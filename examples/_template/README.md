# Template for a new example

Copy [`example.py`](example.py) (or a notebook from [`02-statistics/notebooks/`](../02-statistics/notebooks/)) into the folder that fits, then work through the checklist. This folder is not part of the catalogue.

## Checklist

- [ ] One question, written as a question, in the front matter (`question:`). Plain words, no trading calls.
- [ ] `routes:` lists exactly the API paths the file calls, and each one is in [`routes.txt`](../routes.txt) (public routes and raw data a free key can read).
- [ ] `key:` is `none`, `optional` (runs without a key, does more with one) or `free`; `level:` is `beginner`, `intermediate` or `advanced`; `runtime:` is the offline run time.
- [ ] The key comes from `FINUTIES_API_KEY`, never from the code. Notebooks are saved without outputs.
- [ ] Every call prints a provenance line (the shared client does it for you).
- [ ] The method is a textbook one, its settings are explained, and the example makes no performance claim.
- [ ] It runs offline: `FINUTIES_MODE=fixtures python <your file>`. A new route needs a synthetic fixture in [`_fixtures/`](../_fixtures/).
- [ ] The folder README describes it and ends with the disclaimer line below.
- [ ] `node tools/catalogue.mjs` updates the catalogue; then run the checks in [CONTRIBUTING.md](../../CONTRIBUTING.md#before-you-open-a-pull-request).

Educational example. FinUties is not a broker and does not give investment advice.
