# Ghost integration — operational baseline

Status: P01 baseline documented; release acceptance remains open. 2026-12-23.

## Scope
Ghost and Farman remain independent complementary products. Expose both through the existing Farman MCP/OAuth connection. Retain native RMMZit engine, agent and Script mechanism. No new controller, database, queue, public listener or Ghost fork.

## Verified operational evidence
- Farman MCP lists and loads `ghost-native` skill 1.0.3 (SHA256 bdf29188e2ea1745d683b98fbadded568609cd05a474612323a894838cc72d1e).
- Client tool discovery exposes 54 Windows Ghost tools and 39 Linux tools. Skill records Ghost 0.24.8, LAB-Win11 device 1 and LAB-GitLab device 4. Linux graphical session and persistent cross-call state are not validated.
- Direct `lab_gitlab_ghost_shell` call returned hostname `lab-gitlab`, OS `Linux`, exit 0, duration 914 ms. Installed binaries observed at `/opt/farman/ghost/0.24.8/{ghost,ghost-mcp,ghost-http}`.
- Canonical source baseline: `8d53466407ed1980dca88670174dc40192258ebc` in this repository. No Ghost-named tracked files were found in that baseline. Previous legacy release is not accepted as a release of this repository.

## Remaining work
P02: preserve native tool schemas and skill; recover reviewed existing integration source. P03: package native Script installation/update assets for Windows and Linux with verified upstream provenance. P04: version and publish integration through approved GitLab release engineering and this canonical repository; review redistribution rights. P05: final install, upgrade, single-connection access and rollback acceptance. Do not mark deployment or publication complete until evidence exists.

This document records observed behavior, not a new architecture or a release. See FARMAN.md for owner repository correction.

## Implementation update — 2026-12-23
P02 complete: existing provider, route, Windows transport, native schemas and build/install scripts merged in c5508de. No RMMZit engine or agent changes. P03 endpoint provisioning and upgrade acceptance remain open. P04 publishes the independent Ghost component with SHA256; no agent re-signing or new signing infrastructure is required. Existing upstream signing identity is unchanged. P05 remains the final operational acceptance gate.

## Current execution plan
See [FRM-GHOST-AUTO-001](FRM-GHOST-AUTO-001.md). Owner prohibits changes to original Farman and Ghost code and excludes access management. Installation evidence and remaining work are recorded in that plan.


## Operational update — 2026-12-23
Candidate [1.1.0-candidate.3](https://github.com/khosravimm/farman-rmm/releases/tag/ghost-v1.1.0-candidate.3) published and installed on device 12, run 509 exit 0. Ghost 0.24.8; Windows 54 and Linux 39 tool definitions; OS tags 10 Linux and 2 Windows. Native scripts and schedules registered; MCP service active in run 510. Package bank: [ghost-package-bank](https://github.com/khosravimm/farman-rmm/tree/ghost-package-bank), commit ef6aabb680ac8dda41fc34845b608ffaa8bef9fb. Existing Patcher invoked explicitly, not automatically by main installer. Automatic install/upgrade hook, future bank synchronization, actual per-OS upgrade and final acceptance remain open. See [execution status revision 1.1.2](FRM-GHOST-AUTO-001.md). No core changes or new infrastructure in this documentation update.

## T11 hook update — 2026-12-23
`packaging/install.sh` now invokes the existing Post-install Patcher automatically after install/upgrade on systems with Farman MCP, with pinned verified candidate bundle and persisted central package bank URL; no Ghost scripts or product cores changed. Operational T13 deployment and T14 acceptance remain open. See [T11 implementation](FRM-GHOST-AUTO-001.md#t11-implementation--post-install-hook-in-existing-installer-2026-12-23).
