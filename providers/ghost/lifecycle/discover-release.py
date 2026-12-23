#!/usr/bin/env python3
"""Discover upstream stable release; emit a candidate manifest, not an activation."""
import json
import re
import urllib.request
import sys

URL = "https://api.github.com/repos/NORTHTEKDevs/ghost/releases/latest"

def main():
    req = urllib.request.Request(URL, headers={"Accept":"application/vnd.github+json","User-Agent":"Farman-Ghost"})
    with urllib.request.urlopen(req, timeout=60) as response:
        release = json.load(response)
    tag = release["tag_name"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag) or release["draft"] or release["prerelease"]:
        raise ValueError("Expected stable upstream release")
    artifacts = []
    for os_name, filename in (("linux","ghost-linux-x86_64.tar.gz"),("windows","ghost-windows-x64.zip")):
        matches = [a for a in release["assets"] if a["name"] == filename]
        if len(matches) != 1:
            raise ValueError("Missing or ambiguous asset: " + filename)
        digest = matches[0].get("digest") or ""
        if not re.fullmatch(r"sha256:[a-fA-F0-9]{64}", digest):
            raise ValueError("Upstream asset digest unavailable: " + filename)
        artifacts.append(dict(os=os_name, arch="x86_64", filename=filename, sha256=digest[7:].lower()))
    json.dump(dict(schema_version=1, upstream_version=tag[1:], artifacts=artifacts), sys.stdout, indent=2)
    print()

if __name__ == "__main__":
    main()
