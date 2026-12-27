# Farman branding fork — FRM-BRANDING-FORK-001

Version: 0.1.15 | 2026-12-23

Farman is a public, branding-only fork of Max-Zit/rmmzit under AGPLv3.
Upstream baseline: 54de495aaee0290c29071d02c1984fddc20af308.
Branding commit: c8606b905fd154d996a1e92d2fa5bd1e6d5944f1.

## Scope
Only console display name, browser title, source link, README and matching brand test are modified. Original icons, service identifiers, API, database, agent, update signatures and license remain unchanged. Upstream documentation and attribution remain intact.

## Maintenance
Daily workflow calls GitHub merge-upstream on main. No force push. A conflict requires review; never discard upstream fixes. Fork Actions must be enabled and token write permission available. Scheduled execution is not yet verified.

## Acceptance and release
Build from a pinned upstream revision plus branding commit; run web brand test and upstream tests. Record exact source commit, version, artifact hash and test results. Official upstream binaries are not branded builds. Do not change upstream signing keys or redirect agent updates. A branded server upgrade requires backup, compatibility and rollback validation; upstream automatic server updates may overwrite branding. No production deployment until those gates pass.

## Build environment
Use the exact toolchain declared in go.mod (currently go1.27.5). Download from go.dev and verify SHA256 against official distribution metadata. Build in an isolated CI workspace, not the production RMM server. Run TestBrandName and go build ./... as initial gates. Initial attempts task105/run85 and task107/run87 failed because Go was unavailable; isolated toolchain bootstrap submitted, result pending.

## Build recovery
Task109/run89 and task128/run107 failed at toolchain download DNS resolution, not compilation. Added GitHub-hosted build workflow using go.mod and setup-go; execution pending. No production upgrade or release yet.

## Hosted CI evidence
2026-12-23: run [51188448920](https://github.com/khosravimm/farman-rmm/actions/runs/51188448920) at source 3acab0a05afb779d4f8421c671c2cf837407dd12: runner, checkout and setup-go passed; branding test running, build pending. OpenSSF Scorecard run 51188448806 succeeded. Security run 51188448933 pending. This is not release acceptance. Upstream sync execution remains unverified.

## Candidate gate
Hosted build runs 51188448920 and 51188633649 passed. Added full upstream tests and Linux amd64 server-only candidate artifact with source commit and SHA256 manifest. Retain upstream agent and signing identity. Candidate is not an upstream signed update; no use of upstream publish script (targets upstream repository). Version 0.27.0 is provisional pending installed server version verification. No production change yet.

## Candidate acceptance evidence
Run 51188895266 at 31ca7b6d46e618bba5331519cfbff00cf03196ee passed branding, full upstream tests, compilation, packaging and upload. Artifact 17603216104, archive SHA256 fdedb7376438b4409009321284b14e9dff66286a7f248cd022ad2f64e17a4272. Server version 0.27.0 confirmed. Artifact retrieval and local verification pending. Security workflow pending; no production deployment. Artifact is not a signed upstream update.

## Candidate distribution
Task143/run122: local gh CLI lacks authentication. Publish a commit-specific prerelease in this fork after all build gates, using repository-scoped CI token. No upstream tag, signing key, agent update or production change. Public assets include binary, source commit, license and SHA256 manifest. Publication pending CI.

## Published candidate
CI run 51193012917 succeeded. Published prerelease farman-0.27.0-rc-a2b70d9c2323, source a2b70d9c2323f606dfc1ad4fbd15b78d69d989ec. Binary SHA256 d92a6dd115346987eb5dbe4a9f669eef824af99426c714a90c5efae4b6dcc8ac. This is a server-only candidate, not a signed upstream update. Security run 51193013095 pending. Deployment acceptance pending.

## Maintenance correction
Upstream main still 54de495aaee0290c29071d02c1984fddc20af308; sync workflow active. Added immediate sync on workflow change and explicit build dispatch after changed upstream merge (token-generated push does not trigger ordinary push CI). Build and publish permissions separated; docs-only pushes ignored by build; existing release tag skipped. Fixed server version 0.27.0 must be reviewed before accepting a new upstream version. No automatic production deployment. Security run 51193013095 cancelled; rerun required.

## Release identity gate
Resolve latest upstream stable release dynamically; require upstream main to equal the release commit and be an ancestor of fork HEAD. If upstream main contains unreleased changes, stop candidate publication until reviewed. Record VERSION in checksum manifest and verify binary version and source commit before publishing. Current upstream v0.27.0 resolves to 54de495aaee0290c29071d02c1984fddc20af308. Sync run 51196121160 passed without new upstream changes. Dynamic gate pending CI. Production upgrade remains controlled, no package hold or diversion.

## CI ancestry correction
Run 51196471769 job 158128385100 failed at ancestry validation after checkout with depth=1. Set fetch-depth: 0 and persist-credentials: false; retain ancestry gate and add explicit diagnostic. New run pending. No production change.

## Publication permission incident
Run 51196121108 build passed; publish job 158131246918 failed HTTP 403 at release creation despite reported Contents: write and Metadata: read. Existing releases remain available. Repository Actions permission endpoints could not be inspected through the connector. Do not broaden token permissions or bypass policy without evidence. Await current run 51196676959; if repeated, inspect repository policy and retry failed publish job after correction. SQL backup restore was validated twice in isolated PostgreSQL, including 125 restored user tables; not a full application DR test.

## Security CI scheduling
Run 51196677148 was cancelled after a documentation push. Exclude only FARMAN.md and README.md from security push triggers; retain all PR, weekly, manual and code-change checks and existing concurrency. New workflow run pending. Do not interpret cancellation as a security finding.

## Publication permission diagnostic
Compare successful run 51193012917 with failed publish jobs 158131246918 and 158133004187. Restore workflow-level contents: write declaration while explicitly limiting build job to contents: read and publish job to contents: write. Effective per-job permissions remain unchanged. This is a diagnostic hypothesis, not a confirmed cause of HTTP 403. Dynamic build and artifact 17605433158 passed; archive SHA256 b194ecb0ee9cb3ea7b5d3ef0be8c0f98f173b88ad066401904b4a7524e10fdc5. No production change.

## Publication acceptance
Run 51198840122: build 158136416933 and publish 158140376710 both succeeded after permission declaration correction a6c69834b48a10a7be21fa2b708d459f21aef3f4. HTTP403 incident resolved for this run; underlying GitHub authorization mechanism not independently established. Security run 51198840115: PostgreSQL17 and licenses passed; remaining jobs pending. No further workflow changes or production deployment required for this gate.

## Final acceptance — revision 0.1.15 — 2026-12-23
FRM-BRANDING-FORK-001: CLOSED for the agreed branding fork and CI acceptance scope. Build and automatic prerelease publication run 51198840122 PASS; security run 51198840115 all five jobs PASS (Go, race, fuzz, PostgreSQL17, licenses); Scorecard 51198840151 PASS. Accepted source a6c69834b48a10a7be21fa2b708d459f21aef3f4; release farman-0.27.0-rc-a6c69834b48a. Existing operational server remains on previously accepted candidate, not redeployed. Console and fleet acceptance previously recorded. Future upstream changes, full application DR and authenticated web login are outside this closure evidence. No additional CI or production changes required.

## Repository and Ghost distribution correction — 2026-12-23
Owner designates `khosravimm/farman-rmm` as the sole active Farman product repository. `khosravimm/farman` and `khosravimm/farman-public` are archived (verified via GitHub API). Ghost component 1.0.3 published in the former repository is not an accepted release of this product. Preserve operational Ghost integration until its replacement is validated; do not copy the legacy engine or controller wholesale. Port only reviewed component integration and installation assets, preserve upstream engine, protocol and signing identity, and publish versioned component assets through this public repository so clients need no GitHub credentials. Review source and redistribution rights before public publication. Migration and end-to-end installation acceptance remain open. No production change in this correction.

## Product completion integration — revision 0.2.0 — 2026-12-24
Mission `FRM-PRODUCT-COMPLETION-001` completed repository-side integration across Build/Release, Installer, Native Package Lifecycle, canonical MCP packaging (`farman-mcp/` v0.3.0), per-lane durable sequence coordination, Ghost component (`providers/ghost/` v1.2.0), automated `ghost-package-bank` publishing workflow, Windows/Linux transport hardening, and documentation:
- **Upstream sync:** RMMZit `v0.28.0` (`2c09c0cd5e6d4c442566b0bc225031e0917bd413`) merged in `f5ce74fbd45b391904b9e5054d605f4f9d5a51cd`; branded build verified.
- **Integrated CI/Release:** `.github/workflows/farman-build.yml` builds branded `rmmzit-server`, DEB/RPM packages (preserving verified upstream agents), `farman-mcp-0.3.0.tar.gz`, `farman-ghost-1.2.0.tar.gz`, `install.sh`, `COMPONENTS.json`, `SOURCE_COMMIT`, `VERSION`, and `SHA256SUMS`. Optional Ed25519 manifest signing activates when `FARMAN_RELEASE_KEY` secret is provided (no private key stored in repository).
- **Installer & Native Upgrade:** `packaging/install.sh` installs branded Farman DEB/RPM packages (removing the `SKIP_PKG` bypass), enforces signature verification unless `--allow-unsigned-candidate` is explicitly passed, supports `--repair` and `--with-mcp`, and reports honest component status. `packaging/linux/server-postinstall.sh` runs the Ghost patcher as root during DEB/RPM install/upgrade (covering native root-helper UI upgrades without placing privileged hooks in the sandboxed `rmmzit-server.service`).
- **Owner decision (2026-12-24):** Preserve upstream agent and signing identity. Dedicated Farman signing is deferred, not a completion prerequisite. Evaluate native signed upstream upgrade with reapplication of accepted branding and existing Ghost patcher first; feasibility and rollback remain unverified. Unsigned branded releases remain test candidates only.
- **Operational acceptance:** T14 remains `PENDING_OPERATIONAL_ACCEPTANCE` until executed against real servers. See [docs/INSTALL-UPGRADE.md](docs/INSTALL-UPGRADE.md) and [docs/FRM-INDEPENDENT-AUDIT-001-REVIEW.md](docs/FRM-INDEPENDENT-AUDIT-001-REVIEW.md).

## Owner scope clarification (2026-12-24)
The RMMZit agent lifecycle is entirely outside Farman project scope. Do not develop, build, sign, publish, upgrade or independently test agents as Farman work. Preserve native upstream behavior without intervention. Existing agents are only used as integration dependencies.

## Final delivery closure — 2026-12-25 (Release c556a02)
Mission `FARMAN — FINAL DELIVERY & PROJECT CLOSURE` is closed on the evidence recorded in `docs/handover-pipeline/FARMAN-ACCEPTANCE-MATRIX.md`, `FARMAN-SESSION-SUMMARY.md`, `FARMAN-PROJECT-HANDOVER.md` (section 21), and `FARMAN-PIPELINE-AUDIT.md`.
- **Final release:** `farman-0.28.0-rc-c556a0284f64` from commit `c556a0284f6446ff94afaab5f0d842cf90ef3a35` on `main`; CI runs Farman build `51743265998`, Security `51743266022`, Ghost bank sync `51743289214` succeeded.
- **Operational deployment:** `install.sh` with explicit `--allow-unsigned-candidate --with-mcp --repair` completed with `Result=success` / `Exit 0` on Farman Server (full backup taken; first attempt with an older tag was replaced by the correct release; no data loss). Installed components: Server `0.28.0`, MCP `0.3.1`, Ghost component `1.2.1` (upstream `0.24.8`). Autoupdate remains off; branding `Sign in · Farman` preserved.
- **T14 acceptance:** all 24 criteria recorded with E2/E3 evidence: Scripts-as-User Native User through real MCP (`execution_context=user`, Task `1633` / Run `1568`, Exit 0, session=2, admin=False), restart recovery with two dependent jobs (Task `1631`/`1632`, Runs `1566`/`1567`), OAuth via Logto (real token with valid claims; invalid/no-scope rejected 401; temporary client removed), real backup restore into a temporary database, post-upgrade scheduler run `1569` and post-upgrade Ensure cycles, snapshot parity (12 devices all online, 1 user, 4 scripts, 76 schedules, 8 settings), and eight Native/Ghost Windows/Linux System/User scenarios.
- **Recorded evidence limits:** clean-VM fresh install not repeated (T14-01), live 3600s token expiry waited out not tested (T14-05), destructive production rollback drill not performed (T14-20; real restore validated in a temporary database), and signed Native UI upgrade not exercised (REM-04: open risk retained by owner with autoupdate disabled). REM-03 remains owner-approved simple Ed25519 with the release secret not yet provisioned.
- **No new architecture:** no new controller, database, listener, feature, or parallel implementation was added; accepted RMMZit, Ghost, MCP and Logto capabilities are preserved. Public docs pass the F-12 confidentiality scan with zero findings.

## Upgrade to RMMZit v0.29.1 — 2026-12-25 (Release 38ceb70)
- **Upstream base:** RMMZit `v0.29.1` (`b503e377e7d750cfee6ef1700b330565afb143f6`, identical to upstream `main`) merged into `main` in `19fa45a49d4fa0a30fbf037f195afee7f5596f1c` without conflicts; the build pin was updated to `v0.29.1` in `38ceb70a2f6ac156f7d40d1b37ddf231cf55da85`. Farman hooks in `packaging/linux/server-postinstall.sh` are preserved alongside upstream `as_console` hardening. Local checks passed: brand test, `go build ./...`, MCP/Ghost/pipeline unit tests, and `bash -n` on installer/post-install scripts.
- **Release:** `farman-0.29.1-rc-38ceb70a2f6a` (prerelease, unsigned candidate) published by Farman build run `51753616606` (build/publish success); Security run `51753616588` and OpenSSF Scorecard run `51753616537` succeeded. `install.sh` SHA256 `3e15075ef41230ac9d49371d75b4e1ae114e120769835393ae6d521b1d4b43e5`. The Native UI `Install` button for the signed upstream package was not used because it would rewrite the branded server (REM-04).
- **Operational deployment on Farman Server:** full backup `/var/backups/farman/pre-upgrade-38ceb70-20261225T082431Z` (verified PostgreSQL dump, MCP state DB integrity ok, previous binary, configs, component archive, baseline counts and device-list MD5) followed by `install.sh --farman-release farman-0.29.1-rc-38ceb70a2f6a --allow-unsigned-candidate --with-mcp --repair` in an isolated systemd unit: `Result=success`, `UPGRADE_SCRIPT_EXIT=0`. Installed components: Server `0.29.1`, MCP `0.3.1`, Ghost component `1.2.1` (upstream `0.24.8`). Services `rmmzit-server`, `farman-mcp`, `nginx`, `farman-logto` and `rmmzit-agent` are active; branding `Sign in · Farman` is preserved; server autoupdate remains off (`server_updates.auto=false`).
- **Post-upgrade verification:** database parity with the pre-upgrade baseline (12 devices / 1 user / 4 scripts / 76 schedules / 8 settings; device-list MD5 `ff149cab6e63d2d5ecbb2a279009f9cc`), `security.scripts_as_user=true` preserved, MCP state DB `integrity_check=ok`, and a smoke script executed through the API (Task `1647`, Run `1582`, Exit 0, Audit `4001`). Both scheduled Ensure cycles fired post-upgrade at 08:45 UTC across all 12 devices (Runs `1585`–`1596`, all Exit 0; Audit `4009`–`4020`). No new architecture, controller, database, listener, feature or parallel implementation was added.

## Stable upstream release and signed rolling publication — 2026-12-27
- Resolve the official stable upstream release from the release API and verify the fetched tag commit is on upstream main; package only when the fork includes that release and no later upstream main commits.
- The daily sync merges the stable release commit, not upstream main. Changes to upstream workflow files require authorized maintainer review and merge; the hosted token is deliberately not elevated. Sync and build failures open/update an issue with a run link. A missed build is dispatched when the rolling manifest version differs.
- Build retains branding and verified native upstream agent dependencies, runs build/vet/full Go and integration test gates, publishes a commit-specific candidate, and promotes signed, verified assets to farman-latest. The rolling script refuses downgrade and does not replace a verified same-version package. Manifest/signature uploads follow packages; read-back verifies both Linux package formats.
- Production installation remains controlled separately; server automatic installation remains disabled. No private signing credentials or shared build-host credential are passed to new services. GitHub Release uploads are not atomic; the native signature and checksum checks fail closed during a partial publication.

## Farman update check cadence — 2026-12-27
Owner requests a two-hour version discovery interval instead of six hours. Changed only the native server update-check interval, corresponding restart/check regression assertions, and localized settings documentation. Automatic installation settings and agent/vulnerability schedules are unchanged. Existing signed same-version rolling assets are immutable; the change takes effect when a subsequent signed server version containing this commit is installed.
