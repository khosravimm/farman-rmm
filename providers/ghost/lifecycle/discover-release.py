#!/usr/bin/env python3
"""Synchronize verified upstream Ghost packages into the central file bank.

Optionally publishes the verified bank to the `ghost-package-bank` branch when
`GHOST_PACKAGE_BANK_GIT_DIR` points to an authorized checkout (used by the
GitHub Actions workflow `.github/workflows/ghost-package-bank.yml`, eliminating
any need for Git credentials on the operational server).

Security:
- Verifies SHA256 against GitHub Release API asset digest AND cross-checks
  upstream SHA256SUMS when present (C-F02).
- Passes PostgreSQL credentials via libpq environment variables rather than
  command-line URLs (C-F13 / D-F07).
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

URL = "https://api.github.com/repos/NORTHTEKDevs/ghost/releases/latest"
BANK = Path(os.environ.get("GHOST_PACKAGE_BANK", "/var/lib/rmmzit/ghost-packages"))
EXPECTED_REPO_URLS = {
    "https://github.com/khosravimm/farman-rmm",
    "https://github.com/khosravimm/farman-rmm.git",
}


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pg_env(db_url: str) -> dict:
    """Convert a postgres:// URL into libpq environment variables (no password in argv)."""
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


def _fetch_upstream_checksums(release: dict) -> dict[str, str]:
    """Read upstream SHA256SUMS asset when published to cross-verify API digests."""
    for asset in release.get("assets", []):
        if asset.get("name") in ("SHA256SUMS", "SHA256SUMS.txt", "checksums.txt"):
            req = urllib.request.Request(asset["browser_download_url"], headers={"User-Agent": "Farman-Ghost"})
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    text = resp.read().decode("utf-8", errors="replace")
            except (urllib.error.URLError, TimeoutError, OSError):
                return {}
            sums = {}
            for line in text.splitlines():
                parts = line.strip().split()
                if len(parts) >= 2 and re.fullmatch(r"[a-fA-F0-9]{64}", parts[0]):
                    sums[parts[-1].lstrip("*")] = parts[0].lower()
            return sums
    return {}


def main() -> None:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Farman-Ghost"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(URL, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        release = json.load(resp)

    tag = release["tag_name"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag) or release.get("draft") or release.get("prerelease"):
        raise ValueError("Expected stable upstream release")

    upstream_sums = _fetch_upstream_checksums(release)
    artifacts = []
    for os_name, filename in (("linux", "ghost-linux-x86_64.tar.gz"), ("windows", "ghost-windows-x64.zip")):
        matches = [a for a in release["assets"] if a["name"] == filename]
        if len(matches) != 1:
            raise ValueError("Missing or ambiguous asset: " + filename)
        checksum = matches[0].get("digest") or ""
        if not re.fullmatch(r"sha256:[a-fA-F0-9]{64}", checksum):
            raise ValueError("Upstream asset digest unavailable: " + filename)
        api_sha = checksum[7:].lower()
        if filename in upstream_sums and upstream_sums[filename] != api_sha:
            raise ValueError(f"Digest mismatch between GitHub API and upstream SHA256SUMS for {filename}")
        artifacts.append(
            dict(
                os=os_name,
                arch="x86_64",
                filename=filename,
                sha256=api_sha,
                size=matches[0].get("size"),
                digest_source="github-api+upstream-checksums" if filename in upstream_sums else "github-api",
            )
        )

    manifest = dict(
        schema_version=1,
        upstream_version=tag[1:],
        provenance=dict(
            source_repo="https://github.com/NORTHTEKDevs/ghost",
            tag_name=tag,
            release_id=release.get("id"),
            published_at=release.get("published_at"),
            verified_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        ),
        artifacts=artifacts,
    )

    BANK.mkdir(parents=True, exist_ok=True)
    target = BANK / tag[1:]
    target.mkdir(exist_ok=True)

    def publish_json(path: Path) -> None:
        data = json.dumps(manifest, indent=2) + "\n"
        if path.exists() and path.read_text(encoding="utf-8") == data:
            return
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as f:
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
            url = f"https://github.com/NORTHTEKDevs/ghost/releases/download/{tag}/{a['filename']}"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Farman-Ghost"}), timeout=120) as response, staged.open("wb") as out:
                shutil.copyfileobj(response, out)
            if digest(staged) != a["sha256"]:
                raise ValueError("SHA256 mismatch: " + a["filename"])
            os.replace(staged, dest)
            print("VERIFIED", dest)
        publish_json(target / "release.json")
        publish_json(BANK / "release.json")

    print(json.dumps(manifest, indent=2))

    bank_repo = os.environ.get("GHOST_PACKAGE_BANK_GIT_DIR")
    if bank_repo:
        repo = Path(bank_repo)
        if (repo / ".git").exists() or (repo / ".git").is_file():
            current_branch = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True,
                text=True,
            ).stdout.strip()
            if current_branch != "ghost-package-bank":
                print("BANK_BRANCH_MISMATCH", current_branch)
                sys.exit(1)
            remote_url = subprocess.run(
                ["git", "-C", str(repo), "remote", "get-url", "origin"],
                capture_output=True,
                text=True,
            ).stdout.strip()
            if remote_url not in EXPECTED_REPO_URLS:
                print("BANK_REMOTE_INVALID")
                sys.exit(1)

            ver_dir = repo / manifest["upstream_version"]
            ver_dir.mkdir(exist_ok=True)
            shutil.copy2(BANK / "release.json", repo / "release.json")
            for art in artifacts:
                shutil.copy2(target / art["filename"], ver_dir / art["filename"])
            shutil.copy2(target / "release.json", ver_dir / "release.json")

            subprocess.run(["git", "-C", str(repo), "add", "release.json", manifest["upstream_version"]], check=True)
            diff = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"])
            if diff.returncode == 1:
                msg = "Publish verified Ghost package bank " + manifest["upstream_version"]
                subprocess.run(["git", "-C", str(repo), "commit", "-m", msg], check=True)
                print("BANK_COMMITTED", manifest["upstream_version"])
                push = subprocess.run(
                    ["git", "-C", str(repo), "push", "origin", "HEAD:ghost-package-bank"],
                    capture_output=True,
                    text=True,
                )
                if push.returncode != 0:
                    print("BANK_PUBLISH_FAILED", (push.stdout + push.stderr).strip()[-500:])
                    sys.exit(1)
                print("BANK_PUBLISHED", manifest["upstream_version"])
            elif diff.returncode == 0:
                print("BANK_ALREADY_PUBLISHED", manifest["upstream_version"])
            else:
                print("BANK_DIFF_ERROR", diff.returncode)
                sys.exit(1)
        else:
            print("BANK_PUBLISH_SKIPPED missing git checkout:", bank_repo)
    else:
        print("BANK_PUBLISH_SKIPPED GHOST_PACKAGE_BANK_GIT_DIR not configured (managed by GitHub Actions workflow)")

    bundle = os.environ.get("GHOST_INTEGRATION_BUNDLE")
    if bundle:
        root = Path(os.environ.get("FARMAN_ROOT", "/opt/farman-mcp"))
        marker = root / "skills/ghost-native/.active-version"
        if marker.exists() and marker.read_text(encoding="utf-8").strip() == manifest["upstream_version"]:
            print("Router and Skills already active")
            return
        db = os.environ["RMMZIT_DB"]
        env = pg_env(db)
        sql = """SELECT DISTINCT ON (j.name) json_build_object('name',j.name,'output',r.output)
FROM script_runs r JOIN script_jobs j ON j.id=r.job_id
WHERE j.name IN ('Farman Ghost Ensure Linux','Farman Ghost Ensure Windows')
AND r.exit_code=0 AND NOT r.timed_out AND NOT r.truncated
AND r.output LIKE '%GHOST_SCHEMA:%'
ORDER BY j.name,r.id DESC"""
        rows = subprocess.check_output(["psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-c", sql], env=env, text=True)
        schemas = {}
        for line in rows.splitlines():
            row = json.loads(line)
            for entry in row["output"].splitlines():
                if entry.startswith("GHOST_SCHEMA:"):
                    item = json.loads(entry[len("GHOST_SCHEMA:") :])
                    if item["version"] == manifest["upstream_version"]:
                        schemas[row["name"].rsplit(" ", 1)[-1].lower()] = item["tools"]
        if not all(k in schemas for k in ("linux", "windows")):
            print("Router update pending successful native Manager schema capture")
            return
        with tempfile.TemporaryDirectory() as work:
            paths = {}
            for platform in ("linux", "windows"):
                paths[platform] = Path(work) / (platform + ".json")
                paths[platform].write_text(json.dumps(schemas[platform]), encoding="utf-8")
            subprocess.run(
                [
                    str(root / "venv/bin/python"),
                    str(Path(bundle) / "update-router-skills.py"),
                    "--bundle",
                    bundle,
                    "--root",
                    str(root),
                    "--version",
                    manifest["upstream_version"],
                    "--linux-tools",
                    str(paths["linux"]),
                    "--windows-tools",
                    str(paths["windows"]),
                ],
                check=True,
            )


if __name__ == "__main__":
    main()
