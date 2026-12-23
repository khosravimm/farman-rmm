#!/usr/bin/env python3
"""Synchronize verified upstream Ghost packages into the central file bank."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import urllib.request

URL = "https://api.github.com/repos/NORTHTEKDevs/ghost/releases/latest"
BANK = Path(os.environ.get("GHOST_PACKAGE_BANK", "/var/lib/rmmzit/ghost-packages"))

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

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
        checksum = matches[0].get("digest") or ""
        if not re.fullmatch(r"sha256:[a-fA-F0-9]{64}", checksum):
            raise ValueError("Upstream asset digest unavailable: " + filename)
        artifacts.append(dict(os=os_name, arch="x86_64", filename=filename, sha256=checksum[7:].lower()))
    manifest = dict(schema_version=1, upstream_version=tag[1:], artifacts=artifacts)
    BANK.mkdir(parents=True, exist_ok=True)
    target = BANK / tag[1:]
    target.mkdir(exist_ok=True)
    def publish_json(path):
        data = json.dumps(manifest, indent=2) + "\n"
        if path.exists() and path.read_text() == data:
            return
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(data)
        try:
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(dir=BANK) as work:
        for a in artifacts:
            dest = target / a["filename"]
            if dest.is_file() and digest(dest) == a["sha256"]:
                print("REUSE", dest)
                continue
            staged = Path(work) / a["filename"]
            url = "https://github.com/NORTHTEKDevs/ghost/releases/download/" + tag + "/" + a["filename"]
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Farman-Ghost"}), timeout=120) as response, staged.open("wb") as out:
                shutil.copyfileobj(response, out)
            if digest(staged) != a["sha256"]:
                raise ValueError("SHA256 mismatch: " + a["filename"])
            os.replace(staged, dest)
            print("VERIFIED", dest)
        publish_json(target / "release.json")
        publish_json(BANK / "release.json")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    main()
