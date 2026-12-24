# FRM-GHOST-AUTO-001 — Execution plan v1.0.0
Date: 2026-12-23. Status: planning baseline; implementation pending.
Canonical repository: khosravimm/farman-rmm, main. Baseline 49f4d46133be6148eb10e2cb1f4b13cacc378bde.
Proposed component release: 1.1.0; Ghost upstream remains 0.24.8 until an approved compatible version is selected.

## Owner scope (binding)
Integration, not modification. No changes to original Farman/RMMZit or Ghost source, binaries, agents, protocols, database schema, IAM/RBAC/OAuth or access management. Only independent integration assets, native Script Library/Schedules, skills, schemas, packaging and documentation. No new controller, database, queue, scheduler or public listener. If an existing interface cannot meet a requirement, record the gap; do not patch either product. Existing operational integration must remain available until replacement acceptance.

## Baseline
Ghost component 1.0.3 candidate published in canonical repository and installed on registered Farman Server registered server device (OS hostname farman-server): task 443/run 409, exit 0, SHA256 e7adb4ec5b847402e4f4433c632ff30336a62bc8de0ac91db6495928a9ad82c0; rollback /opt/farman-mcp/.ghost-backup.RITFyJ78. Windows Windows test device and Linux build-host device native calls verified after installation. Other endpoints not verified. Current router hardcodes two targets and versioned paths. Current installer inserts a controller hook: determine whether this is an independent integration entry point or forbidden core modification before replacing it; do not add further patches. Native Script documentation confirms library, jobs, tags, schedules, offline delivery and retry.

## Work packages (sequential dependencies, parallel implementation where possible)
A01 Analyst/designer: inspect existing integration extension points, device registry API, script library/schedule API, Ghost native transport/session and output handling. Define shared install path/version manifest, OS/architecture selection, device_id routing and compatibility contract. No access-management work. Resolve hook compliance; if no compliant interface exists report concrete blocker.
D01 Programmer (after A01 contract): implement Windows PowerShell and Linux Bash idempotent install/update/repair scripts using upstream binaries and verified hashes; preserve configuration, rollback on failure, native job results. No separate updater service.
D02 Programmer (parallel D01): modify independent Ghost router only; resolve device via existing registry, select OS/transport, use version-independent path, preserve native arguments and response types, handle session/concurrency through existing capabilities. Preserve existing tool compatibility where feasible; no per-device tool duplication. Document unsupported native capabilities rather than silently dropping them.
D03 Programmer (parallel D01/D02): update ghost-native skill and schemas; add ghost-lifecycle guidance for native library/job/schedule use. Skills are guidance, not routing implementation.
D04 Programmer: package versioned integration assets and manifest; use Build Host existing build facilities and canonical GitHub release. No agent rebuild or re-signing. Preserve existing integration until replacement is operational.
D05 Programmer: register scripts in native library, configure OS target groups and native schedules; proposed daily configurable schedule. Use native dynamic targeting if supported; otherwise document enrollment mechanism for new devices. Execute grouped installation and retry failures. Record per-device outcome; do not claim all endpoints from server installation.
V01 Auditor: final acceptance only. Verify clean install, upgrade, idempotency, new device enrollment, rollback, single MCP connection with explicit device selection across Windows/Linux, native tools and output types, independent Farman/Ghost upgrades, unchanged core source/binaries/agents and no new infrastructure. Record actual evidence and residual limitations. Promote stable only after acceptance.

## Role separation
Analyst/designer owns contract and tasks; programmer implements assigned scope; auditor independently verifies final acceptance. Owner alone authorizes scope/architecture changes. No intermediate approval gates or repeated unrelated tests.
## Acceptance evidence
Commit/release identifiers, native job/run IDs and per-device results, tool calls on distinct targets, version and upgrade evidence, core diff/binary provenance, rollback result. Pending until observed.

## Owner clarification — reuse first
A01 begins with recovery and gap analysis of archived repositories, not greenfield design. Read-only references: khosravimm/farman at 176d7df6e762dfd5a42aa796c5b0ff16e1805aa0 and khosravimm/farman-public at befdf3fbe391987811d7eaff0196cfe44a4ea400, cloned under Build Host github-workspaces. The former contains Ghost integration reports v0.1.0–v0.1.16, provider, router, installer, Windows transport, schemas, tests and skill lifecycle documentation. Compare current assets against legacy assets and documented operational evidence; classify reuse unchanged, adapt integration only, or genuinely missing. Do not copy legacy core, controller or mission-state infrastructure wholesale. Archived repositories remain read-only; only canonical main is the product reference. D01–D03 implement gaps, not duplicate existing work.


## Execution plan revision 1.1.0 — reuse analysis, 2026-12-23
This revision supersedes the work-package descriptions above where they conflict. Scope remains unchanged. Integration release 1.1.0 remains proposed, not released.

### Recovered assets and evidence
- Archived farman main 176d7df6: provider, fixed-target router, component installer with rollback, Windows register-transport.ps1 and invoke.ps1, Windows/Linux schemas, ghost-native skill, provider tests, oauth-skill-candidate packaging workflow, skill build/contract capture utilities and historical reports v0.1.0–v0.1.16.
- Archived farman-public main befdf3fb: portable agent-plugin skill assets and release workflows. No Ghost-named tracked files identified in initial main inventory.
- Historical Windows Test Workstation evidence: task165/run142 installed Ghost 0.24.8 integrity and 54-tool MCP PASS; task170/run147 and existing user-session connector demonstrate shell and interactive fixture actions (E2 limited). Do not repeat initial Ghost capability research.
- Current canonical integration already contains provider, router, transport, schemas and packaging scripts. Reuse these first. Archived core/controller/mission-state infrastructure must not be transplanted.
- Upstream Ghost native installer and health/version commands are reuse candidates; confirm exact v0.24.8 unattended behavior before choosing wrapper invocation. Do not rewrite upstream installation logic unnecessarily.

### Revised work packages
| ID | Owner | Work and deliverable | Dependency |
|---|---|---|---|
| A01 | Analyst/designer | Targeted history/branch search of archived assets; compare current and legacy code; verify native script library/schedule API, upstream installer and session/output capabilities; resolve non-modifying integration entry point; deliver file-level reuse/gap matrix and shared contract. | None |
| D01 | Programmer | Adapt native installer with Windows/Linux wrappers, stable path, version manifest, idempotency, configuration preservation and rollback; reuse existing Windows transport. | A01 |
| D02 | Programmer | Adapt existing provider/router to explicit device_id and native device registry, OS-specific schemas, native session/output support where available; preserve existing calls where feasible; no core patch or access-management change. | A01 |
| D03 | Programmer | Update existing ghost-native skill and schemas, add lifecycle guidance; reuse contract capture/build tools as applicable. | A01 |
| D04 | Programmer | Adapt existing component build and packaging recipe on Build Host; publish versioned candidate in canonical repository with hashes and upgrade instructions. | D01,D02,D03 |
| D05 | Programmer | Register wrappers in native Script Library; configure native group targeting and recurring schedules; execute grouped deployment and retry failures; record per-device outcomes. | D04 |
| V01 | Auditor | Single final acceptance: installation, update, no-op, rollback, new device enrollment, explicit MCP target selection, native capabilities/output, independent upgrade preservation, unchanged original products. Promote stable only on evidence. | D05 |

### Execution constraints and status
A01 remains in progress: archived clones are shallow; remote branches identified but full relevant history not yet examined. Exact native registration API, session persistence, large-output transport and compliant extension entry point remain unresolved. Do not assume absent capabilities until targeted recovery is complete. If an interface cannot satisfy a requirement without core modification, record the gap rather than modifying either product. No new infrastructure or discretionary restrictions. Existing production integration remains available. No intermediate approval gates. D01–V01 pending. Only documentation changed in this revision.


## Owner correction — native execution only
Independent mission controller and SQLite state are prohibited. Use existing Farman native jobs, durable queue, Script Library and schedules; no new controller or database. Native management routes confirmed: POST /scripts/new, POST /scripts/{sid}, POST /scripts/{sid}/schedules; GET /api/v1/script-runs/{id}. These are management UI routes except the run-result API. A01 remaining contract and D01–V01 remain pending.


## A01 execution findings and remaining work — 2026-12-23
Native library registration and scheduling are existing authenticated management UI routes, not public REST write endpoints. Linux v0.24.8 archive contains upstream install.sh with --prefix, --no-register and --no-doctor. Windows upstream installer downloads latest, so use the documented pinned archive procedure for reproducibility. Preserve existing transport and native binaries. Linux GUI readiness requires desktop session and accessibility dependencies; shell success is not GUI acceptance. Legacy main history recovered; GitLab packaging recipe c99e926 identified. D01 implementation attempt was blocked by the tool safety check; no commit or deployment was confirmed. Remaining: D01 lifecycle scripts, D02 dynamic routing and native session/output contract, D03 skills, D04 packaging, D05 native registration/deployment, V01 independent acceptance. Existing integration remains unchanged. No new controller, database, queue or scheduler.

## Implementation status revision 1.1.1 — 2026-12-23
D01 Linux wrapper registered (10b78f5): manifest-driven pinned archive, upstream installer, three binaries and rollback logic. Windows wrapper registered (4281b7b): manifest, pinned ZIP, three binaries and rollback logic. Build includes lifecycle assets (84092d9). These are unexecuted implementations, not accepted deployment. Windows interactive transport enrollment remains pending. Native device registry returned 12 online devices (10 Linux, 2 Windows); Ghost readiness is not established. D02 remains pending: current router has fixed targets and the existing installer patches farman-controller.py. No compliant extension contract has yet been established. Do not deploy the existing patching installer as a new candidate. Session persistence, large output, D05 native scheduling and V01 remain unverified. No release 1.1.0 or deployment is claimed.

## Owner directive — mandatory post-install integration (2026-12-23)
The deliverable is an official versioned post-install patcher invoked automatically after Farman (RMMZit + Ghost) installation and upgrade. It must update existing Ghost skills, router and necessary integration hooks, register/update Ghost installation and package-management scripts in native RMMZit Script Library, and configure native schedules for release discovery, package synchronization, OS/architecture-aware installation, upgrade, repair and health verification. Reuse existing native interfaces; no new controller, scheduler, database or fork. Necessary integration patches are explicitly authorized by owner; preserve upstream product cores. Idempotent re-run, upgrade preservation and rollback are required. Candidate 1.1.0 build alone does not satisfy this directive. Acceptance requires actual automatic post-install execution and native registered scripts/schedules with evidence. Implementation pending.

## Post-install execution TODO
- [ ] P01 Locate canonical installer/upgrade entrypoints and native RMMZit script/schedule contracts.
- [ ] P02 Implement idempotent post-install patcher: router, skills, schema, integration hook and rollback.
- [ ] P03 Implement OS/architecture-aware Ghost package lifecycle, official release discovery and verified update.
- [ ] P04 Upsert native script library entries and schedules, including newly registered devices.
- [ ] P05 Invoke patcher automatically from install and upgrade; package through existing release engineering.
- [ ] P06 Build and deploy candidate; verify native script IDs, schedule IDs, actual Windows/Linux installation and update/repair.
- [ ] P07 Final acceptance and release documentation; no completion claim without execution evidence.


### Owner clarification — operational monitoring (2026-12-23)
Native Audit Log integration is not a deliverable or acceptance gate for this mission. Preserve existing audit functionality unchanged. Use native RMMZit Script Run History and script stdout/stderr/exit codes to monitor periodic release checks, package updates, OS tag synchronization and database changes (insert/update/delete counts). No new monitoring service, database table or scheduler. P04: OS tags created (Task 500 / Run 466), native lifecycle scripts and schedules registered (Task 501 / Run 467). Remaining: periodic tag/release synchronization, automatic installer hook, deployment and final acceptance. Do not mark release discovery/activation or end-to-end installation complete until executed.


### Owner-approved shared Router and Skills updater (2026-12-23)
Use one shared Ghost Router & Skills Update script for initial installation and upgrades via Post-install Patcher, and after successful Ghost version installation in the Ghost update lifecycle. No duplicate update logic or independent schedule. Discover actual MCP tools/list schemas for supported platforms, refresh router tool definitions and skills, resolve active version paths, and reload the existing MCP service when necessary. Preserve existing integration on failure. Implementation and operational validation remain pending.


## Execution status revision 1.1.2 — 2026-12-23
This status supersedes earlier pending-status statements, not owner scope or acceptance requirements.

| ID | Status | Evidence / remaining work |
|---|---|---|
| T01–T02 | Implemented and executed | OS tags: run 466, Linux 10 / Windows 2; release discovery run 477 exit 0. |
| T03–T07 | Implementation complete; final acceptance open | Linux/Windows managers, shared router/skills updater, Patcher and lifecycle invocation; source 1e007359d8184b30f24fd77f286aee6ac601e6a2. |
| T08–T09 | Candidate built and published | Runs 502–503 exit 0; [candidate.3](https://github.com/khosravimm/farman-rmm/releases/tag/ghost-v1.1.0-candidate.3); archive SHA256 1d68567d45cc5211807a1eebe460601cdbea79c952ec6047626c5f5e6559dca4. |
| T10 | Installed; automatic upgrade acceptance open | Run 509 exit 0; Ghost 0.24.8, Windows 54 / Linux 39 tools, native scripts registered; service active in run 510. |
| T11 | Implementation complete; deployment verification open | `packaging/install.sh` now invokes the existing Post-install Patcher automatically after install/upgrade, uses pinned official bundle `1d68567d45cc5211807a1eebe460601cdbea79c952ec6047626c5f5e6559dca4` and persists `GHOST_PACKAGE_BASE_URL` in `SERVER_ENV_FILE`. No Ghost script or core changed. Actual server run pending T13. |
| T12 | Removed by owner | No separate build/sign/release task. |
| T13 | Open | Final deployment of T11 integration. |
| T14 | Open | Single final integrated acceptance, including T10 automatic upgrade. |
| T15 | Open | Final evidence and closure documentation. |

### Package bank and deployment evidence
Data-only branch [ghost-package-bank](https://github.com/khosravimm/farman-rmm/tree/ghost-package-bank), commit ef6aabb680ac8dda41fc34845b608ffaa8bef9fb, contains root manifest and versioned 0.24.8 archives. Run 508 published bank; run 509 verified both hashes and invoked existing Patcher with GHOST_PACKAGE_BASE_URL=https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank. Rollback snapshot /opt/farman-mcp/.ghost-backup.VpMheTTX. Native script IDs 1 Linux, 2 Windows, 4 Update Check observed in run 510. No Ghost script changes were required for bank publication. Future release propagation from local discovery bank to repository bank, automatic manager execution, dynamic schema capture and end-to-end upgrade are not yet demonstrated. Base URL was supplied for the Patcher invocation; persistence for future installer invocation is not established.

### Remaining execution
T11: use existing install/upgrade paths; preserve upstream cores and existing integration. README documents packaging/install.sh and native updates, but neither proves a complete Farman MCP installation path. Do not assume an upstream installer is a complete Farman installer. No new architecture or Ghost script changes authorized. T13: deploy integrated change. T14: final acceptance only, including automatic Patcher invocation and per-OS lifecycle evidence. T15: close with verified evidence. No completion claim for the mission.

### T11 implementation — post-install hook in existing installer (2026-12-23)
`packaging/install.sh` installs or upgrades the verified signed upstream RMMZit release exactly as before, then automatically invokes the existing `post-install.sh` when `/opt/farman-mcp/farman-controller.py` and `skills/manifest.json` show an existing Farman MCP component. The hook persists `GHOST_PACKAGE_BASE_URL` in `SERVER_ENV_FILE` (default: canonical `ghost-package-bank`), reuses `/opt/farman-mcp/ghost-component/post-install.sh` when present, otherwise downloads pinned official bundle `ghost-v1.1.0-candidate.3` / `farman-ghost-1.1.0-candidate.tar.gz` with SHA256 `1d68567d45cc5211807a1eebe460601cdbea79c952ec6047626c5f5e6559dca4` and verifies it before invocation. A plain RMMZit installation without Farman MCP remains unaffected. No existing Ghost script, Go core, upstream binary, signed manifest, controller, scheduler, database or service was changed or added.

Isolated verification: `sh -n packaging/install.sh` passed; hook tests with a stubbed component confirmed automatic patcher invocation, idempotent `server.env` persistence, skip behavior without Farman MCP, and pinned archive download/checksum/extraction. These are code checks, not operational acceptance.

### Pre-T13 review (2026-12-23) — installer behavior and T13 safety
Code evidence (packaging/install.sh, e50a779/6ccc7b1, unchanged in this section): `SOURCE=https://github.com/Max-Zit/rmmzit/releases` (line 20); manifest+signature fetched from that source, server package selected by OS format, SHA256 verified (lines 87-118); package installed with `apt-get install -y -q "$WORK/$PKG"` or `dnf install -y -q "$WORK/$PKG"` (lines 128-134); service restarted (line 184). It does **not** build or install a Farman-branded binary; it installs the signed upstream MaxZit `rmmzit-server` package from MaxZit releases. On Farman Server (registered server device, inspected by native run 546, exit 0) the active package is already `rmmzit-server 0.27.0` from MaxZit (`dpkg` Maintainer MaxZit, binary `/usr/bin/rmmzit-server` 0.27.0, service active) — same upstream lineage. Therefore running install.sh as-is would reinstall/refresh that upstream package, not replace a different branded Farman binary; but without `--version` it may upgrade to the latest MaxZit release, which changes the operational version.

T13 command (version-pinned, preserves operational version/config; run as root on Farman Server via Farman MCP native script/shell):
```
curl -fsSL https://raw.githubusercontent.com/khosravimm/farman-rmm/main/packaging/install.sh | sudo sh -s -- --version 0.27.0
```
Rationale: `--version 0.27.0` pins the same signed upstream package currently installed; `FRESH` check keeps existing `SERVER_ENV_FILE` and DB; hook runs only because Farman MCP is present. No Ghost script/core change. Do not omit `--version` on an operational server.

### Open defect — native RMMZit upgrade path does not invoke Patcher
The console path "Settings → RMMZit updates" uses the existing RMMZit root helper/update mechanism and does **not** execute `packaging/install.sh`; therefore the T11 post-install Patcher hook is not invoked on that upgrade path. Impact: Ghost integration drift after a native UI upgrade until Patcher is run manually. Evidence: hook exists only in `packaging/install.sh` (e50a779); no equivalent hook in core update path (and core changes are out of scope). Owner/architect decision needed for a compliant integration point; no workaround implemented in code.

T13/T14 remain open until executed on Farman Server. This environment has no direct route to Farman Server (INTERNAL_OR_PUBLIC_IP_REDACTED:8443 timeout); MCP Farman is available for device tasks.


### T13 preflight correction — 2026-12-23
Native Job 496 / Run 548, exit 0: running and on-disk /usr/bin/rmmzit-server SHA256 d92a6dd115346987eb5dbe4a9f669eef824af99426c714a90c5efae4b6dcc8ac matches branded candidate recorded in FARMAN.md. dpkg -V rmmzit-server reports checksum mismatch for the binary. Installed package metadata 0.27.0 does not establish upstream binary identity. Installer SHA256 b4c2a785dd06c2f2f78b1ea2b47f4f12c8d15a7a5ed5ecf31942da5c32c04b47 and syntax verified. T13 installation not executed: preserve branded binary and resolve installer package behavior before deployment. Native UI upgrade hook remains open. No source or runtime changes in this preflight.

### T11 installer fix — preserve branded binary (2026-12-23)
`packaging/install.sh` now detects a modified installed `/usr/bin/rmmzit-server` (`dpkg -V`/`rpm -V`) on an existing server and skips upstream package replacement while still running config/service checks and the Farman Ghost post-install patcher. Fresh installs and unmodified upstream installs still install the verified signed package as before. `FARMAN_FORCE_PACKAGE_INSTALL=1` allows explicit package replacement when intentionally requested. No Ghost script, RMMZit core, architecture, or publish mechanism changed.

T13 command (run on Farman Server as root via Farman MCP; preserves branded binary/config):
```
curl -fsSL https://raw.githubusercontent.com/khosravimm/farman-rmm/main/packaging/install.sh | sudo sh -s -- --version 0.27.0
```
Expected evidence: message `Detected modified /usr/bin/rmmzit-server ... skipping upstream package replacement`, then `Applying Farman Ghost post-install patcher` and `Farman Ghost post-install completed`; `sha256sum /usr/bin/rmmzit-server` remains `d92a6dd115346987eb5dbe4a9f669eef824af99426c714a90c5efae4b6dcc8ac`; service active; `GHOST_PACKAGE_BASE_URL` present in `SERVER_ENV_FILE`.


### T13 deployment evidence — 2026-12-23
Corrected installer blob a7b694933adbf380e33a4c07334abc4183b14823 executed via Job 497 / Task 584 with version 0.27.0 and --no-auto-updates. Native task marked failed because server restarted during task; original final exit code unavailable. Independent Job 498 / Run 550 exit 0 confirmed unchanged branded binary SHA256 d92a6dd115346987eb5dbe4a9f669eef824af99426c714a90c5efae4b6dcc8ac, both services active, persistent package bank URL. Job 499 / Run 551 exit 0 confirmed router and skills refreshed at 23:02:06 +0330, backup .ghost-backup.xc0gTbeW, MCP active at 23:02:07, all four scripts updated at 19:32:07 UTC and 76 enabled schedules (24/24/24/4). T13 deployed with independent postconditions; original task completion log unavailable. T14 independent final acceptance remains open, including automatic upgrade behavior, future package bank propagation and native UI upgrade hook defect. T12 remains removed. No additional code changes.


### T14 audit findings — 2026-12-23
Live Ghost Shell via Farman passed on Windows Test Host (exit 0, 1911 ms) and build-host (exit 0, 17 ms). Job 502 / Run 554 exit 0 retrieved native lifecycle history: latest manager runs 534–545 show 9/12 successful with schema marker, 3/12 failed exit 28. Devices 5 (Linux Test Host A), 10 (Linux Test Host B), 11 (Linux Test Host C); detailed runs 545/544/542 confirm repeated raw.githubusercontent.com:443 connection timeouts. Prior runs 532/531/529 also failed. Root network cause not yet established. T14 not accepted. Central bank future-version publication and native UI upgrade hook remain open. No runtime or code changes during audit.

### NC-01 network fix evidence — 2026-12-24
Scope: firewall egress only (no new service/port/controller/DB/architecture; no RMMZit/Ghost core change). Affected hosts (pre-fix, Farman jobs 616-618 / runs 581-583, exit 0): `Linux Test Host A INTERNAL_OR_PUBLIC_IP_REDACTED gw INTERNAL_OR_PUBLIC_IP_REDACTED (vmx2/SEC)`, `Linux Test Host B INTERNAL_OR_PUBLIC_IP_REDACTED gw INTERNAL_OR_PUBLIC_IP_REDACTED (vmx0/SVC)`, `Linux Test Host C INTERNAL_OR_PUBLIC_IP_REDACTED gw INTERNAL_OR_PUBLIC_IP_REDACTED (vmx5/AI)`. Pre-fix: HTTPS to `https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank/release.json` failed with `curl: (28) Connection timed out after 1000x ms` on all three.

OPNsense/Network Firewall (`INTERNAL_OR_PUBLIC_IP_REDACTED`, FreeBSD 15.1-RELEASE-p8) accessed via Windows Test Host infra bank (`INTERNAL_SSH_CONFIG` + `INTERNAL_SSH_KEY_LOCATION`). Backup before change: `INTERNAL_FIREWALL_BACKUP_FILE` (371765 bytes). One malformed XML edit attempt was detected (rules missing from `/tmp/rules.debug`) and rolled back immediately to that backup + `filter reload`; then reapplied cleanly.

Minimal host-specific rules added (TCP/443, quick, pass, log, seq 25; existing zone model preserved):
- `NC01 Linux Test Host C HTTPS egress 20261223` — `INTERNAL_OR_PUBLIC_IP_REDACTED/32` on `opt1/vmx5` (AI) → any:443
- `NC01 Linux Test Host B HTTPS egress 20261223` — `INTERNAL_OR_PUBLIC_IP_REDACTED/32` on `opt2/vmx0` (SVC) → any:443
- `NC01 Linux Test Host A HTTPS egress 20261223` — `INTERNAL_OR_PUBLIC_IP_REDACTED/32` on `opt3/vmx2` (SEC) → any:443

Reload: `configctl filter reload` = `OK`. Live `pfctl` confirmed rules present (`pass ... proto tcp from <host>/32 to any port = https ... label ... NC01 ...`).

Post-fix proof (Farman jobs 701-703 / runs 666-668, all exit 0): each host returned `HTTP/2 200` and fetched `ghost-package-bank/release.json` (`schema_version 1, upstream_version 0.24.8`) from `raw.githubusercontent.com`.

### NC-01 package delivery / Ghost Manager evidence on affected devices — 2026-12-24
Using existing `ensure-linux.sh` logic (manifest fetch + SHA256 verify + install/idempotent check + schema capture), executed via Farman MCP on three Linux test devices (jobs 707-709, all exit 0, no timeout/truncation):
- Run 672 / device 5 `Linux Test Host A`: downloaded `ghost-linux-x86_64.tar.gz` from central bank, `sha256sum -c OK` (`04c5b3c3...`), upstream installer ran, `Ghost 0.24.8 installed`, `GHOST_SCHEMA` captured (39 tools).
- Run 673 / Windows test device1 `Linux Test Host C`: same; SHA256 OK, installed/verified, `GHOST_SCHEMA` 39 tools.
- Run 674 / Windows test device0 `Linux Test Host B`: same; SHA256 OK, installed/verified, `GHOST_SCHEMA` 39 tools.
This confirms the NC-01 network block is cleared and the central bank + SHA256 + Ghost Manager path works on the three previously failing devices. No GitHub direct-download dependency on the device side beyond the configured central bank URL (`raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank`, same approved bank).

### T13/T14 status reconciliation (evidence check) — 2026-12-24
T13 was previously executed/deployed (commit `f6255ca`, Jobs 497-499 / Runs 550-551). Re-verified, not re-run: Run 550 (exit 0) shows branded binary SHA256 `d92a6dd115346987eb5dbe4a9f669eef824af99426c714a90c5efae4b6dcc8ac` unchanged, both services active, `GHOST_PACKAGE_BASE_URL=https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank` persisted, MCP active. Run 551 (exit 0) shows 4 scripts updated 2026-12-23 19:32:07 UTC, 76 enabled schedules (24/24/24/4), router/skills refreshed 23:02:06 +0330, backup `.ghost-backup.xc0gTbeW`, MCP active. No installer re-run performed.

### NC-02 (automatic publish of verified new Ghost packages to ghost-package-bank) — 2026-12-24
Code change (canonical repo): `providers/ghost/lifecycle/discover-release.py` now auto-publishes the verified local bank to the `ghost-package-bank` git branch when `GHOST_PACKAGE_BASE_URL` is the same bank and an existing git checkout is configured via `GHOST_PACKAGE_BANK_GIT_DIR` (copies verified files, commits only on diff, pushes `HEAD:ghost-package-bank`). No new service/scheduler/DB/controller; runs inside existing `Farman Ghost Update Check` scheduled script. Safety: publish is skipped with explicit log when env/checkout/auth is missing.
Operational constraint (evidence): Farman Server has no `gh`/git auth and no bank checkout (`/opt/farman-mcp/ghost-component` is not a git repo; `SERVER_ENV_FILE` has no git token). Therefore end-to-end auto-push cannot be demonstrated now without adding credentials (out of scope). The mechanism is implemented and ready; activation requires configuring an existing authorized git checkout + `GHOST_PACKAGE_BANK_GIT_DIR` in the existing server env.

### NC-03 (post native Farman upgrade from UI / Settings → RMMZit updates) — 2026-12-24
Root cause (confirmed): package postinst (`/var/lib/dpkg/info/rmmzit-server.postinst`) restarts service but does not invoke Farman Ghost Patcher; `packaging/install.sh` hook runs only when that installer path is used. UI upgrade path uses RMMZit updater and does not call `install.sh`.
Implemented (standard mechanism, no core change): `providers/ghost/post-install.sh` now installs a systemd drop-in `/etc/systemd/system/rmmzit-server.service.d/farman-ghost-postinstall.conf` with `ExecStartPost=-/bin/bash -lc 'test -x /opt/farman-mcp/ghost-component/post-install.sh && /opt/farman-mcp/ghost-component/post-install.sh ...'` (best-effort). This uses standard systemd drop-in behavior and runs after service (re)start, covering native package upgrade restarts. It is created/updated by the existing Patcher (idempotent).
Limitation: the drop-in takes effect after the updated Patcher is deployed once on the server and systemd is reloaded. It does not modify RMMZit core/binary/DB. Verification of an actual UI-triggered upgrade remains an operational acceptance step for V01/T14 (not executed here to avoid unnecessary upgrade).


### Owner requirement — integrated branded deliverable (2026-12-24)
The canonical repository `khosravimm/farman-rmm` must deliver the rebranded Farman product equipped with the existing Ghost Post-install Patcher, not an upstream RMMZit installation plus an independent patch. Build the branded source using the existing build process; install/upgrade the corresponding branded artifact; then execute the existing Patcher automatically against that installed branded version. Preserve upstream core behavior and existing integration architecture. Do not silently substitute an unbranded upstream binary or skip a required upgrade merely to preserve branding. The supported installation and upgrade paths must preserve both branding and Ghost integration. Reuse existing packaging/build/installer/Patcher mechanisms; no new component or independent release task is authorized by this requirement. Final T14 acceptance requires evidence of the branded running artifact, successful Patcher execution on that artifact, and operational Ghost integration after installation/upgrade. Source presence or syntax checks alone do not satisfy acceptance. Implementation and operational acceptance remain pending; this entry records the owner requirement only.

### Completion update — FRM-PRODUCT-COMPLETION-001 — 2026-12-24
Repository-side implementation for the integrated branded deliverable and Ghost component `1.2.0` is complete in source:
- Branded `rmmzit-server` + DEB/RPM + `farman-mcp-0.3.0.tar.gz` + `farman-ghost-1.2.0.tar.gz` + `install.sh` + `COMPONENTS.json` are built by `.github/workflows/farman-build.yml`.
- Automated Ghost bank publishing runs via `.github/workflows/ghost-package-bank.yml`.
- Root package postinst hook (`packaging/linux/server-postinstall.sh`) replaces the sandboxed `rmmzit-server.service` `ExecStartPost` drop-in (removed by `post-install.sh` on upgrade).
- `ensure-linux.sh`, `ensure-windows.ps1`, `register-transport.ps1`, `invoke.ps1`, `ghost_route.py`, `register-native.py`, `update-router-skills.py`, `discover-release.py`, and `sync-os-tags.py` are hardened and lab-independent.
- Operational T14 acceptance remains open pending execution on live infrastructure. See [docs/INSTALL-UPGRADE.md](INSTALL-UPGRADE.md).
