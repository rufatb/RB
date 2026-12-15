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


# ── the scoring ──────────────────────────────────────────────────────────────

import csv

import pytest


def bars_on(d, open_, at945, noon, close):
    return {d: [open_, at945, noon, close]}


def test_the_outcome_is_against_xiu_from_0945_and_a_missing_bar_is_counted():
    d = '2024-03-01'
    tsx = {'A': {'bars': bars_on(d, 100, 100, 101, 104)},   # +4% from 09:45, +1% to noon
           'B': {'bars': bars_on(d, 50, 50, 50, 49)},        # -2%
           'C': {'bars': {}},                                # no bar on d
           T.MARKET: {'bars': bars_on(d, 29.7, 30, 30.3, 30.3)}}   # +1% from 09:45, +1% to noon
    found = [('A', d, 'LONG', (8.6, 28.1, 4.8)), ('B', d, 'SHORT', (-3.0, -11.0, -1.3)),
             ('C', d, 'LONG', (1.0, 1.0, 1.0))]
    ctx = {'A': {d: {'move_atr': 1.2, 'rvol': 1.4}}}
    pos52, rsi = {'A': {d: 0.97}}, {'A': {d: 65.0}}
    ev, unscored = T.score(found, tsx, {'A': 'X', 'B': 'X'}.get, {('X', d, 'close'): 1.5},
                           ctx, pos52, rsi)
    assert unscored == 1 and [e['ticker'] for e in ev] == ['A', 'B']
    a, b = ev
    assert a['y'] == pytest.approx(4.0 - 1.0) and a['raw'] == pytest.approx(4.0)
    assert a['sector'] == pytest.approx(4.0 - 1.5)
    assert a['noon'] == pytest.approx(1.0 - 1.0)
    assert a['pre'] == pytest.approx(0.0 - (30 / 29.7 - 1) * 100)
    assert (a['s50'], a['s200'], a['hist']) == (8.6, 28.1, 4.8)
    assert (a['move_atr'], a['pos52'], a['rsi']) == (1.2, 0.97, 65.0)
    assert b['y'] == pytest.approx(-(-2.0 - 1.0))            # SHORT: +3 against XIU
    assert b['move_atr'] is None and b['pos52'] is None and b['rsi'] is None
    no_market = {**tsx, T.MARKET: {'bars': {}}}
    assert T.score(found[:1], no_market, lambda t: None, {}, {}, {}, {}) == ([], 1)


def test_the_placebo_draws_from_the_same_name_and_keeps_the_side():
    cal = [d.date().isoformat() for d in pd.bdate_range('2024-01-01', periods=30)]
    tsx = {'A': {'bars': {d: [100, 100, 100, 101.0] for d in cal}},
           T.MARKET: {'bars': {d: [100, 100, 100, 100.0] for d in cal}}}
    outs, pos = T.outcomes(tsx, ['A'], cal)
    longs = [{'ticker': 'A', 'session': cal[k], 'side': 'LONG', 'y': 1.0} for k in (5, 15, 25)]
    draws, skipped = T.placebo(longs, outs, pos, draws=200, seed=T.SEED)
    assert skipped == 0 and np.allclose(draws, 1.0)
    assert T.verdict(longs * 40, draws, [0.1, 0.2])['bar']['follows']['placebo_p_under_0.01'] is False


def events(values, sides):
    return [{'ticker': 'T%d' % (i % 7), 'session': '2024-%03d' % (i // 2), 'side': s, 'y': v}
            for i, (v, s) in enumerate(zip(values, sides))]


SIDES = ['SHORT' if i % 4 == 0 else 'LONG' for i in range(400)]     # 75% LONG, as the population


def test_the_verdict_needs_both_legs():
    rng = np.random.default_rng(1)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert T.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    drift = events([(0.8 if s == 'LONG' else -0.4) + 0.3 * rng.standard_normal() for s in SIDES], SIDES)
    got = T.verdict(drift, np.zeros(2000), [0.1, 0.2])
    assert got['primary']['t'] >= 3 and got['primary']['mean_pct'] > T.COST_PER_PICK
    assert got['bar']['follows']['both_legs_positive'] is False
    assert got['verdict'] == 'NULL' and got['rejection_79']
    assert got['legs']['LONG in an uptrend']['mean_pct'] > 0
    assert got['legs']['SHORT in a downtrend']['mean_pct'] < 0


def test_the_verdict_labels():
    rng = np.random.default_rng(2)
    reverse = events(list(-0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert T.verdict(reverse, np.zeros(2000), [-0.1, -0.2])['verdict'] == 'REVERSES'
    assert T.verdict(reverse, np.zeros(2000), [-0.1, 0.2])['verdict'] == 'NULL'    # a secondary disagrees
    strong = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert T.verdict(strong, np.full(2000, 0.6), [0.1, 0.2])['verdict'] == 'NULL'  # the placebo drifts as much
    small = events(list(0.1 + 0.3 * rng.standard_normal(400)), SIDES)
    got_small = T.verdict(small, np.zeros(2000), [0.1, 0.2])
    assert got_small['primary']['t'] >= 3 and got_small['verdict'] == 'NULL'        # below the 0.13% cost
    noise = events(list(0.3 * rng.standard_normal(400)), SIDES)
    got = T.verdict(noise, np.zeros(2000), [0.1, 0.2])
    assert abs(got['primary']['t']) < 3 and got['verdict'] == 'NULL' and got['rejection_79']
    assert got['control']['t_planted'] == pytest.approx(0.20 / got['primary']['se'], rel=1e-2)
    few = events(list(5 * rng.standard_normal(10)), SIDES[:10])
    assert T.verdict(few, np.zeros(2000), [0.1, 0.2])['verdict'] == 'UNDERPOWERED'


def test_the_placebo_counts_a_tie_as_at_least_the_observed_mean_and_the_secondaries_bind():
    vals = [0.25 if (i // 2) % 2 == 0 else 0.75 for i in range(400)]
    ev = events(vals, SIDES)
    tie = T.verdict(ev, np.full(2000, 0.5), [0.1, 0.2])
    assert tie['primary']['mean_pct'] == pytest.approx(0.5)
    assert tie['placebo']['p_one_sided_follows'] == 1.0          # a draw equal to the mean counts
    assert tie['bar']['follows']['placebo_p_under_0.01'] is False
    neg = events([-v for v in vals], SIDES)
    assert T.verdict(neg, np.full(2000, -0.5), [-0.1, -0.2])['bar']['reverses']['placebo_p_under_0.01'] is False
    rng = np.random.default_rng(3)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert T.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    assert T.verdict(both, np.zeros(2000), [0.1, -0.2])['verdict'] == 'NULL'      # a secondary disagrees
    assert T.verdict(both, np.zeros(2000), [None, 0.2])['verdict'] == 'NULL'      # a secondary is missing


def test_the_descriptive_splits_read_the_side():
    long_in = {'side': 'LONG', 's50': 8.6, 's200': 28.1, 'hist': 4.8, 'pos52': 0.95, 'rsi': 70.0,
               'move_atr': 1.0}
    long_out = {'side': 'LONG', 's50': 9.0, 's200': 4.0, 'hist': 0.5, 'pos52': 0.9499, 'rsi': 69.9,
                'move_atr': -1.2}
    short_in = {'side': 'SHORT', 's50': -3.0, 's200': -20.0, 'hist': -1.3, 'pos52': 0.05, 'rsi': 30.0,
                'move_atr': -1.0}
    short_out = {'side': 'SHORT', 's50': -6.0, 's200': -2.0, 'hist': -0.4, 'pos52': None, 'rsi': None,
                 'move_atr': 0.99}
    four = (long_in, long_out, short_in, short_out)
    assert [T.in_stack(e) for e in four] == [True, False, True, False]
    assert [T.far_from_200(e) for e in four] == [True, False, True, False]
    assert [T.at_52_extreme(e) for e in four] == [True, False, True, False]
    assert [T.at_rsi_extreme(e) for e in four] == [True, False, True, False]
    assert [T.big_move(e) for e in four] == [True, False, True, False]
    assert T.big_move({'side': 'LONG', 'move_atr': None}) is False


def test_the_daily_panels_score_open_to_close_against_the_market():
    data = {'A': {'daily': [['2020-01-02', 10.0, 11.0, 9.0, 10.5, 1e3]]}, 'B': {'daily': []}}
    found = [('A', '2020-01-02', 'SHORT', (-1.0, -2.0, -0.1)), ('B', '2020-01-02', 'LONG', (1.0, 2.0, 0.1)),
             ('A', '2020-01-03', 'LONG', (1.0, 2.0, 0.1))]
    ev, unscored = T.score_daily(found, data, {'2020-01-02': 1.0}.get)
    assert unscored == 2 and len(ev) == 1
    assert ev[0]['y'] == pytest.approx(-(5.0 - 1.0))
    assert (ev[0]['s50'], ev[0]['s200'], ev[0]['hist']) == (-1.0, -2.0, -0.1)


def test_the_counts_print_beside_the_registered_ones():
    primary = [('A', 's1', 'LONG', (8.6, 28.1, 4.8)), ('B', 's1', 'SHORT', (-6.0, -2.0, -0.4)),
               ('A', 's2', 'LONG', (1.0, 2.0, 0.1))]
    got = T.counts_now(primary, primary[:1], [])
    assert set(got) == set(T.REGISTERED)
    assert got['primary_setups'] == {'now': 3, 'registered': 46935}
    assert got['primary_stacked']['now'] == 2 and got['sp500_setups']['now'] == 0
    assert got['primary_long']['now'] == 2 and got['primary_short']['now'] == 1


def test_the_run_gets_one_look(tmp_path):
    out = tmp_path / 'trend_align_day163.json'
    out.write_text('{}')
    with pytest.raises(SystemExit, match='one look'):
        T.run(out=out)


def eod(rows):
    return [{'date': r[0], 'adjOpen': r[1], 'adjHigh': r[2], 'adjLow': r[3], 'adjClose': r[4],
             'volume': r[5]} for r in rows]


def test_the_live_record_classifies_nominations(tmp_path):
    cal = [d.date().isoformat() for d in pd.bdate_range('2025-01-01', periods=270)]
    rising = [[d, 1, 1, 1, 100.0 * 1.002 ** i, 1e3] for i, d in enumerate(cal)]    # all three above
    # flat, then falling from row 240: by row 259 the MACD line is still falling
    falling = [[d, 1, 1, 1, 100.0 * 0.99 ** max(0, i - 239), 1e3] for i, d in enumerate(cal)]
    flat = [[d, 99.5, 100.0, 99.0, 99.5, 1e3] for d in cal]                        # at the averages
    for rows in (rising, falling):
        for r in rows:
            r[1] = r[2] = r[3] = r[4]
    data = {T.MARKET: flat, 'UP': rising, 'DN': falling, 'MID': flat}
    fetch = lambda endpoint, symbol, **kw: eod(data[symbol]) if symbol in data else None
    d = cal[260]                                                  # its prior session is row 259
    picks = tmp_path / 'picks.csv'
    with open(picks, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['session', 'model', 'kind', 'ticker', 'side', 'r_pct'])
        w.writerow([d, 'claude', 'nominated', 'UP', 'LONG', '0.5'])         # the trend's own side
        w.writerow([d, 'claude', 'nominated', 'DN', 'SHORT', '0.4'])        # the trend's own side
        w.writerow([d, 'claude', 'nominated', 'UP', 'SHORT', '-0.3'])       # against it
        w.writerow([d, 'claude', 'nominated', 'DN', 'LONG', '-0.2'])        # against it
        w.writerow([d, 'claude', 'nominated', 'MID', 'LONG', '0.2'])        # neither
        w.writerow([d, 'claude', 'nominated', 'ZZ', 'LONG', '1.0'])         # no bars: unread
        w.writerow([cal[100], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # under 252 bars: unread
        w.writerow([cal[240], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # 240 bars: unread
        w.writerow([d, 'deepseek', 'nominated', 'UP', 'LONG', '0.5'])       # not Claude's
        w.writerow([d, 'claude', 'nominated', 'MID', 'SHORT', ''])          # not scored yet
    got = T.live(fetch=fetch, path=picks, first=cal[0], today=cal[-1])
    assert got['nominations_scored'] == 8
    assert got['on_the_trends_own_side'] == {'n': 2, 'right': 2, 'mean_r_pct': 0.45}
    assert got['against_the_trend'] == {'n': 2, 'right': 0, 'mean_r_pct': -0.25}
    assert got['neither'] == {'n': 1, 'right': 1, 'mean_r_pct': 0.2}
    assert got['prior_session_unread'] == 3 and got['names_without_bars'] == ['ZZ']
