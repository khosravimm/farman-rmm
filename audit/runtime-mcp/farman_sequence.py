import json,time,uuid,logging
TERMINAL=("done","failed","cancelled","expired")
def init(connect):
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS sequence_jobs (seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL, idem TEXT UNIQUE NOT NULL, payload TEXT NOT NULL, state TEXT NOT NULL, native_id INTEGER, submitted REAL, result TEXT, error TEXT)")
def enqueue(connect,device_id,shell,script,timeout,key):
    payload=json.dumps([device_id,shell,script,timeout],ensure_ascii=False)
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        row=c.execute("SELECT * FROM sequence_jobs WHERE idem=?",(key,)).fetchone()
        if row:
            if row["payload"]!=payload: return {"error":"idempotency payload conflict"}
            return dict(row)
        jid=str(uuid.uuid4())
        c.execute("INSERT INTO sequence_jobs(id,idem,payload,state) VALUES(?,?,?,'queued')",(jid,key,payload))
        return dict(c.execute("SELECT * FROM sequence_jobs WHERE id=?",(jid,)).fetchone())
def status(connect,jid):
    with connect() as c:
        row=c.execute("SELECT * FROM sequence_jobs WHERE id=?",(jid,)).fetchone()
        return dict(row) if row else None
def step(connect,adapter):
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        row=c.execute("SELECT * FROM sequence_jobs WHERE state NOT IN ('done','failed','cancelled','expired') ORDER BY seq LIMIT 1").fetchone()
        if not row:return False
        j=dict(row)
        if j["state"]=="queued":
            c.execute("UPDATE sequence_jobs SET state='submitting',submitted=? WHERE id=?",(time.time(),j["id"]))
            j["submitted"]=time.time()
    try:
        if j["native_id"] is None:
            if time.time()-j["submitted"]>=86400:
                raise RuntimeError("Ambiguous submission outside native idempotency retention; manual reconciliation required")
            r=adapter().submit_script(*json.loads(j["payload"]),j["idem"])
            if r.get("error"):
                code=r.get("http_status",0)
                if code in (400,401,403,404,422):
                    with connect() as c:c.execute("UPDATE sequence_jobs SET state='failed',result=? WHERE id=?",(json.dumps(r),j["id"]))
                    return True
                raise RuntimeError(str(r))
            with connect() as c:c.execute("UPDATE sequence_jobs SET state='running',native_id=?,error=NULL WHERE id=?",(int(r["id"]),j["id"]))
        else:
            r=adapter().task_status(j["native_id"])
            if r["status"] in TERMINAL:
                with connect() as c:c.execute("UPDATE sequence_jobs SET state=?,result=?,error=NULL WHERE id=?",(r["status"],json.dumps(r),j["id"]))
    except Exception as e:
        with connect() as c:c.execute("UPDATE sequence_jobs SET error=? WHERE id=?",(str(e),j["id"]))
        logging.warning("Sequence job %s reconciliation pending",j["id"])
    return True
