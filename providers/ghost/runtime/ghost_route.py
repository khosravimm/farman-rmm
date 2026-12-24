"""Ghost MCP router: dynamic device_id targeting over native RMMZit script jobs.

Improvements (WP-09 / C-F08 / C-F12 / C-F14):
- Removes hardcoded lab defaults (device_id 1/4, D:\\AI-LAB paths).
- Resolves active Ghost version dynamically from .active-version / env.
- Uses per-request correlation IDs for Windows scheduled-task transport so
  concurrent calls never overwrite each other's request/call files.
- Bounds polling by timeout and includes 'refused' in terminal job states.
- Preserves native Ghost tool schemas and CallToolResult output types.
"""
import asyncio
import base64
import json
import os
import re
import time
import uuid
from copy import deepcopy
from pathlib import Path

from mcp import types

from ghost_provider import GhostProvider

TERMINAL = ("done", "failed", "cancelled", "expired", "refused")


def _active_version(root: Path) -> str:
    env_ver = os.environ.get("FARMAN_GHOST_VERSION", "").strip()
    if env_ver and re.fullmatch(r"\d+\.\d+\.\d+", env_ver):
        return env_ver
    marker = root / "skills/ghost-native/.active-version"
    if marker.is_file():
        v = marker.read_text(encoding="utf-8").strip()
        if re.fullmatch(r"\d+\.\d+\.\d+", v):
            return v
    return "0.24.8"


def _optional_int_env(name: str) -> int | None:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return None
    val = int(raw)
    if val < 1:
        raise ValueError(f"{name} must be a positive integer")
    return val


def _ps_quote(value: str) -> str:
    return value.replace("'", "''")


def build_windows_script(transport_dir: str, task_name: str, req_b64: str, req_id: str, wait_seconds: int) -> str:
    """Build PowerShell wrapper using per-request correlation IDs and bounded wait."""
    safe_dir = _ps_quote(transport_dir)
    safe_task = _ps_quote(task_name)
    safe_id = re.sub(r"[^a-zA-Z0-9-]", "", req_id)
    return (
        "$ErrorActionPreference='Stop'\n"
        f"$d='{safe_dir}'\n"
        f"$id='{safe_id}'\n"
        "$reqPath=Join-Path $d \"request-$id.json\"\n"
        "$callPath=Join-Path $d \"call-$id.json\"\n"
        "$errPath=Join-Path $d \"error-$id.txt\"\n"
        "Remove-Item $callPath,$errPath -ErrorAction SilentlyContinue\n"
        f"[IO.File]::WriteAllText($reqPath,[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{req_b64}')),[Text.Encoding]::UTF8)\n"
        "try {\n"
        f"  Start-ScheduledTask -TaskName '{safe_task}'\n"
        f"  $deadline=(Get-Date).AddSeconds({max(5, int(wait_seconds))})\n"
        "  while((Get-Date) -lt $deadline){\n"
        "    if(Test-Path -LiteralPath $callPath){\n"
        "      $out=Get-Content -LiteralPath $callPath -Raw -Encoding UTF8\n"
        "      Remove-Item $callPath,$reqPath -ErrorAction SilentlyContinue\n"
        "      Write-Output $out; exit 0\n"
        "    }\n"
        "    if(Test-Path -LiteralPath $errPath){\n"
        "      $err=Get-Content -LiteralPath $errPath -Raw -Encoding UTF8\n"
        "      Remove-Item $errPath,$reqPath -ErrorAction SilentlyContinue\n"
        "      throw $err\n"
        "    }\n"
        "    Start-Sleep -Milliseconds 300\n"
        "  }\n"
        "  throw 'Timed out waiting for interactive Ghost transport response (check that an interactive user session is active)'\n"
        "} finally {\n"
        "  Remove-Item $reqPath -ErrorAction SilentlyContinue\n"
        "}\n"
    )


def build_linux_script(linux_bin: str, payload_b64: str) -> str:
    """Build Bash wrapper invoking native Linux ghost-mcp over stdio."""
    safe_bin = json.dumps(linux_bin)
    return (
        "set -euo pipefail\n"
        "python3 - <<'PY'\n"
        "import subprocess, json, base64\n"
        f"p = subprocess.Popen([{safe_bin}], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)\n"
        "try:\n"
        "  for req in [\n"
        "    {'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'farman','version':'1.2'}}},\n"
        "    {'jsonrpc':'2.0','method':'notifications/initialized'},\n"
        f"    json.loads(base64.b64decode('{payload_b64}'))\n"
        "  ]:\n"
        "    p.stdin.write(json.dumps(req) + '\\n'); p.stdin.flush()\n"
        "    if 'id' in req:\n"
        "      while True:\n"
        "        line = p.stdout.readline()\n"
        "        if not line: raise RuntimeError('Ghost closed stdout')\n"
        "        response = json.loads(line)\n"
        "        if response.get('id') == req['id']: break\n"
        "      if 'error' in response: raise RuntimeError(str(response['error']))\n"
        "  print(json.dumps(response['result'], ensure_ascii=False))\n"
        "finally:\n"
        "  p.terminate()\n"
        "  try: p.wait(timeout=5)\n"
        "  except subprocess.TimeoutExpired: p.kill()\n"
        "PY\n"
    )


def install(mcp, enqueue, status, result, root):
    root = Path(root)
    schemas = json.loads((root / "skills/ghost-native/tools.json").read_text(encoding="utf-8"))
    names = {t["name"] for t in schemas}
    linux_schemas = json.loads((root / "skills/ghost-native/linux-tools.json").read_text(encoding="utf-8"))

    default_win_device = _optional_int_env("FARMAN_GHOST_DEVICE_ID")
    default_linux_device = _optional_int_env("FARMAN_GHOST_LINUX_DEVICE_ID")
    win_root = os.environ.get("FARMAN_GHOST_WINDOWS_ROOT", r"C:\ProgramData\Farman\Ghost")
    linux_root = os.environ.get("FARMAN_GHOST_LINUX_ROOT", "/opt/farman/ghost")
    task_name = os.environ.get("FARMAN_GHOST_TASK", "Farman-Ghost-MCP-Invoke")
    timeout = int(os.environ.get("FARMAN_GHOST_TIMEOUT", "1500"))
    linux_prefix = os.environ.get("FARMAN_GHOST_LINUX_PREFIX", "linux_ghost_")

    def _win_transport_dir() -> str:
        explicit = os.environ.get("FARMAN_GHOST_TRANSPORT", "").strip()
        if explicit:
            return explicit
        return win_root.rstrip("\\/") + r"\transport"

    def _linux_binary() -> str:
        explicit = os.environ.get("FARMAN_GHOST_LINUX_BIN", "").strip()
        if explicit:
            return explicit
        return f"{linux_root.rstrip('/')}/{_active_version(root)}/ghost-mcp"

    async def _poll_job(job_id: str, max_wait: int) -> dict:
        deadline = time.monotonic() + max(10, max_wait + 30)
        while time.monotonic() < deadline:
            j = status(job_id)
            if j["state"] in TERMINAL:
                return j
            await asyncio.sleep(1)
        raise TimeoutError(f"Ghost job {job_id} did not reach terminal state within {max_wait + 30}s")

    class Client:
        async def request(self, method, params, target=None):
            if method == "tools/list":
                return {"tools": schemas}
            chosen = default_win_device if target is None else target
            if chosen is None:
                raise ValueError("device_id is required (no FARMAN_GHOST_DEVICE_ID default configured)")
            req_id = uuid.uuid4().hex
            req_b64 = base64.b64encode(
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": method, "params": params}, ensure_ascii=False).encode("utf-8")
            ).decode("ascii")
            script = build_windows_script(_win_transport_dir(), task_name, req_b64, req_id, max(10, timeout - 15))
            # Unique idempotency key per distinct tool call prevents accidental replay of side-effectful calls.
            j = enqueue(chosen, "powershell", script, timeout, f"ghost-win-{req_id}")
            if j.get("error"):
                raise RuntimeError(str(j["error"]))
            j = await _poll_job(j["id"], timeout)
            if j["state"] != "done":
                raise RuntimeError(f"Ghost job {j['id']} {j['state']}")
            r = result(json.loads(j["result"])["run_id"])
            if r.get("exit_code") != 0 or r.get("truncated") or r.get("timed_out"):
                raise RuntimeError("Ghost transport output incomplete")
            v = json.loads(r["output"])["tools"]
            if "error" in v:
                raise RuntimeError(str(v["error"]))
            return v["result"]

    provider = GhostProvider(Client())
    linux_names = {f"{linux_prefix}{t['name']}": t["name"] for t in linux_schemas}

    async def linux_call(name, arguments, target=None):
        chosen = default_linux_device if target is None else target
        if chosen is None:
            raise ValueError("device_id is required (no FARMAN_GHOST_LINUX_DEVICE_ID default configured)")
        req_id = uuid.uuid4().hex
        payload = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": arguments}}, ensure_ascii=False)
        encoded = base64.b64encode(payload.encode("utf-8")).decode("ascii")
        script = build_linux_script(_linux_binary(), encoded)
        j = enqueue(chosen, "bash", script, timeout, f"ghost-lnx-{req_id}")
        if j.get("error"):
            raise RuntimeError(str(j["error"]))
        j = await _poll_job(j["id"], timeout)
        if j["state"] != "done":
            raise RuntimeError(f"Ghost job {j['id']} {j['state']}")
        r = result(json.loads(j["result"])["run_id"])
        if r.get("exit_code") != 0 or r.get("truncated") or r.get("timed_out"):
            raise RuntimeError("Ghost transport output incomplete")
        return types.CallToolResult.model_validate(json.loads(r["output"].strip().splitlines()[-1]))

    async def resolve_target(target, windows):
        if type(target) is not int or target < 1:
            raise ValueError("device_id must be a positive integer")
        response = await mcp.call_tool("farman_list_devices", {})
        if isinstance(response, tuple):
            response = response[0]
        if isinstance(response, dict):
            response = response.get("result", response)
        records = []
        for item in response:
            if isinstance(item, dict):
                records.append(item)
            elif getattr(item, "type", None) == "text":
                decoded = json.loads(item.text)
                records.extend(decoded if isinstance(decoded, list) else [decoded])
        device = next((d for d in records if d.get("id") == target), None)
        if device is None:
            raise ValueError("Device not found in authorized registry")
        os_name = str(device.get("os", "")).lower()
        if not os_name or ("windows" in os_name) != windows:
            raise ValueError("Device OS does not match Ghost tool family")
        if not device.get("online"):
            raise RuntimeError("Device is offline")
        return target

    def routed_schema(tool, prefix=""):
        t = deepcopy(tool)
        t["name"] = prefix + t["name"]
        schema = t["inputSchema"]
        props = schema.setdefault("properties", {})
        if "device_id" in props:
            raise ValueError("Native schema already defines device_id")
        props["device_id"] = {"type": "integer", "minimum": 1, "description": "Target Farman device ID"}
        return types.Tool.model_validate(t)

    @mcp._mcp_server.list_tools()
    async def list_all():
        return (
            await mcp.list_tools()
            + [routed_schema(t) for t in await provider.list_tools()]
            + [routed_schema(t, linux_prefix) for t in linux_schemas]
        )

    @mcp._mcp_server.call_tool(validate_input=False)
    async def call_all(name, arguments):
        if name in linux_names or name in names:
            args = dict(arguments or {})
            target = args.pop("device_id", None)
            if target is not None:
                target = await resolve_target(target, name in names)
            if name in linux_names:
                return await linux_call(linux_names[name], args, target)
            return types.CallToolResult.model_validate(await Client().request("tools/call", {"name": name, "arguments": args}, target))
        return await mcp.call_tool(name, arguments)
