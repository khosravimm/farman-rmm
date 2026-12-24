---
name: farman-native
version: 0.3.1
description: Operational workflow for Farman MCP.
---
# Farman native operations
Use `farman_list_devices` to verify target identity and online status before running scripts.

For the current legacy retirement mission, Windows Test Host (5f8d13f0-f9db-44fb-9bce-9c7215c694b8) must be accessed exclusively via RDC. If RDC is unavailable, report the dependency as blocked; do not use Farman or SSH as a substitute. Preserve VM21 and shared Portal/Nginx/PostgreSQL. LAB-AI legacy agent removal requires owner action; do not retry through another route.

Submit authorized scripts with `farman_submit_script` and a unique `idempotency_key`. Independent devices execute on independent per-device lanes so an offline device never blocks unrelated devices. Pass an explicit shared `lane` or `depends_on` job UUID when strict ordering across dependent mission steps is required.

Poll `farman_job_status` using the returned controller UUID, then `farman_task_status` and `farman_run_result` using native IDs. Terminal task states are `done`, `failed`, `cancelled`, `expired`, and `refused`. Verify exit code, timeout, truncation, and expected output. Use `farman_cancel_job` or `farman_cancel_task` to request cancellation.

Reuse the same `idempotency_key` for identical retries within the native 24-hour retention window. Do not equate `queued` with success. Native timeout range is 5-1500 seconds; observed output boundary is 1048576 bytes. Never log credentials.

For farman_submit_script, execution_context defaults to system. Linux user execution uses a constrained runuser wrapper and requires target_user. Windows user execution is submitted through the native RMMZit run_as=user API (never a SYSTEM-launched ScheduledTask wrapper); the server must enforce its Scripts-as-user administrator setting, token capability, supported agent version and signed-in-user match, and records the audit event. A denied native request is a hard failure, never silently downgraded to SYSTEM. Windows user execution requires an active interactive session.
