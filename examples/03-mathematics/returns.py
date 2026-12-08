# finuties-example:
#   question: When do simple and log returns differ, and how do they compound and annualise?
#   routes: /api/v1/economics/eia-series
#   key: optional
#   level: intermediate
#   runtime: under 1 s
"""Simple vs log returns, compounding and annualising.

    python examples/03-mathematics/returns.py            # synthetic numbers, no key needed
    python examples/03-mathematics/returns.py --live     # the same on daily Brent spot prices (EIA)

Route (only with --live): GET /api/v1/economics/eia-series?series_id=PET.RBRTE.D
"""
from __future__ import annotations

import math
import statistics
import sys
from pathlib import Path
from typing import Sequence


def simple_returns(prices: Sequence[float]) -> list[float]:
    """R_t = P_t / P_{t-1} - 1"""
    return [b / a - 1 for a, b in zip(prices, prices[1:])]


def log_returns(prices: Sequence[float]) -> list[float]:
    """r_t = ln(P_t / P_{t-1}) = ln(1 + R_t)"""
    return [math.log(b / a) for a, b in zip(prices, prices[1:])]


def simple_to_log(r: float) -> float:
    return math.log1p(r)


def log_to_simple(r: float) -> float:
    return math.expm1(r)


def compound(simple: Sequence[float]) -> float:
    """Total simple return of a sequence: product of (1 + R_t) minus 1. Simple returns multiply."""
    total = 1.0
    for r in simple:
        total *= 1 + r
    return total - 1


def compound_log(logs: Sequence[float]) -> float:
    """Total simple return from log returns: log returns add, then convert once."""
    return math.expm1(math.fsum(logs))


def geometric_mean_return(simple: Sequence[float]) -> float:
    """The constant per-period return that gives the same end value."""
    return (1 + compound(simple)) ** (1 / len(simple)) - 1


def annualise_return(per_period: float, periods_per_year: int) -> float:
    """Compounded: (1 + r)^periods - 1. Use for a geometric per-period return."""
    return (1 + per_period) ** periods_per_year - 1


def annualise_volatility(per_period_std: float, periods_per_year: int) -> float:
    """sigma * sqrt(periods). Assumes independent returns; real returns are not quite."""
    return per_period_std * math.sqrt(periods_per_year)


def cagr(start_value: float, end_value: float, years: float) -> float:
    """Compound annual growth rate."""
    return (end_value / start_value) ** (1 / years) - 1


def demo(prices: Sequence[float], periods_per_year: int = 252) -> None:
    sr, lr = simple_returns(prices), log_returns(prices)
    print(f"periods: {len(sr)}")
    print(f"total return, compounding simple returns: {compound(sr):+.4%}")
    print(f"total return, summing log returns:        {compound_log(lr):+.4%}  (same number)")
    print(f"sum of simple returns (wrong):            {math.fsum(sr):+.4%}")
    print(f"arithmetic mean per period: {statistics.fmean(sr):+.5%}  geometric: {geometric_mean_return(sr):+.5%}")
    print(f"annualised volatility: {annualise_volatility(statistics.stdev(lr), periods_per_year):.2%}")


def main(argv: list[str]) -> int:
    print("+50% then -50% is not zero:", f"{compound([0.5, -0.5]):+.0%}")
    print(f"10% a year for 10 years: {annualise_return(0.10, 10):+.1%} in total, CAGR back: {cagr(100, 100 * 1.1**10, 10):.1%}")
    if argv[:1] == ["--live"]:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_shared" / "python"))
        from finuties_client import FinUtiesClient
        from series_data import BRENT, series_values
        series_id = argv[1] if len(argv) > 1 else BRENT
        demo([v for _, v in series_values(FinUtiesClient(), series_id)])
    else:
        demo([100, 102, 99, 101, 105, 103, 104, 108, 107, 110])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except RuntimeError as err:  # FinUtiesError from the --live mode
        print(f"error: {err}")
        sys.exit(1)
