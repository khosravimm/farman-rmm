---
name: ghost-native
version: 1.2.0
description: Use native Ghost MCP through Farman.
---
# Ghost native access
Ghost 0.24.8 through Farman native scripts. Windows: 54 native tools; Linux: 39 prefixed tools. Consult tools.json and linux-tools.json for exact schemas. Supply explicit device_id or configure FARMAN_GHOST defaults. Transport availability depends on the target installation.

Call `farman_list_devices` first, verify online status and OS, then supply `device_id` to the matching Windows or Linux tool family. The router strips `device_id` before forwarding to native Ghost. One-shot stdio is used per call; Windows transport uses per-request correlation IDs inside the configured interactive user session. Defaults are configurable via `FARMAN_GHOST_*` environment variables (including `FARMAN_GHOST_LINUX_PREFIX`, default `linux_ghost_`; set `lab_gitlab_` only if legacy client compatibility is required). Preserve existing IAM and controller; no separate listener or database.

Execution context: system runs as the native agent identity; user runs as the specified Linux account or the registered Windows interactive principal. Linux user requires target_user. Windows target_user, if supplied, must match the registered principal. Omitted context retains Windows user / Linux system defaults. GUI access depends on an active matching session.
