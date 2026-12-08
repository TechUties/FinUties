# Contributing to FinUties Research

Thanks for helping. This repository is the open part of FinUties, built and maintained by [TechUties](https://www.techuties.com): examples, dataset notes and research questions on public market data. The FinUties platform itself (data collection, API server, analytics) and the Terminal ([terminal.finuties.com](https://terminal.finuties.com)) are hosted services and not part of this repository.

## Three ways to help

### 1. Fix an example

Something is wrong, unclear or out of date: a broken call, a confusing explanation, a number that does not match its source.

- Small fix: open a pull request straight away.
- Not sure what is wrong: open a [bug report](https://github.com/TechUties/FinUties/issues/new?template=bug_report.yml) with the steps and the output (without your key).

### 2. Add an example

Start from the template: [`examples/_template/`](examples/_template/) has a runnable `example.py` and the checklist. Every example answers **one question** and starts with a short front matter (question, routes, key, level, runtime) that the [catalogue](examples/README.md#catalogue) is built from. Want to check the idea first? Open an [example request](https://github.com/TechUties/FinUties/issues/new?template=example_request.yml).

### 3. Propose a research question

A question you would like answered from public market data, even if you do not want to write the code: open a [research question](https://github.com/TechUties/FinUties/issues/new?template=research_question.yml). Good questions name the dataset, the period and what would change your mind. We turn the ones that fit into examples and link them back.

## What stays out of this repository

These rules keep the repository useful and safe for everyone:

- **No keys or personal data.** Read your key from `FINUTIES_API_KEY`; never put a key, an account e-mail or a screenshot with a key in code, notebooks, outputs, issues or pull requests. Commit only `.env.example`.
- **Public routes only.** Examples use the routes in [`examples/routes.txt`](examples/routes.txt): routes that need no key and raw data a free account key can read. No paid analytics, no undocumented routes, no server-side code, data-gathering jobs or scrapers (suggest a new data source in an issue instead).
- **No data files.** Examples fetch data when they run; tests use synthetic fixtures.
- **No trading calls.** No recommendations, no performance claims, no rule presented as profitable. A trading rule is always labelled "toy example, not a strategy", and trading examples run on the paper simulator, never on a live account.
- **No sizing or risk advice.** No logic that decides how much to trade or sets risk limits for someone.

## Rules for examples

- A free FinUties account key is enough to run it, and `FINUTIES_MODE=fixtures` runs it offline.
- Explain the method and its settings. Use textbook settings and say why.
- Every call prints a provenance line (the shared client in [`examples/_shared/`](examples/_shared/) does it).
- Save notebooks without outputs.
- End the folder README with: "Educational example. FinUties is not a broker and does not give investment advice."

## Before you open a pull request

```bash
python -m pip install -r examples/requirements.txt -r examples/requirements-dev.txt
node tools/catalogue.mjs                 # rebuild the catalogue from the front matter
node tools/validate-examples.mjs
node tools/validate-notebooks.mjs
node tools/ci/wording-check.mjs
python -m pytest tests
node --test tests/js/*.test.mjs
```

CI runs the same checks, plus a secrets scan, a commit and text check, and the public boundary check.

## Sign your commits (DCO)

We use the [Developer Certificate of Origin](https://developercertificate.org/). Add a sign-off line to every commit:

```bash
git commit -s -m "Examples: add rolling correlation"
```

By signing off you certify the DCO: you wrote the change or have the right to submit it under this repository's licence, the Apache License 2.0.

## How your change lands

Our maintainers review your pull request here. Accepted changes are merged through our release process, which may land your change in a TechUties pull request. We link it from your pull request, which stays the public record of your contribution.

## Contact

Questions about contributing that do not fit an issue: hello@finuties.com.

## Security problems

Please do not report security issues in public. See [SECURITY.md](SECURITY.md) or write to security@finuties.com.

## Licence

This repository is licensed under the [Apache License 2.0](LICENSE) (see also [NOTICE](NOTICE)). By contributing you agree that your contribution is licensed under the same licence (inbound = outbound, section 5 of the licence). We do not ask for a CLA; the DCO sign-off is enough.

Dependencies you add must use a licence compatible with Apache-2.0 (for example MIT, BSD, ISC or Apache-2.0). We do not accept GPL or AGPL code.

---

FinUties is a product of [TechUties](https://www.techuties.com). FinUties and TechUties names and logos are trademarks of TechUties and are not covered by the licence.
