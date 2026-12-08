# FinUties Research

Examples, dataset notes and research questions on public market data: filings, ownership, positioning, rates, economics and calendars. Every example answers one question with raw data from the [FinUties API](https://www.finuties.com/?ref=github) and a textbook method you can read line by line.

**What this is:** small, tested examples in Python, TypeScript, curl and notebooks; a catalogue of the questions they answer; offline fixtures so everything runs without a key or network.

**What this is not:** a trading system, a source of recommendations or a copy of the FinUties platform. The API server, the data collection and the [Terminal](https://terminal.finuties.com/?ref=github) are hosted by FinUties and are not in this repository.

**Not a broker. Not investment advice.** Educational examples on public data.

Contact: [hello@finuties.com](mailto:hello@finuties.com). Security problems: [SECURITY.md](SECURITY.md).

## Three ways in

1. **No key.** Run the [quickstart](quickstart/) (its first call needs nothing), then open the [start-without-a-key notebook](examples/00-basics/00_start_without_a_key.ipynb): what the API knows and how fresh it is.
2. **Free key.** Get a free account ([waitlist](https://www.finuties.com/register/?ref=github)), run the quickstart again for the second call, then pick from the [catalogue](examples/README.md#catalogue): 27 examples from first steps to statistics.
3. **MCP.** Add [one config block](quickstart/README.md#connect-an-ai-assistant-mcp) to your MCP client and ask your AI assistant about the same data, with the same free key.

## 60-second quickstart

```bash
git clone https://github.com/TechUties/FinUties.git && cd FinUties

# 1. No key: the market brief
python quickstart/quickstart.py

# 2. Free key (never put it in code)
export FINUTIES_API_KEY=...
python quickstart/quickstart.py
```

The second run adds three rows of weekly wheat positioning (CFTC Commitments of Traders). The same two calls in [curl](quickstart/quickstart.sh), [TypeScript](quickstart/quickstart.ts) and [MCP](quickstart/mcp.py). No network? `FINUTIES_MODE=fixtures` runs every example on synthetic sample answers.

## What you can find out

A few questions from the [catalogue](examples/README.md#catalogue):

- Is this week's wheat positioning unusual compared with its own history? ([notebook](examples/02-statistics/notebooks/cot_positioning_zscore.ipynb))
- Is WTI volatility low, middle or high compared with its own past? ([notebook](examples/02-statistics/notebooks/wti_volatility_levels.ipynb))
- How concentrated is the value reported in 13F holdings? ([notebook](examples/02-statistics/notebooks/holdings_concentration.ipynb))
- How sure can we be about the mean return and the volatility of a price series? ([script](examples/02-statistics/bootstrap_ci.py))
- Why do Sharpe and Sortino ratios mislead after many tests? ([script](examples/03-mathematics/ratios.py))

Every call prints a provenance line (path, pull time, `as_of`, row count, source), so any number here can be checked by running the same query again. Where each dataset comes from and how to credit it: [SOURCES.md](examples/SOURCES.md). What works with and without a key, limits and key safety: [ACCESS.md](examples/ACCESS.md).

## Contribute

Fix an example, add one from the template, or propose a research question: [CONTRIBUTING.md](CONTRIBUTING.md). Issue forms: [example request](https://github.com/TechUties/FinUties/issues/new?template=example_request.yml), [research question](https://github.com/TechUties/FinUties/issues/new?template=research_question.yml).

CI runs on every pull request, offline and without a key: a secrets scan, commit and text checks, the public boundary check, and the example checks (routes, wording, catalogue, every notebook and script on fixtures, offline tests). The commands are in [CONTRIBUTING.md](CONTRIBUTING.md#before-you-open-a-pull-request).

## Terminal

The FinUties Terminal is hosted at [terminal.finuties.com](https://terminal.finuties.com/?ref=github). The community snapshot that lived in this repository until 8 December 2026 is still in its history, but it is not maintained.

## Support and licence

Contact: hello@finuties.com. Support here is best effort: we aim to answer issues within a week. Account, plan, billing and data access questions go to [finuties.com](https://www.finuties.com/?ref=github). Security problems: [SECURITY.md](SECURITY.md). Code of conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

Apache License 2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). Contributions are accepted under the same licence with a DCO sign-off.

---

FinUties is a product of [TechUties](https://www.techuties.com). FinUties and TechUties names and logos are trademarks of TechUties and are not covered by the licence.

Educational example. FinUties is not a broker and does not give investment advice.
