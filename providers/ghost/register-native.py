#!/usr/bin/env python3
"""Register Ghost lifecycle scripts through existing authenticated console routes."""
import argparse
import os
import re
import ssl
import urllib.request
import urllib.parse
from pathlib import Path
from html.parser import HTMLParser

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href", "")
            if re.fullmatch(r"/scripts/\d+", href):
                self.links.append(href)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--url", default=os.environ.get("RMMZIT_CONSOLE_URL"))
    p.add_argument("--cookie-file", type=Path, default=os.environ.get("RMMZIT_SESSION_FILE"))
    args = p.parse_args()
    if not args.url or not args.cookie_file:
        p.error("Existing authenticated administrator session and console URL required")
    base = args.url.rstrip("/")
    if not base.startswith("https://"):
        p.error("HTTPS console required")
    cookie = args.cookie_file.read_text().strip()
    if not cookie:
        p.error("Empty session")
    def request(path, fields=None):
        data = urllib.parse.urlencode(fields, doseq=True).encode() if fields is not None else None
        req = urllib.request.Request(base + path, data=data, headers={"Cookie": cookie, "Origin": base, "Referer": base + path})
        with urllib.request.urlopen(req, context=ssl.create_default_context()) as res:
            if urllib.parse.urlsplit(res.url).path == "/login":
                raise RuntimeError("Administrator session rejected")
            return res.read().decode(), urllib.parse.urlsplit(res.url).path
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
    import html
    for name, shell, body in (("Farman Ghost Ensure Linux", "bash", linux_body), ("Farman Ghost Ensure Windows", "powershell", windows_body)):
        page, _ = request("/scripts")
        links = Links()
        links.feed(page)
        matches = []
        for path in set(links.links):
            detail, _ = request(path)
            if re.search(r'name="name"\s+value="' + re.escape(html.escape(name, quote=True)) + '"', detail):
                matches.append(path)
        if len(matches) > 1:
            raise RuntimeError("Duplicate managed script")
        path = matches[0] if matches else "/scripts/new"
        _, saved = request(path, {"name": name, "shell": shell, "script": body, "timeout": os.environ.get("GHOST_JOB_TIMEOUT", "1500"), "description": "Farman managed Ghost lifecycle"})
        if not re.fullmatch(r"/scripts/\d+", saved):
            raise RuntimeError("Script registration failed: " + name)
        detail, _ = request(saved)
        if html.escape(body, quote=False) not in detail and html.escape(body, quote=True) not in detail:
            # Go templates may use numeric HTML entities; compare decoded text.
            if body not in html.unescape(detail):
                raise RuntimeError("Saved script verification failed: " + name)
        print(name, saved, flush=True)

if __name__ == "__main__":
    main()
