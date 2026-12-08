# 03 · Mathematics

**Goal:** get the arithmetic of returns and risk right before you build anything on top of it.

**What you learn**

- simple vs log returns, why simple returns multiply and log returns add, and why +50% then −50% is a loss;
- arithmetic vs geometric mean, compounding, annualising returns and volatility, CAGR;
- drawdown and maximum drawdown, and how much gain a loss needs to recover;
- Sharpe and Sortino ratios with their pitfalls, and multiple testing: the best of 100 random series looks good by chance (Bonferroni and Holm corrections);
- Monte Carlo price paths with geometric Brownian motion, and what such a model leaves out;
- time zones and daylight saving time when you line up series from New York and Frankfurt.

| File | Topic | Route |
| --- | --- | --- |
| `returns.py` | Simple vs log returns, compounding, annualising | none, or `GET /api/v1/economics/eia-series` with `--live` |
| `drawdown.py` | Drawdown and maximum drawdown | none, or `GET /api/v1/economics/eia-series` with `--live` |
| `ratios.py` | Sharpe, Sortino, multiple testing | none (synthetic data) |
| `monte_carlo.py` | GBM price paths and quantiles | none (synthetic data) |
| `timezones_dst.py` | Aligning markets across time zones and DST | none |

Settings such as 252 trading days, λ, μ and σ are illustrative textbook values, explained in the code.

**Key:** only the `--live` modes call the API (daily Brent spot prices from the EIA); a free account key is enough (`FINUTIES_API_KEY`).

**Run**

```bash
python examples/03-mathematics/returns.py
python examples/03-mathematics/returns.py --live
python examples/03-mathematics/drawdown.py
python examples/03-mathematics/ratios.py
python examples/03-mathematics/monte_carlo.py
python examples/03-mathematics/timezones_dst.py
```

Standard library only (on Windows also `pip install tzdata` for the time-zone database). Offline tests: `python -m pytest tests/test_mathematics.py`.

Educational example. FinUties is not a broker and does not give investment advice.
