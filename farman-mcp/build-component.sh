#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
out=$(realpath -m "${1:?output directory required}")
mkdir -p "$out"
ver=$(tr -d '[:space:]' < "$repo/farman-mcp/VERSION")
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

mkdir -p "$stage/skills" "$stage/ghost-defaults"
cp "$repo/farman-mcp/"{VERSION,farman-controller.py,rmmzit_adapter.py,farman_sequence.py,farman_task_reconcile.py,farman_recovery_migration.py,farman_token_verifier.py,requirements.txt,farman-mcp.service,farman-mcp.env.example,install-mcp.sh} "$stage/"
chmod 0755 "$stage/install-mcp.sh"
cp -R "$repo/farman-mcp/skills/." "$stage/skills/"
if [[ -d "$repo/skills/github-access" ]]; then
  cp -R "$repo/skills/github-access" "$stage/skills/"
fi
# Include canonical Ghost defaults so controller can import before Ghost component install.
cp "$repo/providers/ghost/ghost_provider.py" "$stage/ghost-defaults/"
cp "$repo/providers/ghost/runtime/ghost_route.py" "$stage/ghost-defaults/"

python3 -m py_compile "$stage/"*.py "$stage/ghost-defaults/"*.py
rm -rf "$stage/__pycache__" "$stage/ghost-defaults/__pycache__"
bash -n "$stage/install-mcp.sh"

archive="farman-mcp-${ver}.tar.gz"
tar -czf "$out/$archive" -C "$stage" .
(cd "$out" && sha256sum "$archive" > "${archive}.sha256" && cat "${archive}.sha256")
