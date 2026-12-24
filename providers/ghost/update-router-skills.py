#!/usr/bin/env python3
"""Shared installer/updater for Ghost MCP schemas and routing version."""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def read_tools(path: Path) -> list:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        data = data.get("tools", data)
        if isinstance(data, dict):
            data = data.get("result", data)
        if isinstance(data, dict):
            data = data.get("tools")
    if not isinstance(data, list) or not data:
        raise ValueError(f"No tools in {path}")
    names = set()
    for tool in data:
        name = tool["name"]
        schema = tool["inputSchema"]
        if not isinstance(name, str) or not name or name in names or not isinstance(schema, dict):
            raise ValueError(f"Invalid or duplicate tool in {path}")
        if "device_id" in schema.get("properties", {}):
            raise ValueError(f"Router parameter collision: {name}")
        names.add(name)
    return data


def discover(command: Path) -> list:
    import asyncio
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def run():
        async with stdio_client(StdioServerParameters(command=str(command))) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                tools, cursor = [], None
                while True:
                    page = await session.list_tools(cursor=cursor)
                    tools.extend(t.model_dump(mode="json", by_alias=True, exclude_none=True) for t in page.tools)
                    cursor = page.nextCursor
                    if not cursor:
                        return tools

    return asyncio.run(run())


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--root", type=Path, default=Path("/opt/farman-mcp"))
    p.add_argument("--version", required=True)
    p.add_argument("--windows-tools", type=Path)
    p.add_argument("--windows-mcp", type=Path)
    p.add_argument("--linux-tools", type=Path)
    p.add_argument("--linux-mcp", type=Path)
    a = p.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", a.version):
        raise ValueError("Invalid Ghost version")

    def obtain(file, binary):
        if bool(file) == bool(binary):
            p.error("Supply exactly one schema file or MCP binary per platform")
        if file:
            return read_tools(file)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tools.json"
            path.write_text(json.dumps(discover(binary)), encoding="utf-8")
            return read_tools(path)

    win, linux = obtain(a.windows_tools, a.windows_mcp), obtain(a.linux_tools, a.linux_mcp)
    with tempfile.TemporaryDirectory(prefix="ghost-router-") as tmp:
        stage = Path(tmp)
        shutil.copytree(a.bundle / "runtime", stage / "runtime")
        shutil.copy2(a.bundle / "install-component.sh", stage)
        skill = stage / "runtime/skills/ghost-native"
        for filename, tools in (("tools.json", win), ("linux-tools.json", linux)):
            (skill / filename).write_text(json.dumps(tools, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        route = stage / "runtime/ghost_route.py"
        source = route.read_text(encoding="utf-8")
        source = re.sub(r"(?<=Ghost\\)\d+\.\d+\.\d+(?=\\transport)", a.version, source)
        source = re.sub(r"(?<=/opt/farman/ghost/)\d+\.\d+\.\d+(?=/ghost-mcp)", a.version, source)
        source = re.sub(r"(?<=FARMAN_GHOST_VERSION', ')\d+\.\d+\.\d+(?=')", a.version, source)
        route.write_text(source, encoding="utf-8")
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        text = re.sub(
            r"(?m)^Ghost \d+\.\d+\.\d+[^\n]*",
            f"Ghost {a.version} through Farman native scripts. Windows: {len(win)} native tools; Linux: {len(linux)} prefixed tools. Consult tools.json and linux-tools.json for exact schemas. Supply explicit device_id or configure FARMAN_GHOST defaults. Transport availability depends on the target installation.",
            text,
        )
        (skill / "SKILL.md").write_text(text, encoding="utf-8")
        subprocess.run(["bash", str(stage / "install-component.sh"), str(stage), str(a.root)], check=True)

    marker = a.root / "skills/ghost-native/.active-version"
    marker.parent.mkdir(parents=True, exist_ok=True)
    tmp_marker = marker.with_suffix(".tmp")
    tmp_marker.write_text(a.version + "\n", encoding="utf-8")
    tmp_marker.chmod(0o644)
    os.replace(tmp_marker, marker)
    print(f"Ghost {a.version}: Router and Skills updated; Windows={len(win)} Linux={len(linux)}")


if __name__ == "__main__":
    main()
