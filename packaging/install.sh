#!/bin/sh
# Official Farman server installer / upgrader / repair script.
# FARMAN_INSTALLER_VERSION=1.0.0
# Installer version: 1.0.0 (pinned here; releases and COMPONENTS.json record it).
# Keeps native RMMZit package identity (rmmzit-server), service name,
# configuration (/etc/rmmzit/server.env), PostgreSQL data and agent protocol.
#
# By default installs an integrated branded Farman release from
# https://github.com/khosravimm/farman-rmm/releases (server DEB/RPM + optional
# MCP component + versioned Ghost component patcher).
#
# Options (sh -s -- OPTIONS when piped):
#   --installer-version         print installer version and exit
#   --farman-release TAG          install specific Farman release tag
#   --version X                   install upstream version X (with --upstream)
#   --upstream                    install signed upstream MaxZit package (NO Farman brand)
#   --source URL                  override release base URL
#   --allow-unsigned-candidate    explicitly allow installing an unsigned Farman candidate
#                                 after SHA256 verification (never silently bypassed)
#   --repair                      reinstall the same version and run MCP/Ghost repair
#   --db URL                      use an existing PostgreSQL database (postgres://...)
#   --no-auto-updates             do not enable OS automatic security updates
#   --with-mcp                    install or upgrade the canonical Farman MCP component
#   --mcp-issuer URL              OIDC issuer URL for MCP (e.g. Logto)
#   --mcp-resource URL            MCP protected resource URL (e.g. https://mcp.example/mcp)
#   --mcp-scope SCOPE             OAuth scope required by MCP (default: farman:admin)
#   --mcp-allowed-hosts LIST      comma-separated allowed Host headers
#   --mcp-allowed-origins LIST    comma-separated allowed Origin headers
#   --rmmzit-token-file PATH      existing RMMZit API token file for MCP credential
#   --ghost-bank-url URL          central Ghost package bank HTTPS URL
#   --skip-ghost                  skip Ghost component installation/patching
#
# Running again on an existing server upgrades in place while preserving
# PostgreSQL data, users, enrolled agents, configuration and Farman branding.
set -eu

FARMAN_INSTALLER_VERSION="1.0.0"
FARMAN_REPO="khosravimm/farman-rmm"
FARMAN_RELEASES="https://github.com/${FARMAN_REPO}/releases"
UPSTREAM_RELEASES="https://github.com/Max-Zit/rmmzit/releases"
DEFAULT_GHOST_BANK="https://raw.githubusercontent.com/${FARMAN_REPO}/ghost-package-bank"

MODE="farman"
SOURCE=""
FARMAN_RELEASE=""
VERSION=""
DB_URL=""
AUTO_UPDATES=1
ALLOW_UNSIGNED=0
REPAIR=0
WITH_MCP=0
SKIP_GHOST=0
MCP_ISSUER=""
MCP_RESOURCE=""
MCP_SCOPE=""
MCP_ALLOWED_HOSTS=""
MCP_ALLOWED_ORIGINS=""
RMMZIT_TOKEN_FILE=""
GHOST_BANK_URL="${GHOST_PACKAGE_BASE_URL:-$DEFAULT_GHOST_BANK}"
FARMAN_ROOT="${FARMAN_ROOT:-/opt/farman-mcp}"

# Upstream Ed25519 release signing keys (base64), matching internal/update.TrustedKeys.
UPSTREAM_KEYS="PN4k0FwwUIjaVht58ouaDRmO6TzJPZiISY1TB47KmzI="
# Optional Farman Ed25519 public signing keys (space-separated base64).
# Empty until the project owner generates and registers an offline Farman signing key.
FARMAN_KEYS="${FARMAN_TRUSTED_KEYS:-3TuqC/fmJYOGDk9KSyPv3yJxF7RR4dkXPFgMU080wCs=}"

say() { printf '\033[1m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[33mwarning:\033[0m %s\n' "$*" >&2; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

# Run apt-get unattended and without reading stdin. The installer is often piped
# (curl ... | sh -s --): if dpkg prompts for a conffile it would consume the rest
# of the script from stdin and overwrite admin-edited config such as
# /etc/rmmzit/server.env (losing RMMZIT_DB). Keep modified conffiles, take the
# packaged version when the admin did not touch them.
apt_get() {
    DEBIAN_FRONTEND=noninteractive apt-get -y -q \
        -o Dpkg::Options::=--force-confdef \
        -o Dpkg::Options::=--force-confold \
        "$@" </dev/null
}

while [ $# -gt 0 ]; do
    case "$1" in
        --farman-release) FARMAN_RELEASE=${2:?}; shift 2 ;;
        --version) VERSION=${2:?}; shift 2 ;;
        --upstream) MODE="upstream"; shift ;;
        --source) SOURCE=${2:?}; shift 2 ;;
        --allow-unsigned-candidate) ALLOW_UNSIGNED=1; shift ;;
        --repair) REPAIR=1; shift ;;
        --db) DB_URL=${2:?}; shift 2 ;;
        --no-auto-updates) AUTO_UPDATES=0; shift ;;
        --with-mcp) WITH_MCP=1; shift ;;
        --mcp-issuer) MCP_ISSUER=${2:?}; shift 2 ;;
        --mcp-resource) MCP_RESOURCE=${2:?}; shift 2 ;;
        --mcp-scope) MCP_SCOPE=${2:?}; shift 2 ;;
        --mcp-allowed-hosts) MCP_ALLOWED_HOSTS=${2:?}; shift 2 ;;
        --mcp-allowed-origins) MCP_ALLOWED_ORIGINS=${2:?}; shift 2 ;;
        --rmmzit-token-file) RMMZIT_TOKEN_FILE=${2:?}; shift 2 ;;
        --ghost-bank-url) GHOST_BANK_URL=${2:?}; shift 2 ;;
        --skip-ghost) SKIP_GHOST=1; shift ;;
        --installer-version) printf 'Farman installer %s\n' "$FARMAN_INSTALLER_VERSION"; exit 0 ;;
        -h|--help) sed -n '2,36p' "$0" 2>/dev/null || true; exit 0 ;;
        *) die "unknown option $1" ;;
    esac
done

say "Farman installer $FARMAN_INSTALLER_VERSION"

[ "$(id -u)" = 0 ] || die "run as root (sudo sh)"
[ "$(uname -m)" = x86_64 ] || die "the Farman/RMMZit server packages are built for x86_64 (amd64)"
[ -r /etc/os-release ] || die "unknown Linux distribution"
OS_IDS=$(. /etc/os-release; echo "${ID:-} ${ID_LIKE:-}")
OS_NAME=$(. /etc/os-release; echo "${PRETTY_NAME:-$ID}")
case " $OS_IDS " in
    *" debian "*|*" ubuntu "*) PM=apt; FORMAT=deb ;;
    *" rhel "*|*" fedora "*|*" centos "*|*" almalinux "*|*" rocky "*) PM=dnf; FORMAT=rpm ;;
    *) die "unsupported distribution $OS_NAME; use Debian, Ubuntu, AlmaLinux or Rocky Linux" ;;
esac

say "Installing required system packages"
if [ "$PM" = apt ]; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -q </dev/null
    PKGS="curl openssl ca-certificates postgresql-client tar gzip python3 util-linux"
    [ -z "$DB_URL" ] && PKGS="$PKGS postgresql"
    [ "$AUTO_UPDATES" = 1 ] && PKGS="$PKGS unattended-upgrades"
    # shellcheck disable=SC2086
    apt_get install $PKGS || apt_get install curl openssl ca-certificates postgresql-client tar gzip python3 util-linux $([ -z "$DB_URL" ] && echo postgresql) $([ "$AUTO_UPDATES" = 1 ] && echo unattended-upgrades)
else
    PKGS="curl openssl ca-certificates postgresql tar gzip python3 util-linux"
    [ -z "$DB_URL" ] && PKGS="$PKGS postgresql-server"
    [ "$AUTO_UPDATES" = 1 ] && PKGS="$PKGS dnf-automatic"
    # shellcheck disable=SC2086
    dnf install -y -q $PKGS </dev/null
fi
openssl version | grep -q '^OpenSSL [3-9]' || die "OpenSSL 3 or newer is needed to verify release signatures"

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

verify_ed25519() {
    _file="$1"
    _sig="$2"
    _keys="$3"
    [ -n "$_keys" ] || return 1
    base64 -d "$_sig" > "$WORK/sig.bin" 2>/dev/null || return 1
    for _k in $_keys; do
        printf -- '-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEA%s\n-----END PUBLIC KEY-----\n' "$_k" > "$WORK/key.pem"
        if openssl pkeyutl -verify -pubin -inkey "$WORK/key.pem" -rawin -in "$_file" -sigfile "$WORK/sig.bin" >/dev/null 2>&1; then
            return 0
        fi
    done
    return 1
}

parse_manifest_server() {
    awk -v fmt="$FORMAT" '
        /^  "version":/ { ver = $2; gsub(/[",]/, "", ver) }
        /^    \{/ { name = kind = format = sum = "" }
        /"name":/ { name = $2; gsub(/[",]/, "", name) }
        /"kind":/ { kind = $2; gsub(/[",]/, "", kind) }
        /"format":/ { format = $2; gsub(/[",]/, "", format) }
        /"sha256":/ { sum = $2; gsub(/[",]/, "", sum) }
        /^    \}/ { if (kind == "server" && format == fmt) { pkg = name; pkgsum = sum } }
        END { printf "%s\n%s\n%s\n", ver, pkg, pkgsum }
    ' "$1"
}

resolve_latest_farman_tag() {
    curl -fsSL -H "Accept: application/vnd.github+json" "https://api.github.com/repos/${FARMAN_REPO}/releases?per_page=20" \
        | python3 -c '
import json, sys
for r in json.load(sys.stdin):
    t = r.get("tag_name", "")
    if t.startswith("farman-") and not r.get("draft"):
        names = {a["name"] for a in r.get("assets", [])}
        if "COMPONENTS.json" in names and "SHA256SUMS" in names:
            print(t)
            break
'
}

FRESH=1
[ -f /etc/rmmzit/server.env ] && ! grep -q 'CHANGE_ME' /etc/rmmzit/server.env && FRESH=0
PREV_BIN_BACKUP=""
if [ "$FRESH" = 0 ] && [ -x /usr/bin/rmmzit-server ]; then
    PREV_BIN_BACKUP="$WORK/rmmzit-server.prev"
    cp -a /usr/bin/rmmzit-server "$PREV_BIN_BACKUP"
fi
DB_BACKUP_PATH=""
if [ "$FRESH" = 0 ] && [ -r /etc/rmmzit/server.env ]; then
    if command -v pg_dump >/dev/null 2>&1 && command -v python3 >/dev/null 2>&1; then
        mkdir -p /var/cache/rmmzit/backups
        chmod 0700 /var/cache/rmmzit/backups
        _ts=$(date -u +%Y%m%dT%H%M%SZ)
        _db_dump="/var/cache/rmmzit/backups/pre-upgrade-${_ts}.dump"
        _pg_rc=0
      python3 - "$_db_dump" <<'PYEOF' || _pg_rc=$?
import os, subprocess, sys
from urllib.parse import parse_qs, unquote, urlsplit

dump_path = sys.argv[1]
db_url = ""
with open("/etc/rmmzit/server.env", "r", encoding="utf-8") as fh:
    for raw in fh:
        if raw.startswith("RMMZIT_DB="):
            db_url = raw.split("=", 1)[1].strip().strip('"').strip("'")
            break
if not db_url:
    sys.exit(2)

parts = urlsplit(db_url)
env = os.environ.copy()
if parts.hostname:
    env["PGHOST"] = parts.hostname
if parts.port:
    env["PGPORT"] = str(parts.port)
if parts.username is not None:
    env["PGUSER"] = unquote(parts.username)
if parts.password is not None:
    env["PGPASSWORD"] = unquote(parts.password)
db_name = unquote(parts.path.lstrip("/"))
if db_name:
    env["PGDATABASE"] = db_name
qs = parse_qs(parts.query)
if "sslmode" in qs and qs["sslmode"]:
    env["PGSSLMODE"] = qs["sslmode"][0]
if "options" in qs and qs["options"]:
    env["PGOPTIONS"] = qs["options"][0]

rc = subprocess.run(
    ["pg_dump", "-Fc", "-f", dump_path],
    env=env,
    stderr=subprocess.DEVNULL,
).returncode
sys.exit(0 if rc == 0 else 1)
PYEOF
        if [ "$_pg_rc" -eq 0 ]; then
            _dump_ok=0
            if [ -s "$_db_dump" ]; then
                if command -v pg_restore >/dev/null 2>&1; then
                    if pg_restore --list "$_db_dump" >/dev/null 2>&1; then
                        _dump_ok=1
                    fi
                else
                    _dump_ok=1
                fi
            fi
            if [ "$_dump_ok" -eq 1 ]; then
                chmod 0600 "$_db_dump"
                DB_BACKUP_PATH="$_db_dump"
                say "Saved and verified pre-upgrade PostgreSQL backup: $DB_BACKUP_PATH"
            else
                rm -f "$_db_dump"
                warn "pre-upgrade PostgreSQL backup verification failed; binary-only rollback may be incompatible after schema migrations"
            fi
            unset _dump_ok
        elif [ "$_pg_rc" -ne 2 ]; then
            rm -f "$_db_dump"
            warn "pre-upgrade PostgreSQL backup failed; binary-only rollback may be incompatible after schema migrations"
        else
            rm -f "$_db_dump"
        fi
        unset _ts _db_dump _pg_rc
    else
        warn "pg_dump or python3 not found; pre-upgrade PostgreSQL backup skipped (binary-only rollback may be incompatible after schema migrations)"
    fi
fi

SIGNED_VERIFIED=0
COMPONENTS_FILE=""
if [ "$MODE" = "upstream" ]; then
    SRC="${SOURCE:-$UPSTREAM_RELEASES}"
    warn "Using --upstream mode: package comes from MaxZit upstream and does NOT carry Farman branding."
    case "$SRC" in
        https://github.com/*) if [ -n "$VERSION" ]; then BASE="$SRC/download/v$VERSION"; else BASE="$SRC/latest/download"; fi ;;
        *) BASE="${SRC%/}" ;;
    esac
    say "Downloading signed upstream release from $BASE"
    curl -fsSL -o "$WORK/manifest.json" "$BASE/manifest.json" || die "no release found at $BASE"
    curl -fsSL -o "$WORK/manifest.json.sig" "$BASE/manifest.json.sig" || die "the release has no signature"
    verify_ed25519 "$WORK/manifest.json" "$WORK/manifest.json.sig" "$UPSTREAM_KEYS" || die "the release is not signed with an RMMZit release key"
    SIGNED_VERIFIED=1
    VALS=$(parse_manifest_server "$WORK/manifest.json")
    REL_VERSION=$(printf '%s\n' "$VALS" | sed -n 1p)
    PKG=$(printf '%s\n' "$VALS" | sed -n 2p)
    PKG_SHA=$(printf '%s\n' "$VALS" | sed -n 3p)
else
    if [ -n "$SOURCE" ]; then
        BASE="${SOURCE%/}"
    else
        if [ -z "$FARMAN_RELEASE" ]; then
            say "Resolving latest integrated Farman release from ${FARMAN_REPO}"
            FARMAN_RELEASE=$(resolve_latest_farman_tag) || die "failed to query Farman releases"
            [ -n "$FARMAN_RELEASE" ] || die "no integrated Farman release found (missing COMPONENTS.json/SHA256SUMS)"
        fi
        BASE="${FARMAN_RELEASES}/download/${FARMAN_RELEASE}"
    fi
    say "Downloading Farman release metadata from $BASE"
    curl -fsSL -o "$WORK/SHA256SUMS" "$BASE/SHA256SUMS" || die "SHA256SUMS not found at $BASE"
    curl -fsSL -o "$WORK/COMPONENTS.json" "$BASE/COMPONENTS.json" || die "COMPONENTS.json not found at $BASE"
    COMPONENTS_FILE="$WORK/COMPONENTS.json"

    if curl -fsSL -o "$WORK/manifest.json" "$BASE/manifest.json" && curl -fsSL -o "$WORK/manifest.json.sig" "$BASE/manifest.json.sig"; then
        if verify_ed25519 "$WORK/manifest.json" "$WORK/manifest.json.sig" "$FARMAN_KEYS $UPSTREAM_KEYS"; then
            SIGNED_VERIFIED=1
            say "Ed25519 release signature verified"
        else
            rm -f "$WORK/manifest.json.sig"
            if [ "$ALLOW_UNSIGNED" != 1 ]; then
                die "manifest signature verification failed (check FARMAN_TRUSTED_KEYS or explicitly pass --allow-unsigned-candidate)"
            fi
            warn "Proceeding with unsigned/untrusted candidate due to --allow-unsigned-candidate (SHA256 verified)"
        fi
    else
        if [ "$ALLOW_UNSIGNED" != 1 ]; then
            die "Farman release at $BASE is unsigned; pass --allow-unsigned-candidate only for approved candidate testing"
        fi
        warn "Farman release at $BASE has no Ed25519 signature; continuing because --allow-unsigned-candidate was specified"
    fi

    REL_VERSION=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["server_version"])' "$COMPONENTS_FILE")
    if [ "$FORMAT" = "deb" ]; then
        PKG="rmmzit-server_${REL_VERSION}_amd64.deb"
    else
        PKG="rmmzit-server-${REL_VERSION}-1.x86_64.rpm"
    fi
    PKG_SHA=$(awk -v f="$PKG" '$2 == f || $2 == "*"f { print $1; exit }' "$WORK/SHA256SUMS")
    if [ "$SIGNED_VERIFIED" = 1 ]; then
        M_VALS=$(parse_manifest_server "$WORK/manifest.json")
        M_SHA=$(printf '%s\n' "$M_VALS" | sed -n 3p)
        [ "$M_SHA" = "$PKG_SHA" ] || die "SHA256SUMS disagrees with signed manifest for $PKG"
    fi
fi

case "$PKG" in *[!A-Za-z0-9._+-]*|"") die "the release lists a bad package name: $PKG" ;; esac
case "$PKG_SHA" in *[!0-9a-fA-F]*|"") die "the release lists a bad checksum for $PKG" ;; esac
case "$REL_VERSION" in *[!0-9.]*|"") die "the release has no valid version: $REL_VERSION" ;; esac
case "$PKG" in */*|*..*) die "unsafe package name: $PKG" ;; esac

say "Downloading $PKG ($REL_VERSION)"
curl -fsSL -o "$WORK/$PKG" "$BASE/$PKG" || die "download of $PKG failed"
echo "$PKG_SHA  $WORK/$PKG" | sha256sum -c - >/dev/null || die "the checksum of $PKG does not match release metadata"

# Note: Do NOT skip package installation when dpkg/rpm reports a modified
# binary — Farman releases ship the branded rmmzit-server inside the native
# package itself, so both upgrades and same-version --repair install cleanly.
say "Installing $MODE package $PKG ($REL_VERSION)"
chmod 644 "$WORK/$PKG"
# Keep the administrator's config aside: if a conffile prompt ever replaces
# /etc/rmmzit/server.env, restore the database URL below.
ENV_SAVE=""
if [ -f /etc/rmmzit/server.env ] && grep -q '^RMMZIT_DB=postgres://' /etc/rmmzit/server.env && ! grep -q '^RMMZIT_DB=.*CHANGE_ME' /etc/rmmzit/server.env; then
    ENV_SAVE="$WORK/server.env.before"
    cp -p /etc/rmmzit/server.env "$ENV_SAVE"
fi
export FARMAN_SKIP_GHOST_POSTINSTALL=1
export FARMAN_SKIP_MCP_POSTINSTALL=1
if [ "$PM" = apt ]; then
    if [ "$REPAIR" = 1 ]; then
        apt_get install --allow-downgrades --reinstall "$WORK/$PKG" || die "package repair failed"
    else
        apt_get install --reinstall "$WORK/$PKG" || die "package installation failed"
    fi
else
    if [ "$REPAIR" = 1 ]; then
        dnf reinstall -y -q "$WORK/$PKG" </dev/null || dnf install -y -q "$WORK/$PKG" </dev/null || die "package repair failed"
    else
        dnf install -y -q "$WORK/$PKG" </dev/null || die "package installation failed"
        INSTALLED_NOW=$(/usr/bin/rmmzit-server -version 2>/dev/null | awk '{print $NF}' || true)
        if [ "$INSTALLED_NOW" != "$REL_VERSION" ]; then
            dnf reinstall -y -q "$WORK/$PKG" </dev/null || die "package reinstall failed"
        fi
    fi
fi
unset FARMAN_SKIP_GHOST_POSTINSTALL FARMAN_SKIP_MCP_POSTINSTALL

# Guard against a conffile prompt overwriting the admin's server.env during a
# piped install: if the database URL got replaced by the template placeholder,
# put the previous RMMZIT_DB line back.
if [ -n "$ENV_SAVE" ] && grep -q '^RMMZIT_DB=.*CHANGE_ME' /etc/rmmzit/server.env 2>/dev/null; then
    _old_db=$(grep -m1 '^RMMZIT_DB=' "$ENV_SAVE")
    if [ -n "$_old_db" ]; then
        _tmp=$(mktemp)
        grep -v '^RMMZIT_DB=' /etc/rmmzit/server.env > "$_tmp" || true
        if [ -s "$_tmp" ] && [ -n "$(tail -c 1 "$_tmp")" ]; then printf '\n' >> "$_tmp"; fi
        printf '%s\n' "$_old_db" >> "$_tmp"
        install -m 0640 -o root -g rmmzit "$_tmp" /etc/rmmzit/server.env
        rm -f "$_tmp"
        warn "Restored RMMZIT_DB in /etc/rmmzit/server.env after package install"
    fi
fi

# Verify installed binary version matches requested release.
INSTALLED_VER=$(/usr/bin/rmmzit-server -version 2>/dev/null | awk '{print $NF}' || true)
[ "$INSTALLED_VER" = "$REL_VERSION" ] || die "installed binary reports version '$INSTALLED_VER', expected '$REL_VERSION'"

# Persist database setup on fresh install only.
ENV=/etc/rmmzit/server.env
if [ "$FRESH" = 1 ]; then
    if [ -z "$DB_URL" ]; then
        say "Setting up PostgreSQL"
        if [ "$PM" = dnf ] && [ ! -f /var/lib/pgsql/data/PG_VERSION ]; then
            postgresql-setup --initdb
            sed -i 's/^\(host[[:space:]].*127\.0\.0\.1\/32[[:space:]]*\)ident/\1scram-sha-256/; s/^\(host[[:space:]].*::1\/128[[:space:]]*\)ident/\1scram-sha-256/' /var/lib/pgsql/data/pg_hba.conf
        fi
        systemctl enable --now postgresql
        DB_PASS=$(head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
        su postgres -s /bin/sh -c "cd /; psql -qc \"SET password_encryption = 'scram-sha-256'; CREATE USER rmmzit PASSWORD '$DB_PASS';\"" 2>/dev/null ||
            su postgres -s /bin/sh -c "cd /; psql -qc \"SET password_encryption = 'scram-sha-256'; ALTER USER rmmzit PASSWORD '$DB_PASS';\""
        su postgres -s /bin/sh -c "cd /; createdb -O rmmzit rmmzit" 2>/dev/null || true
        DB_URL="postgres://rmmzit:$DB_PASS@127.0.0.1:5432/rmmzit?sslmode=disable"
    fi
    tmp=$(mktemp)
    grep -v '^RMMZIT_DB=' "$ENV" > "$tmp" || true
    if [ -s "$tmp" ] && [ -n "$(tail -c 1 "$tmp")" ]; then printf '\n' >> "$tmp"; fi
    printf 'RMMZIT_DB=%s\n' "$DB_URL" >> "$tmp"
    install -m 0640 -o root -g rmmzit "$tmp" "$ENV"
    rm -f "$tmp"
fi

if [ "$AUTO_UPDATES" = 1 ]; then
    if [ "$PM" = apt ]; then
        printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades
    else
        sed -i 's/^upgrade_type.*/upgrade_type = security/; s/^apply_updates.*/apply_updates = yes/' /etc/dnf/automatic.conf 2>/dev/null || true
        systemctl enable --now dnf-automatic.timer >/dev/null 2>&1 || true
    fi
fi

if command -v firewall-cmd >/dev/null 2>&1 && firewall-cmd --state >/dev/null 2>&1; then
    firewall-cmd -q --permanent --add-port=8443/tcp --add-port=8444/tcp && firewall-cmd -q --reload
elif command -v ufw >/dev/null 2>&1 && ufw status 2>/dev/null | grep -q 'Status: active'; then
    ufw allow 8443/tcp >/dev/null && ufw allow 8444/tcp >/dev/null
fi

start_errors() {
    command -v journalctl >/dev/null 2>&1 || return 0
    J=$(timeout 15 journalctl -u rmmzit-server --since "@$1" --no-pager -q -o cat -n 500 2>/dev/null) || return 0
    L=$(printf '%s\n' "$J" | grep -E '^error:|^(time=[^ ]+ )?level=ERROR( |$)' | uniq | tail -n 3) || true
    [ -n "$L" ] || L=$(printf '%s\n' "$J" | tail -n 5)
    [ -n "$L" ] || return 0
    echo "The console's last messages:" >&2
    printf '%s\n' "$L" | cut -c 1-300 | sed 's/^/    /' >&2
}

systemctl enable rmmzit-server >/dev/null 2>&1 || true
STARTED=$(date +%s)
systemctl restart rmmzit-server
SERVER_OK=0
for i in $(seq 60); do
    if curl -fsk -o /dev/null https://127.0.0.1:8443/login; then
        SERVER_OK=1
        break
    fi
    sleep 1
done
if [ "$SERVER_OK" != 1 ]; then
    start_errors "$STARTED"
    if [ -n "$PREV_BIN_BACKUP" ] && [ -f "$PREV_BIN_BACKUP" ]; then
        warn "Stopping rmmzit-server and restoring previous /usr/bin/rmmzit-server binary after failed restart"
        systemctl stop rmmzit-server || true
        install -m 0755 "$PREV_BIN_BACKUP" /usr/bin/rmmzit-server
        if [ -n "$DB_BACKUP_PATH" ] && [ -f "$DB_BACKUP_PATH" ] && command -v pg_restore >/dev/null 2>&1 && command -v python3 >/dev/null 2>&1; then
            warn "Restoring pre-upgrade PostgreSQL backup from $DB_BACKUP_PATH"
            _restore_rc=0
            python3 - "$DB_BACKUP_PATH" <<'PYEOF' || _restore_rc=$?
import os, subprocess, sys
from urllib.parse import parse_qs, unquote, urlsplit

dump_path = sys.argv[1]
db_url = ""
with open("/etc/rmmzit/server.env", "r", encoding="utf-8") as fh:
    for raw in fh:
        if raw.startswith("RMMZIT_DB="):
            db_url = raw.split("=", 1)[1].strip().strip('"').strip("'")
            break
if not db_url:
    sys.exit(2)

parts = urlsplit(db_url)
env = os.environ.copy()
if parts.hostname:
    env["PGHOST"] = parts.hostname
if parts.port:
    env["PGPORT"] = str(parts.port)
if parts.username is not None:
    env["PGUSER"] = unquote(parts.username)
if parts.password is not None:
    env["PGPASSWORD"] = unquote(parts.password)
db_name = unquote(parts.path.lstrip("/"))
if db_name:
    env["PGDATABASE"] = db_name
else:
    sys.exit(3)
qs = parse_qs(parts.query)
if "sslmode" in qs and qs["sslmode"]:
    env["PGSSLMODE"] = qs["sslmode"][0]
if "options" in qs and qs["options"]:
    env["PGOPTIONS"] = qs["options"][0]

rc = subprocess.run(
    ["pg_restore", "--clean", "--if-exists", "--no-owner", "--no-acl", "-d", db_name, dump_path],
    env=env,
    stderr=subprocess.DEVNULL,
).returncode
sys.exit(0 if rc == 0 else 1)
PYEOF
            if [ "$_restore_rc" -eq 0 ]; then
                warn "Pre-upgrade PostgreSQL backup restored; restarting rolled-back rmmzit-server"
                systemctl restart rmmzit-server || true
            else
                warn "PostgreSQL restore from $DB_BACKUP_PATH failed (exit $_restore_rc); leaving rmmzit-server stopped to avoid binary/DB schema mismatch"
                die "the console did not start and DB rollback failed; rmmzit-server was left stopped (see: journalctl -u rmmzit-server)"
            fi
        else
            warn "no verified pre-upgrade DB backup or restore tool available; leaving rmmzit-server stopped to avoid binary/DB schema mismatch"
            die "the console did not start and atomic DB rollback could not run; rmmzit-server was left stopped (see: journalctl -u rmmzit-server)"
        fi
    fi
    die "the console did not start; see: journalctl -u rmmzit-server"
fi

SERVER_STATUS="installed ($MODE $REL_VERSION, signed=$SIGNED_VERIFIED)"
MCP_STATUS="not-installed"
GHOST_STATUS="skipped"

# Optional canonical MCP installation / upgrade / repair.
if [ "$WITH_MCP" = 1 ] || { [ "$REPAIR" = 1 ] && [ -f "$FARMAN_ROOT/farman-controller.py" ]; }; then
    if [ -n "$COMPONENTS_FILE" ]; then
        MCP_ARCHIVE=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["mcp_component"]["archive"])' "$COMPONENTS_FILE")
        case "$MCP_ARCHIVE" in ''|*/*|*..*|*[!A-Za-z0-9._-]*) die "unsafe archive name: $MCP_ARCHIVE" ;; esac
        MCP_SHA=$(awk -v f="$MCP_ARCHIVE" '$2 == f || $2 == "*"f { print $1; exit }' "$WORK/SHA256SUMS")
        [ -n "$MCP_SHA" ] || die "MCP archive $MCP_ARCHIVE missing from SHA256SUMS"
        say "Downloading and installing Farman MCP component ($MCP_ARCHIVE)"
        curl -fsSL -o "$WORK/$MCP_ARCHIVE" "$BASE/$MCP_ARCHIVE" || die "download of $MCP_ARCHIVE failed"
        echo "$MCP_SHA  $WORK/$MCP_ARCHIVE" | sha256sum -c - >/dev/null || die "checksum mismatch for $MCP_ARCHIVE"
        mkdir -p "$WORK/mcp-bundle"
        tar -xzf "$WORK/$MCP_ARCHIVE" -C "$WORK/mcp-bundle" || die "failed to extract $MCP_ARCHIVE"
        set --
        [ -n "$MCP_ISSUER" ] && set -- "$@" --issuer "$MCP_ISSUER"
        [ -n "$MCP_RESOURCE" ] && set -- "$@" --resource "$MCP_RESOURCE"
        [ -n "$MCP_SCOPE" ] && set -- "$@" --scope "$MCP_SCOPE"
        [ -n "$MCP_ALLOWED_HOSTS" ] && set -- "$@" --allowed-hosts "$MCP_ALLOWED_HOSTS"
        [ -n "$MCP_ALLOWED_ORIGINS" ] && set -- "$@" --allowed-origins "$MCP_ALLOWED_ORIGINS"
        [ -n "$RMMZIT_TOKEN_FILE" ] && set -- "$@" --rmmzit-token-file "$RMMZIT_TOKEN_FILE"
        FARMAN_ROOT="$FARMAN_ROOT" bash "$WORK/mcp-bundle/install-mcp.sh" "$@" || die "Farman MCP installation failed"
        MCP_STATUS="installed ($MCP_ARCHIVE)"
    elif [ -x "$FARMAN_ROOT/install-mcp.sh" ]; then
        FARMAN_ROOT="$FARMAN_ROOT" bash "$FARMAN_ROOT/install-mcp.sh" || die "Farman MCP repair failed"
        MCP_STATUS="repaired"
    else
        die "--with-mcp requires an integrated Farman release containing COMPONENTS.json"
    fi
elif [ -f "$FARMAN_ROOT/farman-controller.py" ]; then
    MCP_STATUS="existing-preserved"
fi

# Persist central Ghost package bank URL cleanly (atomic, preserving 0640 root:rmmzit).
if [ "$SKIP_GHOST" != 1 ] && [ -f "$FARMAN_ROOT/farman-controller.py" ] && [ -f "$FARMAN_ROOT/skills/manifest.json" ]; then
    say "Applying Farman Ghost post-install patcher"
    case "$GHOST_BANK_URL" in
        https://*) ;;
        *) die "GHOST_PACKAGE_BASE_URL must be an HTTPS URL: $GHOST_BANK_URL" ;;
    esac
    tmp=$(mktemp)
    grep -v '^GHOST_PACKAGE_BASE_URL=' "$ENV" > "$tmp" || true
    if [ -s "$tmp" ] && [ -n "$(tail -c 1 "$tmp")" ]; then printf '\n' >> "$tmp"; fi
    printf 'GHOST_PACKAGE_BASE_URL=%s\n' "$GHOST_BANK_URL" >> "$tmp"
    install -m 0640 -o root -g rmmzit "$tmp" "$ENV"
    rm -f "$tmp"
    export GHOST_PACKAGE_BASE_URL="$GHOST_BANK_URL"
    export FARMAN_ROOT

    if [ -n "$COMPONENTS_FILE" ]; then
        GHOST_ARCHIVE=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["ghost_component"]["archive"])' "$COMPONENTS_FILE")
        case "$GHOST_ARCHIVE" in ''|*/*|*..*|*[!A-Za-z0-9._-]*) die "unsafe archive name: $GHOST_ARCHIVE" ;; esac
        GHOST_SHA=$(awk -v f="$GHOST_ARCHIVE" '$2 == f || $2 == "*"f { print $1; exit }' "$WORK/SHA256SUMS")
        [ -n "$GHOST_SHA" ] || die "Ghost archive $GHOST_ARCHIVE missing from SHA256SUMS"
        curl -fsSL -o "$WORK/$GHOST_ARCHIVE" "$BASE/$GHOST_ARCHIVE" || die "download of $GHOST_ARCHIVE failed"
        echo "$GHOST_SHA  $WORK/$GHOST_ARCHIVE" | sha256sum -c - >/dev/null || die "checksum mismatch for $GHOST_ARCHIVE"
        mkdir -p "$WORK/ghost-bundle"
        tar -xzf "$WORK/$GHOST_ARCHIVE" -C "$WORK/ghost-bundle" || die "extraction of $GHOST_ARCHIVE failed"
        bash "$WORK/ghost-bundle/post-install.sh" || die "Farman Ghost post-install patcher failed"
        GHOST_STATUS="installed ($GHOST_ARCHIVE)"
    elif [ -x "$FARMAN_ROOT/ghost-component/post-install.sh" ]; then
        bash "$FARMAN_ROOT/ghost-component/post-install.sh" || die "Farman Ghost post-install patcher failed"
        GHOST_STATUS="repaired (existing bundle)"
    else
        die "No Ghost component bundle available in release or at $FARMAN_ROOT/ghost-component"
    fi
elif [ "$SKIP_GHOST" = 1 ]; then
    GHOST_STATUS="skipped (--skip-ghost)"
else
    GHOST_STATUS="skipped (MCP not installed; use --with-mcp for full Farman install)"
fi

IP=$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for (i = 1; i <= NF; i++) if ($i == "src") print $(i + 1)}' || true)
echo
say "Installation summary"
echo "  Installer:    Farman installer $FARMAN_INSTALLER_VERSION"
echo "  Server:       $SERVER_STATUS"
echo "  Web console:  https://${IP:-<this server>}:8443"
echo "  MCP:          $MCP_STATUS"
echo "  Ghost:        $GHOST_STATUS"
if [ "$MCP_STATUS" = "not-installed" ] || [ "$GHOST_STATUS" = "skipped (MCP not installed; use --with-mcp for full Farman install)" ]; then
    echo "  NOTE: Base server is running, but full Farman (MCP + Ghost) is NOT yet installed."
fi
if [ -f /var/lib/rmmzit/setup-token.txt ]; then
    echo "  Setup token:  (stored in /var/lib/rmmzit/setup-token.txt; not printed)"
fi
