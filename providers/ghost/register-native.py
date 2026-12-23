#!/usr/bin/env python3
"""Generate native library specifications for the local installer command."""
import argparse
import os
import json
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", type=Path, required=True)
    args = p.parse_args()
    manifest = (args.bundle / "lifecycle/release.json").read_text()
    linux = (args.bundle / "lifecycle/ensure-linux.sh").read_text()
    windows = (args.bundle / "lifecycle/ensure-windows.ps1").read_text()
    # Embed the manifest and script so native jobs need no additional file server.
    import base64
    enc = lambda s: base64.b64encode(s.encode()).decode()
    linux_body = "set -eu\nw=$(mktemp -d)\ntrap 'rm -rf \"$w\"' EXIT\nprintf %s " + enc(manifest) + " | base64 -d > \"$w/release.json\"\nprintf %s " + enc(linux) + " | base64 -d > \"$w/ensure.sh\"\nbash \"$w/ensure.sh\" \"$w/release.json\"\n"
    windows_body = "$ErrorActionPreference='Stop'\n$w=Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())\nNew-Item -ItemType Directory $w | Out-Null\ntry {\n"
    for name, body in (("release.json", manifest), ("ensure.ps1", windows)):
        windows_body += "[IO.File]::WriteAllBytes((Join-Path $w '" + name + "'),[Convert]::FromBase64String('" + enc(body) + "'))\n"
    windows_body += "& (Join-Path $w 'ensure.ps1') -Manifest (Join-Path $w 'release.json')\n} finally { Remove-Item $w -Recurse -Force }\n"
    entries = []
    for name, shell, script, env in (
        ("Farman Ghost Ensure Linux", "bash", linux_body, "GHOST_LINUX_TAG_ID"),
        ("Farman Ghost Ensure Windows", "powershell", windows_body, "GHOST_WINDOWS_TAG_ID"),
    ):
        tag = int(os.environ[env])
        if tag <= 0:
            raise ValueError("Existing OS tag required")
        entries.append(dict(Name=name, Shell=shell, Body=script,
            Timeout=int(os.environ.get("GHOST_JOB_TIMEOUT", "1500")),
            Days=list(range(7)), Minute=int(os.environ.get("GHOST_SCHEDULE_MINUTE", "120")),
            Target={"tags": [tag]}))
    print(json.dumps(entries))

if __name__ == "__main__":
    main()
