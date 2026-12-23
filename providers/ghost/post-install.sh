#!/usr/bin/env bash
set -euo pipefail
bundle=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=${FARMAN_ROOT:-/opt/farman-mcp}
# Registration is mandatory; fail before changing runtime if bundle incomplete.
test -f "$bundle/register-native.py"
test -f "$bundle/lifecycle/release.json"
test -f "$bundle/install-component.sh"
test -x "$bundle/farman-ghost-register"
: "${RMMZIT_DB:?Existing RMMZit database environment required}"
export RMMZIT_DB
spec=$(mktemp)
trap 'rm -f "$spec"' EXIT
"$root/venv/bin/python" "$bundle/register-native.py" --bundle "$bundle" > "$spec"
bash "$bundle/install-component.sh" "$bundle" "$root"
"$bundle/farman-ghost-register" < "$spec"
echo "Farman Ghost post-install completed"
