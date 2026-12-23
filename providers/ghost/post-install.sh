#!/usr/bin/env bash
set -euo pipefail
bundle=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=${FARMAN_ROOT:-/opt/farman-mcp}
test -f "$bundle/register-native.py"
test -f "$bundle/lifecycle/release.json"
test -f "$bundle/install-component.sh"
test -f "$bundle/lifecycle/sync-os-tags.py"
python3 "$bundle/lifecycle/sync-os-tags.py"
python3 "$bundle/register-native.py" --bundle "$bundle" --check
bash "$bundle/install-component.sh" "$bundle" "$root"
python3 "$bundle/register-native.py" --bundle "$bundle"
echo "Farman Ghost post-install completed"
