"""Read-only reconciliation of existing native RMMZit tasks."""
import json
import logging
import urllib.error
from contextlib import closing

TERMINAL = {"done", "failed", "cancelled", "expired", "refused"}
log = logging.getLogger(__name__)


def reconcile_one(connect, adapter) -> bool:
    with closing(connect()) as c:
        row = c.execute(
            "SELECT id,native_task_id FROM jobs WHERE kind!='health' "
            "AND state IN ('running','reconcile') AND native_task_id IS NOT NULL "
            "ORDER BY created,id LIMIT 1"
        ).fetchone()
    if row is None:
        return False
    try:
        api = adapter()
        task = api.task_status(row["native_task_id"])
        status = task["status"]
        result = {"task": task}
        if status in TERMINAL and task.get("run_id"):
            result["run"] = api.run_result(task["run_id"])
        with closing(connect()) as c, c:
            c.execute(
                "UPDATE jobs SET state=?,result=?,last_error=NULL WHERE id=?",
                (status if status in TERMINAL else "reconcile", json.dumps(result), row["id"]),
            )
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            with closing(connect()) as c, c:
                c.execute(
                    "UPDATE jobs SET state='failed',last_error=?,result=? WHERE id=?",
                    ("HTTP 404", json.dumps({"error": "native task not found", "http_status": 404}), row["id"]),
                )
        else:
            log.warning("Task reconciliation HTTP error: %d", exc.code)
            with closing(connect()) as c, c:
                c.execute("UPDATE jobs SET last_error=? WHERE id=?", (f"HTTP {exc.code}", row["id"]))
    except Exception as exc:
        log.warning("Task reconciliation failed: %s", type(exc).__name__)
        with closing(connect()) as c, c:
            c.execute("UPDATE jobs SET last_error=? WHERE id=?", (type(exc).__name__, row["id"]))
    return True
