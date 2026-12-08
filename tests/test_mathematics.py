import math
from datetime import date, datetime, time, timezone

import pytest

import drawdown
import monte_carlo
import ratios
import returns
import timezones_dst as tz


def test_simple_vs_log_returns_and_compounding():
    prices = [100, 150, 75]
    sr, lr = returns.simple_returns(prices), returns.log_returns(prices)
    assert sr == [0.5, -0.5]
    assert math.isclose(returns.compound(sr), -0.25)
    assert math.isclose(returns.compound_log(lr), -0.25)
    assert math.isclose(returns.log_to_simple(returns.simple_to_log(0.1)), 0.1)


def test_geometric_mean_and_annualising():
    assert math.isclose(returns.geometric_mean_return([0.1, 0.1]), 0.1)
    assert math.isclose(returns.annualise_return(0.01, 12), 1.01**12 - 1)
    assert math.isclose(returns.annualise_volatility(0.01, 252), 0.01 * math.sqrt(252))
    assert math.isclose(returns.cagr(100, 200, 7), 2 ** (1 / 7) - 1)


def test_drawdown_series_and_maximum():
    values = [100, 110, 105, 120, 90, 95, 100, 125, 118]
    dd = drawdown.drawdowns(values)
    assert dd[0] == 0 and dd[3] == 0 and math.isclose(dd[4], -0.25)
    m = drawdown.max_drawdown(values)
    assert (m.peak_index, m.trough_index, m.recovery_index) == (3, 4, 7)
    assert drawdown.max_drawdown([3, 2, 1]).recovery_index is None


def test_sharpe_and_sortino():
    r = [0.01, -0.005, 0.002, 0.004, -0.001] * 50
    s = ratios.sharpe_ratio(r)
    assert s > 0 and math.isclose(s, ratios.sharpe_ratio(r, 0.0, 252))
    assert ratios.sortino_ratio(r) > s  # few downside periods
    assert ratios.downside_deviation([0.01, 0.02]) == 0
    assert ratios.sortino_ratio([0.01, 0.02]) == math.inf


def test_multiple_testing_corrections():
    p = [0.01, 0.04, 0.03, 0.5]
    assert ratios.bonferroni(p) == [0.04, 0.16, 0.12, 1.0]
    assert ratios.holm(p) == pytest.approx([0.04, 0.09, 0.09, 0.5])
    assert all(h <= b for h, b in zip(ratios.holm(p), ratios.bonferroni(p)))


def test_best_of_many_noise_series_is_not_significant_after_correction():
    n = 504
    sharpes = [ratios.sharpe_ratio(ratios.noise_returns(n, seed)) for seed in range(100)]
    p = [ratios.sharpe_p_value(s, n) for s in sharpes]
    best = min(range(100), key=p.__getitem__)
    assert ratios.holm(p)[best] > 0.05


def test_gbm_paths_shape_and_median():
    paths = monte_carlo.gbm_paths(100, 0.05, 0.2, 252, 3000, seed=1)
    assert len(paths) == 3000 and len(paths[0]) == 253 and paths[0][0] == 100
    ends = sorted(p[-1] for p in paths)
    assert abs(ends[1500] - 100 * math.exp(0.05 - 0.02)) < 3
    assert monte_carlo.gbm_paths(100, 0.05, 0.2, 5, 2, seed=9) == monte_carlo.gbm_paths(100, 0.05, 0.2, 5, 2, seed=9)


def test_time_zones_and_dst():
    winter, gap_week, summer = date(2026, 1, 15), date(2026, 3, 16), date(2026, 7, 15)
    assert tz.local_to_utc(winter, time(16), tz.NEW_YORK).hour == 21
    assert tz.local_to_utc(summer, time(16), tz.NEW_YORK).hour == 20
    assert tz.close_gap_hours(winter) == 4.5 and tz.close_gap_hours(gap_week) == 3.5
    mismatch = tz.dst_mismatch_days(2026)
    assert date(2026, 3, 16) in mismatch and date(2026, 7, 15) not in mismatch
    late = datetime(2026, 3, 16, 23, 30, tzinfo=timezone.utc)
    assert tz.utc_to_local_date(late, tz.FRANKFURT) == date(2026, 3, 17)
    assert tz.utc_to_local_date(late, tz.NEW_YORK) == date(2026, 3, 16)
    with pytest.raises(ValueError):
        tz.utc_to_local_date(datetime(2026, 1, 1), tz.NEW_YORK)
