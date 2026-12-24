"""Additive recovery schema migration; existing health jobs preserved."""
import os
import sqlite3
from contextlib import closing

DB = os.getenv("FARMAN_DB", "/var/lib/farman-mcp/state.db")


def migrate(connection: sqlite3.Connection) -> None:
    columns = {r[1] for r in connection.execute("PRAGMA table_info(jobs)")}
    additions = {
        "kind": "TEXT NOT NULL DEFAULT 'health'",
        "native_task_id": "INTEGER",
        "submission_key": "TEXT",
        "submitted_at": "REAL",
        "payload": "TEXT",
        "last_error": "TEXT",
    }
    for name, declaration in additions.items():
        if name not in columns:
            connection.execute(f"ALTER TABLE jobs ADD COLUMN {name} {declaration}")
    connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS jobs_submission_key ON jobs(submission_key)")
    connection.execute("UPDATE jobs SET state='queued' WHERE state='running' AND kind='health'")
    connection.execute("UPDATE jobs SET state='reconcile' WHERE state='running' AND kind!='health'")


if __name__ == "__main__":
    with closing(sqlite3.connect(DB)) as c:
        with c:
            c.execute("BEGIN IMMEDIATE")
            migrate(c)
        print("RECOVERY_SCHEMA_OK")
