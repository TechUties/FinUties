# MCP connection recipe

FinUties also speaks the Model Context Protocol (MCP), so an AI assistant or agent can read the same data as the REST API, with the same key.

- Address: `https://data.finuties.com/mcp/jsonrpc`
- Transport: JSON-RPC 2.0 over HTTPS POST (protocol version `2024-11-05`, stateless, no streaming)
- Auth: `Authorization: Bearer <your key>` (or `X-API-Key: <your key>`)
- Key: a free account key is enough for the raw data.

## Client configuration

Most MCP clients that support remote servers accept a block like this. Put your key in the client's secret store or environment, not in a file you share.

```json
{
  "mcpServers": {
    "finuties": {
      "url": "https://data.finuties.com/mcp/jsonrpc",
      "headers": { "Authorization": "Bearer ${FINUTIES_API_KEY}" }
    }
  }
}
```

## Check it with curl

```bash
curl -sS -X POST https://data.finuties.com/mcp/jsonrpc \
  -H "Authorization: Bearer $FINUTIES_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'
```

## Check it with Python

`list_tools.py` sends the same `tools/list` request with the standard library and prints the tool names:

```bash
python examples/01-api-clients/mcp/list_tools.py
```

Educational example. FinUties is not a broker and does not give investment advice.
