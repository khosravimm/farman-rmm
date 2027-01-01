# Agent distribution regression — 2026-12-30

Status: OPEN — deployment mitigation verified; product fix pending. Proposed priority: P1. Evidence: E2 (one real deployment/client).

## Incident
Farman/RMMZit 0.32.0 Linux AMD64: unauthenticated GET `/downloads/rmmzit-agent-linux-amd64` on management port 8443 returned HTTP 303 to `/login?next=...`. Following redirects saved a 2.6 KiB HTML login page instead of ELF, causing `Syntax error: newline unexpected`. The management certificate was self-issued with localhost/internal SANs, causing issuer and hostname validation failures. Agent transport port 8444 is distinct.

## Verified deployment mitigation
An exact-match Nginx HTTPS route `/agent-distribution/rmmzit-agent-linux-amd64` on port 443 serves the packaged binary from `/usr/share/rmmzit/downloads/`. Console authentication unchanged. TLS validation and SHA-256 equality verified on fresh client; ELF `install --help` succeeded. Nginx and server active. First reload test returned 404 and rolled back; retry after reload settling succeeded. Evidence: native runs 5369, 5370, 5373, 5374, 5376. Enrollment not verified. Original route and generated instructions remain unchanged. No credentials included.

## Required development changes
- Configurable canonical external artifact URL, separate from management and agent transport URLs; generated install commands must use it.
- Explicit artifact-only allowlist or scoped expiring authorization for unattended downloads across supported platforms; preserve console/API authentication and enrollment certificate pinning.
- Fail-fast downloads with TLS verification, HTTP/content validation and trusted checksum/signature verification before privileged execution; no insecure TLS flags as default.
- Package configuration in deployment automation with upgrade and rollback support; assess upstream contribution versus fork-specific changes.

## Proposed mandatory release gate
- [ ] Fresh Linux AMD64/ARM64 and Windows clients without console cookies download correct artifacts using generated instructions.
- [ ] External TLS chain and SAN valid; negative certificate tests fail closed.
- [ ] Login redirects, HTML with HTTP 200, truncated or modified artifacts rejected before execution.
- [ ] Unauthorized console/API access remains denied; arbitrary files and traversal rejected.
- [ ] Valid enrollment succeeds and device appears online; invalid/revoked enrollment rejected; certificate pinning preserved.
- [ ] Upgrade from affected version preserves existing agent connections and canonical URL; rollback tested.
- [ ] Automated integration tests and release checklist enforce above; installation documentation and changelog updated before closure.

This record is not evidence of a source-code fix or implemented CI gate.

## 2027-01-01 Linux deployment update
Farman overlay in tools/agent-distribution. Runs 8006, 8008, 8009, 8010 verified HTTPS, ARM64 byte equality, AMD64 verification from a second host, simulated failure rejection and checksum service. Native 8443 remains authenticated. Pending authenticated UI, enrollment, ARM execution and upgrade testing.
