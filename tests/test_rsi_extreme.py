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
           R.MARKET: {'bars': bars_on(d, 29.7, 30, 30.3, 30.3)}}   # +1% from 09:45, +1% to noon
    found = [('A', d, 'LONG', 74.7), ('B', d, 'SHORT', 25.0), ('C', d, 'LONG', 71.0)]
    ctx = {'A': {d: {'move_atr': 1.41, 'rvol': 1.4}}}
    pos52 = {'A': {d: 0.97}}
    ev, unscored = R.score(found, tsx, {'A': 'X', 'B': 'X'}.get, {('X', d, 'close'): 1.5}, ctx, pos52)
    assert unscored == 1 and [e['ticker'] for e in ev] == ['A', 'B']
    a, b = ev
    assert a['y'] == pytest.approx(4.0 - 1.0) and a['raw'] == pytest.approx(4.0)
    assert a['sector'] == pytest.approx(4.0 - 1.5)
    assert a['noon'] == pytest.approx(1.0 - 1.0)
    assert a['pre'] == pytest.approx(0.0 - (30 / 29.7 - 1) * 100)
    assert (a['rsi'], a['move_atr'], a['pos52']) == (74.7, 1.41, 0.97)
    assert b['y'] == pytest.approx(-(-2.0 - 1.0))            # SHORT: +3 against XIU
    assert b['move_atr'] is None and b['pos52'] is None
    no_market = {**tsx, R.MARKET: {'bars': {}}}
    assert R.score(found[:1], no_market, lambda t: None, {}, {}, {}) == ([], 1)


def test_the_placebo_draws_from_the_same_name_and_keeps_the_side():
    cal = [d.date().isoformat() for d in pd.bdate_range('2024-01-01', periods=30)]
    # A beats XIU by 1% after 09:45 every session: a drift its placebo shares
    tsx = {'A': {'bars': {d: [100, 100, 100, 101.0] for d in cal}},
           R.MARKET: {'bars': {d: [100, 100, 100, 100.0] for d in cal}}}
    outs, pos = R.outcomes(tsx, ['A'], cal)
    longs = [{'ticker': 'A', 'session': cal[k], 'side': 'LONG', 'y': 1.0} for k in (5, 15, 25)]
    draws, skipped = R.placebo(longs, outs, pos, draws=200, seed=R.SEED)
    assert skipped == 0 and np.allclose(draws, 1.0)
    # the drift is the placebo's too, so a LONG-only setup on it never passes
    assert R.verdict(longs * 40, draws, [0.1, 0.2])['bar']['follows']['placebo_p_under_0.01'] is False


def events(values, sides):
    return [{'ticker': 'T%d' % (i % 7), 'session': '2024-%03d' % (i // 2), 'side': s, 'y': v}
            for i, (v, s) in enumerate(zip(values, sides))]


SIDES = ['SHORT' if i % 5 == 0 else 'LONG' for i in range(400)]     # 80% LONG, as the population leans


def test_the_verdict_needs_both_legs():
    rng = np.random.default_rng(1)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert R.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    drift = events([(0.8 if s == 'LONG' else -0.8) + 0.3 * rng.standard_normal() for s in SIDES], SIDES)
    got = R.verdict(drift, np.zeros(2000), [0.1, 0.2])
    assert got['primary']['t'] >= 3 and got['primary']['mean_pct'] > R.COST_PER_PICK
    assert got['bar']['follows']['both_legs_positive'] is False
    assert got['verdict'] == 'NULL' and got['rejection_77']
    assert got['legs']['LONG at RSI >= 70 (overbought)']['mean_pct'] > 0
    assert got['legs']['SHORT at RSI <= 30 (oversold)']['mean_pct'] < 0
    mirror = [{**e, 'y': -e['y']} for e in drift]
    assert R.verdict(mirror, np.zeros(2000), [-0.1, -0.2])['verdict'] == 'NULL'


def test_the_verdict_labels():
    rng = np.random.default_rng(2)
    reverse = events(list(-0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert R.verdict(reverse, np.zeros(2000), [-0.1, -0.2])['verdict'] == 'REVERSES'
    assert R.verdict(reverse, np.zeros(2000), [-0.1, 0.2])['verdict'] == 'NULL'    # a secondary disagrees
    strong = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert R.verdict(strong, np.full(2000, 0.6), [0.1, 0.2])['verdict'] == 'NULL'  # the placebo drifts as much
    noise = events(list(0.3 * rng.standard_normal(400)), SIDES)
    got = R.verdict(noise, np.zeros(2000), [0.1, 0.2])
    assert abs(got['primary']['t']) < 3 and got['verdict'] == 'NULL' and got['rejection_77']
    assert got['control']['t_planted'] == pytest.approx(0.20 / got['primary']['se'], rel=1e-2)
    few = events(list(5 * rng.standard_normal(10)), SIDES[:10])
    assert R.verdict(few, np.zeros(2000), [0.1, 0.2])['verdict'] == 'UNDERPOWERED'


def test_the_descriptive_splits_read_the_side():
    long_deep = {'side': 'LONG', 'rsi': 80.0, 'pos52': 0.95, 'move_atr': 1.0}
    long_band = {'side': 'LONG', 'rsi': 79.99, 'pos52': 0.9499, 'move_atr': -1.2}
    short_deep = {'side': 'SHORT', 'rsi': 20.0, 'pos52': 0.05, 'move_atr': -1.0}
    short_band = {'side': 'SHORT', 'rsi': 20.01, 'pos52': None, 'move_atr': 0.99}
    assert [R.is_deep(e) for e in (long_deep, long_band, short_deep, short_band)] == [True, False, True, False]
    assert [R.at_52_extreme(e) for e in (long_deep, long_band, short_deep, short_band)] == [True, False, True, False]
    assert [R.big_move(e) for e in (long_deep, long_band, short_deep, short_band)] == [True, False, True, False]
    assert R.big_move({'side': 'LONG', 'move_atr': None}) is False


def test_the_daily_panels_score_open_to_close_against_the_market():
    data = {'A': {'daily': [['2020-01-02', 10.0, 11.0, 9.0, 10.5, 1e3]]}, 'B': {'daily': []}}
    found = [('A', '2020-01-02', 'SHORT', 25.0), ('B', '2020-01-02', 'LONG', 75.0),
             ('A', '2020-01-03', 'LONG', 72.0)]
    ev, unscored = R.score_daily(found, data, {'2020-01-02': 1.0}.get)
    assert unscored == 2 and len(ev) == 1
    assert ev[0]['y'] == pytest.approx(-(5.0 - 1.0))


def test_the_counts_print_beside_the_registered_ones():
    primary = [('A', 's1', 'LONG', 85.0), ('B', 's1', 'SHORT', 25.0), ('A', 's2', 'LONG', 71.0)]
    got = R.counts_now(primary, primary[:1], [])
    assert set(got) == set(R.REGISTERED)
    assert got['primary_setups'] == {'now': 3, 'registered': 13108}
    assert got['primary_deep']['now'] == 1 and got['sp500_setups']['now'] == 0


def test_the_run_gets_one_look(tmp_path):
    out = tmp_path / 'rsi_extreme_day161.json'
    out.write_text('{}')
    with pytest.raises(SystemExit, match='one look'):
        R.run(out=out)


def eod(rows):
    return [{'date': r[0], 'adjOpen': r[1], 'adjHigh': r[2], 'adjLow': r[3], 'adjClose': r[4],
             'volume': r[5]} for r in rows]


def test_the_live_record_classifies_nominations(tmp_path):
    cal = [d.date().isoformat() for d in pd.bdate_range('2025-01-01', periods=270)]
    line = lambda c: [[d, x, x, x, x, 1e3] for d, x in zip(cal, c)]
    up = [100.0]
    dn = [500.0]
    for i in range(1, 270):
        up.append(up[-1] + (-0.5 if i % 10 == 0 else 1.0))     # mostly rising: RSI near 90
        dn.append(dn[-1] - (-0.5 if i % 10 == 0 else 1.0))     # mostly falling: RSI near 10
    data = {R.MARKET: line([50.0] * 270), 'UP': line(up), 'DN': line(dn),
            'MID': line([100.0 + (1.0 if i % 2 else 0.0) for i in range(270)])}   # RSI near 50
    fetch = lambda endpoint, symbol, **kw: eod(data[symbol]) if symbol in data else None
    d = cal[260]                                                  # its prior session is row 259
    picks = tmp_path / 'picks.csv'
    with open(picks, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['session', 'model', 'kind', 'ticker', 'side', 'r_pct'])
        w.writerow([d, 'claude', 'nominated', 'UP', 'LONG', '0.5'])         # on the extreme's side
        w.writerow([d, 'claude', 'nominated', 'DN', 'SHORT', '0.4'])        # on the extreme's side
        w.writerow([d, 'claude', 'nominated', 'UP', 'SHORT', '-0.3'])       # fading it
        w.writerow([d, 'claude', 'nominated', 'MID', 'LONG', '0.2'])        # no setup
        w.writerow([d, 'claude', 'nominated', 'ZZ', 'LONG', '1.0'])         # no bars: unread
        w.writerow([cal[100], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # under 252 bars: unread
        w.writerow([cal[240], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # 240 bars: unread
        w.writerow([d, 'deepseek', 'nominated', 'UP', 'LONG', '0.5'])       # not Claude's
        w.writerow([d, 'claude', 'nominated', 'DN', 'LONG', ''])            # not scored yet
    got = R.live(fetch=fetch, path=picks, first=cal[0], today=cal[-1])
    assert got['nominations_scored'] == 7
    assert got['on_an_rsi_extremes_own_side'] == {'n': 2, 'right': 2, 'mean_r_pct': 0.45}
    assert got['fading_an_rsi_extreme'] == {'n': 1, 'right': 0, 'mean_r_pct': -0.3}
    assert got['the_other_nominations']['n'] == 2                 # fading + no setup
    assert got['prior_session_unread'] == 3 and got['names_without_bars'] == ['ZZ']
