"""Day-163, lab item 24: the counting code of the trend test.

Offline: synthetic bars only; no network, no return read."""
import datetime as dt

import numpy as np
import pandas as pd

import trend_align as T
from metrics import macd


def days(n, start=dt.date(2025, 1, 1)):
    return [(start + dt.timedelta(days=i)).isoformat() for i in range(n)]


def bar(d, c):
    return [d, c, c * 1.01, c * 0.99, c, 1000.0]


def walk(n, seed=0, drift=0.0):
    rng = np.random.default_rng(seed)
    return list(100.0 * np.exp(np.cumsum(drift + 0.01 * rng.standard_normal(n))))


def test_the_averages_are_the_briefs_own_arithmetic():
    closes = walk(260, seed=1)
    s50, s200, _ = T.trend_series(closes)
    for i in (199, 230, 259):
        want50 = 100.0 * (closes[i] / np.mean(closes[i - 49:i + 1]) - 1)
        want200 = 100.0 * (closes[i] / np.mean(closes[i - 199:i + 1]) - 1)
        assert abs(s50[i] - want50) < 1e-9
        assert abs(s200[i] - want200) < 1e-9
    assert np.isnan(s50[48]) and not np.isnan(s50[49])     # 50 closes needed
    assert np.isnan(s200[198]) and not np.isnan(s200[199])  # 200 closes needed


def test_the_histogram_is_metrics_macd_on_the_closes_up_to_each_day():
    closes = walk(300, seed=2)
    _, _, hist = T.trend_series(closes)
    for i in (34, 120, 299):                               # the whole series seeds both alike
        got = macd(pd.Series(closes[:i + 1]))['hist']
        assert abs(hist[i] - got) < 1e-9
    assert np.isnan(hist[33])                              # metrics.macd needs 35 closes
    assert macd(pd.Series(closes[:34]))['hist'] is None


def test_the_histogram_never_reads_a_later_close():
    closes = walk(300, seed=3)
    _, _, a = T.trend_series(closes)
    later = closes[:250] + [c * 3.0 for c in closes[250:]]
    _, _, b = T.trend_series(later)
    assert np.allclose(a[:250], b[:250], equal_nan=True)
    assert not np.isclose(a[260], b[260])


def test_a_years_seed_barely_moves_the_histogram():
    closes = walk(600, seed=4)
    _, _, hist = T.trend_series(closes)
    i = 599
    brief = macd(pd.Series(closes[i - 251:i + 1]))['hist']  # the brief's year of bars
    assert abs(brief - hist[i]) < 1e-5 * max(1.0, abs(hist[i]))


def test_readings_need_252_bars_up_to_the_prior_session_and_land_on_the_next():
    dates = days(270)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    closes = walk(270, seed=5)
    rows = [bar(d, c) for d, c in zip(dates, closes)]
    got = T.readings(rows, nx, dates[0], dates[-1])
    assert dates[251] not in got                           # d-1 = row 250: only 251 rows
    assert dates[252] in got                               # d-1 = row 251: the first with 252
    s50, s200, hist = T.trend_series(closes)
    assert got[dates[252]] == (float(s50[251]), float(s200[251]), float(hist[251]))
    assert len(got) == 269 - 251                           # the last row has no next session
    bad = [list(r) for r in rows]
    bad[3][4] = 0.0                                        # a bad bar is dropped before counting
    assert dates[252] not in T.readings(bad, nx, dates[0], dates[-1])


def test_the_window_bounds_the_session_d_not_the_prior_session():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, c) for d, c in zip(dates, walk(300, seed=6))]
    got = T.readings(rows, nx, dates[280], dates[285])
    assert sorted(got) == dates[280:286]


def test_a_setup_needs_all_three_on_one_side():
    by_d = {'2026-01-05': (8.6, 28.1, 4.8),                # SHOP.TO on 12-14: LONG
            '2026-01-06': (-3.0, -11.0, -1.3),             # BMO.TO on 12-14: SHORT
            '2026-01-07': (2.0, 5.0, -0.1),                # the MACD disagrees: none
            '2026-01-08': (-1.0, 4.0, -0.2),               # above the 200-day only: none
            '2026-01-09': (1.0, None, 0.3),                # a value missing: none
            '2026-01-12': (0.0, 3.0, 0.5)}                 # exactly at the average: none
    got = T.setups({'X.TO': by_d})
    assert [(e[1], e[2]) for e in got] == [('2026-01-05', 'LONG'), ('2026-01-06', 'SHORT')]


def test_setups_are_in_date_then_ticker_order_and_members_only():
    rd = {'B.TO': {'2026-01-05': (1.0, 1.0, 1.0)}, 'A.TO': {'2026-01-06': (-1.0, -1.0, -1.0),
                                                          '2026-01-05': (1.0, 2.0, 0.1)}}
    got = T.setups(rd)
    assert [(e[0], e[1]) for e in got] == [('A.TO', '2026-01-05'), ('B.TO', '2026-01-05'),
                                           ('A.TO', '2026-01-06')]
    kept = T.setups(rd, member=lambda d, t: t != 'B.TO')
    assert [e[0] for e in kept] == ['A.TO', 'A.TO']


def test_the_full_stack_tier():
    # a LONG: close above the 50-day, the 50-day above the 200-day (sma50_pct < sma200_pct)
    assert T.is_stacked('LONG', (8.6, 28.1, 4.8))
    assert not T.is_stacked('LONG', (9.0, 4.0, 0.5))       # the 50-day below the 200-day
    assert T.is_stacked('SHORT', (-3.0, -11.0, -1.3))
    assert not T.is_stacked('SHORT', (-6.0, -2.0, -0.4))
    ev = [('A', 'd', 'LONG', (8.6, 28.1, 4.8)), ('B', 'd', 'LONG', (9.0, 4.0, 0.5)),
          ('C', 'd', 'SHORT', (-3.0, -11.0, -1.3))]
    assert T.stacked(ev) == 2
