"""Ghost provider: native schema and result preservation.
Transport is injected by the existing authenticated Farman gateway.
No credential acquisition, process spawning or policy overrides here.
"""
from copy import deepcopy

class GhostProvider:
    def __init__(self, client):
        self.client = client

    async def list_tools(self):
        tools = []
        cursor = None
        while True:
            params = {"cursor": cursor} if cursor else {}
            result = await self.client.request("tools/list", params)
            tools.extend(deepcopy(result["tools"]))
            cursor = result.get("nextCursor")
            if not cursor:
                return tools

    async def call_tool(self, name, arguments):
        return await self.client.request("tools/call", {
            "name": name, "arguments": arguments
        })
