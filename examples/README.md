# Examples

Small, readable examples for the FinUties API. Each folder has its own README with the goal, what you learn, the routes it calls, the key it needs and how to run it.

**No key yet?** Start with [`00-basics/00_start_without_a_key.ipynb`](00-basics/00_start_without_a_key.ipynb): it runs without a key. [ACCESS.md](ACCESS.md) explains what works without a key, what a free account key covers and how to keep a key safe. [SOURCES.md](SOURCES.md) lists where each dataset comes from and how to credit it.

| Folder | What you learn |
| --- | --- |
| [`_shared/`](_shared/) | Tiny Python and JavaScript clients: key from the environment, retries, plain error messages, paging, provenance lines, offline fixtures |
| [`00-basics/`](00-basics/) | Start without a key, check your key, first request, paging, errors and rate limits |
| [`01-api-clients/`](01-api-clients/) | Python, TypeScript, curl and MCP connection recipes |
| [`02-statistics/`](02-statistics/) | Returns, rolling and EWMA volatility, z-scores, rolling correlation, bootstrap intervals, five study notebooks |
| [`03-mathematics/`](03-mathematics/) | Simple vs log returns, compounding, annualising, drawdown, Sharpe and Sortino, multiple testing, Monte Carlo, time zones and DST |
| [`04-trading-backend/`](04-trading-backend/) | Paper only: order model and state machine, paper broker simulator, toy loop, audit log |
| [`_fixtures/`](_fixtures/) | Synthetic sample answers for offline runs (`FINUTIES_MODE=fixtures`) |

## Setup

```bash
export FINUTIES_API_KEY=...                  # free account key, see ACCESS.md (optional for the first notebook)
# optional: export FINUTIES_API_BASE=https://data.finuties.com
# or keep them in a local file: cp examples/.env.example examples/.env
python -m pip install -r examples/requirements.txt   # only needed for notebooks and plain_requests.py
```

Python 3.12 or Node 22. Most scripts use only the standard library.

**Without a key and without network:** `FINUTIES_MODE=fixtures` makes the shared clients answer from the synthetic files in [`_fixtures/`](_fixtures/). Every notebook and script then runs offline. The numbers are generated, not real data, and every provenance line says so.

```bash
FINUTIES_MODE=fixtures jupyter lab examples/
```

## The rules every example follows

1. The key comes from `FINUTIES_API_KEY`, the address from `FINUTIES_API_BASE` (default `https://data.finuties.com`). No key in code, notebooks or outputs; only `.env.example` is committed.
2. Only routes listed in [`routes.txt`](routes.txt): public routes and raw data a **free account key** can read. No paid analytics.
3. Raw data in, textbook method out. Settings are textbook defaults and explained.
4. Every call prints a provenance line: method, path and parameters, pull time (UTC), the `as_of` the answer states, the row count (`empty` or `partial` when that is the case) and the source.
5. No order size calculation, risk limits or stop rules. The trading backend is paper only and uses a fixed example quantity.
6. No performance claims and no recommendations. A trading rule is always a "toy example, not a strategy".
7. No data files in the repository. Examples fetch data when they run; tests and fixtures use synthetic data. Outputs are never committed.
8. Notebooks are saved without outputs. Dependencies are pinned.

Checks in CI (offline, no key): `node tools/validate-examples.mjs`, `node tools/validate-notebooks.mjs`, `node tools/ci/wording-check.mjs`, `FINUTIES_MODE=fixtures python tools/ci/run-notebooks.py` (runs every notebook top to bottom on the fixtures) and `python -m pytest tests`.

Educational example. FinUties is not a broker and does not give investment advice.
