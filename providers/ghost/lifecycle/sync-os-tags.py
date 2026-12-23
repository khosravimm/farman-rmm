#!/usr/bin/env python3
"""Synchronize native OS tags using the existing RMMZit inventory."""
import os
import subprocess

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
if __name__ == "__main__":
    subprocess.run(["psql","-X","-d",os.environ["RMMZIT_DB"],"-v","ON_ERROR_STOP=1","-f","-"],input=SQL,text=True,check=True)
