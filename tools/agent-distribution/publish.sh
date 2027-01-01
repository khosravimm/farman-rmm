#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
base=${FARMAN_PUBLIC_URL:-https://farman.mmkhosravi.ir}
[[ $base =~ ^https://[a-zA-Z0-9.-]+$ ]]
out=/var/www/farman-agent
install -d -m755 "$out"
src=/usr/share/rmmzit/downloads
hash(){ local f="$src/rmmzit-agent-linux-$1"; [[ -s $f && $(stat -c %u "$f") == 0 && ! -L $f ]] || return 1; sha256sum "$f" | cut -d' ' -f1; }
amd=$(hash amd64)
arm=$(hash arm64)
tmp=$(mktemp "$out/.installer.XXXXXX")
trap 'rm -f "$tmp"' EXIT
sed "s|@BASE@|$base|g;s/@AMD@/$amd/;s/@ARM@/$arm/" install-linux.sh.in > "$tmp"
bash -n "$tmp"
chmod 644 "$tmp"
mv "$tmp" "$out/install-linux.sh"
