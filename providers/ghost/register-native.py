#!/usr/bin/env python3
"""Generate native library specifications for the local installer command."""
import argparse
import os
import json
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    linux = (args.bundle / "lifecycle/ensure-linux.sh").read_text()
    windows = (args.bundle / "lifecycle/ensure-windows.ps1").read_text()
    import base64
    import shlex
    from urllib.parse import urlparse
    enc = lambda s: base64.b64encode(s.encode()).decode()
    base = os.environ["GHOST_PACKAGE_BASE_URL"].rstrip("/")
    if urlparse(base).scheme != "https" or not urlparse(base).hostname:
        raise ValueError("GHOST_PACKAGE_BASE_URL must be an HTTPS URL")
    linux_body = "set -eu\nexport GHOST_PACKAGE_BASE_URL=" + shlex.quote(base) + "\nw=$(mktemp -d)\ntrap 'rm -rf \"$w\"' EXIT\ncurl -fsSL --retry 2 \"$GHOST_PACKAGE_BASE_URL/release.json\" -o \"$w/release.json\"\nprintf %s " + enc(linux) + " | base64 -d > \"$w/ensure.sh\"\nbash \"$w/ensure.sh\" \"$w/release.json\"\n"
    windows_body = "$ErrorActionPreference='Stop'\n$env:GHOST_PACKAGE_BASE_URL='" + base.replace("'", "''") + "'\n$w=Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())\nNew-Item -ItemType Directory $w | Out-Null\ntry {\nInvoke-WebRequest -UseBasicParsing -Uri ($env:GHOST_PACKAGE_BASE_URL + '/release.json') -OutFile (Join-Path $w 'release.json')\n"
    windows_body += "[IO.File]::WriteAllBytes((Join-Path $w 'ensure.ps1'),[Convert]::FromBase64String('" + enc(windows) + "'))\n"
    windows_body += "& (Join-Path $w 'ensure.ps1') -Manifest (Join-Path $w 'release.json')\n} finally { Remove-Item $w -Recurse -Force }\n"
    # Capture actual MCP schemas after the existing Manager returns successfully.
    linux_body += """python3 - "$w/release.json" <<'GHOST_SCHEMA_PY'
import json, os, subprocess, sys
v=json.load(open(sys.argv[1]))["upstream_version"]
p=subprocess.Popen([os.path.join(os.environ.get("GHOST_ROOT","/opt/farman/ghost"),v,"ghost-mcp")],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def send(req):
    p.stdin.write(json.dumps(req)+"\\n"); p.stdin.flush()
    if "id" in req:
        while True:
            line=p.stdout.readline()
            if not line: raise RuntimeError("Ghost closed stdout")
            result=json.loads(line)
            if result.get("id")==req["id"]:
                if "error" in result: raise RuntimeError(str(result["error"]))
                return result["result"]
try:
    send(dict(jsonrpc="2.0",id=1,method="initialize",params=dict(protocolVersion="2024-11-05",capabilities={},clientInfo=dict(name="farman",version="1.0"))))
    send(dict(jsonrpc="2.0",method="notifications/initialized"))
    tools=[]; cursor=None
    while True:
        page=send(dict(jsonrpc="2.0",id=2,method="tools/list",params={"cursor":cursor} if cursor else {}))
        tools.extend(page["tools"]); cursor=page.get("nextCursor")
        if not cursor: break
    print("GHOST_SCHEMA:"+json.dumps(dict(version=v,tools=tools),ensure_ascii=True))
finally:
    p.terminate(); p.wait()
GHOST_SCHEMA_PY
"""
    windows_capture = r"""
$v=(Get-Content (Join-Path $w 'release.json') -Raw | ConvertFrom-Json).upstream_version
$p=New-Object Diagnostics.Process
$p.StartInfo.FileName=Join-Path 'D:\AI-LAB\Releases\Ghost' "$v\bin\ghost-mcp.exe"
$p.StartInfo.UseShellExecute=$false
$p.StartInfo.RedirectStandardInput=$true
$p.StartInfo.RedirectStandardOutput=$true
$p.StartInfo.CreateNoWindow=$true
[void]$p.Start()
function Send-Ghost($req) {
 $p.StandardInput.WriteLine(($req | ConvertTo-Json -Compress -Depth 50)); $p.StandardInput.Flush()
 if ($req.ContainsKey('id')) {
  do {
   $line=$p.StandardOutput.ReadLine()
   if ($null -eq $line) { throw 'Ghost closed stdout' }
   $reply=$line | ConvertFrom-Json
  } until ($reply.id -eq $req.id)
  if ($reply.error) { throw ($reply.error | ConvertTo-Json -Compress) }
  return $reply.result
 }
}
try {
 $null=Send-Ghost @{jsonrpc='2.0';id=1;method='initialize';params=@{protocolVersion='2024-11-05';capabilities=@{};clientInfo=@{name='farman';version='1.0'}}}
 Send-Ghost @{jsonrpc='2.0';method='notifications/initialized'}
 $tools=@(); $cursor=$null
 do {
  $params=@{}; if ($cursor) { $params.cursor=$cursor }
  $page=Send-Ghost @{jsonrpc='2.0';id=2;method='tools/list';params=$params}
  $tools+=@($page.tools); $cursor=$page.nextCursor
 } while ($cursor)
 Write-Output ('GHOST_SCHEMA:'+(@{version=$v;tools=$tools}|ConvertTo-Json -Depth 50 -Compress))
} finally { if (!$p.HasExited) { $p.Kill() }; $p.Dispose() }
"""
    windows_body = windows_body.replace("} finally { Remove-Item $w -Recurse -Force }", windows_capture + "\n} finally { Remove-Item $w -Recurse -Force }")
    import subprocess
    db = os.environ["RMMZIT_DB"]
    def tag_id(name):
        query = "SELECT id FROM tags WHERE name = '" + name + "' AND created_by = 'farman-postinstall'"
        return int(subprocess.check_output(["psql", "-XAt", "-d", db, "-v", "ON_ERROR_STOP=1", "-c", query], text=True).strip())
    import socket
    hostname = socket.gethostname().replace("'", "''")
    server = int(os.environ.get("FARMAN_SERVER_DEVICE_ID") or subprocess.check_output(
        ["psql", "-XAt", "-d", db, "-v", "ON_ERROR_STOP=1", "-c",
         "SELECT id FROM devices WHERE lower(hostname)=lower('" + hostname + "')"], text=True).strip())
    def server_body(filename):
        body = (args.bundle / "lifecycle" / filename).read_text()
        return "set -euo pipefail\nset -a\nsource /etc/rmmzit/server.env\nset +a\nexport GHOST_INTEGRATION_BUNDLE=" + shlex.quote(str(args.bundle.resolve())) + "\nprintf %s " + enc(body) + " | base64 -d | python3 -\n"
    entries = [
        dict(Name="Farman OS Tag Sync", Shell="bash", Body=server_body("sync-os-tags.py"),
             Timeout=1500, Days=list(range(7)), Minutes=list(range(0,1440,60)), Target={"devices":[server]}),
        dict(Name="Farman Ghost Update Check", Shell="bash", Body=server_body("discover-release.py"),
             Timeout=1500, Days=list(range(7)), Minutes=list(range(0,1440,360)), Target={"devices":[server]})
    ]
    for name, shell, script, env in (
        ("Farman Ghost Ensure Linux", "bash", linux_body, "OS-Linux"),
        ("Farman Ghost Ensure Windows", "powershell", windows_body, "OS-Windows"),
    ):
        tag = tag_id(env)
        if tag <= 0:
            raise ValueError("Existing OS tag required")
        entries.append(dict(Name=name, Shell=shell, Body=script,
            Timeout=int(os.environ.get("GHOST_JOB_TIMEOUT", "1500")),
            Days=list(range(7)), Minutes=list(range(int(os.environ.get("GHOST_SCHEDULE_OFFSET", "15")),1440,60)),
            Target={"tags": [tag]}))
    # Registration uses the existing local PostgreSQL installation and native tables.
    import subprocess
    db = os.environ.get("RMMZIT_DB")
    if not db:
        raise RuntimeError("RMMZIT_DB must be supplied by the existing installer environment")
    env = dict(os.environ)
    def sql(statement):
        subprocess.run(["psql", "-X", "-d", db, "-v", "ON_ERROR_STOP=1", "-f", "-"], input=statement, text=True, env=env, check=True)
    if args.check:
        sql("SELECT 1 FROM scripts LIMIT 0; SELECT 1 FROM script_schedules LIMIT 0;")
        return
    def literal(value):
        return "'" + str(value).replace("'", "''") + "'"
    statements = ["BEGIN;", "SET LOCAL standard_conforming_strings=on;", "LOCK TABLE scripts, script_schedules IN SHARE ROW EXCLUSIVE MODE;"]
    for e in entries:
        name = literal(e["Name"])
        target = literal(json.dumps(e["Target"]))
        days = "ARRAY[" + ",".join(map(str,e["Days"])) + "]"
        minutes = e["Minutes"]
        minute = minutes[0]
        if not 0 <= minute < 1440 or not 5 <= e["Timeout"] <= 1500:
            raise ValueError("Invalid native schedule or timeout")
        statements.append(f"""DO $farman$ BEGIN IF EXISTS (SELECT 1 FROM scripts WHERE name={name} AND updated_by<>\'farman-postinstall\') THEN RAISE EXCEPTION \'Managed script name collision\'; END IF; END $farman$;""")
        statements.append(f"""INSERT INTO scripts(name,description,shell,body,timeout,updated_by,updated_at)
VALUES ({name},'Farman managed Ghost lifecycle',{literal(e['Shell'])},{literal(e['Body'])},{e['Timeout']},'farman-postinstall',now())
ON CONFLICT(name) DO UPDATE SET body=EXCLUDED.body,shell=EXCLUDED.shell,timeout=EXCLUDED.timeout,updated_at=now()
WHERE scripts.updated_by='farman-postinstall';""")
        statements.append(f"""DELETE FROM script_schedules x USING scripts s
WHERE x.script_id=s.id AND s.name={name} AND x.created_by='farman-postinstall'
AND (x.minute NOT IN ({",".join(map(str,minutes))}) OR x.target<>{target}::jsonb OR x.days<>{days});""")
        for minute in minutes:
            statements.append(f"""UPDATE script_schedules x SET enabled=true FROM scripts s
WHERE x.script_id=s.id AND s.name={name} AND x.created_by='farman-postinstall'
AND x.minute={minute} AND x.target={target}::jsonb AND x.days={days};""")
            statements.append(f"""INSERT INTO script_schedules(script_id,target,days,minute,enabled,created_by)
SELECT s.id,{target}::jsonb,{days},{minute},true,'farman-postinstall' FROM scripts s
WHERE s.name={name} AND s.updated_by='farman-postinstall'
AND NOT EXISTS (SELECT 1 FROM script_schedules x WHERE x.script_id=s.id AND x.target={target}::jsonb AND x.days={days} AND x.minute={minute});""")
    statements.append("COMMIT;")
    sql("\n".join(statements))

if __name__ == "__main__":
    main()
