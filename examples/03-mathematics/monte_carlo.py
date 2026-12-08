# finuties-example:
#   question: What range of outcomes does a simple random price model produce?
#   routes: none
#   key: none
#   level: intermediate
#   runtime: under 1 s
"""Monte Carlo price paths with geometric Brownian motion (GBM).

    python examples/03-mathematics/monte_carlo.py

dS = mu * S dt + sigma * S dW, simulated exactly in log space:
S_{t+1} = S_t * exp((mu - sigma^2 / 2) * dt + sigma * sqrt(dt) * Z),  Z ~ N(0, 1).

A model of uncertainty, not a forecast. Real prices have fat tails and volatility clusters,
which GBM does not. No key needed.
"""
from __future__ import annotations

import math
import random
import statistics
import sys


def gbm_paths(s0: float, mu: float, sigma: float, days: int, n_paths: int,
              periods_per_year: int = 252, seed: int = 42) -> list[list[float]]:
    rng = random.Random(seed)
    dt = 1 / periods_per_year
    drift = (mu - 0.5 * sigma * sigma) * dt
    shock = sigma * math.sqrt(dt)
    paths = []
    for _ in range(n_paths):
        s, path = s0, [s0]
        for _ in range(days):
            s *= math.exp(drift + shock * rng.gauss(0.0, 1.0))
            path.append(s)
        paths.append(path)
    return paths


def quantile(values: list[float], q: float) -> float:
    return statistics.quantiles(values, n=1000, method="inclusive")[max(0, min(998, round(q * 1000) - 1))]


def main() -> int:
    s0, mu, sigma, days, n = 100.0, 0.05, 0.20, 252, 2000
    ends = [p[-1] for p in gbm_paths(s0, mu, sigma, days, n)]
    print(f"{n} paths, one year, start {s0}, mu {mu:.0%}, sigma {sigma:.0%} (illustrative settings)")
    print(f"mean end value {statistics.fmean(ends):.1f} (theory {s0 * math.exp(mu):.1f})")
    print(f"median end value {statistics.median(ends):.1f} (theory {s0 * math.exp(mu - sigma**2 / 2):.1f})")
    print(f"5% / 95% quantiles: {quantile(ends, 0.05):.1f} / {quantile(ends, 0.95):.1f}")
    print(f"share of paths below the start: {sum(e < s0 for e in ends) / n:.1%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
