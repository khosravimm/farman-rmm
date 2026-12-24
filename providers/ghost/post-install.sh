#!/usr/bin/env bash
set -euo pipefail

bundle=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=${FARMAN_ROOT:-/opt/farman-mcp}
lock_file=/var/lock/farman-ghost-postinstall.lock

if [[ ( -z "${RMMZIT_DB:-}" || -z "${GHOST_PACKAGE_BASE_URL:-}" ) && -r /etc/rmmzit/server.env ]]; then
  set -a
  # shellcheck disable=SC1091
  source /etc/rmmzit/server.env
  set +a
fi

if [[ -z "${GHOST_PACKAGE_BASE_URL:-}" ]]; then
  echo "error: GHOST_PACKAGE_BASE_URL must be configured (e.g. in /etc/rmmzit/server.env)" >&2
  exit 1
fi
if [[ -z "${RMMZIT_DB:-}" ]]; then
  echo "error: RMMZIT_DB must be configured (e.g. in /etc/rmmzit/server.env)" >&2
  exit 1
fi

test -f "$bundle/register-native.py"
test -f "$bundle/lifecycle/release.json"
test -f "$bundle/install-component.sh"
test -f "$bundle/lifecycle/sync-os-tags.py"
test -f "$bundle/lifecycle/discover-release.py"
test -f "$bundle/lifecycle/ensure-linux.sh"
test -f "$bundle/lifecycle/ensure-windows.ps1"

version=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream_version"])' "$bundle/lifecycle/release.json")
active_file="$root/skills/ghost-native/.active-version"
if [[ -f "$active_file" ]]; then
  active_version=$(tr -d '[:space:]' < "$active_file")
  if [[ "$active_version" == dummy* ]]; then
    active_version=""
  fi
  if [[ -n "$active_version" && "$active_version" != "$version" && "$(printf '%s\n%s\n' "$version" "$active_version" | sort -V | head -n1)" == "$version" ]]; then
    echo "Refusing older Ghost bundle $version (active: $active_version)" >&2
    exit 1
  fi
fi

# Prevent concurrent or recursive patcher runs.
if command -v flock >/dev/null 2>&1 && [[ -d /var/lock ]]; then
  exec 8>"$lock_file"
  flock -n 8 || { echo "Another Ghost post-install patcher instance is already running"; exit 0; }
fi

# Equal versions are intentionally eligible for repair.
python3 "$bundle/lifecycle/sync-os-tags.py"
python3 "$bundle/register-native.py" --bundle "$bundle" --check
python3 "$bundle/update-router-skills.py" --bundle "$bundle" --root "$root" --version "$version" \
  --windows-tools "$bundle/runtime/skills/ghost-native/tools.json" \
  --linux-tools "$bundle/runtime/skills/ghost-native/linux-tools.json"

# Retain the existing integration assets with executable permissions for scheduled updates.
persistent="$root/ghost-component"
if [[ "$bundle" != "$persistent" ]]; then
  stage=$(mktemp -d "$root/.ghost-component.XXXXXX")
  chmod 0755 "$stage"
  cp -a "$bundle/." "$stage/"
  chmod 0755 "$stage/post-install.sh" "$stage/install-component.sh" "$stage/lifecycle/ensure-linux.sh"
  if [[ -d "$persistent" ]]; then mv "$persistent" "$stage.previous"; fi
  mv "$stage" "$persistent"
  if ! python3 "$persistent/register-native.py" --bundle "$persistent"; then
    mv "$persistent" "$stage.failed"
    if [[ -d "$stage.previous" ]]; then mv "$stage.previous" "$persistent"; fi
    echo "error: native script registration failed; previous bundle restored" >&2
    exit 1
  fi
  rm -rf "$stage.previous"
else
  chmod 0755 "$persistent/post-install.sh" "$persistent/install-component.sh" "$persistent/lifecycle/ensure-linux.sh"
  python3 "$persistent/register-native.py" --bundle "$persistent"
fi

# Record patcher version markers atomically after successful completion.
rmmzit_ver=""
if command -v rmmzit-server >/dev/null 2>&1; then
  rmmzit_ver=$(rmmzit-server -version 2>/dev/null | awk '{print $NF}' || true)
fi
mkdir -p "$root/skills/ghost-native"
printf '%s\n' "$version" > "$root/skills/ghost-native/.patcher_last_version.tmp"
mv -f "$root/skills/ghost-native/.patcher_last_version.tmp" "$root/skills/ghost-native/.patcher_last_version"
if [[ -n "$rmmzit_ver" ]]; then
  printf '%s\n' "$rmmzit_ver" > "$root/.patcher_last_rmmzit_version.tmp"
  mv -f "$root/.patcher_last_rmmzit_version.tmp" "$root/.patcher_last_rmmzit_version"
fi

# Remove legacy ExecStartPost drop-in on rmmzit-server.service if present.
# rmmzit-server.service runs as unprivileged User=rmmzit with ProtectSystem=strict,
# so privileged patching belongs in the native root package postinst hook
# (packaging/linux/server-postinstall.sh), not inside the server sandbox.
legacy_dropin="/etc/systemd/system/rmmzit-server.service.d/farman-ghost-postinstall.conf"
if [[ -f "$legacy_dropin" ]]; then
  rm -f "$legacy_dropin"
  if command -v systemctl >/dev/null 2>&1; then
    systemctl daemon-reload >/dev/null 2>&1 || true
  fi
fi

echo "Farman Ghost post-install completed (ghost=$version, rmmzit=${rmmzit_ver:-unknown})"
