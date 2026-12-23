#!/usr/bin/env python3
"""Synchronize verified upstream Ghost packages into the central file bank.
   Also optionally auto‑publish the verified bank to the `ghost-package-bank`
   branch of the repository when `GHOST_PACKAGE_BANK_GIT_DIR` points to a
   checkout with proper Git credentials.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import subprocess
import urllib.request
import sys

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
    # print manifest for debugging / pipeline consumption
    print(json.dumps(manifest, indent=2))
    # NC-02: publish verified local bank to canonical ghost-package-bank git branch when git checkout is configured
    bank_repo = os.environ.get("GHOST_PACKAGE_BANK_GIT_DIR")
    if bank_repo:
        repo = Path(bank_repo)
        if (repo / ".git").exists() or (repo / ".git").is_file():
            for name in ("release.json",):
                shutil.copy2(BANK / name, repo / name)
            ver_dir = repo / manifest["upstream_version"]
            ver_dir.mkdir(exist_ok=True)
            for art in artifacts:
                shutil.copy2(target / art["filename"], ver_dir / art["filename"])
            shutil.copy2(target / "release.json", ver_dir / "release.json")
            subprocess.run(["git", "-C", str(repo), "add", "release.json", manifest["upstream_version"]], check=True)
            diff = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"])
            push_done = 0
            if diff.returncode != 0:
                msg = "Publish verified Ghost package bank " + manifest["upstream_version"]
                subprocess.run(["git", "-C", str(repo), "commit", "-m", msg], check=True)
                # verify branch exists
                branch_check = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "--verify", "ghost-package-bank"],
                    capture_output=True, text=True
                )
                if branch_check.returncode != 0:
                    print("BANK_BRANCH_MISSING ghost-package-bank")
                    sys.exit(1)
                push = subprocess.run(
                    ["git", "-C", str(repo), "push", "origin", "HEAD:ghost-package-bank"],
                    capture_output=True, text=True
                )
                if push.returncode != 0:
                    print("BANK_PUBLISH_FAILED", (push.stdout + push.stderr).strip()[-500:])
                    sys.exit(1)
                else:
                    print("BANK_PUBLISHED", manifest["upstream_version"])
                    push_done = 1
            else:
                print("BANK_ALREADY_PUBLISHED", manifest["upstream_version"])
            # Verify remote and branch, then push if not done
            current_branch = subprocess.run([
                "git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True, text=True
            ).stdout.strip()
            if current_branch != "ghost-package-bank":
                print("BANK_BRANCH_MISMATCH", current_branch)
                sys.exit(1)
            remote_url = subprocess.run([
                "git", "-C", str(repo), "remote", "get-url", "origin"],
                capture_output=True, text=True
            ).stdout.strip()
            if not remote_url:
                print("BANK_REMOTE_MISSING")
                sys.exit(1)
            if push_done == 0:
                push = subprocess.run(
                    ["git", "-C", str(repo), "push", "origin", "HEAD:ghost-package-bank"],
                    capture_output=True, text=True
                )
                if push.returncode != 0:
                    print("BANK_PUBLISH_FAILED", (push.stdout + push.stderr).strip()[-500:])
                    sys.exit(1)
                else:
                    print("BANK_PUBLISHED", manifest["upstream_version"])
        else:
            print("BANK_PUBLISH_SKIPPED missing git checkout:", bank_repo)
    else:
        print("BANK_PUBLISH_SKIPPED GHOST_PACKAGE_BANK_GIT_DIR not configured")
    # Router & Skills update using manager history
    bundle = os.environ.get("GHOST_INTEGRATION_BUNDLE")
    if bundle:
        root = Path(os.environ.get("FARMAN_ROOT", "/opt/farman-mcp"))
        marker = root / "skills/ghost-native/.active-version"
        if marker.exists() and marker.read_text().strip() == manifest["upstream_version"]:
            print("Router and Skills already active")
            return
        # Native Manager run history supplies actual schemas only after successful installation.
        db = os.environ["RMMZIT_DB"]
        sql = """SELECT DISTINCT ON (j.name) json_build_object('name',j.name,'output',r.output)
FROM script_runs r JOIN script_jobs j ON j.id=r.job_id
WHERE j.name IN ('Farman Ghost Ensure Linux','Farman Ghost Ensure Windows')
AND r.exit_code=0 AND NOT r.timed_out AND NOT r.truncated
AND r.output LIKE '%GHOST_SCHEMA:%'
ORDER BY j.name,r.id DESC"""
        rows = subprocess.check_output(["psql","-XAt","-d",db,"-v","ON_ERROR_STOP=1","-c",sql],text=True)
        schemas = {}
        for line in rows.splitlines():
            row = json.loads(line)
            for entry in row["output"].splitlines():
                if entry.startswith("GHOST_SCHEMA:"):
                    item = json.loads(entry[len("GHOST_SCHEMA:"):])
                    if item["version"] == manifest["upstream_version"]:
                        schemas[row["name"].rsplit(" ",1)[-1].lower()] = item["tools"]
        if not all(k in schemas for k in ("linux","windows")):
            print("Router update pending successful native Manager schema capture")
            return
        with tempfile.TemporaryDirectory() as work:
            paths = {}
            for platform in ("linux","windows"):
                paths[platform] = Path(work) / (platform + ".json")
                paths[platform].write_text(json.dumps(schemas[platform]))
            subprocess.run([str(root / "venv/bin/python"), str(Path(bundle) / "update-router-skills.py"),
                "--bundle", bundle, "--root", str(root), "--version", manifest["upstream_version"],
                "--linux-tools", str(paths["linux"]), "--windows-tools", str(paths["windows"])], check=True)

if __name__ == "__main__":
    main()
