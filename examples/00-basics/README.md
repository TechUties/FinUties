# 00 · Basics

**Goal:** look at the FinUties API without a key, then connect with your key, make a first request, page through a longer result, and handle errors and rate limits.

**What you learn**

- what you can read without a key: what the API is, whether it is up, how fresh the data is, recipes, resources, the glossary and the plain-language overview (`/api/v2`);
- where the key goes (`FINUTIES_API_KEY`, sent as `Authorization: Bearer <key>`) and how to point at another address (`FINUTIES_API_BASE`);
- how list routes return rows (`{"items": [...]}`) and how `limit` and `offset` page through them;
- what 401, 402, 403, 404 and 429 mean and which ones are worth retrying;
- how to print a provenance line for every call (method, path, parameters, pull time, `as_of`, row count, source).

| File | What it does | Key | Routes |
| --- | --- | --- | --- |
| `00_start_without_a_key.ipynb` | Start here: everything you can read without a key; the last part uses your key if you have one | none (optional) | `GET /`, `GET /health`, data freshness, `GET /api/v1/recipes`, `GET /api/v1/resources`, `GET /api/v1/knowledge/glossary`, `GET /api/v2/brief`, `GET /api/v2/instruments`, `GET /api/v2/explain/{code}` |
| `01_start_with_your_key.ipynb` | Key check, recipes, one small positioning query | free | `GET /api/v1/auth/me`, `GET /api/v1/recipes`, `GET /api/v1/cftc/legacy_futures-facts` |
| `connect.py` | Health check, key check, rate-limit headers | free | `GET /health`, `GET /api/v1/auth/me` |
| `first_request.py` | Five rows of wheat positioning (CFTC COT) | free | `GET /api/v1/cftc/legacy_futures-facts` |
| `paging.py` | Three pages of US CPI rows | free | `GET /api/v1/economics/bls-series` |
| `errors_and_rate_limits.py` | Missing key, a 404 on purpose, rate-limit headers | free | `GET /api/v1/cftc/legacy_futures-facts` |
| `basics.mjs` | The scripts above in JavaScript (Node 22) | free | same |
| `curl.sh` | The scripts above with curl | free | same |

**Key:** none for the first notebook. For the rest a free account key is enough; see [../ACCESS.md](../ACCESS.md).

**Run**

```bash
pip install -r examples/requirements.txt
jupyter lab examples/00-basics/00_start_without_a_key.ipynb   # no key needed

export FINUTIES_API_KEY=...            # or: cp examples/.env.example examples/.env
python examples/00-basics/connect.py
python examples/00-basics/first_request.py
python examples/00-basics/paging.py
python examples/00-basics/errors_and_rate_limits.py
node examples/00-basics/basics.mjs
bash examples/00-basics/curl.sh
```

The Python scripts use only the standard library. `FINUTIES_MODE=fixtures` runs the notebooks and the Python and JavaScript scripts on synthetic data without a key or network (`curl.sh` always calls the API).

Educational example. FinUties is not a broker and does not give investment advice.
