# FRM-GHOST-AUTO-001 — Execution plan v1.0.0
Date: 2026-12-23. Status: planning baseline; implementation pending.
Canonical repository: khosravimm/farman-rmm, main. Baseline 49f4d46133be6148eb10e2cb1f4b13cacc378bde.
Proposed component release: 1.1.0; Ghost upstream remains 0.24.8 until an approved compatible version is selected.

## Owner scope (binding)
Integration, not modification. No changes to original Farman/RMMZit or Ghost source, binaries, agents, protocols, database schema, IAM/RBAC/OAuth or access management. Only independent integration assets, native Script Library/Schedules, skills, schemas, packaging and documentation. No new controller, database, queue, scheduler or public listener. If an existing interface cannot meet a requirement, record the gap; do not patch either product. Existing operational integration must remain available until replacement acceptance.

## Baseline
Ghost component 1.0.3 candidate published in canonical repository and installed on registered LAB-RMMZit device 12 (OS hostname lab-farman): task 443/run 409, exit 0, SHA256 e7adb4ec5b847402e4f4433c632ff30336a62bc8de0ac91db6495928a9ad82c0; rollback /opt/farman-mcp/.ghost-backup.RITFyJ78. Windows device 1 and Linux device 4 native calls verified after installation. Other endpoints not verified. Current router hardcodes two targets and versioned paths. Current installer inserts a controller hook: determine whether this is an independent integration entry point or forbidden core modification before replacing it; do not add further patches. Native Script documentation confirms library, jobs, tags, schedules, offline delivery and retry.

## Work packages (sequential dependencies, parallel implementation where possible)
A01 Analyst/designer: inspect existing integration extension points, device registry API, script library/schedule API, Ghost native transport/session and output handling. Define shared install path/version manifest, OS/architecture selection, device_id routing and compatibility contract. No access-management work. Resolve hook compliance; if no compliant interface exists report concrete blocker.
D01 Programmer (after A01 contract): implement Windows PowerShell and Linux Bash idempotent install/update/repair scripts using upstream binaries and verified hashes; preserve configuration, rollback on failure, native job results. No separate updater service.
D02 Programmer (parallel D01): modify independent Ghost router only; resolve device via existing registry, select OS/transport, use version-independent path, preserve native arguments and response types, handle session/concurrency through existing capabilities. Preserve existing tool compatibility where feasible; no per-device tool duplication. Document unsupported native capabilities rather than silently dropping them.
D03 Programmer (parallel D01/D02): update ghost-native skill and schemas; add ghost-lifecycle guidance for native library/job/schedule use. Skills are guidance, not routing implementation.
D04 Programmer: package versioned integration assets and manifest; use LAB-GitLab existing build facilities and canonical GitHub release. No agent rebuild or re-signing. Preserve existing integration until replacement is operational.
D05 Programmer: register scripts in native library, configure OS target groups and native schedules; proposed daily configurable schedule. Use native dynamic targeting if supported; otherwise document enrollment mechanism for new devices. Execute grouped installation and retry failures. Record per-device outcome; do not claim all endpoints from server installation.
V01 Auditor: final acceptance only. Verify clean install, upgrade, idempotency, new device enrollment, rollback, single MCP connection with explicit device selection across Windows/Linux, native tools and output types, independent Farman/Ghost upgrades, unchanged core source/binaries/agents and no new infrastructure. Record actual evidence and residual limitations. Promote stable only after acceptance.

## Role separation
Analyst/designer owns contract and tasks; programmer implements assigned scope; auditor independently verifies final acceptance. Owner alone authorizes scope/architecture changes. No intermediate approval gates or repeated unrelated tests.
## Acceptance evidence
Commit/release identifiers, native job/run IDs and per-device results, tool calls on distinct targets, version and upgrade evidence, core diff/binary provenance, rollback result. Pending until observed.

## Owner clarification — reuse first
A01 begins with recovery and gap analysis of archived repositories, not greenfield design. Read-only references: khosravimm/farman at 176d7df6e762dfd5a42aa796c5b0ff16e1805aa0 and khosravimm/farman-public at befdf3fbe391987811d7eaff0196cfe44a4ea400, cloned under LAB-GitLab github-workspaces. The former contains Ghost integration reports v0.1.0–v0.1.16, provider, router, installer, Windows transport, schemas, tests and skill lifecycle documentation. Compare current assets against legacy assets and documented operational evidence; classify reuse unchanged, adapt integration only, or genuinely missing. Do not copy legacy core, controller or mission-state infrastructure wholesale. Archived repositories remain read-only; only canonical main is the product reference. D01–D03 implement gaps, not duplicate existing work.
