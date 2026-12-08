# FinUties

Public-market data for you: one REST and MCP API over filings, ownership, equities, positioning, rates, economics and calendar data.

This repository is the open part of FinUties. It holds **examples** that show how to work with the API: basics, API clients, statistics, mathematics and a paper-only trading backend. The hosted product is at [www.finuties.com](https://www.finuties.com) (API: [data.finuties.com](https://data.finuties.com), Terminal: [terminal.finuties.com](https://terminal.finuties.com)).

**Not a broker. Not investment advice.**

| Folder | What it is |
| --- | --- |
| `examples/` | Small, readable examples in Python, JavaScript/TypeScript and curl. See the overview below. |
| `tools/` | Checks for notebooks and examples (no secrets, documented routes only, disclaimer present). |
| `tests/` | Offline tests for the examples. They use synthetic data and never need a key. |

## Start without a key, then get a free key

You can start without a key: [`examples/00-basics/00_start_without_a_key.ipynb`](examples/00-basics/00_start_without_a_key.ipynb) shows what the API is, how fresh the data is, the recipes, resources, glossary and a plain-language overview of a few markets.

For data you need a free account key. Sign-up is currently a waitlist at [finuties.com/register](https://www.finuties.com/register/); when your account is open, copy your `fin_sk_...` key from Settings. A free key reads **raw data**: filings, ownership, equities, positioning, rates, economics and calendar (180 requests per minute, 20,000 per day). Analytics and the analysis assistant are part of paid plans and are not used anywhere in this repository. Details, limits and key safety: [examples/ACCESS.md](examples/ACCESS.md).

Keep your key in an environment variable or a local `.env` file. Never commit it.

## Terminal

The FinUties Terminal lives at [terminal.finuties.com](https://terminal.finuties.com).

This repository no longer carries a community copy of the Terminal. The snapshot that was here until 8 December 2026 is still in the history of this repository, but it is not maintained and gets no updates or fixes.

## Examples

Python 3.12 or Node 22. Every example reads your key from `FINUTIES_API_KEY` and, optionally, the API address from `FINUTIES_API_BASE` (default `https://data.finuties.com`). The first notebook needs no key; a free account key is enough for all the others.

```bash
pip install -r examples/requirements.txt
jupyter lab examples/00-basics/00_start_without_a_key.ipynb   # no key needed
export FINUTIES_API_KEY=fin_sk_...        # or: cp examples/.env.example examples/.env
python examples/00-basics/connect.py
```

Without a key and without network, `FINUTIES_MODE=fixtures` runs every notebook and script on synthetic sample answers from [`examples/_fixtures/`](examples/_fixtures/). Where each dataset comes from and how to credit it: [examples/SOURCES.md](examples/SOURCES.md).

| Folder | What you learn |
| --- | --- |
| [`examples/_shared/`](examples/_shared/) | A tiny Python and JavaScript client: key from the environment, retries, clear errors, paging. |
| [`examples/00-basics/`](examples/00-basics/) | Start without a key, check your key, first request, paging, errors and rate limits (Python, JavaScript, curl, two notebooks). |
| [`examples/01-api-clients/`](examples/01-api-clients/) | Calling the API from Python, TypeScript and curl, and connecting an MCP client. |
| [`examples/02-statistics/`](examples/02-statistics/) | Returns and volatility (rolling, EWMA), z-scores, rolling correlation, bootstrap confidence intervals, plus five study notebooks. |
| [`examples/03-mathematics/`](examples/03-mathematics/) | Simple vs log returns, compounding, annualising, drawdown, Sharpe and Sortino with their pitfalls, multiple testing, Monte Carlo paths, time zones and DST. |
| [`examples/04-trading-backend/`](examples/04-trading-backend/) | Paper only: order model, order state machine, paper broker simulator, a minimal loop with a toy rule, audit log. |

Run the offline checks (no key, no network):

```bash
python -m pip install -r examples/requirements.txt -r examples/requirements-dev.txt
python -m pytest tests
node --test tests/js/*.test.mjs
node tools/validate-examples.mjs
node tools/validate-notebooks.mjs
node tools/ci/wording-check.mjs
FINUTIES_MODE=fixtures python tools/ci/run-notebooks.py
FINUTIES_MODE=fixtures bash tools/ci/run-scripts.sh
```

### Replayable evidence

Trust here means **rerun the same query**. After each call the examples print one provenance line:

1. HTTP method and path (and query parameters)
2. Pull time (UTC) and any `as_of` / `generated_at` field the response returns
3. Row count; an empty or partial result is named, not smoothed
4. Source when the response names one (for example CFTC, BLS, SEC 13F), or `synthetic fixture` in fixture mode

## Status

| What | State |
| --- | --- |
| **Terminal** | Hosted at [terminal.finuties.com](https://terminal.finuties.com). Not in this repository. |
| **Examples** | Educational. In CI every notebook and script runs on synthetic fixtures, without a key or network. |
| **CI** | GitHub Actions on every push and pull request: a secrets scan; the example checks (routes, wording, notebooks, offline tests); a check that the Terminal stays hosted at terminal.finuties.com. |
| **Not in this repository** | The FinUties platform itself: data collection, API server, analytics, and the Terminal. Point the examples at the hosted API. |

## Support

Contact: hello@finuties.com. Support in this repository is best effort: we aim to answer issues within a week. Questions about your account, plan, billing or data access go to [finuties.com](https://www.finuties.com), not GitHub. Security problems: see [SECURITY.md](SECURITY.md). How to contribute: [CONTRIBUTING.md](CONTRIBUTING.md). Code of conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Licence

Apache License 2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). Contributions are accepted under the same licence with a DCO sign-off (see [CONTRIBUTING.md](CONTRIBUTING.md)).

---

FinUties is a product of [TechUties](https://www.techuties.com). [finuties.com](https://www.finuties.com)

FinUties and TechUties names and logos are trademarks of TechUties and are not covered by the licence.
