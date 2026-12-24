# Deployed MCP audit snapshot (frozen historical record)

Farman Server `/opt/farman-mcp`, task 756/run 721, 2026-12-24.
This directory is a **frozen historical audit snapshot** and is NOT used for builds or installation.

The canonical active MCP product source, systemd unit, reproducible requirements, and installer live in:

- [`farman-mcp/`](../../farman-mcp/)

Do not edit files in `audit/runtime-mcp/` for product changes; edit `farman-mcp/` (and `providers/ghost/` for Ghost components). No credential files or databases are stored here. See `docs/FARMAN-ARCHITECTURE-BASELINE.md` (FAB-001).
