# finuties-example:
#   question: Why do Sharpe and Sortino ratios mislead after many tests?
#   routes: none
#   key: none
#   level: advanced
#   runtime: under 1 s
"""Sharpe and Sortino ratios, their pitfalls, and why testing many ideas inflates the best one.

    python examples/03-mathematics/ratios.py

Everything here runs on synthetic random returns. No key needed.
"""
from __future__ import annotations

import math
import random
import statistics
import sys
from typing import Sequence


def sharpe_ratio(returns: Sequence[float], risk_free_per_period: float = 0.0, periods_per_year: int = 252) -> float:
    """Annualised Sharpe: mean excess return / stdev of returns * sqrt(periods)."""
    excess = [r - risk_free_per_period for r in returns]
    sd = statistics.stdev(excess)
    return 0.0 if sd == 0 else statistics.fmean(excess) / sd * math.sqrt(periods_per_year)


def downside_deviation(returns: Sequence[float], target: float = 0.0) -> float:
    """sqrt(mean(min(r - target, 0)^2)) over ALL periods (not only the negative ones)."""
    return math.sqrt(statistics.fmean([min(r - target, 0.0) ** 2 for r in returns]))


def sortino_ratio(returns: Sequence[float], target: float = 0.0, periods_per_year: int = 252) -> float:
    """Annualised Sortino: mean excess over target / downside deviation * sqrt(periods)."""
    dd = downside_deviation(returns, target)
    return math.inf if dd == 0 else statistics.fmean([r - target for r in returns]) / dd * math.sqrt(periods_per_year)


def sharpe_p_value(sharpe_annual: float, n_periods: int, periods_per_year: int = 252) -> float:
    """One-sided p-value for 'true Sharpe > 0', normal approximation (iid returns).

    t = per-period Sharpe * sqrt(n). Rough, but enough to show the multiple-testing problem.
    """
    t = sharpe_annual / math.sqrt(periods_per_year) * math.sqrt(n_periods)
    return 0.5 * math.erfc(t / math.sqrt(2))


def bonferroni(p_values: Sequence[float]) -> list[float]:
    m = len(p_values)
    return [min(1.0, p * m) for p in p_values]


def holm(p_values: Sequence[float]) -> list[float]:
    """Holm step-down adjusted p-values (controls the family-wise error, less strict than Bonferroni)."""
    m = len(p_values)
    order = sorted(range(m), key=p_values.__getitem__)
    adjusted, running = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted


def noise_returns(n: int, seed: int, sigma: float = 0.01) -> list[float]:
    rng = random.Random(seed)
    return [rng.gauss(0.0, sigma) for _ in range(n)]


def main() -> int:
    n_days, n_trials = 504, 100   # two years of daily data, 100 random "ideas"
    sharpes = [sharpe_ratio(noise_returns(n_days, seed)) for seed in range(n_trials)]
    best = max(range(n_trials), key=sharpes.__getitem__)
    p = [sharpe_p_value(s, n_days) for s in sharpes]
    print(f"{n_trials} series of pure noise (true Sharpe = 0), {n_days} days each")
    print(f"best Sharpe found: {sharpes[best]:.2f}   raw p-value {p[best]:.4f}")
    print(f"after Bonferroni: {bonferroni(p)[best]:.3f}   after Holm: {holm(p)[best]:.3f}")
    print("A high best-of-many Sharpe is expected by chance. Count every idea you tried.")
    print()
    print("Pitfalls: Sharpe treats upside and downside swings alike; it assumes returns are roughly")
    print("independent and normal; annualising with sqrt(252) overstates it when returns are")
    print("autocorrelated; short samples give very wide error bars.")
    r = noise_returns(n_days, 1)
    print(f"example series: Sharpe {sharpe_ratio(r):+.2f}, Sortino {sortino_ratio(r):+.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
