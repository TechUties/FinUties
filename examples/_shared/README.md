# Shared client

Two tiny clients the other examples use, plus two helpers. Both clients read your key from `FINUTIES_API_KEY` and the API address from `FINUTIES_API_BASE` (optional, default `https://data.finuties.com`).

| File | Language | Dependencies |
| --- | --- | --- |
| `python/finuties_client.py` | Python 3.12 | none (standard library) |
| `js/finuties-client.mjs` | Node 22 | none (built-in `fetch`) |
| `python/series_data.py` | Python 3.12 | the client; one `*-series` route as `[(date, value)]` |
| `python/notebook_helpers.py` | Python 3.12 | pandas, numpy; rows as a DataFrame and plain data checks for the notebooks |

What the clients do:

- send the key as `Authorization: Bearer <key>`; routes that need no key are called with `auth=False` (Python) or `{ auth: false }` (JavaScript) and send no key;
- retry rate limits (`429`, honouring `Retry-After` up to 60 seconds) and temporary server errors (`502`, `503`, `504`) with exponential backoff, at most 3 times;
- turn every other error into a `FinUtiesError` with the HTTP status and a plain hint (for example 401 "The key is missing, wrong or expired", 402 "This route is not part of your plan", 403 "Your key is not allowed to read this route");
- page through list routes with `limit` and `offset` (`iter_pages` / `iterPages`, capped at 5 pages by default so a typo cannot pull a whole table);
- return rows from `{ "items": [...] }`, `{ "data": [...] }` or a bare list (`rows`);
- print a provenance line for every call (`print_provenance` / `provenance`): method, path and parameters, `pulled_at` (UTC), the `as_of` or `generated_at` the answer states, the row count (`empty`, or `partial` when the API holds more rows than were returned) and the source;
- with `FINUTIES_MODE=fixtures`, answer from the synthetic files in [`../_fixtures/`](../_fixtures/) instead of the API: no key, no network.

The Python client also reads a local `.env` file (nearest one up from the current folder, or `examples/.env`) if the variables are not set. Copy `examples/.env.example` to `examples/.env`; never commit `.env`.

Route: any route in [`../routes.txt`](../routes.txt). Key: none for public routes, a free account key for the rest.

Tests: `tests/test_shared_client.py`, `tests/test_fixtures_mode.py` and `tests/js/finuties-client.test.mjs` run offline.

Educational example. FinUties is not a broker and does not give investment advice.
