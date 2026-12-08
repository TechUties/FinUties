# 02 · Statistics

**Goal:** compute the textbook statistics of financial time series on raw data you fetch yourself.

**What you learn**

- daily log returns and why they add up over time;
- volatility two ways: a rolling 21-day window (equal weights) and EWMA with λ = 0.94 (recent days count more), both annualised with √252;
- z-scores against a rolling window (how unusual is this week compared with the last 26 weeks);
- rolling correlation (63 days) and why one full-sample number hides changes;
- bootstrap confidence intervals: how uncertain a mean or a volatility estimate really is.

| File | What it does | Route |
| --- | --- | --- |
| `stats_tools.py` | The methods above in plain Python (standard library only) | none |
| `volatility.py` | Rolling and EWMA volatility of one daily series (Brent spot by default) | `GET /api/v1/economics/eia-series` |
| `rolling_correlation.py` | 63-day correlation of two daily series (Brent and WTI by default) | `GET /api/v1/economics/eia-series` |
| `bootstrap_ci.py` | 95% intervals for mean return and volatility | `GET /api/v1/economics/eia-series` |
| `notebooks/cot_positioning_zscore.ipynb` | Wheat COT net positioning, a 26-week z-score and a positioning band (`crowded_long`, `neutral`, `crowded_short`) | `GET /api/v1/cftc/legacy_futures-facts` |
| `notebooks/brent_returns_volatility.ipynb` | Brent spot price, monthly returns, 12-month volatility | `GET /api/v1/economics/eia-series` |
| `notebooks/cpi_trend_momentum.ipynb` | US CPI with EWMA(12) trend and 12-month change | `GET /api/v1/economics/bls-series` |
| `notebooks/holdings_concentration.ipynb` | 13F top holdings and top-5 concentration | `GET /api/v1/holdings/top-companies` |
| `notebooks/wti_volatility_levels.ipynb` | WTI rolling and EWMA volatility with terciles of its own history | `GET /api/v1/economics/eia-series` |

The series (`PET.RBRTE.D` Brent, `PET.RWTC.D` WTI, both EIA daily spot prices in USD per barrel) are examples; any daily `series_id` of the route works. All settings are textbook defaults explained in the code.

**Key:** a free account key is enough. Set `FINUTIES_API_KEY` (or `examples/.env`). `FINUTIES_MODE=fixtures` runs everything on synthetic data without a key.

**Run**

```bash
python examples/02-statistics/volatility.py
python examples/02-statistics/rolling_correlation.py PET.RBRTE.D PET.RWTC.D
python examples/02-statistics/bootstrap_ci.py PET.RWTC.D
pip install -r examples/requirements.txt && jupyter lab examples/02-statistics/notebooks/
```

Offline tests with synthetic data: `python -m pytest tests/test_statistics.py`.

Educational example. FinUties is not a broker and does not give investment advice.
