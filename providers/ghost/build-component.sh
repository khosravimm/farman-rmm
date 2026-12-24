#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
out=$(realpath -m "${1:?output directory required}")
mkdir -p "$out"

comp_ver=$(tr -d '[:space:]' < "$repo/providers/ghost/VERSION")
ghost_ver=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream_version"])' "$repo/providers/ghost/lifecycle/release.json")
linux_sha=$(python3 -c 'import json,sys; m=json.load(open(sys.argv[1])); print([a["sha256"] for a in m["artifacts"] if a["os"]=="linux" and a["arch"]=="x86_64"][0])' "$repo/providers/ghost/lifecycle/release.json")
win_sha=$(python3 -c 'import json,sys; m=json.load(open(sys.argv[1])); print([a["sha256"] for a in m["artifacts"] if a["os"]=="windows" and a["arch"]=="x86_64"][0])' "$repo/providers/ghost/lifecycle/release.json")
source_commit=$(git -C "$repo" rev-parse HEAD 2>/dev/null || echo "unknown")

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

mkdir -p "$stage/runtime/skills/ghost-native" "$stage/upstream"
cp "$repo/providers/ghost/ghost_provider.py" "$repo/providers/ghost/runtime/ghost_route.py" "$stage/runtime/"
cp "$repo/providers/ghost/"{VERSION,install-component.sh,post-install.sh,register-native.py,update-router-skills.py} "$stage/"
cp -R "$repo/providers/ghost/runtime/windows" "$stage/runtime/"
cp -R "$repo/providers/ghost/lifecycle" "$stage/"
cp "$repo"/skills/ghost-native/{SKILL.md,tools.json,linux-tools.json} "$stage/runtime/skills/ghost-native/"

chmod 0755 "$stage/install-component.sh" "$stage/post-install.sh" "$stage/lifecycle/ensure-linux.sh"
chmod 0755 "$stage/register-native.py" "$stage/update-router-skills.py" "$stage/lifecycle/discover-release.py" "$stage/lifecycle/sync-os-tags.py"

base="https://github.com/NORTHTEKDevs/ghost/releases/download/v${ghost_ver}"
for f in ghost-linux-x86_64.tar.gz ghost-windows-x64.zip; do
  curl -fsSL --retry 2 "$base/$f" -o "$stage/upstream/$f"
done
printf '%s  ghost-linux-x86_64.tar.gz\n%s  ghost-windows-x64.zip\n' "$linux_sha" "$win_sha" > "$stage/upstream/SHA256SUMS"
(cd "$stage/upstream" && sha256sum -c SHA256SUMS)

curl -fsSL "https://api.github.com/repos/NORTHTEKDevs/ghost/license?ref=v${ghost_ver}" \
  | python3 -c 'import json,sys,base64; sys.stdout.buffer.write(base64.b64decode(json.load(sys.stdin)["content"]))' > "$stage/upstream/LICENSE"

printf 'Component: %s\nGhost upstream: %s\nSource commit: %s\n' "$comp_ver" "$ghost_ver" "$source_commit" > "$stage/COMPONENT.txt"

bash -n "$stage/install-component.sh" "$stage/post-install.sh" "$stage/lifecycle/ensure-linux.sh"
python3 -m py_compile "$stage/register-native.py" "$stage/update-router-skills.py" \
  "$stage/lifecycle/discover-release.py" "$stage/lifecycle/sync-os-tags.py" \
  "$stage/runtime/ghost_provider.py" "$stage/runtime/ghost_route.py"
find "$stage" -type d -name '__pycache__' -exec rm -rf {} +

archive="farman-ghost-${comp_ver}.tar.gz"
tar -czf "$out/$archive" -C "$stage" .
(cd "$out" && sha256sum "$archive" > "${archive}.sha256" && cat "${archive}.sha256")
