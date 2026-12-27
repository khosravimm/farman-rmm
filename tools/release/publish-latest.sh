#!/usr/bin/env bash
# Publish only verified signed assets. Publish the manifest pair after packages;
# transient non-matching manifest/signature is rejected by the native updater.
set -euo pipefail
V=${1:?version}
DIST=${2:-dist}
REPO=${FARMAN_REPO:-khosravimm/farman-rmm}
cd "$(dirname "$0")/../.."
[[ "$V" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]]
test -s "$DIST/manifest.json" && test -s "$DIST/manifest.json.sig"
test "$(jq -er .version "$DIST/manifest.json")" = "$V"
PKG_DEB="rmmzit-server_${V}_amd64.deb"
PKG_RPM="rmmzit-server-${V}-1.x86_64.rpm"
for f in "$PKG_DEB" "$PKG_RPM" install.sh INSTALLER_VERSION; do test -s "$DIST/$f"; done
# Verify each manifest-listed file and require the complete signed asset set.
mapfile -t filenames < <(jq -er '.files[].name' "$DIST/manifest.json")
test "${#filenames[@]}" -gt 0
verify=$(mktemp)
work=$(mktemp -d)
trap 'rm -f "$verify"; rm -rf "$work"' EXIT
go build -o "$verify" ./tools/relsign
ASSETS=()
for f in "${filenames[@]}"; do
  [[ "$f" =~ ^[A-Za-z0-9._-]+$ && "$f" != "." && "$f" != ".." ]]
  "$verify" verify -dir "$DIST" -file "$f"
  ASSETS+=("$DIST/$f")
done
for f in "$PKG_DEB" "$PKG_RPM" install.sh INSTALLER_VERSION; do
  "$verify" verify -dir "$DIST" -file "$f"
done
if gh release view farman-latest --repo "$REPO" >/dev/null 2>&1; then
  gh release download farman-latest --repo "$REPO" --pattern manifest.json --pattern manifest.json.sig --dir "$work"
  current=$(jq -er .version "$work/manifest.json")
  [[ "$current" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]]
  if [ "$current" = "$V" ]; then
    # Same version is immutable for the native updater; verify its published
    # package and signature instead of replacing it under the same version.
    gh release download farman-latest --repo "$REPO" --pattern "$PKG_DEB" --pattern "$PKG_RPM" --dir "$work"
    "$verify" verify -dir "$work" -file "$PKG_DEB"
    "$verify" verify -dir "$work" -file "$PKG_RPM"
    echo "Farman $V already published and verified"
    exit 0
  fi
  if [ "$(printf '%s\n' "$current" "$V" | sort -V | tail -n1)" != "$V" ]; then
    echo "Refusing downgrade from $current to $V" >&2; exit 1
  fi
  gh release upload farman-latest --repo "$REPO" --clobber "${ASSETS[@]}"
  gh release upload farman-latest --repo "$REPO" --clobber "$DIST/manifest.json.sig" "$DIST/manifest.json"
else
  gh release create farman-latest --repo "$REPO" --prerelease --latest=false --title "Farman rolling signed updates" --notes "Signed release assets for Farman servers." "${ASSETS[@]}" "$DIST/manifest.json.sig" "$DIST/manifest.json"
fi
# Read back the live endpoint, verify exact manifest and package signatures.
mkdir "$work/verify"
gh release download farman-latest --repo "$REPO" --pattern manifest.json --pattern manifest.json.sig --pattern "$PKG_DEB" --pattern "$PKG_RPM" --dir "$work/verify"
cmp "$DIST/manifest.json" "$work/verify/manifest.json"
cmp "$DIST/manifest.json.sig" "$work/verify/manifest.json.sig"
"$verify" verify -dir "$work/verify" -file "$PKG_DEB"
"$verify" verify -dir "$work/verify" -file "$PKG_RPM"
echo "Published and verified Farman $V"
