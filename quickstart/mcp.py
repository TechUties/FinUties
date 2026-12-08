"""FinUties quickstart for MCP: check the server without a key, then list the MCP tools with a free key."""
import json
import os
import urllib.request

BASE = os.environ.get("FINUTIES_API_BASE", "https://data.finuties.com").rstrip("/")
KEY = os.environ.get("FINUTIES_API_KEY", "").strip()

with urllib.request.urlopen(BASE + "/health", timeout=30) as resp:  # noqa: S310  1. no key
    print("Server:", json.load(resp).get("status", "answered"))

if KEY:  # 2. free key: the same tools/list call an AI assistant makes when it connects
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).encode()
    headers = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    req = urllib.request.Request(BASE + "/mcp/jsonrpc", data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
        for tool in json.load(resp).get("result", {}).get("tools", []):
            print("-", tool.get("name"))
else:
    print("Set FINUTIES_API_KEY (a free account key from finuties.com) to list the MCP tools.")
