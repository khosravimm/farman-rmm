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
# Determine if downgrade safeguard is needed
bundle_version=$(python3 -c "import json,sys;print(json.load(open('$bundle/lifecycle/release.json'))['upstream_version'])")
active_file="$root/skills/ghost-native/.active-version"
skip_router_update=0
if [ -f "$active_file" ]; then
    active_version=$(cat "$active_file")
    if [ -n "$active_version" ] && [ "$(printf "%s\n%s" "$bundle_version" "$active_version" | sort -V | head -n1)" = "$bundle_version" ]; then
        skip_router_update=1
    fi
fi

if [ "$skip_router_update" -eq 0 ]; then
    python3 "$bundle/update-router-skills.py" --bundle "$bundle" --root "$root" --version "$version" \
      --windows-tools "$bundle/runtime/skills/ghost-native/tools.json" \
      --linux-tools "$bundle/runtime/skills/ghost-native/linux-tools.json"
fi
# python3 "$bundle/update-router-skills.py" --bundle "$bundle" --root "$root" --version "$version" \
 #--windows-tools "$bundle/runtime/skills/ghost-native/tools.json" \
 #--linux-tools "$bundle/runtime/skills/ghost-native/linux-tools.json"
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

# NC-03: conditional systemd drop‑in execution
dropin_dir="/etc/systemd/system/rmmzit-server.service.d"
dropin="$dropin_dir/farman-ghost-postinstall.conf"
if command -v systemctl >/dev/null 2>&1 && [ -d /etc/systemd/system ]; then
  mkdir -p "$dropin_dir"
  cat > "$dropin" <<'CONF'
[Service]
# Run Ghost Patcher only when the Ghost version has changed.
ExecStartPost=-/bin/bash -c 'root="${FARMAN_ROOT:-/opt/farman-mcp}"; active_file="$root/skills/ghost-native/.active-version"; last_file="$root/skills/ghost-native/.patcher_last_version"; rmmzit_active_file="$root/.active-rmmzit-version"; rmmzit_last_file="$root/.patcher_last_rmmzit_version"; ghost_active=""; ghost_last=""; rmmzit_active=""; rmmzit_last=""; if [ -f "$active_file" ]; then ghost_active=$(cat "$active_file"); if [[ "$ghost_active" == dummy* ]]; then ghost_active=""; fi; fi; if [ -f "$last_file" ]; then ghost_last=$(cat "$last_file"); fi; if command -v rmmzit-server >/dev/null 2>&1; then rmmzit_active=$(rmmzit-server --version 2>/dev/null | awk '\''{print $2}'\''); fi; if [ -f "$rmmzit_last_file" ]; then rmmzit_last=$(cat "$rmmzit_last_file"); fi; bundle_version=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['upstream_version'])" "$root/ghost-component/lifecycle/release.json"); if [ -n "$ghost_active" ] && [ "$ghost_active" != "$bundle_version" ] && [ "$(printf \"%%s\\n%%s\" "$bundle_version" "$ghost_active" | sort -V | head -n1)" = "$bundle_version" ]; then exit 0; fi; if [ "$ghost_active" != "$ghost_last" ] || [ "$rmmzit_active" != "$rmmzit_last" ]; then if [ -x "$root/ghost-component/post-install.sh" ]; then "$root/ghost-component/post-install.sh" >>/var/log/farman-ghost-patcher.log 2>&1; rc=$?; echo "$(date +%%Y-%%m-%%dT%%H:%%M:%%S) Patcher exit $rc" >>/var/log/farman-ghost-patcher.log; if [ $rc -eq 0 ]; then [ -n "$ghost_active" ] && echo "$ghost_active" > "$last_file"; [ -n "$rmmzit_active" ] && echo "$rmmzit_active" > "$rmmzit_last_file"; fi; fi; fi'
CONF
  systemctl daemon-reload >/dev/null 2>&1 || true
fi

echo "Farman Ghost post-install completed"