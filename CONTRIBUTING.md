# Contributing to FinUties

Thanks for helping. This repository is the open part of FinUties, built and maintained by [TechUties](https://www.techuties.com):

- `examples/`: how to connect to the FinUties API, plus basic, statistical, mathematical and trading-backend examples.

The FinUties platform itself (data collection, API server, analytics) and the Terminal ([terminal.finuties.com](https://terminal.finuties.com)) are not open source and are not part of this repository.

## What we welcome

- Bug fixes in the examples and the tools.
- New examples and clearer explanations in existing ones.
- Better docs.

## What we cannot accept

- Server-side code, data-gathering jobs or scrapers. Suggest a new data source in an issue instead.
- Anything that needs routes that are not in the public API documentation.
- Bundled data files. Examples fetch data when they run.
- Trading rules presented as profitable, performance claims, or buy and sell recommendations.
- Code that places orders on a live trading account. Trading examples run on the paper simulator.
- Logic that decides how much to trade, or risk limits, presented as advice.

## Rules for examples

- Read your key from the `FINUTIES_API_KEY` environment variable (and the address from `FINUTIES_API_BASE` if you need another one). Never put a key in code, notebooks or outputs. Commit only `.env.example`.
- A free FinUties account key must be enough to run it.
- Explain the method and its settings. Use textbook settings and say why.
- Label any trading rule as "toy example, not a strategy".
- Save notebooks without outputs.
- End the example README with: "Educational example. FinUties is not a broker and does not give investment advice."
- Tests run offline on synthetic data.

## Before you open a pull request

```bash
node tools/validate-notebooks.mjs
node tools/validate-examples.mjs
python -m pip install -r examples/requirements-dev.txt
python -m pytest tests
node --test tests/js/*.test.mjs
```

## Sign your commits (DCO)

We use the [Developer Certificate of Origin](https://developercertificate.org/). Add a sign-off line to every commit:

```bash
git commit -s -m "Examples: add rolling correlation"
```

By signing off you certify the DCO: you wrote the change or have the right to submit it under this repository's licence, the Apache License 2.0.

## How your change lands

Our maintainers review your pull request here. Accepted changes are merged through our release process, which may land your change in a TechUties pull request that keeps you as co-author. We will link it from your pull request.

## Contact

Questions about contributing that do not fit an issue: hello@finuties.com.

## Security problems

Please do not report security issues in public. See [SECURITY.md](SECURITY.md) or write to security@finuties.com.

## Licence

This repository is licensed under the [Apache License 2.0](LICENSE) (see also [NOTICE](NOTICE)). By contributing you agree that your contribution is licensed under the same licence (inbound = outbound, section 5 of the licence). We do not ask for a CLA; the DCO sign-off is enough.

Dependencies you add must use a licence compatible with Apache-2.0 (for example MIT, BSD, ISC or Apache-2.0). We do not accept GPL or AGPL code.

---

FinUties is a product of [TechUties](https://www.techuties.com). FinUties and TechUties names and logos are trademarks of TechUties and are not covered by the licence.
