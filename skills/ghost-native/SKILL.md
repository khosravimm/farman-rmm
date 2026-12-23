---
name: ghost-native
version: 1.1.0
description: Use native Ghost MCP through Farman.
---
# Ghost native access
Ghost 0.24.8 through Farman native Script and existing durable sequential queue. Windows: 54 unprefixed native tools, LAB-Win11 device 1 interactive safe session. Linux: 39 lab_gitlab_ prefixed tools, LAB-GitLab device 4 agent identity root; graphical session not validated. Direct ghost_window(op=list) and lab_gitlab_ghost_shell(op=run,cmd="uname -s") are verified. Refresh connector if schemas absent. Windows and Linux schemas are tools.json and linux-tools.json. Routing defaults configurable through FARMAN_GHOST environment variables. One-shot stdio per call; persistent cross-call state and large image output not validated. Preserve existing IAM and controller. No separate public listener or database.

Candidate 1.1.0: call farman_list_devices first, then supply device_id to the matching Windows or Linux tool family. Omission retains legacy default. The router removes device_id before forwarding to native Ghost. Target must be online and have the appropriate installed Ghost transport. Linux prefix remains for compatibility and does not identify the selected host when device_id is supplied. Dynamic routing is pending operational acceptance. Existing controller hook required for component upgrade; no controller patch.
