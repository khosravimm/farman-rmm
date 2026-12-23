---
name: ghost-native
version: 1.1.0
description: Use native Ghost MCP through Farman.
---
# Ghost native access
Ghost 0.24.8 through Farman native scripts. Windows: 54 native tools; Linux: 39 prefixed tools. Consult the current tools.json and linux-tools.json for exact schemas. Existing routing defaults and device_id selection apply. Transport availability depends on the target installation.

Candidate 1.1.0: call farman_list_devices first, then supply device_id to the matching Windows or Linux tool family. Omission retains legacy default. The router removes device_id before forwarding to native Ghost. Target must be online and have the appropriate installed Ghost transport. Linux prefix remains for compatibility and does not identify the selected host when device_id is supplied. Dynamic routing is pending operational acceptance. Existing controller hook required for component upgrade; no controller patch.
