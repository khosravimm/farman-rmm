#!/usr/bin/env bash
set -euo pipefail
manifest="${1:-$(dirname "$0")/release.json}"
root="${GHOST_ROOT:-/opt/farman/ghost}"
force="${GHOST_FORCE_REPAIR:-0}"

[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo "Unsupported platform"; exit 2; }
metadata=$(python3 - "$manifest" <<'PY'
import json, re, sys
m = json.load(open(sys.argv[1]))
v = m["upstream_version"]
a = [x for x in m["artifacts"] if x["os"] == "linux" and x["arch"] == "x86_64"]
assert re.fullmatch(r"\d+\.\d+\.\d+", v) and len(a) == 1
assert a[0]["filename"] == "ghost-linux-x86_64.tar.gz"
assert re.fullmatch(r"[a-fA-F0-9]{64}", a[0]["sha256"])
print(v, a[0]["filename"], a[0]["sha256"].lower())
PY
)
read -r version archive sha <<< "$metadata"
target="$root/$version"
marker="$target/.archive-sha256"

mkdir -p "$root"
exec 9>"$root/.install.lock"
flock 9

# Fast-path idempotency check BEFORE downloading (fixes C-F11 repeated hourly downloads).
if [[ "$force" != "1" && -f "$marker" ]] && [[ "$(tr -d '[:space:]' < "$marker")" == "$sha" ]]; then
  healthy=1
  for f in ghost ghost-mcp ghost-http; do
    [[ -x "$target/$f" ]] || healthy=0
  done
  if [[ "$healthy" == "1" && -f "$target/.binaries.sha256" ]]; then
    (cd "$target" && sha256sum -c .binaries.sha256 >/dev/null 2>&1) || healthy=0
  else
    healthy=0
  fi
  if [[ "$healthy" == "1" ]] && "$target/ghost" --version >/dev/null 2>&1; then
    echo "Ghost $version already installed and verified"
    exit 0
  fi
  echo "Ghost $version local verification failed; repairing from package bank"
fi

work=$(mktemp -d "$root/.stage.XXXXXX")
trap 'rm -rf "$work"' EXIT

base="${GHOST_PACKAGE_BASE_URL:?Central package bank URL required}"
case "$base" in
  https://*) ;;
  *) echo "GHOST_PACKAGE_BASE_URL must be an HTTPS URL" >&2; exit 2 ;;
esac

curl -4 -fSL --retry 2 "${base%/}/$version/$archive" -o "$work/$archive"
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
if [[ "$same" == 1 && "$force" != "1" ]]; then
  (cd "$target" && sha256sum ghost ghost-mcp ghost-http > .binaries.sha256.tmp && mv -f .binaries.sha256.tmp .binaries.sha256)
  printf '%s\n' "$sha" > "$marker.tmp" && mv -f "$marker.tmp" "$marker"
  echo "Ghost $version already installed"
  exit 0
fi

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
); then
  rollback
  exit 4
fi

(cd "$target" && sha256sum ghost ghost-mcp ghost-http > .binaries.sha256.tmp && mv -f .binaries.sha256.tmp .binaries.sha256)
printf '%s\n' "$sha" > "$marker.tmp" && mv -f "$marker.tmp" "$marker"
echo "Ghost $version installed"
