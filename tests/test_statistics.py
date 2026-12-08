import math
import random
import statistics

import pytest

import stats_tools as st


def gbm(n=300, sigma=0.01, seed=1):
    rng, p, out = random.Random(seed), 100.0, [100.0]
    for _ in range(n):
        p *= math.exp(rng.gauss(0, sigma))
        out.append(p)
    return out


def test_log_returns_sum_to_total():
    prices = gbm()
    assert math.isclose(math.fsum(st.log_returns(prices)), math.log(prices[-1] / prices[0]), rel_tol=1e-9)


def test_rolling_volatility_matches_known_sigma():
    rets = st.log_returns(gbm(n=3000, sigma=0.01, seed=2))
    vol = [v for v in st.rolling_volatility(rets, window=252) if v is not None]
    assert vol and abs(statistics.fmean(vol) - 0.01 * math.sqrt(252)) < 0.02
    assert st.rolling_volatility(rets[:5], window=21) == [None] * 5


def test_ewma_volatility_reacts_to_a_shock():
    rets = [0.001] * 50 + [0.05] + [0.001] * 5
    ewma = st.ewma_volatility(rets, lam=0.94)
    assert ewma[50] > ewma[49] * 3
    assert ewma[-1] < ewma[50]
    with pytest.raises(ValueError):
        st.ewma_volatility(rets, lam=1.0)


def test_rolling_zscore():
    z = st.rolling_zscore([1.0] * 25 + [2.0], window=26)
    assert z[:25] == [None] * 25 and z[-1] > 4
    assert st.rolling_zscore([3.0] * 30, window=26)[-1] is None  # zero variance -> undefined


def test_correlation_and_rolling_correlation():
    x = st.log_returns(gbm(seed=3))
    assert math.isclose(st.correlation(x, x), 1.0)
    assert math.isclose(st.correlation(x, [-v for v in x]), -1.0)
    roll = st.rolling_correlation(x, x, window=63)
    assert roll[61] is None and math.isclose(roll[62], 1.0)
    with pytest.raises(ValueError):
        st.rolling_correlation(x, x[:-1])


def test_align_keeps_common_dates_in_order():
    days, a, b = st.align([("2026-01-02", 1.0), ("2026-01-05", 2.0), ("2026-01-06", 3.0)],
                          [("2026-01-06", 30.0), ("2026-01-02", 10.0)])
    assert days == ["2026-01-02", "2026-01-06"] and a == [1.0, 3.0] and b == [10.0, 30.0]


def test_bootstrap_ci_contains_estimate_and_is_repeatable():
    sample = [random.Random(4).gauss(0.5, 1) for _ in range(1)] + [random.Random(i).gauss(0.5, 1) for i in range(200)]
    est, lo, hi = st.bootstrap_ci(sample, n_resamples=500)
    assert lo < est < hi
    assert st.bootstrap_ci(sample, n_resamples=500) == (est, lo, hi)
    narrow = st.bootstrap_ci(sample, n_resamples=500, confidence=0.5)
    assert narrow[1] >= lo and narrow[2] <= hi
