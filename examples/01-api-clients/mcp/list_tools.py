# finuties-example:
#   question: Which tools does the FinUties MCP server offer an AI assistant?
#   routes: /mcp/jsonrpc
#   key: free
#   level: intermediate
#   runtime: live only
"""List the MCP tools FinUties offers (JSON-RPC 2.0 over HTTPS, standard library only).

Route: POST /mcp/jsonrpc  {"method": "tools/list"}
"""
import json
import os
import sys
import urllib.request

BASE = os.environ.get("FINUTIES_API_BASE", "https://data.finuties.com").rstrip("/")
KEY = os.environ.get("FINUTIES_API_KEY", "").strip()


def main() -> int:
    if not KEY:
        print("Set FINUTIES_API_KEY (free account key from finuties.com Settings).")
        return 2
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).encode()
    req = urllib.request.Request(
        f"{BASE}/mcp/jsonrpc", data=body, method="POST",
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
        reply = json.load(resp)
    if "error" in reply:
        print(f"MCP error: {reply['error']}")
        return 1
    for tool in reply.get("result", {}).get("tools", []):
        print(f"- {tool.get('name')}: {(tool.get('description') or '').splitlines()[0][:100]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
