#!/usr/bin/env bash
set -euo pipefail
bundle=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=${FARMAN_ROOT:-/opt/farman-mcp}
if [[ -z "${RMMZIT_DB:-}" ]]; then
 set -a
 source /etc/rmmzit/server.env
 set +a
fi
test -f "$bundle/register-native.py"
test -f "$bundle/lifecycle/release.json"
test -f "$bundle/install-component.sh"
test -f "$bundle/lifecycle/sync-os-tags.py"
test -f "$bundle/lifecycle/discover-release.py"
test -f "$bundle/lifecycle/ensure-linux.sh"
test -f "$bundle/lifecycle/ensure-windows.ps1"
python3 "$bundle/lifecycle/sync-os-tags.py"
python3 "$bundle/register-native.py" --bundle "$bundle" --check
version=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream_version"])' "$bundle/lifecycle/release.json")
python3 "$bundle/update-router-skills.py" --bundle "$bundle" --root "$root" --version "$version" \
 --windows-tools "$bundle/runtime/skills/ghost-native/tools.json" \
 --linux-tools "$bundle/runtime/skills/ghost-native/linux-tools.json"
# Retain the existing integration assets for scheduled updates.
persistent="$root/ghost-component"
if [[ "$bundle" != "$persistent" ]]; then
 stage=$(mktemp -d "$root/.ghost-component.XXXXXX")
 cp -a "$bundle/." "$stage/"
 if [[ -d "$persistent" ]]; then mv "$persistent" "$stage.previous"; fi
 mv "$stage" "$persistent"
 if ! python3 "$persistent/register-native.py" --bundle "$persistent"; then
  mv "$persistent" "$stage.failed"
  if [[ -d "$stage.previous" ]]; then mv "$stage.previous" "$persistent"; fi
  exit 1
 fi
 rm -rf "$stage.previous"
else
 python3 "$persistent/register-native.py" --bundle "$persistent"
fi

# NC-03: standard systemd drop-in so the existing Patcher runs after native
# rmmzit-server restarts/upgrades (ExecStartPost, best-effort; no core change).
dropin_dir=/etc/systemd/system/rmmzit-server.service.d
dropin="$dropin_dir/farman-ghost-postinstall.conf"
if command -v systemctl >/dev/null 2>&1 && [ -d /etc/systemd/system ]; then
 mkdir -p "$dropin_dir"
 cat > "$dropin" <<CONF
[Service]
# Farman Ghost integration: refresh router/skills/native registrations after
# RMMZit service (re)start, including post-upgrade restart. Best-effort (-).
ExecStartPost=-/bin/bash -lc 'test -x $persistent/post-install.sh && $persistent/post-install.sh >/var/log/farman-ghost-postinstall.log 2>&1 || true'
CONF
 systemctl daemon-reload >/dev/null 2>&1 || true
fi
echo "Farman Ghost post-install completed"
