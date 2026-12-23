#!/usr/bin/env bash
set -euo pipefail
version=0.24.8
archive=ghost-linux-x86_64.tar.gz
sha=04c5b3c369499ea476a30f16a42ebae485e38a95bc42b1b1f1bf0a74a2620359
root="${GHOST_ROOT:-/opt/farman/ghost}"
target="$root/$version"
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo "Unsupported platform"; exit 2; }
mkdir -p "$root"
exec 9>"$root/.install.lock"
flock 9
work=$(mktemp -d "$root/.stage.XXXXXX")
trap 'rm -rf "$work"' EXIT
curl -fSL --retry 2 "https://github.com/NORTHTEKDevs/ghost/releases/download/v$version/$archive" -o "$work/$archive"
printf '%s  %s\n' "$sha" "$work/$archive" | sha256sum -c -
mkdir "$work/unpack"
tar -xzf "$work/$archive" -C "$work/unpack"
binary=$(find "$work/unpack" -type f -name ghost-mcp -print -quit)
[[ -n "$binary" && -x "$binary" ]] || { echo "Upstream executable missing"; exit 3; }
if [[ -x "$target/ghost-mcp" ]] && cmp -s "$binary" "$target/ghost-mcp"; then
  echo "Ghost $version already installed"
  exit 0
fi
mkdir -p "$target"
backup="$work/previous"
if [[ -e "$target/ghost-mcp" ]]; then cp -a "$target/ghost-mcp" "$backup"; fi
install -m 0755 "$binary" "$target/.ghost-mcp.new"
mv -f "$target/.ghost-mcp.new" "$target/ghost-mcp"
if ! "$target/ghost-mcp" --version; then
  if [[ -e "$backup" ]]; then mv -f "$backup" "$target/ghost-mcp"; else rm -f "$target/ghost-mcp"; fi
  exit 4
fi
echo "Ghost $version executable installed"
