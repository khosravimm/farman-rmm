#!/usr/bin/env bash
set -euo pipefail
manifest="${1:-$(dirname "$0")/release.json}"
root="${GHOST_ROOT:-/opt/farman/ghost}"
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo "Unsupported platform"; exit 2; }
metadata=$(python3 - "$manifest" <<'PY'
import json,re,sys
m=json.load(open(sys.argv[1]))
v=m["upstream_version"]
a=[x for x in m["artifacts"] if x["os"]=="linux" and x["arch"]=="x86_64"]
assert re.fullmatch(r"\d+\.\d+\.\d+",v) and len(a)==1
assert a[0]["filename"]=="ghost-linux-x86_64.tar.gz"
assert re.fullmatch(r"[a-fA-F0-9]{64}",a[0]["sha256"])
print(v,a[0]["filename"],a[0]["sha256"])
PY
)
read -r version archive sha <<< "$metadata"
target="$root/$version"
mkdir -p "$root"
exec 9>"$root/.install.lock"
flock 9
work=$(mktemp -d "$root/.stage.XXXXXX")
trap 'rm -rf "$work"' EXIT
curl -fSL --retry 2 "${GHOST_PACKAGE_BASE_URL:?Central package bank URL required}/$version/$archive" -o "$work/$archive"
printf '%s  %s\n' "$sha" "$work/$archive" | sha256sum -c -
mkdir "$work/unpack" "$work/install"
tar -xzf "$work/$archive" -C "$work/unpack"
installer=$(find "$work/unpack" -type f -name install.sh -print -quit)
test -n "$installer"
(cd "$(dirname "$installer")" && bash "$installer" --prefix "$work/install" --no-register --no-doctor)
same=1
for f in ghost ghost-mcp ghost-http; do
 test -x "$work/install/$f"
 cmp -s "$work/install/$f" "$target/$f" || same=0
done
if [[ "$same" == 1 ]]; then echo "Ghost $version already installed"; exit 0; fi
mkdir -p "$target" "$work/backup"
for f in ghost ghost-mcp ghost-http; do
 if [[ -e "$target/$f" ]]; then cp -a "$target/$f" "$work/backup/$f"; fi
done
rollback() {
 for f in ghost ghost-mcp ghost-http; do
  if [[ -e "$work/backup/$f" ]]; then mv -f "$work/backup/$f" "$target/$f"; else rm -f "$target/$f"; fi
 done
}
if ! (
 set -e
 for f in ghost ghost-mcp ghost-http; do
  install -m 0755 "$work/install/$f" "$target/.$f.new" || exit 1
  mv -f "$target/.$f.new" "$target/$f" || exit 1
 done
 "$target/ghost" --version
); then rollback; exit 4; fi
echo "Ghost $version installed"
