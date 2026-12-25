#!/bin/bash
# Publishes a built, signed Farman release to the rolling update location
# consumed by the panel updater (RMMZIT_UPDATE_SOURCE):
#
#   https://github.com/khosravimm/farman-rmm/releases/download/farman-latest/
#       manifest.json  manifest.json.sig  rmmzit-server_<V>_amd64.deb
#       rmmzit-server-<V>-1.x86_64.rpm  ...
#
# Flat layout is required: internal/update.Base() treats any
# ".../releases/download/<tag>" base as a flat directory. The versioned tag
# farman-<V>-rc-<sha> stays the immutable record; 'farman-latest' is the
# moving pointer installed branded servers poll.
#
# Prerequisites (fail loudly if missing, never publish unsigned to latest):
#   - signed manifest in dist/ (farman-build.yml with FARMAN_RELEASE_KEY
#     secret, or locally):
#       go run ./tools/relsign sign -key <farman-release.key> -version <V> -dir dist
#   - gh auth for khosravimm/farman-rmm with contents:write
#
# Usage: bash tools/release/publish-latest.sh <version> [dist-dir]
set -euo pipefail
V=${1:?version e.g. 0.29.1}
DIST=${2:-dist}
REPO=${FARMAN_REPO:-khosravimm/farman-rmm}
cd "$(dirname "$0")/../.."
case "$V" in *[!0-9.]*) echo "bad version: $V" >&2; exit 1 ;; esac
[ -f "$DIST/manifest.json" ] || { echo "$DIST/manifest.json missing; sign first" >&2; exit 1; }
[ -f "$DIST/manifest.json.sig" ] || { echo "$DIST/manifest.json.sig missing; refusing unsigned publish" >&2; exit 1; }
MANIFEST_VERSION=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$DIST/manifest.json")
[ "$MANIFEST_VERSION" = "$V" ] || { echo "manifest version $MANIFEST_VERSION != requested $V" >&2; exit 1; }
FIRST_SRV=$(python3 -c 'import json,sys; m=json.load(open(sys.argv[1])); print([f["name"] for f in m["files"] if f.get("kind")=="server"][0])' "$DIST/manifest.json")
go run ./tools/relsign verify -dir "$DIST" -file "$FIRST_SRV" >/dev/null
PKG_DEB="rmmzit-server_${V}_amd64.deb"
PKG_RPM="rmmzit-server-${V}-1.x86_64.rpm"
for f in "$PKG_DEB" "$PKG_RPM"; do [ -f "$DIST/$f" ] || { echo "$DIST/$f missing" >&2; exit 1; }; done
[ -f "$DIST/install.sh" ] || { echo "$DIST/install.sh missing; package the versioned installer first" >&2; exit 1; }
INSTALLER_VERSION=$(sed -n 's/^FARMAN_INSTALLER_VERSION="\([^"]*\)"$/\1/p' "$DIST/install.sh")
[ -n "$INSTALLER_VERSION" ] || { echo "$DIST/install.sh has no pinned FARMAN_INSTALLER_VERSION" >&2; exit 1; }
case "$INSTALLER_VERSION" in *[!0-9.]*) echo "bad installer version: $INSTALLER_VERSION" >&2; exit 1 ;; esac
printf '%s\n' "$INSTALLER_VERSION" > "$DIST/INSTALLER_VERSION"
echo "installer version: $INSTALLER_VERSION"
ASSETS=("$DIST/manifest.json" "$DIST/manifest.json.sig" "$DIST/$PKG_DEB" "$DIST/$PKG_RPM" "$DIST/install.sh" "$DIST/INSTALLER_VERSION")
for f in "$DIST"/rmmzit-agent-*; do [ -f "$f" ] && ASSETS+=("$f"); done
if gh release view farman-latest --repo "$REPO" >/dev/null 2>&1; then
  gh release upload farman-latest --repo "$REPO" --clobber "${ASSETS[@]}"
else
  gh release create farman-latest --repo "$REPO" --prerelease --latest=false --title "Farman rolling update (farman-latest)" --notes "Rolling signed update location for branded Farman servers. Publish only via tools/release/publish-latest.sh." "${ASSETS[@]}"
fi
echo "published Farman $V to https://github.com/$REPO/releases/download/farman-latest"