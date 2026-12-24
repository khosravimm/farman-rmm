---
name: farman-native
version: 0.3.0
description: Operational workflow for Farman MCP.
---
# Farman native operations
Use `farman_list_devices` to verify target identity and online status before running scripts.

Submit authorized scripts with `farman_submit_script` and a unique `idempotency_key`. Independent devices execute on independent per-device lanes so an offline device never blocks unrelated devices. Pass an explicit shared `lane` or `depends_on` job UUID when strict ordering across dependent mission steps is required.

Poll `farman_job_status` using the returned controller UUID, then `farman_task_status` and `farman_run_result` using native IDs. Terminal task states are `done`, `failed`, `cancelled`, `expired`, and `refused`. Verify exit code, timeout, truncation, and expected output. Use `farman_cancel_job` or `farman_cancel_task` to request cancellation.

Reuse the same `idempotency_key` for identical retries within the native 24-hour retention window. Do not equate `queued` with success. Native timeout range is 5-1500 seconds; observed output boundary is 1048576 bytes. Never log credentials.
