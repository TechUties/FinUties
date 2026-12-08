# finuties-example:
#   question: How stable is the Brent/WTI correlation over time?
#   routes: /api/v1/economics/eia-series
#   key: free
#   level: intermediate
#   runtime: under 1 s
"""Rolling 63-day correlation of daily log returns between two series.

    python examples/02-statistics/rolling_correlation.py                          # Brent vs WTI
    python examples/02-statistics/rolling_correlation.py PET.RBRTE.D PET.RWTC.D

Route: GET /api/v1/economics/eia-series?series_id=<ID>&limit=500 (once per series)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from finuties_client import FinUtiesClient, run_cli  # noqa: E402
from series_data import BRENT, WTI, series_values  # noqa: E402
from stats_tools import align, correlation, log_returns, rolling_correlation  # noqa: E402


def main(a: str = BRENT, b: str = WTI) -> int:
    client = FinUtiesClient()
    days, pa, pb = align(series_values(client, a), series_values(client, b))
    if len(days) < 70:
        print(f"Only {len(days)} common days; need at least 70.")
        return 1
    ra, rb = log_returns(pa), log_returns(pb)
    roll = rolling_correlation(ra, rb, window=63)
    print(f"{a} vs {b}: {len(days)} common days; full-sample correlation {correlation(ra, rb):+.2f}")
    for d, c in list(zip(days[1:], roll))[-10:]:
        print(f"{d}  63d correlation {c:+.2f}")
    print("Correlation changes over time; one number for the whole sample hides that.")
    return 0


if __name__ == "__main__":
    sys.exit(run_cli(main, *sys.argv[1:3]))
