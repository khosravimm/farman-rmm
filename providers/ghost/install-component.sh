#!/usr/bin/env bash
set -euo pipefail
bundle=$(realpath "${1:?extracted component directory required}")
root=${2:-/opt/farman-mcp}
service=${FARMAN_SERVICE:-farman-mcp}

test -f "$root/farman-controller.py"
grep -q "^from ghost_route import install" "$root/farman-controller.py" || {
  echo "Existing Ghost extension hook required; controller unchanged" >&2
  exit 2
}
test -x "$root/venv/bin/python"
for f in ghost_provider.py ghost_route.py skills/ghost-native/SKILL.md skills/ghost-native/tools.json skills/ghost-native/linux-tools.json; do
  test -f "$bundle/runtime/$f"
done

backup=$(mktemp -d "$root/.ghost-backup.XXXXXXXX")
if [[ -f "$root/skills/manifest.json" ]]; then
  cp -a "$root/skills/manifest.json" "$backup/"
fi
for f in ghost_provider.py ghost_route.py skills/ghost-native; do
  if test -e "$root/$f"; then
    mkdir -p "$backup/$(dirname "$f")"
    cp -a "$root/$f" "$backup/$f"
  fi
done

rollback() {
  trap - ERR
  if [[ -f "$backup/manifest.json" ]]; then
    cp -a "$backup/manifest.json" "$root/skills/manifest.json"
  fi
  for f in ghost_provider.py ghost_route.py skills/ghost-native; do
    if test -e "$backup/$f"; then
      rm -rf "$root/$f"
      cp -a "$backup/$f" "$root/$f"
    else
      rm -rf "$root/$f"
    fi
  done
  if command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
    systemctl restart "$service" || true
  fi
  echo "error: Ghost component install failed; rolled back from $backup" >&2
  exit 1
}
trap rollback ERR

install -d "$root/skills/ghost-native"
for f in ghost_provider.py ghost_route.py skills/ghost-native/SKILL.md skills/ghost-native/tools.json skills/ghost-native/linux-tools.json; do
  install -m 0644 "$bundle/runtime/$f" "$root/$f"
done

"$root/venv/bin/python" - "$root" <<'PY'
import hashlib, json, re, sys
from pathlib import Path

r = Path(sys.argv[1])
m = r / "skills/manifest.json"
entries = json.loads(m.read_text(encoding="utf-8")) if m.is_file() else []
skill = r / "skills/ghost-native/SKILL.md"
data = skill.read_bytes()
ver_match = re.search(r"^version:\s*(.+)$", data.decode("utf-8"), re.M)
if not ver_match:
    raise ValueError("ghost-native SKILL.md missing version header")
version = ver_match.group(1).strip()
entry = {
    "name": "ghost-native",
    "version": version,
    "path": "ghost-native/SKILL.md",
    "sha256": hashlib.sha256(data).hexdigest(),
}
old = next((x for x in entries if x.get("name") == "ghost-native"), {})
entries = [x for x in entries if x.get("name") != "ghost-native"] + [dict(old, **entry)]
tmp = m.with_suffix(".tmp")
tmp.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
tmp.chmod(0o644)
tmp.replace(m)
PY

"$root/venv/bin/python" -m py_compile "$root/ghost_provider.py" "$root/ghost_route.py" "$root/farman-controller.py"
if command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
  if systemctl list-unit-files "${service}.service" >/dev/null 2>&1; then
    systemctl restart "$service"
    systemctl is-active --quiet "$service"
  fi
fi

trap - ERR
echo "Ghost component installed; rollback snapshot: $backup"
