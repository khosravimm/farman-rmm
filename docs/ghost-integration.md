# Ghost integration — operational baseline

Status: P01 baseline documented; release acceptance remains open. 2026-12-23.

## Scope
Ghost and Farman remain independent complementary products. Expose both through the existing Farman MCP/OAuth connection. Retain native RMMZit engine, agent and Script mechanism. No new controller, database, queue, public listener or Ghost fork.

## Verified operational evidence
- Farman MCP lists and loads `ghost-native` skill 1.0.3 (SHA256 bdf29188e2ea1745d683b98fbadded568609cd05a474612323a894838cc72d1e).
- Client tool discovery exposes 54 Windows Ghost tools and 39 Linux tools. Skill records Ghost 0.24.8, Windows Test Host Windows test device and build-host device. Linux graphical session and persistent cross-call state are not validated.
- Direct `lab_gitlab_ghost_shell` call returned hostname `build-host`, OS `Linux`, exit 0, duration 914 ms. Installed binaries observed at `/opt/farman/ghost/0.24.8/{ghost,ghost-mcp,ghost-http}`.
- Canonical source baseline: `8d53466407ed1980dca88670174dc40192258ebc` in this repository. No Ghost-named tracked files were found in that baseline. Previous legacy release is not accepted as a release of this repository.

## Remaining work
P02: preserve native tool schemas and skill; recover reviewed existing integration source. P03: package native Script installation/update assets for Windows and Linux with verified upstream provenance. P04: version and publish integration through approved GitLab release engineering and this canonical repository; review redistribution rights. P05: final install, upgrade, single-connection access and rollback acceptance. Do not mark deployment or publication complete until evidence exists.

This document records observed behavior, not a new architecture or a release. See FARMAN.md for owner repository correction.

## Implementation update — 2026-12-23
P02 complete: existing provider, route, Windows transport, native schemas and build/install scripts merged in c5508de. No RMMZit engine or agent changes. P03 endpoint provisioning and upgrade acceptance remain open. P04 publishes the independent Ghost component with SHA256; no agent re-signing or new signing infrastructure is required. Existing upstream signing identity is unchanged. P05 remains the final operational acceptance gate.

## Current execution plan
See [FRM-GHOST-AUTO-001](FRM-GHOST-AUTO-001.md). Owner prohibits changes to original Farman and Ghost code and excludes access management. Installation evidence and remaining work are recorded in that plan.


## Operational update — 2026-12-23
Candidate [1.1.0-candidate.3](https://github.com/khosravimm/farman-rmm/releases/tag/ghost-v1.1.0-candidate.3) published and installed on registered server device, run 509 exit 0. Ghost 0.24.8; Windows 54 and Linux 39 tool definitions; OS tags 10 Linux and 2 Windows. Native scripts and schedules registered; MCP service active in run 510. Package bank: [ghost-package-bank](https://github.com/khosravimm/farman-rmm/tree/ghost-package-bank), commit ef6aabb680ac8dda41fc34845b608ffaa8bef9fb. Existing Patcher invoked explicitly, not automatically by main installer. Automatic install/upgrade hook, future bank synchronization, actual per-OS upgrade and final acceptance remain open. See [execution status revision 1.1.2](FRM-GHOST-AUTO-001.md). No core changes or new infrastructure in this documentation update.

## T11 hook update — 2026-12-23
`packaging/install.sh` now invokes the existing Post-install Patcher automatically after install/upgrade on systems with Farman MCP, with pinned verified candidate bundle and persisted central package bank URL; no Ghost scripts or product cores changed. Operational T13 deployment and T14 acceptance remain open. See [T11 implementation](FRM-GHOST-AUTO-001.md#t11-implementation--post-install-hook-in-existing-installer-2026-12-23).

## NC-01/02/03 update — 2026-12-24
- NC-01 (network): OPNsense host-specific TCP/443 egress rules added for Linux Test Host C/Linux Test Host B/Linux Test Host A (backup + pfctl reload evidence). Post-fix runs 666-668 returned HTTP/2 200 for central bank manifest. Ghost Manager ensure flow (SHA256-verified) succeeded on three Linux test devices (runs 672-674, exit 0, schema 39 tools).
- T13: re-verified only (no rerun). Runs 550/551 confirm branded SHA256 `d92a6dd1...` unchanged, services/MCP active, `GHOST_PACKAGE_BASE_URL` persisted, 4 scripts/76 schedules present.
- NC-02: `discover-release.py` now publishes verified local bank to `ghost-package-bank` when `GHOST_PACKAGE_BANK_GIT_DIR` is configured (existing git checkout/auth). Operational auto-push not activated on Farman Server (no git auth/checkout/env configured) — requires owner-provided existing auth.
- NC-03: `post-install.sh` now installs standard systemd drop-in `rmmzit-server.service.d/farman-ghost-postinstall.conf` (ExecStartPost best-effort) so Patcher runs after RMMZit service restarts/upgrades; takes effect after deploying updated patcher once. Real UI-upgrade verification still pending. No core/DB/architecture change.

## v1.2.0 completion update — 2026-12-24
- Component version bumped to `1.2.0` (`providers/ghost/VERSION`).
- Privileged `ExecStartPost` drop-in on the sandboxed `rmmzit-server.service` was removed and replaced by a root-level, `flock`-guarded hook in `packaging/linux/server-postinstall.sh` (covers both `packaging/install.sh` and native DEB/RPM root-helper upgrades).
- Added `.github/workflows/ghost-package-bank.yml` to discover, double-verify (GitHub API digest + upstream `SHA256SUMS` when present), and auto-publish verified Ghost archives to `ghost-package-bank` without storing Git credentials on operational servers.
- `ensure-linux.sh` and `ensure-windows.ps1` now verify installed binaries/hashes before downloading (eliminating hourly re-downloads) and support automatic repair.
- Windows transport (`ensure-windows.ps1`, `register-transport.ps1`, `invoke.ps1`) defaults to `C:\ProgramData\Farman\Ghost` (no `INTERNAL_LAB_ARCHIVE`), hardens ACLs with `icacls` (`SYSTEM`/`Administrators` only for binaries and scripts), and uses per-request correlation IDs (`request-<id>.json` → `call-<id>.json`).
- `discover-release.py`, `sync-os-tags.py`, and `register-native.py` pass PostgreSQL credentials through `libpq` environment variables instead of argv.
- Operational T14 acceptance remains pending.
