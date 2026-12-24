#!/usr/bin/env bash
# Canonical idempotent installer / upgrader / repair script for Farman MCP.
# Preserves existing state.db, /etc/farman-mcp/farman-mcp.env, rmmzit-token
# credential, and installed ghost-component / ghost-native skills.
set -euo pipefail

SRC_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT="${FARMAN_ROOT:-/opt/farman-mcp}"
STATE_DIR="${FARMAN_STATE_DIR:-/var/lib/farman-mcp}"
ETC_DIR="${FARMAN_ETC_DIR:-/etc/farman-mcp}"
SERVICE="${FARMAN_SERVICE:-farman-mcp}"
USER_NAME="farman-mcp"

ISSUER=""
RESOURCE=""
SCOPE=""
ALLOWED_HOSTS=""
ALLOWED_ORIGINS=""
RMMZIT_TOKEN_FILE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --issuer) ISSUER="${2:?}"; shift 2 ;;
    --resource) RESOURCE="${2:?}"; shift 2 ;;
    --scope) SCOPE="${2:?}"; shift 2 ;;
    --allowed-hosts) ALLOWED_HOSTS="${2:?}"; shift 2 ;;
    --allowed-origins) ALLOWED_ORIGINS="${2:?}"; shift 2 ;;
    --rmmzit-token-file) RMMZIT_TOKEN_FILE="${2:?}"; shift 2 ;;
    -h|--help) echo "Usage: install-mcp.sh [--issuer URL] [--resource URL] [--scope SCOPE] [--allowed-hosts LIST] [--allowed-origins LIST] [--rmmzit-token-file PATH]"; exit 0 ;;
    *) echo "error: unknown option $1" >&2; exit 1 ;;
  esac
done

[[ "$(id -u)" == "0" ]] || { echo "error: run as root" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "error: python3 is required" >&2; exit 1; }

# Ensure persistent static group and user exist (prevents systemd 217/USER).
if ! grep -q "^${USER_NAME}:" /etc/group; then
  groupadd --system "$USER_NAME"
fi
if ! grep -q "^${USER_NAME}:" /etc/passwd; then
  useradd --system --gid "$USER_NAME" --home-dir "$STATE_DIR" --no-create-home --shell /usr/sbin/nologin "$USER_NAME" 2>/dev/null \
    || useradd --system --gid "$USER_NAME" --home-dir "$STATE_DIR" --no-create-home --shell /sbin/nologin "$USER_NAME"
fi
id "$USER_NAME" >/dev/null 2>&1 || { echo "error: static user $USER_NAME could not be resolved" >&2; exit 1; }

# Safely migrate symlinked STATE_DIR (e.g. from DynamicUser=yes -> /var/lib/private/farman-mcp).
if [[ -L "$STATE_DIR" ]]; then
  if command -v systemctl >/dev/null 2>&1 && systemctl is-active --quiet "$SERVICE"; then
    systemctl stop "$SERVICE"
  fi
  real_state_src=$(readlink -f "$STATE_DIR" || true)
  if [[ -n "$real_state_src" && -d "$real_state_src" ]]; then
    state_backup="${STATE_DIR}.pre-migrate.$(date -u +%Y%m%dT%H%M%SZ)"
    cp -a "$real_state_src" "$state_backup"
    echo "Saved pre-migration state backup: $state_backup"
  fi
  tmp_state_dir=$(mktemp -d "${STATE_DIR}.migrate.XXXXXXXX")
  if [[ -n "$real_state_src" && -d "$real_state_src" ]]; then
    cp -a "$real_state_src"/. "$tmp_state_dir"/
  fi
  rm -f "$STATE_DIR"
  mv "$tmp_state_dir" "$STATE_DIR"
fi

install -d -m 0755 -o root -g "$USER_NAME" "$ROOT" "$ROOT/skills"
install -d -m 0700 -o "$USER_NAME" -g "$USER_NAME" "$STATE_DIR"
chown -R "$USER_NAME:$USER_NAME" "$STATE_DIR"
chmod 0700 "$STATE_DIR"
install -d -m 0750 -o root -g "$USER_NAME" "$ETC_DIR"

# Backup existing Python source, config, env, systemd unit, and manifest before upgrade.
WAS_INSTALLED=0
BACKUP=""
if [[ -f "$ROOT/farman-controller.py" || -f "/etc/systemd/system/${SERVICE}.service" ]]; then
  WAS_INSTALLED=1
  BACKUP=$(mktemp -d "$ROOT/.mcp-backup.XXXXXXXX")
  for f in farman-controller.py rmmzit_adapter.py farman_sequence.py farman_task_reconcile.py farman_recovery_migration.py farman_token_verifier.py VERSION requirements.txt install-mcp.sh; do
    [[ -f "$ROOT/$f" ]] && cp -a "$ROOT/$f" "$BACKUP/"
  done
  [[ -f "$ROOT/skills/manifest.json" ]] && cp -a "$ROOT/skills/manifest.json" "$BACKUP/"
  [[ -d "$ROOT/skills/farman-native" ]] && cp -a "$ROOT/skills/farman-native" "$BACKUP/skills-farman-native"
  [[ -f "$ETC_DIR/farman-mcp.env" ]] && cp -a "$ETC_DIR/farman-mcp.env" "$BACKUP/farman-mcp.env"
  [[ -f "/etc/systemd/system/${SERVICE}.service" ]] && cp -a "/etc/systemd/system/${SERVICE}.service" "$BACKUP/${SERVICE}.service"
fi

rollback() {
  trap - ERR
  if [[ -n "$BACKUP" && -d "$BACKUP" ]]; then
    for f in farman-controller.py rmmzit_adapter.py farman_sequence.py farman_task_reconcile.py farman_recovery_migration.py farman_token_verifier.py VERSION requirements.txt install-mcp.sh; do
      [[ -f "$BACKUP/$f" ]] && cp -a "$BACKUP/$f" "$ROOT/$f"
    done
    [[ -f "$BACKUP/manifest.json" ]] && cp -a "$BACKUP/manifest.json" "$ROOT/skills/manifest.json"
    if [[ -d "$BACKUP/skills-farman-native" ]]; then
      rm -rf "$ROOT/skills/farman-native"
      cp -a "$BACKUP/skills-farman-native" "$ROOT/skills/farman-native"
    elif [[ "$WAS_INSTALLED" == "1" ]]; then
      rm -rf "$ROOT/skills/farman-native"
    fi
    [[ -f "$BACKUP/farman-mcp.env" ]] && cp -a "$BACKUP/farman-mcp.env" "$ETC_DIR/farman-mcp.env"
    [[ -f "$BACKUP/${SERVICE}.service" ]] && cp -a "$BACKUP/${SERVICE}.service" "/etc/systemd/system/${SERVICE}.service"
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl restart "$SERVICE" >/dev/null 2>&1 || true
    echo "error: MCP install/upgrade failed; rolled back from $BACKUP" >&2
  fi
  exit 1
}
trap rollback ERR

# Install canonical Python files (preserve ghost_provider.py / ghost_route.py managed by Ghost component).
for f in farman-controller.py rmmzit_adapter.py farman_sequence.py farman_task_reconcile.py farman_recovery_migration.py farman_token_verifier.py VERSION; do
  install -m 0644 -o root -g "$USER_NAME" "$SRC_DIR/$f" "$ROOT/$f"
done
install -m 0755 -o root -g "$USER_NAME" "$SRC_DIR/install-mcp.sh" "$ROOT/install-mcp.sh"
install -m 0644 -o root -g "$USER_NAME" "$SRC_DIR/requirements.txt" "$ROOT/requirements.txt"

# Ensure ghost_route.py and ghost_provider.py exist so import never fails before Ghost component runs.
for gf in ghost_provider.py ghost_route.py; do
  if [[ ! -f "$ROOT/$gf" && -f "$SRC_DIR/ghost-defaults/$gf" ]]; then
    install -m 0644 -o root -g "$USER_NAME" "$SRC_DIR/ghost-defaults/$gf" "$ROOT/$gf"
  fi
done

# Copy generic skills and merge manifest.json while preserving existing skills (e.g. ghost-native).
python3 - "$SRC_DIR/skills" "$ROOT/skills" <<'PY'
import hashlib, json, re, shutil, sys
from pathlib import Path

src_skills = Path(sys.argv[1])
dst_skills = Path(sys.argv[2])
dst_skills.mkdir(parents=True, exist_ok=True)
manifest_path = dst_skills / "manifest.json"
existing = {}
if manifest_path.is_file():
    for entry in json.loads(manifest_path.read_text(encoding="utf-8")):
        existing[entry["name"]] = entry

for skill_dir in sorted(src_skills.iterdir()):
    if not skill_dir.is_dir():
        continue
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        continue
    target_dir = dst_skills / skill_dir.name
    target_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(skill_md, target_dir / "SKILL.md")
    data = (target_dir / "SKILL.md").read_bytes()
    m = re.search(r"^version:\s*(.+)$", data.decode("utf-8"), re.M)
    ver = m.group(1).strip() if m else "1.0.0"
    existing[skill_dir.name] = {
        "name": skill_dir.name,
        "version": ver,
        "path": f"{skill_dir.name}/SKILL.md",
        "sha256": hashlib.sha256(data).hexdigest(),
    }

tmp = manifest_path.with_suffix(".tmp")
tmp.write_text(json.dumps(list(existing.values()), indent=2) + "\n", encoding="utf-8")
tmp.chmod(0o644)
tmp.replace(manifest_path)
PY
chown -R root:"$USER_NAME" "$ROOT/skills"

# Create or update Python virtualenv reproducibly.
VENV_CREATED=0
if [[ ! -x "$ROOT/venv/bin/python" ]]; then
  python3 -m venv "$ROOT/venv"
  VENV_CREATED=1
fi
# Upgrade pip only for a fresh virtualenv. Re-running the installer during a
# Native UI package upgrade must not introduce an unnecessary PyPI dependency.
if [[ "$VENV_CREATED" == "1" ]]; then
  "$ROOT/venv/bin/pip" install --upgrade pip >/dev/null
fi
"$ROOT/venv/bin/pip" install --disable-pip-version-check -r "$ROOT/requirements.txt" >/dev/null

# Validate Python compilation.
"$ROOT/venv/bin/python" -m py_compile \
  "$ROOT/farman-controller.py" \
  "$ROOT/rmmzit_adapter.py" \
  "$ROOT/farman_sequence.py" \
  "$ROOT/farman_task_reconcile.py" \
  "$ROOT/farman_recovery_migration.py" \
  "$ROOT/farman_token_verifier.py"

# Configure /etc/farman-mcp/farman-mcp.env (preserve existing keys; update only supplied flags).
ENV_FILE="$ETC_DIR/farman-mcp.env"
if [[ ! -f "$ENV_FILE" ]]; then
  install -m 0640 -o root -g "$USER_NAME" "$SRC_DIR/farman-mcp.env.example" "$ENV_FILE"
fi
set_env() {
  local k="$1" v="$2"
  [[ -n "$v" ]] || return 0
  local cur=""
  cur=$(grep -E "^${k}=" "$ENV_FILE" | tail -n1 | cut -d= -f2- || true)
  if [[ -n "$cur" && "$cur" != *example.com* && "$v" == *example.com* ]]; then
    echo "warning: preserving existing non-placeholder value for $k in $ENV_FILE (ignoring example.com override)" >&2
    return 0
  fi
  local tmp
  tmp=$(mktemp)
  grep -v "^${k}=" "$ENV_FILE" > "$tmp" || true
  printf '%s=%s\n' "$k" "$v" >> "$tmp"
  install -m 0640 -o root -g "$USER_NAME" "$tmp" "$ENV_FILE"
  rm -f "$tmp"
}
set_env FARMAN_OIDC_ISSUER "$ISSUER"
set_env FARMAN_MCP_RESOURCE "$RESOURCE"
set_env FARMAN_OAUTH_SCOPE "$SCOPE"
set_env FARMAN_ALLOWED_HOSTS "$ALLOWED_HOSTS"
set_env FARMAN_ALLOWED_ORIGINS "$ALLOWED_ORIGINS"

migrate_legacy_env() {
  local target="$1" legacy="$2"
  local cur="" old=""
  cur=$(grep -E "^${target}=" "$ENV_FILE" | tail -n1 | cut -d= -f2- || true)
  old=$(grep -E "^${legacy}=" "$ENV_FILE" | tail -n1 | cut -d= -f2- || true)
  if [[ ( -z "$cur" || "$cur" == *example.com* ) && -n "$old" && "$old" != *example.com* ]]; then
    echo "info: migrating legacy $legacy to $target in $ENV_FILE" >&2
    set_env "$target" "$old"
  fi
}
migrate_legacy_env FARMAN_OIDC_ISSUER OIDC_ISSUER
migrate_legacy_env FARMAN_OIDC_ISSUER LOGTO_ISSUER
migrate_legacy_env FARMAN_OIDC_ISSUER MCP_ISSUER
migrate_legacy_env FARMAN_MCP_RESOURCE MCP_RESOURCE
migrate_legacy_env FARMAN_OAUTH_SCOPE OAUTH_SCOPE
migrate_legacy_env FARMAN_ALLOWED_HOSTS ALLOWED_HOSTS
migrate_legacy_env FARMAN_ALLOWED_ORIGINS ALLOWED_ORIGINS

# Install RMMZit API token credential if supplied.
if [[ -n "$RMMZIT_TOKEN_FILE" ]]; then
  [[ -f "$RMMZIT_TOKEN_FILE" ]] || { echo "error: token file not found: $RMMZIT_TOKEN_FILE" >&2; exit 1; }
  install -m 0600 -o root -g root "$RMMZIT_TOKEN_FILE" "$ETC_DIR/rmmzit-token"
fi

# Refresh local RMMZit console CA certificate when available (for TLS verification).
if [[ ! -f "$ROOT/rmmzit-console.pem" ]]; then
  for cert in /var/lib/rmmzit/console.pem /var/lib/rmmzit/tls/cert.pem /var/lib/rmmzit/cert.pem; do
    if [[ -f "$cert" ]]; then
      install -m 0644 -o root -g "$USER_NAME" "$cert" "$ROOT/rmmzit-console.pem"
      break
    fi
  done
fi

# Install systemd unit cleanly.
if [[ -d /etc/systemd/system ]]; then
  install -m 0644 "$SRC_DIR/farman-mcp.service" "/etc/systemd/system/${SERVICE}.service"
  systemctl daemon-reload
fi

# Only start/restart service when required config & credential exist.
if grep -q '^FARMAN_OIDC_ISSUER=.*example\.com' "$ENV_FILE" \
  || grep -q '^FARMAN_MCP_RESOURCE=.*example\.com' "$ENV_FILE" \
  || [[ ! -f "$ETC_DIR/rmmzit-token" ]]; then
  if [[ "$WAS_INSTALLED" -eq 0 ]]; then
    echo "Farman MCP files installed at $ROOT (awaiting deployment-specific $ENV_FILE and $ETC_DIR/rmmzit-token before service start)."
    trap - ERR
    exit 0
  fi
  echo "error: existing Farman MCP installation is missing valid OAuth configuration or $ETC_DIR/rmmzit-token; refusing to report success" >&2
  rollback
fi

if command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
  systemctl enable "$SERVICE" >/dev/null 2>&1 || true
  systemctl restart "$SERVICE"
  active=0
  for _ in $(seq 1 10); do
    if systemctl is-active --quiet "$SERVICE"; then
      active=1
      break
    fi
    sleep 1
  done
  if [[ "$active" -ne 1 ]]; then
    echo "error: service $SERVICE failed to become active within 10s" >&2
    rollback
  fi
fi

trap - ERR
echo "Farman MCP $(cat "$ROOT/VERSION") installed and active"
