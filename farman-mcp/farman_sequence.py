"""Durable per-lane sequential job coordinator over native RMMZit tasks.

Fixes Head-of-Line Blocking (C-F01 / D-F04) while preserving ordering:
- Each job runs in a lane (default: "device:<device_id>").
- Jobs inside the same lane (or linked via depends_on) execute strictly in seq
  order.
- Offline devices, ambiguous submissions or failing tasks in one lane never
  block unrelated lanes.
- Uses native RMMZit 24h Idempotency-Key retention (internal/store/idempotency.go)
  and treats done, failed, cancelled, expired and refused as terminal states.
"""
import json
import logging
import time
import uuid
from contextlib import closing

TERMINAL = ("done", "failed", "cancelled", "expired", "refused")
FAILED_TERMINAL = ("failed", "cancelled", "expired", "refused")
IDEMPOTENCY_TTL = 86400  # Matches internal/store.IdempotencyTTL (24 * time.Hour)
RETRY_BASE_SECONDS = 2.0
RETRY_MAX_SECONDS = 60.0
DEFINITIVE_HTTP_ERRORS = (400, 401, 403, 404, 422)

log = logging.getLogger(__name__)


def _default_lane(payload_json: str) -> str:
    try:
        device_id = json.loads(payload_json)[0]
        return f"device:{int(device_id)}"
    except (ValueError, TypeError, IndexError):
        return "global"


def _backoff(attempts: int) -> float:
    return min(RETRY_MAX_SECONDS, RETRY_BASE_SECONDS * (2 ** max(0, attempts - 1)))


def init(connect) -> None:
    with closing(connect()) as c, c:
        c.execute(
            """CREATE TABLE IF NOT EXISTS sequence_jobs (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                id TEXT UNIQUE NOT NULL,
                idem TEXT UNIQUE NOT NULL,
                payload TEXT NOT NULL,
                state TEXT NOT NULL,
                native_id INTEGER,
                submitted REAL,
                result TEXT,
                error TEXT
            )"""
        )
        cols = {r[1] for r in c.execute("PRAGMA table_info(sequence_jobs)")}
        additions = {
            "lane": "TEXT",
            "depends_on": "TEXT",
            "updated_at": "REAL",
            "attempts": "INTEGER NOT NULL DEFAULT 0",
            "next_attempt_at": "REAL NOT NULL DEFAULT 0",
        }
        for name, decl in additions.items():
            if name not in cols:
                c.execute(f"ALTER TABLE sequence_jobs ADD COLUMN {name} {decl}")
        # Backfill legacy rows with per-device lane to eliminate cross-device HOL blocking.
        legacy = c.execute("SELECT id, payload FROM sequence_jobs WHERE lane IS NULL").fetchall()
        for row in legacy:
            c.execute("UPDATE sequence_jobs SET lane=? WHERE id=?", (_default_lane(row["payload"]), row["id"]))


def enqueue(
    connect, device_id: int, shell: str, script: str, timeout: int, key: str,
    lane: str | None = None, depends_on: str | None = None,
    execution_context: str = "system", target_user: str | None = None,
) -> dict:
    payload = json.dumps(
        [device_id, shell, script, timeout, execution_context, target_user],
        ensure_ascii=False,
    )
    job_lane = (lane or f"device:{int(device_id)}").strip()
    if not job_lane:
        job_lane = f"device:{int(device_id)}"
    dep = depends_on.strip() if isinstance(depends_on, str) and depends_on.strip() else None
    now = time.time()
    with closing(connect()) as c, c:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT * FROM sequence_jobs WHERE idem=?", (key,)).fetchone()
        if row:
            if row["payload"] != payload:
                return {"error": "idempotency payload conflict"}
            return dict(row)
        if dep:
            parent = c.execute("SELECT id FROM sequence_jobs WHERE id=?", (dep,)).fetchone()
            if not parent:
                return {"error": f"depends_on job not found: {dep}"}
        jid = str(uuid.uuid4())
        c.execute(
            "INSERT INTO sequence_jobs(id,idem,payload,state,lane,depends_on,updated_at,attempts,next_attempt_at) "
            "VALUES(?,?,?,'queued',?,?,?,?,0)",
            (jid, key, payload, job_lane, dep, now, 0),
        )
        return dict(c.execute("SELECT * FROM sequence_jobs WHERE id=?", (jid,)).fetchone())


def status(connect, jid: str) -> dict | None:
    with closing(connect()) as c:
        row = c.execute("SELECT * FROM sequence_jobs WHERE id=?", (jid,)).fetchone()
        return dict(row) if row else None


def cancel(connect, adapter, jid: str) -> dict:
    now = time.time()
    with closing(connect()) as c, c:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT * FROM sequence_jobs WHERE id=?", (jid,)).fetchone()
        if not row:
            return {"error": "not found"}
        j = dict(row)
        if j["state"] in TERMINAL:
            return j
        if j["native_id"] is None:
            note = {"cancelled_before_submission": j["state"] == "queued", "warning": "submitted state cancelled locally; verify no duplicate" if j["state"] == "submitting" else None}
            c.execute(
                "UPDATE sequence_jobs SET state='cancelled', result=?, error=NULL, updated_at=? WHERE id=?",
                (json.dumps(note), now, jid),
            )
            return dict(c.execute("SELECT * FROM sequence_jobs WHERE id=?", (jid,)).fetchone())
    # Native task exists: request cancellation through the native API.
    res = adapter().post(f"/tasks/{int(j['native_id'])}/cancel", {})
    with closing(connect()) as c, c:
        if not res.get("error"):
            c.execute("UPDATE sequence_jobs SET state='cancelled', result=?, error=NULL, updated_at=? WHERE id=?", (json.dumps(res), now, jid))
        else:
            c.execute("UPDATE sequence_jobs SET error=?, updated_at=? WHERE id=?", (json.dumps(res), now, jid))
        return dict(c.execute("SELECT * FROM sequence_jobs WHERE id=?", (jid,)).fetchone())


def _select_next_job(c, now: float):
    placeholders = ",".join("?" for _ in TERMINAL)
    # Oldest non-terminal row per lane (per-lane FIFO head).
    heads = c.execute(
        f"""SELECT s.* FROM sequence_jobs s
            JOIN (
                SELECT lane, MIN(seq) AS head_seq
                FROM sequence_jobs
                WHERE state NOT IN ({placeholders})
                GROUP BY lane
            ) h ON s.lane = h.lane AND s.seq = h.head_seq
            WHERE COALESCE(s.next_attempt_at, 0) <= ?
            ORDER BY COALESCE(s.updated_at, 0) ASC, s.seq ASC""",
        (*TERMINAL, now),
    ).fetchall()
    for head in heads:
        dep = head["depends_on"]
        if dep:
            parent = c.execute("SELECT state FROM sequence_jobs WHERE id=?", (dep,)).fetchone()
            if parent and parent["state"] not in TERMINAL:
                continue
        return head
    return None


def step(connect, adapter) -> bool:
    now = time.time()
    with closing(connect()) as c, c:
        c.execute("BEGIN IMMEDIATE")
        row = _select_next_job(c, now)
        if not row:
            return False
        j = dict(row)
        dep = j.get("depends_on")
        if dep:
            parent = c.execute("SELECT state FROM sequence_jobs WHERE id=?", (dep,)).fetchone()
            if parent and parent["state"] in FAILED_TERMINAL:
                err_msg = f"dependency {dep} terminated with state '{parent['state']}'"
                c.execute(
                    "UPDATE sequence_jobs SET state='failed', error=?, result=?, updated_at=? WHERE id=?",
                    (err_msg, json.dumps({"error": err_msg, "dependency": dep, "dependency_state": parent["state"]}), now, j["id"]),
                )
                return True
        if j["state"] == "queued":
            c.execute(
                "UPDATE sequence_jobs SET state='submitting', submitted=?, updated_at=? WHERE id=?",
                (now, now, j["id"]),
            )
            j["submitted"] = now
            j["state"] = "submitting"
        else:
            c.execute("UPDATE sequence_jobs SET updated_at=? WHERE id=?", (now, j["id"]))

    try:
        if j["native_id"] is None:
            submitted_at = j["submitted"] if j["submitted"] is not None else now
            if now - submitted_at >= IDEMPOTENCY_TTL:
                msg = "Ambiguous submission exceeded 24h native idempotency TTL; manual reconciliation required"
                with closing(connect()) as c, c:
                    c.execute(
                        "UPDATE sequence_jobs SET state='expired', error=?, result=?, updated_at=? WHERE id=?",
                        (msg, json.dumps({"error": msg, "reconciliation_required": True}), now, j["id"]),
                    )
                log.error("Sequence job %s expired after idempotency TTL", j["id"])
                return True

            payload = json.loads(j["payload"])
            # Backward compatibility for jobs persisted before execution-context support.
            if len(payload) == 4:
                payload.extend(["system", None])
            device_id, shell, script, timeout, execution_context, target_user = payload
            run_as = "user" if execution_context == "user" and shell == "powershell" else None
            native_user = target_user if run_as else None
            r = adapter().submit_script(
                device_id, shell, script, timeout, j["idem"],
                run_as=run_as, user=native_user,
            )
            if r.get("error"):
                code = r.get("http_status", 0)
                if code in DEFINITIVE_HTTP_ERRORS:
                    with closing(connect()) as c, c:
                        c.execute(
                            "UPDATE sequence_jobs SET state='failed', result=?, error=?, updated_at=? WHERE id=?",
                            (json.dumps(r), f"HTTP {code}", now, j["id"]),
                        )
                    return True
                attempts = int(j.get("attempts") or 0) + 1
                delay = _backoff(attempts)
                with closing(connect()) as c, c:
                    c.execute(
                        "UPDATE sequence_jobs SET error=?, attempts=?, next_attempt_at=?, updated_at=? WHERE id=?",
                        (str(r), attempts, now + delay, now, j["id"]),
                    )
                log.warning("Sequence job %s retryable submission error (attempt %d, backoff %.1fs)", j["id"], attempts, delay)
                return True

            with closing(connect()) as c, c:
                c.execute(
                    "UPDATE sequence_jobs SET state='running', native_id=?, error=NULL, attempts=0, next_attempt_at=0, updated_at=? WHERE id=?",
                    (int(r["id"]), now, j["id"]),
                )
        else:
            r = adapter().task_status(j["native_id"])
            if r.get("status") in TERMINAL:
                with closing(connect()) as c, c:
                    c.execute(
                        "UPDATE sequence_jobs SET state=?, result=?, error=NULL, attempts=0, next_attempt_at=0, updated_at=? WHERE id=?",
                        (r["status"], json.dumps(r), now, j["id"]),
                    )
            else:
                with closing(connect()) as c, c:
                    c.execute("UPDATE sequence_jobs SET error=NULL, next_attempt_at=?, updated_at=? WHERE id=?", (now + 1.0, now, j["id"]))
    except Exception as exc:
        attempts = int(j.get("attempts") or 0) + 1
        delay = _backoff(attempts)
        with closing(connect()) as c, c:
            c.execute(
                "UPDATE sequence_jobs SET error=?, attempts=?, next_attempt_at=?, updated_at=? WHERE id=?",
                (str(exc), attempts, now + delay, now, j["id"]),
            )
        log.warning("Sequence job %s reconciliation pending (attempt %d): %s", j["id"], attempts, type(exc).__name__)
    return True
