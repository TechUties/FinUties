# 01 · API clients

**Goal:** call the FinUties API from the language you use, and connect an MCP client.

**What you learn**

- the request every client sends: `GET <base><path>?<query>` with `Authorization: Bearer <key>`;
- how a list response looks (`items`, `limit`, `offset`, `total`) and how to pick fields (`fields=`) and sort order (`order_dir=`);
- how an AI assistant connects over MCP with the same key.

| Folder | What it shows | Route |
| --- | --- | --- |
| `python/plain_requests.py` | Python with `requests`, no helper | `GET /api/v1/rates/treasury-yield-series` |
| `python/with_shared_client.py` | Python with the shared client (retries, clear errors) | same |
| `typescript/` | TypeScript with built-in `fetch`, typed response | same |
| `curl/requests.sh` | curl, field selection, `X-API-Key` header | `GET /api/v1/rates/treasury-yield-series`, `GET /api/v1/calendar/economic/events` |
| `mcp/` | MCP client configuration, curl and Python check | `POST /mcp/jsonrpc` |

**Key:** a free account key is enough. Set `FINUTIES_API_KEY`; `FINUTIES_API_BASE` is optional (default `https://data.finuties.com`).

**Run**

```bash
export FINUTIES_API_KEY=...
pip install -r examples/requirements.txt && python examples/01-api-clients/python/plain_requests.py
python examples/01-api-clients/python/with_shared_client.py
(cd examples/01-api-clients/typescript && npm ci && npm start)
bash examples/01-api-clients/curl/requests.sh
python examples/01-api-clients/mcp/list_tools.py
```

Educational example. FinUties is not a broker and does not give investment advice.
