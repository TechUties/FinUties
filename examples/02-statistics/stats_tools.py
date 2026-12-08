"""Textbook statistics for return series, written out in plain Python so every step is visible.

All functions take plain lists of floats and return lists or floats. `None` marks positions
where a rolling window is not full yet.
"""
from __future__ import annotations

import math
import random
import statistics
from typing import Callable, Sequence

TRADING_DAYS = 252  # common convention for daily data; use 52 for weekly, 12 for monthly


def log_returns(prices: Sequence[float]) -> list[float]:
    """r_t = ln(P_t / P_{t-1}). One value fewer than prices."""
    return [math.log(b / a) for a, b in zip(prices, prices[1:])]


def rolling(values: Sequence[float], window: int, fn: Callable[[Sequence[float]], float]) -> list[float | None]:
    """Apply `fn` to each full window; None until the first window is full."""
    if window < 1:
        raise ValueError("window must be >= 1")
    return [None if i + 1 < window else fn(values[i + 1 - window:i + 1]) for i in range(len(values))]


def rolling_volatility(returns: Sequence[float], window: int = 21, periods_per_year: int = TRADING_DAYS) -> list[float | None]:
    """Sample standard deviation over the last `window` returns, annualised with sqrt(periods).

    21 trading days is about one month, a common textbook window.
    """
    scale = math.sqrt(periods_per_year)
    return [None if v is None else v * scale for v in rolling(returns, window, statistics.stdev)]


def ewma_volatility(returns: Sequence[float], lam: float = 0.94, periods_per_year: int = TRADING_DAYS) -> list[float]:
    """Exponentially weighted volatility: s2_t = lam * s2_{t-1} + (1 - lam) * r_t^2.

    lam = 0.94 is the classic RiskMetrics setting for daily data. Seeded with the first squared return.
    """
    if not 0 < lam < 1:
        raise ValueError("lam must be between 0 and 1")
    out, var = [], None
    for r in returns:
        var = r * r if var is None else lam * var + (1 - lam) * r * r
        out.append(math.sqrt(var * periods_per_year))
    return out


def rolling_zscore(values: Sequence[float], window: int = 26) -> list[float | None]:
    """(x_t - mean of window) / stdev of window. 26 weeks = half a year of weekly data."""
    out: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < window:
            out.append(None)
            continue
        w = values[i + 1 - window:i + 1]
        sd = statistics.stdev(w)
        out.append(None if sd == 0 else (values[i] - statistics.fmean(w)) / sd)
    return out


def correlation(x: Sequence[float], y: Sequence[float]) -> float:
    """Pearson correlation of two equally long series."""
    if len(x) != len(y) or len(x) < 2:
        raise ValueError("need two series of equal length >= 2")
    return statistics.correlation(x, y)


def rolling_correlation(x: Sequence[float], y: Sequence[float], window: int = 63) -> list[float | None]:
    """Pearson correlation over the last `window` points (63 trading days = about a quarter)."""
    if len(x) != len(y):
        raise ValueError("series must be aligned and of equal length")
    return [None if i + 1 < window else correlation(x[i + 1 - window:i + 1], y[i + 1 - window:i + 1])
            for i in range(len(x))]


def align(a: Sequence[tuple[str, float]], b: Sequence[tuple[str, float]]) -> tuple[list[str], list[float], list[float]]:
    """Keep only dates present in both (date, value) series, in date order."""
    da, db = dict(a), dict(b)
    days = sorted(set(da) & set(db))
    return days, [da[d] for d in days], [db[d] for d in days]


def bootstrap_ci(sample: Sequence[float], stat: Callable[[Sequence[float]], float] = statistics.fmean,
                 n_resamples: int = 2000, confidence: float = 0.95, seed: int = 7) -> tuple[float, float, float]:
    """Percentile bootstrap: (estimate, lower, upper).

    Resample the data with replacement, recompute the statistic, take the middle `confidence`
    share of the results. Assumes independent observations; for strongly autocorrelated data
    use a block bootstrap instead. A fixed seed makes the result repeatable.
    """
    if len(sample) < 2:
        raise ValueError("need at least two observations")
    rng = random.Random(seed)
    n = len(sample)
    stats_ = sorted(stat([sample[rng.randrange(n)] for _ in range(n)]) for _ in range(n_resamples))
    tail = (1 - confidence) / 2
    lo = stats_[int(math.floor(tail * (n_resamples - 1)))]
    hi = stats_[int(math.ceil((1 - tail) * (n_resamples - 1)))]
    return stat(sample), lo, hi
