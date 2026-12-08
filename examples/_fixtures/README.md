# Fixtures (synthetic)

Sample answers for offline runs. With `FINUTIES_MODE=fixtures` the shared clients in [`../_shared/`](../_shared/) read these files instead of calling the API: no key, no network. CI runs every notebook this way.

- One file per API path: `/api/v1/economics/eia-series` → `api_v1_economics_eia_series.json`, `/` → `root.json`.
- Each file is `{"synthetic": true, "responses": [{"match": {...}, "status": 200, "body": ...}]}`. The first response whose `match` equals the query parameters wins; one without `match` is the default. `limit` and `offset` are applied like the API does.
- The field names and nesting follow the real answers. **Every number, date and name is generated** by [`make_fixtures.py`](make_fixtures.py) (fixed seeds, standard library only). No row is copied from a real source. Symbols such as `SYNA` and names such as `Synthetic Company A` are made up.
- Regenerate: `python examples/_fixtures/make_fixtures.py`.
- Add a path: add a function to `make_fixtures.py`, list the path in [`../routes.txt`](../routes.txt), regenerate.

Results you get in fixture mode say nothing about markets; every provenance line ends with `source=synthetic fixture`.

Educational example. FinUties is not a broker and does not give investment advice.
