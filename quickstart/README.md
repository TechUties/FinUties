# Quickstart

Two calls in your language, about ten lines each. The first needs no key. The second needs a free account key ([how to get one](../examples/ACCESS.md)).

- **curl:** [`quickstart.sh`](quickstart.sh)
- **Python 3.10+**, standard library only: [`quickstart.py`](quickstart.py)
- **TypeScript**, Node 22.18 or newer, no packages: [`quickstart.ts`](quickstart.ts)
- **MCP**, for an AI assistant: [`mcp.py`](mcp.py)

```bash
bash quickstart/quickstart.sh
python quickstart/quickstart.py
node quickstart/quickstart.ts
python quickstart/mcp.py
```

1. **No key:** `GET /api/v2/brief` returns a short market brief with its `as_of` time.
2. **Free key:** `GET /api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=3` returns three rows of the weekly CFTC Commitments of Traders report for wheat.

Without a key each file makes call 1 and tells you how to add the key. With your key in the environment (never in code) it makes both:

```bash
export FINUTIES_API_KEY=...
python quickstart/quickstart.py
```

## Connect an AI assistant (MCP)

Most MCP clients that support remote servers accept a block like this. Keep the key in the client's secret store or environment.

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

`mcp.py` checks the server without a key, then lists the tools with your key: the same `tools/list` call a client makes when it connects. More in [`examples/01-api-clients/mcp/`](../examples/01-api-clients/mcp/).

## Next

- The [example catalogue](../examples/README.md#catalogue): one question per example, from first steps to statistics.
- Offline tests run these four files against a local server that answers with synthetic fixtures, so CI needs no key and no network (`tests/js/quickstart.test.mjs`).

Educational example. FinUties is not a broker and does not give investment advice.
