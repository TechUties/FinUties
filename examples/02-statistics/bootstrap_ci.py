# finuties-example:
#   question: How sure can we be about the mean return and the volatility of a price series?
#   routes: /api/v1/economics/eia-series
#   key: free
#   level: advanced
#   runtime: about 2 s
"""Bootstrap confidence intervals for the mean daily log return and the annualised volatility.

    python examples/02-statistics/bootstrap_ci.py               # Brent spot price
    python examples/02-statistics/bootstrap_ci.py PET.RWTC.D    # WTI spot price

Route: GET /api/v1/economics/eia-series?series_id=PET.RBRTE.D&limit=500
"""
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from finuties_client import FinUtiesClient, run_cli  # noqa: E402
from series_data import BRENT, series_values  # noqa: E402
from stats_tools import TRADING_DAYS, bootstrap_ci, log_returns  # noqa: E402


def annual_vol(sample):
    return statistics.stdev(sample) * math.sqrt(TRADING_DAYS)


def main(series_id: str = BRENT) -> int:
    values = series_values(FinUtiesClient(), series_id)
    rets = log_returns([v for _, v in values])
    if len(rets) < 30:
        print(f"Only {len(rets)} returns; need at least 30.")
        return 1
    m, lo, hi = bootstrap_ci(rets, statistics.fmean)
    v, vlo, vhi = bootstrap_ci(rets, annual_vol)
    print(f"{series_id}: {len(rets)} daily returns, {values[0][0]} .. {values[-1][0]}")
    print(f"mean daily log return  {m:+.4%}   95% CI [{lo:+.4%}, {hi:+.4%}]")
    print(f"annualised volatility  {v:.2%}     95% CI [{vlo:.2%}, {vhi:.2%}]")
    print("The mean is far less certain than the volatility: two years of data say little about it.")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main, *sys.argv[1:2]))
