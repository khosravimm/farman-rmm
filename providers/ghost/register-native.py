#!/usr/bin/env python3
"""Register or update the four Farman Ghost lifecycle scripts in native RMMZit tables.

Security:
- Validates GHOST_PACKAGE_BASE_URL is HTTPS.
- Passes PostgreSQL credentials via libpq environment variables rather than argv
  (fixes C-F13 / D-F07).
- Avoids hardcoded lab paths (uses FARMAN_GHOST_WINDOWS_ROOT / GHOST_ROOT).
"""
import argparse
import base64
import json
import os
import shlex
import socket
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlparse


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


def build_script_bodies(bundle: Path, base_url: str, linux_root: str, windows_root: str):
    parsed = urlparse(base_url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("GHOST_PACKAGE_BASE_URL must be an HTTPS URL")
    base = base_url.rstrip("/")
    enc = lambda s: base64.b64encode(s.encode("utf-8")).decode("ascii")

    linux = (bundle / "lifecycle/ensure-linux.sh").read_text(encoding="utf-8")
    windows = (bundle / "lifecycle/ensure-windows.ps1").read_text(encoding="utf-8")
    invoke_path = bundle / "runtime/windows/transport/invoke.ps1"
    invoke_b64 = enc(invoke_path.read_text(encoding="utf-8")) if invoke_path.is_file() else ""
    reg_path = bundle / "runtime/windows/register-transport.ps1"
    reg_b64 = enc(reg_path.read_text(encoding="utf-8")) if reg_path.is_file() else ""

    linux_body = (
        "set -eu\n"
        f"export GHOST_PACKAGE_BASE_URL={shlex.quote(base)}\n"
        f"export GHOST_ROOT={shlex.quote(linux_root)}\n"
        "w=$(mktemp -d)\n"
        "trap 'rm -rf \"$w\"' EXIT\n"
        "curl -4 -fsSL --retry 2 \"$GHOST_PACKAGE_BASE_URL/release.json\" -o \"$w/release.json\"\n"
        f"printf %s {enc(linux)} | base64 -d > \"$w/ensure.sh\"\n"
        "bash \"$w/ensure.sh\" \"$w/release.json\"\n"
    )


    win_base = base.replace("'", "''")
    win_root = windows_root.replace("'", "''")
    windows_body = (
        "$ErrorActionPreference='Stop'\n"
        f"$env:GHOST_PACKAGE_BASE_URL='{win_base}'\n"
        f"$root = if ($env:FARMAN_GHOST_ROOT) {{ $env:FARMAN_GHOST_ROOT }} else {{ '{win_root}' }}\n"
        "$w = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())\n"
        "New-Item -ItemType Directory $w | Out-Null\n"
        "try {\n"
        "$curl = Get-Command curl.exe -ErrorAction Stop; & $curl.Source -4 --silent --show-error --fail --location --retry 2 --output (Join-Path $w 'release.json') ($env:GHOST_PACKAGE_BASE_URL + '/release.json'); if ($LASTEXITCODE -ne 0) { throw 'Failed to download Ghost release manifest' }\n"
        f"[IO.File]::WriteAllBytes((Join-Path $w 'ensure.ps1'), [Convert]::FromBase64String('{enc(windows)}'))\n"
    )
    windows_body += (
        "$iu = $env:FARMAN_GHOST_INTERACTIVE_USER; "
        "if ([string]::IsNullOrWhiteSpace($iu)) { "
        "$t = Get-ScheduledTask -TaskName 'Farman-Ghost-MCP-Invoke' -ErrorAction SilentlyContinue; "
        "if ($null -ne $t -and $null -ne $t.Principal) { $iu = $t.Principal.UserId } "
        "}; "
        "if (-not [string]::IsNullOrWhiteSpace($iu)) { $env:FARMAN_GHOST_INTERACTIVE_USER = $iu };\n"
    )
    if invoke_b64:
        windows_body += (
            f"[IO.File]::WriteAllBytes((Join-Path $w 'invoke.ps1'), [Convert]::FromBase64String('{invoke_b64}'))\n"
            "& (Join-Path $w 'ensure.ps1') -Manifest (Join-Path $w 'release.json') -Root $root -TransportInvokePath (Join-Path $w 'invoke.ps1')\n"
        )
    else:
        windows_body += "& (Join-Path $w 'ensure.ps1') -Manifest (Join-Path $w 'release.json') -Root $root\n"
    reg_block = (
        f"[IO.File]::WriteAllBytes((Join-Path $w 'register-transport.ps1'), [Convert]::FromBase64String('{reg_b64}')); "
        "if (-not [string]::IsNullOrWhiteSpace($iu)) { "
        "& (Join-Path $w 'register-transport.ps1') -Root $root -InteractiveUser $iu "
        "} else { "
        "Write-Output 'Skipping register-transport.ps1: FARMAN_GHOST_INTERACTIVE_USER not set and no existing Farman-Ghost-MCP-Invoke task found' "
        "}; "
        if reg_b64
        else ""
    )
    if reg_block:
        windows_body += f"{reg_block}\n"


    return linux_body, windows_body


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()

    db = os.environ.get("RMMZIT_DB")
    if not db:
        raise RuntimeError("RMMZIT_DB must be supplied by the existing installer environment")
    env = pg_env(db)

    base = os.environ["GHOST_PACKAGE_BASE_URL"].rstrip("/")
    linux_root = os.environ.get("GHOST_ROOT", "/opt/farman/ghost")
    windows_root = os.environ.get("FARMAN_GHOST_WINDOWS_ROOT", r"C:\ProgramData\Farman\Ghost")
    linux_body, windows_body = build_script_bodies(args.bundle, base, linux_root, windows_root)

    def sql(statement: str) -> None:
        subprocess.run(["psql", "-X", "-v", "ON_ERROR_STOP=1", "-f", "-"], input=statement, text=True, env=env, check=True)

    if args.check:
        sql("SELECT 1 FROM scripts LIMIT 0; SELECT 1 FROM script_schedules LIMIT 0;")
        return

    def query_scalar(query: str) -> str:
        return subprocess.check_output(["psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-c", query], env=env, text=True).strip()

    def tag_id(name: str) -> int:
        query = f"SELECT id FROM tags WHERE name = '{name}' AND created_by = 'farman-postinstall'"
        return int(query_scalar(query))

    hostname = socket.gethostname().replace("'", "''")
    server = int(
        os.environ.get("FARMAN_SERVER_DEVICE_ID")
        or query_scalar(f"SELECT id FROM devices WHERE lower(hostname)=lower('{hostname}')")
    )

    def server_body(filename: str) -> str:
        body = (args.bundle / "lifecycle" / filename).read_text(encoding="utf-8")
        encoded = base64.b64encode(body.encode("utf-8")).decode("ascii")
        return (
            "set -euo pipefail\n"
            "set -a\n"
            "source /etc/rmmzit/server.env\n"
            "set +a\n"
            f"export GHOST_INTEGRATION_BUNDLE={shlex.quote(str(args.bundle.resolve()))}\n"
            f"printf %s {encoded} | base64 -d | python3 -\n"
        )

    entries = [
        dict(Name="Farman OS Tag Sync", Shell="bash", Body=server_body("sync-os-tags.py"),
             Timeout=1500, Days=list(range(7)), Minutes=list(range(0, 1440, 60)), Target={"devices": [server]}),
        dict(Name="Farman Ghost Update Check", Shell="bash", Body=server_body("discover-release.py"),
             Timeout=1500, Days=list(range(7)), Minutes=list(range(0, 1440, 360)), Target={"devices": [server]}),
    ]
    for name, shell, script, tag_name in (
        ("Farman Ghost Ensure Linux", "bash", linux_body, "OS-Linux"),
        ("Farman Ghost Ensure Windows", "powershell", windows_body, "OS-Windows"),
    ):
        tag = tag_id(tag_name)
        if tag <= 0:
            raise ValueError("Existing OS tag required: " + tag_name)
        entries.append(
            dict(
                Name=name,
                Shell=shell,
                Body=script,
                Timeout=int(os.environ.get("GHOST_JOB_TIMEOUT", "1500")),
                Days=list(range(7)),
                Minutes=list(range(int(os.environ.get("GHOST_SCHEDULE_OFFSET", "15")), 1440, 60)),
                Target={"tags": [tag]},
            )
        )

    def literal(value) -> str:
        return "'" + str(value).replace("'", "''") + "'"

    statements = ["BEGIN;", "SET LOCAL standard_conforming_strings=on;", "LOCK TABLE scripts, script_schedules IN SHARE ROW EXCLUSIVE MODE;"]
    for e in entries:
        name = literal(e["Name"])
        target = literal(json.dumps(e["Target"]))
        days = "ARRAY[" + ",".join(map(str, e["Days"])) + "]"
        minutes = e["Minutes"]
        if not all(0 <= m < 1440 for m in minutes) or not 5 <= e["Timeout"] <= 1500:
            raise ValueError("Invalid native schedule or timeout")
        statements.append(
            f"DO $farman$ BEGIN IF EXISTS (SELECT 1 FROM scripts WHERE name={name} AND updated_by<>'farman-postinstall') "
            "THEN RAISE EXCEPTION 'Managed script name collision'; END IF; END $farman$;"
        )
        statements.append(
            f"INSERT INTO scripts(name,description,shell,body,timeout,updated_by,updated_at) "
            f"VALUES ({name},'Farman managed Ghost lifecycle',{literal(e['Shell'])},{literal(e['Body'])},{e['Timeout']},'farman-postinstall',now()) "
            f"ON CONFLICT(name) DO UPDATE SET body=EXCLUDED.body,shell=EXCLUDED.shell,timeout=EXCLUDED.timeout,updated_at=now() "
            f"WHERE scripts.updated_by='farman-postinstall';"
        )
        statements.append(
            f"DELETE FROM script_schedules x USING scripts s "
            f"WHERE x.script_id=s.id AND s.name={name} AND x.created_by='farman-postinstall' "
            f"AND (x.minute NOT IN ({','.join(map(str, minutes))}) OR x.target<>{target}::jsonb OR x.days<>{days});"
        )
        for minute in minutes:
            statements.append(
                f"UPDATE script_schedules x SET enabled=true FROM scripts s "
                f"WHERE x.script_id=s.id AND s.name={name} AND x.created_by='farman-postinstall' "
                f"AND x.minute={minute} AND x.target={target}::jsonb AND x.days={days};"
            )
            statements.append(
                f"INSERT INTO script_schedules(script_id,target,days,minute,enabled,created_by) "
                f"SELECT s.id,{target}::jsonb,{days},{minute},true,'farman-postinstall' FROM scripts s "
                f"WHERE s.name={name} AND s.updated_by='farman-postinstall' "
                f"AND NOT EXISTS (SELECT 1 FROM script_schedules x WHERE x.script_id=s.id AND x.target={target}::jsonb AND x.days={days} AND x.minute={minute});"
            )
    statements.append("COMMIT;")
    sql("\n".join(statements))


if __name__ == "__main__":
    main()
