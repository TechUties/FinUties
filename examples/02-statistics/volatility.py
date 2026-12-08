# finuties-example:
#   question: How does rolling volatility compare with EWMA volatility on Brent?
#   routes: /api/v1/economics/eia-series
#   key: free
#   level: intermediate
#   runtime: under 1 s
"""Rolling and EWMA volatility of one daily series' log returns.

    python examples/02-statistics/volatility.py               # Brent spot price (EIA PET.RBRTE.D)
    python examples/02-statistics/volatility.py PET.RWTC.D    # WTI spot price

Route: GET /api/v1/economics/eia-series?series_id=PET.RBRTE.D&limit=500
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from finuties_client import FinUtiesClient, run_cli  # noqa: E402
from series_data import BRENT, series_values  # noqa: E402
from stats_tools import ewma_volatility, log_returns, rolling_volatility  # noqa: E402


def main(series_id: str = BRENT) -> int:
    values = series_values(FinUtiesClient(), series_id)
    if len(values) < 30:
        print(f"Only {len(values)} days for {series_id}; need at least 30.")
        return 1
    days = [d for d, _ in values][1:]
    rets = log_returns([v for _, v in values])
    roll = rolling_volatility(rets, window=21)
    ewma = ewma_volatility(rets, lam=0.94)
    print(f"{series_id}: {len(values)} days, {values[0][0]} .. {values[-1][0]}")
    print("date        21d vol   EWMA vol   (annualised)")
    for d, r, e in list(zip(days, roll, ewma))[-10:]:
        print(f"{d}  {r:7.2%}   {e:7.2%}")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main, *sys.argv[1:2]))
