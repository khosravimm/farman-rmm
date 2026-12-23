#!/usr/bin/env bash
set -euo pipefail
bundle=$(realpath "${1:?extracted component directory required}")
root=${2:-/opt/farman-mcp}
service=${FARMAN_SERVICE:-farman-mcp}
test -f "$root/farman-controller.py"
test -x "$root/venv/bin/python"
for f in ghost_provider.py ghost_route.py skills/ghost-native/SKILL.md skills/ghost-native/tools.json skills/ghost-native/linux-tools.json; do test -f "$bundle/runtime/$f"; done
backup=$(mktemp -d "$root/.ghost-backup.XXXXXXXX")
cp -a "$root/farman-controller.py" "$root/skills/manifest.json" "$backup/"
for f in ghost_provider.py ghost_route.py skills/ghost-native; do
 if test -e "$root/$f"; then mkdir -p "$backup/$(dirname "$f")"; cp -a "$root/$f" "$backup/$f"; fi
done
rollback() {
 trap - ERR
 cp -a "$backup/farman-controller.py" "$root/"
 cp -a "$backup/manifest.json" "$root/skills/"
 for f in ghost_provider.py ghost_route.py skills/ghost-native; do
  if test -e "$backup/$f"; then rm -rf "$root/$f"; cp -a "$backup/$f" "$root/$f"; else rm -rf "$root/$f"; fi
 done
 systemctl restart "$service"
}
trap rollback ERR
install -d "$root/skills/ghost-native"
for f in ghost_provider.py ghost_route.py skills/ghost-native/SKILL.md skills/ghost-native/tools.json skills/ghost-native/linux-tools.json; do install -m 644 "$bundle/runtime/$f" "$root/$f"; done
"$root/venv/bin/python" - "$root" <<'PY'
import sys,json,hashlib,re
from pathlib import Path
r=Path(sys.argv[1]); p=r/'farman-controller.py'; s=p.read_text()
hook='from ghost_route import install\ninstall(mcp, farman_submit_script, farman_job_status, farman_run_result, Path("/opt/farman-mcp"))\n'
if 'from ghost_route import install' not in s:
 marker='if __name__ == "__main__":'
 assert s.count(marker)==1
 p.write_text(s.replace(marker,hook.replace('"/opt/farman-mcp"',repr(str(r)))+marker))
m=r/'skills/manifest.json'; entries=json.loads(m.read_text()); skill=r/'skills/ghost-native/SKILL.md'; data=skill.read_bytes()
version=re.search(r'^version:\s*(.+)$',data.decode(),re.M).group(1).strip()
entry={'name':'ghost-native','version':version,'path':'ghost-native/SKILL.md','sha256':hashlib.sha256(data).hexdigest()}
old=next((x for x in entries if x['name']=='ghost-native'),{})
entries=[x for x in entries if x['name']!='ghost-native']+[dict(old,**entry)]
m.write_text(json.dumps(entries,indent=2)+'\n')
PY
"$root/venv/bin/python" -m py_compile "$root/ghost_provider.py" "$root/ghost_route.py" "$root/farman-controller.py"
systemctl restart "$service"
systemctl is-active --quiet "$service"
trap - ERR
echo "Ghost component installed; rollback snapshot: $backup"
