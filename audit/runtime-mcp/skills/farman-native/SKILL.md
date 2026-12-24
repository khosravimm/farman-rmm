---
name: farman-native
version: 0.2.1
description: Operational workflow for Farman MCP.
---
# Farman native operations
Use farman_list_devices to verify target identity and online status. Windows Test Host is Windows test device; Farman Server is registered server device. Both support direct Farman execution. RDC is no longer the required Win11 route.
Submit authorized scripts with farman_submit_script and a unique idempotency key. Poll farman_job_status using the returned controller UUID, then farman_task_status and farman_run_result using native IDs. Verify exit code, timeout, truncation and expected output. Reuse the same key for identical retries. Do not equate queued with success.
Native timeout range is 5-1500 seconds; observed output boundary is 1048576 bytes. Do not log credentials. Preserve existing services and record evidence. Farman Server self-agent acceptance: task69/run50, exit0, agent/server active, agent enabled. VM rename remains pending.
