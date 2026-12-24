#!/usr/bin/env python3
"""Synchronize native OS tags using the existing RMMZit inventory.

Passes PostgreSQL credentials via libpq environment variables instead of argv
(fixes C-F13 / D-F07).
"""
import os
import subprocess
from urllib.parse import unquote, urlparse

SQL = """
BEGIN;
LOCK TABLE tags, device_tags IN SHARE ROW EXCLUSIVE MODE;
INSERT INTO tags(name,created_by,created_at)
SELECT n,'farman-postinstall',now()
FROM (VALUES ('OS-Linux'),('OS-Windows')) AS v(n)
WHERE NOT EXISTS (SELECT 1 FROM tags WHERE name=v.n);
DELETE FROM device_tags dt USING tags t, devices d
WHERE dt.tag_id=t.id AND dt.device_id=d.id
AND t.created_by='farman-postinstall'
AND t.name IN ('OS-Linux','OS-Windows')
AND t.name IS DISTINCT FROM CASE
 WHEN lower(d.os) ~ '(linux|ubuntu|debian|fedora|centos|rocky|almalinux|suse|arch linux)' THEN 'OS-Linux'
 WHEN lower(d.os) LIKE '%windows%' THEN 'OS-Windows'
 END;
INSERT INTO device_tags(device_id,tag_id)
SELECT d.id,t.id FROM devices d JOIN tags t ON t.name=CASE
 WHEN lower(d.os) ~ '(linux|ubuntu|debian|fedora|centos|rocky|almalinux|suse|arch linux)' THEN 'OS-Linux'
 WHEN lower(d.os) LIKE '%windows%' THEN 'OS-Windows'
 END
WHERE t.created_by='farman-postinstall'
AND NOT EXISTS (SELECT 1 FROM device_tags dt WHERE dt.device_id=d.id AND dt.tag_id=t.id);
COMMIT;
SELECT t.id,t.name,count(dt.device_id) AS devices FROM tags t
LEFT JOIN device_tags dt ON dt.tag_id=t.id
WHERE t.name IN ('OS-Linux','OS-Windows') GROUP BY t.id,t.name ORDER BY t.name;
"""


def pg_env(db_url: str) -> dict:
    u = urlparse(db_url)
    if u.scheme not in ("postgres", "postgresql") or not u.hostname:
        raise ValueError("RMMZIT_DB must be a postgres:// URL")
    env = dict(os.environ)
    env["PGHOST"] = u.hostname
    env["PGPORT"] = str(u.port or 5432)
    if u.username:
        env["PGUSER"] = unquote(u.username)
    if u.password:
        env["PGPASSWORD"] = unquote(u.password)
    dbname = u.path.lstrip("/")
    if dbname:
        env["PGDATABASE"] = unquote(dbname)
    q = dict(part.split("=", 1) for part in u.query.split("&") if "=" in part)
    if "sslmode" in q:
        env["PGSSLMODE"] = q["sslmode"]
    return env


if __name__ == "__main__":
    env = pg_env(os.environ["RMMZIT_DB"])
    subprocess.run(["psql", "-X", "-v", "ON_ERROR_STOP=1", "-f", "-"], input=SQL, env=env, text=True, check=True)
