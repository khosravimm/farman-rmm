#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
out=$(realpath -m "${1:?output directory required}")
mkdir -p "$out"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/runtime/skills/ghost-native" "$stage/upstream"
cp "$repo/providers/ghost/ghost_provider.py" "$repo/providers/ghost/runtime/ghost_route.py" "$stage/runtime/"
cp "$repo/providers/ghost/"{install-component.sh,post-install.sh,register-native.py} "$stage/"
cp -R "$repo/providers/ghost/runtime/windows" "$stage/runtime/"
cp -R "$repo/providers/ghost/lifecycle" "$stage/"
(cd "$repo" && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -o "$stage/farman-ghost-register" ./cmd/farman-ghost-register)
cp "$repo"/skills/ghost-native/{SKILL.md,tools.json,linux-tools.json} "$stage/runtime/skills/ghost-native/"
base=https://github.com/NORTHTEKDevs/ghost/releases/download/v0.24.8
for f in ghost-linux-x86_64.tar.gz ghost-windows-x64.zip; do curl -fsSL --retry 2 "$base/$f" -o "$stage/upstream/$f"; done
printf '%s\n' '04c5b3c369499ea476a30f16a42ebae485e38a95bc42b1b1f1bf0a74a2620359  ghost-linux-x86_64.tar.gz' 'f2fc2ba6158d492efa9c2f1572e6a2b225c20675b49432643b61eac8732fa27d  ghost-windows-x64.zip' > "$stage/upstream/SHA256SUMS"
(cd "$stage/upstream" && sha256sum -c SHA256SUMS)
curl -fsSL https://api.github.com/repos/NORTHTEKDevs/ghost/license?ref=v0.24.8 | python3 -c 'import json,sys,base64; sys.stdout.buffer.write(base64.b64decode(json.load(sys.stdin)["content"]))' > "$stage/upstream/LICENSE"
printf '%s\n' 'Component: 1.1.0 candidate' 'Ghost upstream: 0.24.8' 'Legacy source: 176d7df6e762dfd5a42aa796c5b0ff16e1805aa0' > "$stage/COMPONENT.txt"
bash -n "$stage/install-component.sh"
bash -n "$stage/post-install.sh"
python3 -m py_compile "$stage/register-native.py"
rm -rf "$stage/__pycache__"
bash -n "$stage/lifecycle/ensure-linux.sh"
python3 -m py_compile "$stage/runtime/"*.py
rm -rf "$stage/runtime/__pycache__"
tar -czf "$out/farman-ghost-1.1.0-candidate.tar.gz" -C "$stage" .
(cd "$out" && sha256sum farman-ghost-1.1.0-candidate.tar.gz > farman-ghost-1.1.0-candidate.tar.gz.sha256 && cat farman-ghost-1.1.0-candidate.tar.gz.sha256)
