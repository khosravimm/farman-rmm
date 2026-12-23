#!/usr/bin/env python3
"""Synchronize verified upstream Ghost packages into the central file bank.
   Also optionally auto‑publish the verified bank to the `ghost-package-bank`
   branch of the repository when `GHOST_PACKAGE_BANK_GIT_DIR` points to a
   checkout with proper Git credentials.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

URL = "https://api.github.com/repos/NORTHTEKDevs/ghost/releases/latest"
BANK = Path(os.environ.get("GHOST_PACKAGE_BANK", "/var/lib/rmmzit/ghost-packages"))

def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main() -> None:
    # --- fetch latest stable release ---
    req = urllib.request.Request(URL, headers={"Accept":"application/vnd.github+json","User-Agent":"Farman-Ghost"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        release = json.load(resp)
    tag = release["tag_name"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag) or release["draft"] or release["prerelease"]:
        raise ValueError("Expected stable upstream release")

    artifacts = []
    for os_name, filename in (("linux","ghost-linux-x86_64.tar.gz"), ("windows","ghost-windows-x64.zip")):
        matches = [a for a in release["assets"] if a["name"] == filename]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous asset: {filename}")
        checksum = matches[0].get("digest") or ""
        if not re.fullmatch(r"sha256:[a-fA-F0-9]{64}", checksum):
            raise ValueError(f"Upstream asset digest unavailable: {filename}")
        artifacts.append({"os": os_name, "arch": "x86_64", "filename": filename, "sha256": checksum[7:].lower()})

    manifest = {"schema_version": 1, "upstream_version": tag[1:], "artifacts": artifacts}
    # --- write to local bank ---
    BANK.mkdir(parents=True, exist_ok=True)
    target = BANK / tag[1:]
    target.mkdir(exist_ok=True)
    def publish_json(p: Path) -> None:
        data = json.dumps(manifest, indent=2) + "\n"
        if p.exists() and p.read_text() == data:
            return
        with tempfile.NamedTemporaryFile(mode="w", dir=p.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(data)
        try:
            os.replace(tmp, p)
        finally:
            tmp.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(dir=BANK) as work:
        for a in artifacts:
            dest = target / a["filename"]
            if dest.is_file() and digest(dest) == a["sha256"]:
                print("REUSE", dest)
                continue
            staged = Path(work) / a["filename"]
            url = f"https://github.com/NORTHTEKDevs/ghost/releases/download/{tag}/{a[\"filename\"]}"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Farman-Ghost"}), timeout=120) as resp, staged.open("wb") as out:
                shutil.copyfileobj(resp, out)
            if digest(staged) != a["sha256"]:
                raise ValueError(f"SHA256 mismatch: {a[\"filename\"]}")
            os.replace(staged, dest)
            print("VERIFIED", dest)
        publish_json(target / "release.json")
        publish_json(BANK / "release.json")
    # print manifest for debugging / pipeline consumption
    print(json.dumps(manifest, indent=2))

    # --- optional auto‑publish to ghost‑package‑bank branch ---
    bank_repo = os.environ.get("GHOST_PACKAGE_BANK_GIT_DIR")
    if not bank_repo:
        print("BANK_PUBLISH_SKIPPED GHOST_PACKAGE_BANK_GIT_DIR not configured")
        return
    repo = Path(bank_repo)
    if not (repo / ".git").exists():
        print("BANK_PUBLISH_SKIPPED missing git checkout:", bank_repo)
        return
    # copy files into the checkout
    for name in ("release.json",):
        shutil.copy2(BANK / name, repo / name)
    ver_dir = repo / manifest["upstream_version"]
    ver_dir.mkdir(exist_ok=True)
    for art in artifacts:
        shutil.copy2(target / art["filename"], ver_dir / art["filename"])
    shutil.copy2(target / "release.json", ver_dir / "release.json")
    # stage and commit (allow empty to ensure pending commits are pushed)
    subprocess.run(["git", "-C", str(repo), "add", "release.json", manifest["upstream_version"]], check=True)
    # Commit only if there are staged changes; otherwise just push any pending commit
    diff = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"])
    if diff.returncode != 0:
        msg = f"Publish verified Ghost package bank {manifest['upstream_version']}"
        subprocess.run(["git", "-C", str(repo), "commit", "-m", msg], check=True)
    # Push (will also push any existing pending commit)
    push = subprocess.run(["git", "-C", str(repo), "push", "origin", "HEAD:ghost-package-bank"], capture_output=True, text=True)
    if push.returncode != 0:
        print("BANK_PUBLISH_FAILED", (push.stdout + push.stderr).strip()[-500:])
        sys.exit(1)
    else:
        print("BANK_PUBLISHED", manifest["upstream_version"])

if __name__ == "__main__":
    main()
