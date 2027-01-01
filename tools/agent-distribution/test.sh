#!/bin/bash
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat >"$tmp/curl" <<'FAKE'
#!/bin/bash
while [[ $1 != -o ]]; do shift; done
printf '%s' "$BODY" >"$2"
printf '%s' "$HTTP"
exit "$RC"
FAKE
chmod +x "$tmp/curl"
for test in redirect html truncated modified tls; do
 export HTTP=200 BODY='<!doctype html>' RC=0
 case "$test" in
 redirect) HTTP=303 ;;
 truncated) BODY=ELF ;;
 modified) BODY=modified ;;
 tls) RC=60 ;;
 esac
 if PATH="$tmp:$PATH" bash "$1" --verify-only; then exit 1; fi
 echo "$test rejected"
done
