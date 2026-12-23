"""Farman local controller OAuth integration rc.15."""
import sqlite3, os, time, json, threading, uuid
from pathlib import Path
from rmmzit_adapter import RMMZit
from mcp.server.fastmcp import FastMCP
DB = os.getenv("FARMAN_DB", "/var/lib/farman-mcp/state.db")
from farman_token_verifier import FarmanTokenVerifier, auth_settings
from mcp.server.transport_security import TransportSecuritySettings
mcp = FastMCP("Farman", instructions="Use farman_list_skills and farman_load_skill for current operational guidance. Verify target identity and job results.", host="127.0.0.1", port=8765, stateless_http=True, json_response=True,
              token_verifier=FarmanTokenVerifier(), auth=auth_settings,
              transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=True,
                  allowed_hosts=["127.0.0.1:*", "localhost:*", "mcp.mmkhosravi.ir", "mcp.mmkhosravi.ir:443"],
                  allowed_origins=["https://mcp.mmkhosravi.ir", "https://chatgpt.com"]))
def adapter():
    credential = Path(os.environ.get("CREDENTIALS_DIRECTORY", "/nonexistent")) / "rmmzit-token"
    if not credential.is_file():
        raise RuntimeError("Dedicated RMMZit service credential not configured")
    return RMMZit("/opt/farman-mcp/rmmzit-console.pem", credential)

@mcp.tool()
def farman_list_devices() -> list:
    """Read registered devices through the authenticated RMMZit API."""
    return adapter().inventory()

@mcp.tool()
def farman_submit_script(device_id: int, shell: str, script: str, timeout: int, idempotency_key: str) -> dict:
    """Submit an authorized script to the native RMMZit device queue. Reuse the same idempotency key for retries of the identical request. Returns durable controller job; poll farman_job_status for native task ID and terminal result."""
    if device_id <= 0 or shell not in ("bash","powershell") or not script.strip() or timeout <= 0 or not idempotency_key.strip():
        raise ValueError("Invalid script submission parameters")
    return sequence.enqueue(connect,device_id,shell,script,timeout,idempotency_key)

@mcp.tool()
def farman_task_status(task_id: int) -> dict:
    """Read native RMMZit task status."""
    return adapter().task_status(task_id)

@mcp.tool()
def farman_cancel_task(task_id: int) -> dict:
    """Request cancellation of a native RMMZit task; verify final state using task status."""
    if task_id <= 0:
        raise ValueError("Invalid task ID")
    return adapter().post("/tasks/"+str(task_id)+"/cancel",{})

@mcp.tool()
def farman_run_result(run_id: int) -> dict:
    """Read native RMMZit script run output and exit status."""
    return adapter().run_result(run_id)

def connect():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    return c
with connect() as c:
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, created REAL NOT NULL, state TEXT NOT NULL, result TEXT)")
    from farman_recovery_migration import migrate
    migrate(c)
import farman_sequence as sequence
sequence.init(connect)
@mcp.tool()
def farman_controller_status() -> dict:
    """Return persistent controller queue counts."""
    with connect() as c:
        return {"version":"0.2.0-rc.41", "queue":dict(c.execute("SELECT state,count(*) FROM jobs GROUP BY state").fetchall()),"sequence":dict(c.execute("SELECT state,count(*) FROM sequence_jobs GROUP BY state").fetchall())}
@mcp.tool()
def farman_enqueue_health_check() -> str:
    """Queue a local controller health check."""
    key = str(uuid.uuid4())
    with connect() as c:
        c.execute("INSERT INTO jobs (id,created,state,result) VALUES (?,?,'queued',NULL)", (key,time.time()))
    return key
@mcp.tool()
def farman_job_status(job_id: str) -> dict:
    """Retrieve a durable job record."""
    job=sequence.status(connect,job_id)
    if job is not None:return job
    with connect() as c:
        row = c.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(row) if row else {"error":"not found"}

SKILL_ROOT = Path("/opt/farman-mcp/skills")
@mcp.tool()
def farman_list_skills() -> list:
    """List versioned Farman operational skills."""
    return json.loads((SKILL_ROOT / "manifest.json").read_text())

@mcp.tool()
def farman_load_skill(name: str) -> str:
    """Load a registered operational skill and verify its integrity."""
    import hashlib
    for entry in farman_list_skills():
        if entry["name"] == name:
            path = (SKILL_ROOT / entry["path"]).resolve()
            if not path.is_relative_to(SKILL_ROOT.resolve()):
                raise ValueError("Invalid skill path")
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError("Skill integrity mismatch")
            return data.decode("utf-8")
    raise ValueError("Unknown skill")

def worker():
    from farman_task_reconcile import reconcile_one
    while True:
        if reconcile_one(connect, adapter):
            time.sleep(1)
            continue
        if sequence.step(connect,adapter):
            time.sleep(1)
            continue
        with connect() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT id FROM jobs WHERE state='queued' AND kind='health' ORDER BY created,id LIMIT 1").fetchone()
            if row:
                c.execute("UPDATE jobs SET state='running' WHERE id=?", (row["id"],))
        if row:
            with connect() as c:
                c.execute("UPDATE jobs SET state='done',result=? WHERE id=?", (json.dumps({"health":"ok"}),row["id"]))
        else:
            time.sleep(1)
from ghost_route import install
install(mcp, farman_submit_script, farman_job_status, farman_run_result, Path("/opt/farman-mcp"))
if __name__ == "__main__":
    threading.Thread(target=worker,daemon=True).start()
    mcp.run(transport="streamable-http")
