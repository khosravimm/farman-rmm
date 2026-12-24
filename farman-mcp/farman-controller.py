"""Farman MCP controller (canonical active source).

Preserves the existing FastMCP Streamable HTTP architecture, single endpoint,
native RMMZit adapter, per-lane durable sequence queue, Logto OAuth verifier,
skill loader and Ghost router hook. All deployment-specific settings are read
from environment variables rather than hardcoded lab values.
"""
import hashlib
import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from contextlib import closing
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

import farman_sequence as sequence
from farman_recovery_migration import migrate
from farman_token_verifier import FarmanTokenVerifier, auth_settings
from rmmzit_adapter import RMMZit

CONTROLLER_VERSION = "0.3.0"
FARMAN_ROOT = Path(os.getenv("FARMAN_ROOT", "/opt/farman-mcp"))
DB = os.getenv("FARMAN_DB", "/var/lib/farman-mcp/state.db")
HOST = os.getenv("FARMAN_HOST", "127.0.0.1")
PORT = int(os.getenv("FARMAN_PORT", "8765"))
RMMZIT_CA = os.getenv("FARMAN_RMMZIT_CA", str(FARMAN_ROOT / "rmmzit-console.pem"))
SKILL_ROOT = Path(os.getenv("FARMAN_SKILL_ROOT", str(FARMAN_ROOT / "skills")))

log = logging.getLogger(__name__)


def _csv_env(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


allowed_hosts = _csv_env("FARMAN_ALLOWED_HOSTS", ["127.0.0.1:*", "localhost:*"])
allowed_origins = _csv_env("FARMAN_ALLOWED_ORIGINS", ["http://127.0.0.1:*", "http://localhost:*"])

mcp = FastMCP(
    "Farman",
    instructions="Use farman_list_skills and farman_load_skill for current operational guidance. Verify target identity and job results.",
    host=HOST,
    port=PORT,
    stateless_http=True,
    json_response=True,
    token_verifier=FarmanTokenVerifier(),
    auth=auth_settings,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    ),
)


def adapter() -> RMMZit:
    credential = Path(os.environ.get("CREDENTIALS_DIRECTORY", "/nonexistent")) / "rmmzit-token"
    if not credential.is_file():
        env_cred = os.getenv("FARMAN_RMMZIT_TOKEN_FILE", "")
        if env_cred and Path(env_cred).is_file():
            credential = Path(env_cred)
        else:
            raise RuntimeError("Dedicated RMMZit service credential not configured")
    return RMMZit(RMMZIT_CA, credential)


def connect() -> sqlite3.Connection:
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    return c


def init_db() -> None:
    Path(DB).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as c, c:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, created REAL NOT NULL, state TEXT NOT NULL, result TEXT)")
        migrate(c)
    sequence.init(connect)


@mcp.tool()
def farman_list_devices() -> list:
    """Read registered devices through the authenticated RMMZit API."""
    return adapter().inventory()


@mcp.tool()
def farman_submit_script(
    device_id: int,
    shell: str,
    script: str,
    timeout: int,
    idempotency_key: str,
    lane: str | None = None,
    depends_on: str | None = None,
) -> dict:
    """Submit an authorized script to the native RMMZit device queue.

    Reuse the same idempotency_key for retries of the identical request.
    Independent devices execute on independent lanes (default lane:
    device:<device_id>) so an offline device never blocks unrelated devices.
    Pass an explicit shared lane or depends_on job UUID to enforce strict
    ordering across dependent multi-device mission steps.
    """
    if device_id <= 0 or shell not in ("bash", "powershell") or not script.strip() or timeout <= 0 or not idempotency_key.strip():
        raise ValueError("Invalid script submission parameters")
    return sequence.enqueue(connect, device_id, shell, script, timeout, idempotency_key, lane=lane, depends_on=depends_on)


@mcp.tool()
def farman_task_status(task_id: int) -> dict:
    """Read native RMMZit task status."""
    return adapter().task_status(task_id)


@mcp.tool()
def farman_cancel_task(task_id: int) -> dict:
    """Request cancellation of a native RMMZit task; verify final state using task status."""
    if task_id <= 0:
        raise ValueError("Invalid task ID")
    return adapter().post("/tasks/" + str(task_id) + "/cancel", {})


@mcp.tool()
def farman_cancel_job(job_id: str) -> dict:
    """Cancel a controller-tracked sequence job (and its native task when submitted)."""
    if not job_id or not job_id.strip():
        raise ValueError("Invalid job ID")
    return sequence.cancel(connect, adapter, job_id.strip())


@mcp.tool()
def farman_run_result(run_id: int) -> dict:
    """Read native RMMZit script run output and exit status."""
    return adapter().run_result(run_id)


@mcp.tool()
def farman_controller_status() -> dict:
    """Return persistent controller queue counts."""
    with closing(connect()) as c:
        return {
            "version": CONTROLLER_VERSION,
            "queue": dict(c.execute("SELECT state,count(*) FROM jobs GROUP BY state").fetchall()),
            "sequence": dict(c.execute("SELECT state,count(*) FROM sequence_jobs GROUP BY state").fetchall()),
        }


@mcp.tool()
def farman_enqueue_health_check() -> str:
    """Queue a local controller health check."""
    key = str(uuid.uuid4())
    with closing(connect()) as c, c:
        c.execute("INSERT INTO jobs (id,created,state,result) VALUES (?,?,'queued',NULL)", (key, time.time()))
    return key


@mcp.tool()
def farman_job_status(job_id: str) -> dict:
    """Retrieve a durable job record."""
    job = sequence.status(connect, job_id)
    if job is not None:
        return job
    with closing(connect()) as c:
        row = c.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(row) if row else {"error": "not found"}


@mcp.tool()
def farman_list_skills() -> list:
    """List versioned Farman operational skills."""
    manifest = SKILL_ROOT / "manifest.json"
    if not manifest.is_file():
        return []
    return json.loads(manifest.read_text(encoding="utf-8"))


@mcp.tool()
def farman_load_skill(name: str) -> str:
    """Load a registered operational skill and verify its integrity."""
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


def worker() -> None:
    from farman_task_reconcile import reconcile_one

    while True:
        try:
            did_work = False
            if reconcile_one(connect, adapter):
                did_work = True
            if sequence.step(connect, adapter):
                did_work = True
            row = None
            with closing(connect()) as c, c:
                c.execute("BEGIN IMMEDIATE")
                row = c.execute("SELECT id FROM jobs WHERE state='queued' AND kind='health' ORDER BY created,id LIMIT 1").fetchone()
                if row:
                    c.execute("UPDATE jobs SET state='running' WHERE id=?", (row["id"],))
            if row:
                did_work = True
                with closing(connect()) as c, c:
                    c.execute("UPDATE jobs SET state='done',result=? WHERE id=?", (json.dumps({"health": "ok"}), row["id"]))
            time.sleep(0.25 if did_work else 1.0)
        except Exception:
            log.exception("Worker loop error; continuing after backoff")
            time.sleep(2.0)


from ghost_route import install

if (SKILL_ROOT / "ghost-native/tools.json").is_file() and (SKILL_ROOT / "ghost-native/linux-tools.json").is_file():
    install(mcp, farman_submit_script, farman_job_status, farman_run_result, FARMAN_ROOT)


if __name__ == "__main__":
    init_db()
    threading.Thread(target=worker, daemon=True).start()
    mcp.run(transport="streamable-http")
