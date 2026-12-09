"""Day-161, lab item 22: the counting code of the RSI-extreme test.

Offline: synthetic bars only; no network, no return read."""
import datetime as dt

import numpy as np
import pandas as pd

import rsi_extreme as R
from metrics import rsi


def days(n, start=dt.date(2025, 1, 1)):
    return [(start + dt.timedelta(days=i)).isoformat() for i in range(n)]


def rows_from(closes, dates):
    return [[d, c, c, c, c, 1000.0] for d, c in zip(dates, closes)]


def walk(n, seed=161):
    rng = np.random.default_rng(seed)
    return list(50 * np.exp(np.cumsum(0.015 * rng.standard_normal(n))))


def test_the_series_is_metrics_rsi_on_every_prefix():
    closes = walk(400)
    v = R.rsi_series(closes)
    assert all(np.isnan(v[i]) for i in range(R.RSI_PERIOD))
    for i in range(R.RSI_PERIOD, 400, 7):
        assert abs(v[i] - rsi(pd.Series(closes[:i + 1]))) < 1e-12


def test_an_undefined_rsi_is_none_and_no_setup():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rising = [10.0 + i * 0.01 for i in range(300)]        # no loss: metrics.rsi gives None
    got = R.readings(rows_from(rising, dates), nx, dates[0], dates[-1])
    assert got and all(v is None for v in got.values())
    assert R.setups({'A.TO': got}) == []


def test_readings_need_252_bars_up_to_the_prior_session_and_land_on_the_next():
    dates = days(270)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    closes = walk(270, seed=5)
    got = R.readings(rows_from(closes, dates), nx, dates[0], dates[-1])
    assert dates[251] not in got                          # d-1 = row 250: only 251 rows
    assert dates[252] in got                              # d-1 = row 251: the first with 252 rows
    assert abs(got[dates[252]] - rsi(pd.Series(closes[:252]))) < 1e-12
    assert len(got) == 269 - 251                          # the last row has no next session
    bad = rows_from(closes, dates)
    bad[3][4] = 0.0                                       # a bad close is dropped before counting
    assert dates[252] not in R.readings(bad, nx, dates[0], dates[-1])


def test_the_window_bounds_the_session_d_not_the_prior_session():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    got = R.readings(rows_from(walk(300, seed=9), dates), nx, dates[280], dates[285])
    assert sorted(got) == dates[280:286]


def test_setups_take_both_extremes_inclusive_on_the_extremes_own_side():
    rs = {'A.TO': {'2025-06-02': 70.0, '2025-06-03': 85.0, '2025-06-04': 69.99, '2025-06-05': None},
          'B.TO': {'2025-06-02': 30.0, '2025-06-03': 15.0, '2025-06-04': 30.01, '2025-06-05': 50.0}}
    ev = R.setups(rs)
    assert [(t, d, s) for t, d, s, _ in ev] == [
        ('A.TO', '2025-06-02', 'LONG'), ('B.TO', '2025-06-02', 'SHORT'),
        ('A.TO', '2025-06-03', 'LONG'), ('B.TO', '2025-06-03', 'SHORT')]
    assert R.deep(ev) == 2                                # 85 and 15
    only_b = R.setups(rs, member=lambda d, t: t == 'B.TO')
    assert {t for t, _, _, _ in only_b} == {'B.TO'}
