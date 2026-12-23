"""Persistent mission checkpoints for the existing Farman controller."""
import sqlite3
import json
import time

def initialize(db):
    with sqlite3.connect(db) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS mission_steps (
            mission TEXT NOT NULL, ordinal INTEGER NOT NULL,
            name TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'pending',
            evidence TEXT, updated REAL NOT NULL,
            PRIMARY KEY(mission, ordinal))""")

def register(db, mission, steps):
    initialize(db)
    with sqlite3.connect(db) as c:
        for i, name in enumerate(steps, 1):
            c.execute("INSERT OR IGNORE INTO mission_steps VALUES (?,?,?,'pending',NULL,?)",
                      (mission,i,name,time.time()))
        actual = c.execute("SELECT name FROM mission_steps WHERE mission=? ORDER BY ordinal",(mission,)).fetchall()
        if [r[0] for r in actual] != list(steps):
            raise ValueError("Mission definition mismatch")

def status(db, mission):
    with sqlite3.connect(db) as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute("SELECT * FROM mission_steps WHERE mission=? ORDER BY ordinal",(mission,))]

def checkpoint(db, mission, ordinal, evidence):
    with sqlite3.connect(db) as c:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT ordinal FROM mission_steps WHERE mission=? AND state!='done' ORDER BY ordinal LIMIT 1",(mission,)).fetchone()
        if not row or row[0] != ordinal:
            raise ValueError("Checkpoint out of sequence")
        c.execute("UPDATE mission_steps SET state='done', evidence=?, updated=? WHERE mission=? AND ordinal=?",
                  (json.dumps(evidence,ensure_ascii=False),time.time(),mission,ordinal))

