"""Day-162, lab item 23: the counting code of the close-location test.

Offline: synthetic bars only; no network, no return read."""
import datetime as dt

import close_location as C


def days(n, start=dt.date(2025, 1, 1)):
    return [(start + dt.timedelta(days=i)).isoformat() for i in range(n)]


def bar(d, h, l, c, o=None):
    return [d, o if o is not None else c, h, l, c, 1000.0]


def test_the_place_is_zero_at_the_low_one_at_the_high_and_none_without_a_range():
    assert C.location(bar('2025-06-02', 110.0, 100.0, 100.0)) == 0.0
    assert C.location(bar('2025-06-02', 110.0, 100.0, 110.0)) == 1.0
    assert abs(C.location(bar('2025-06-02', 110.0, 100.0, 107.5)) - 0.75) < 1e-12
    assert C.location(bar('2025-06-02', 100.0, 100.0, 100.0)) is None
    # NA.TO on 12-10: a 206.84 close three cents above its 206.81 low
    assert C.location(bar('2026-12-10', 209.0, 206.81, 206.84)) < C.LOW


def test_a_constant_adjustment_factor_leaves_the_place_unchanged():
    raw = bar('2025-06-02', 52.0, 48.0, 51.0)
    adj = [raw[0]] + [x * 0.93 for x in raw[1:5]] + [raw[5]]
    assert abs(C.location(raw) - C.location(adj)) < 1e-12


def test_locations_need_252_bars_up_to_the_prior_session_and_land_on_the_next():
    dates = days(270)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0 + i % 3, 9.0, 10.0 + (i % 5) * 0.4) for i, d in enumerate(dates)]
    got = C.locations(rows, nx, dates[0], dates[-1])
    assert dates[251] not in got                          # d-1 = row 250: only 251 rows
    assert dates[252] in got                              # d-1 = row 251: the first with 252 rows
    assert abs(got[dates[252]] - C.location(rows[251])) < 1e-12   # d's value is d-1's bar
    assert len(got) == 269 - 251                          # the last row has no next session
    bad = [list(r) for r in rows]
    bad[3][4] = 0.0                                       # a bad bar is dropped before counting
    assert dates[252] not in C.locations(bad, nx, dates[0], dates[-1])


def test_the_window_bounds_the_session_d_not_the_prior_session():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0, 9.0, 10.0) for d in dates]
    got = C.locations(rows, nx, dates[280], dates[285])
    assert sorted(got) == dates[280:286]


def test_a_prior_session_the_name_missed_gives_no_reading_for_d():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0, 9.0, 10.0) for i, d in enumerate(dates) if i != 290]
    got = C.locations(rows, nx, dates[0], dates[-1])
    assert dates[291] not in got                          # its d-1 (290) has no bar for the name
    assert dates[290] in got and dates[292] in got


def test_setups_take_both_tenths_inclusive_on_the_closes_own_side():
    cl = {'A.TO': {'2025-06-02': 0.90, '2025-06-03': 1.0, '2025-06-04': 0.8999, '2025-06-05': None},
          'B.TO': {'2025-06-02': 0.10, '2025-06-03': 0.0, '2025-06-04': 0.1001, '2025-06-05': 0.5}}
    ev = C.setups(cl)
    assert [(t, d, s) for t, d, s, _ in ev] == [
        ('A.TO', '2025-06-02', 'LONG'), ('B.TO', '2025-06-02', 'SHORT'),
        ('A.TO', '2025-06-03', 'LONG'), ('B.TO', '2025-06-03', 'SHORT')]
    assert C.deep(ev) == 2                                # 1.0 and 0.0
    only_b = C.setups(cl, member=lambda d, t: t == 'B.TO')
    assert {t for t, _, _, _ in only_b} == {'B.TO'}


# ── the scoring ──────────────────────────────────────────────────────────────

import csv

import numpy as np
import pandas as pd
import pytest


def bars_on(d, open_, at945, noon, close):
    return {d: [open_, at945, noon, close]}


def test_the_outcome_is_against_xiu_from_0945_and_a_missing_bar_is_counted():
    d = '2024-03-01'
    tsx = {'A': {'bars': bars_on(d, 100, 100, 101, 104)},   # +4% from 09:45, +1% to noon
           'B': {'bars': bars_on(d, 50, 50, 50, 49)},        # -2%
           'C': {'bars': {}},                                # no bar on d
           C.MARKET: {'bars': bars_on(d, 29.7, 30, 30.3, 30.3)}}   # +1% from 09:45, +1% to noon
    found = [('A', d, 'LONG', 0.97), ('B', d, 'SHORT', 0.03), ('C', d, 'LONG', 0.95)]
    ctx = {'A': {d: {'move_atr': 1.2, 'rvol': 1.4}}}
    pos52, rng = {'A': {d: 0.97}}, {'A': {d: 1.6}}
    ev, unscored = C.score(found, tsx, {'A': 'X', 'B': 'X'}.get, {('X', d, 'close'): 1.5}, ctx, pos52, rng)
    assert unscored == 1 and [e['ticker'] for e in ev] == ['A', 'B']
    a, b = ev
    assert a['y'] == pytest.approx(4.0 - 1.0) and a['raw'] == pytest.approx(4.0)
    assert a['sector'] == pytest.approx(4.0 - 1.5)
    assert a['noon'] == pytest.approx(1.0 - 1.0)
    assert a['pre'] == pytest.approx(0.0 - (30 / 29.7 - 1) * 100)
    assert (a['clv'], a['move_atr'], a['pos52'], a['range_atr']) == (0.97, 1.2, 0.97, 1.6)
    assert b['y'] == pytest.approx(-(-2.0 - 1.0))            # SHORT: +3 against XIU
    assert b['move_atr'] is None and b['pos52'] is None and b['range_atr'] is None
    no_market = {**tsx, C.MARKET: {'bars': {}}}
    assert C.score(found[:1], no_market, lambda t: None, {}, {}, {}, {}) == ([], 1)


def test_the_range_is_in_atr14_ending_at_the_prior_session():
    dates = days(40)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0, 9.0, 10.0) for d in dates]              # every true range 2.0
    rows[30] = bar(dates[30], 13.0, 9.0, 10.0)                   # d-1's range 4.0: true ranges 2 x 13 + 4
    got = C.ranges(rows, nx, dates[0], dates[-1])
    assert dates[14] not in got and dates[15] in got             # 14 true ranges need 15 rows
    assert got[dates[15]] == pytest.approx(1.0)
    assert got[dates[31]] == pytest.approx(4.0 / ((13 * 2.0 + 4.0) / 14))


def test_the_placebo_draws_from_the_same_name_and_keeps_the_side():
    cal = [d.date().isoformat() for d in pd.bdate_range('2024-01-01', periods=30)]
    tsx = {'A': {'bars': {d: [100, 100, 100, 101.0] for d in cal}},
           C.MARKET: {'bars': {d: [100, 100, 100, 100.0] for d in cal}}}
    outs, pos = C.outcomes(tsx, ['A'], cal)
    longs = [{'ticker': 'A', 'session': cal[k], 'side': 'LONG', 'y': 1.0} for k in (5, 15, 25)]
    draws, skipped = C.placebo(longs, outs, pos, draws=200, seed=C.SEED)
    assert skipped == 0 and np.allclose(draws, 1.0)
    assert C.verdict(longs * 40, draws, [0.1, 0.2])['bar']['follows']['placebo_p_under_0.01'] is False


def events(values, sides):
    return [{'ticker': 'T%d' % (i % 7), 'session': '2024-%03d' % (i // 2), 'side': s, 'y': v}
            for i, (v, s) in enumerate(zip(values, sides))]


SIDES = ['SHORT' if i % 9 < 4 else 'LONG' for i in range(400)]     # 56% LONG, as the population


def test_the_verdict_needs_both_legs():
    rng = np.random.default_rng(1)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert C.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    drift = events([(0.8 if s == 'LONG' else -0.4) + 0.3 * rng.standard_normal() for s in SIDES], SIDES)
    got = C.verdict(drift, np.zeros(2000), [0.1, 0.2])
    assert got['primary']['t'] >= 3 and got['primary']['mean_pct'] > C.COST_PER_PICK
    assert got['bar']['follows']['both_legs_positive'] is False
    assert got['verdict'] == 'NULL' and got['rejection_78']
    assert got['legs']['LONG after a close in the top tenth']['mean_pct'] > 0
    assert got['legs']['SHORT after a close in the bottom tenth']['mean_pct'] < 0


def test_the_verdict_labels():
    rng = np.random.default_rng(2)
    reverse = events(list(-0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert C.verdict(reverse, np.zeros(2000), [-0.1, -0.2])['verdict'] == 'REVERSES'
    assert C.verdict(reverse, np.zeros(2000), [-0.1, 0.2])['verdict'] == 'NULL'    # a secondary disagrees
    strong = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert C.verdict(strong, np.full(2000, 0.6), [0.1, 0.2])['verdict'] == 'NULL'  # the placebo drifts as much
    small = events(list(0.1 + 0.3 * rng.standard_normal(400)), SIDES)
    got_small = C.verdict(small, np.zeros(2000), [0.1, 0.2])
    assert got_small['primary']['t'] >= 3 and got_small['verdict'] == 'NULL'        # below the 0.13% cost
    noise = events(list(0.3 * rng.standard_normal(400)), SIDES)
    got = C.verdict(noise, np.zeros(2000), [0.1, 0.2])
    assert abs(got['primary']['t']) < 3 and got['verdict'] == 'NULL' and got['rejection_78']
    assert got['control']['t_planted'] == pytest.approx(0.20 / got['primary']['se'], rel=1e-2)
    few = events(list(5 * rng.standard_normal(10)), SIDES[:10])
    assert C.verdict(few, np.zeros(2000), [0.1, 0.2])['verdict'] == 'UNDERPOWERED'


def test_the_descriptive_splits_read_the_side():
    long_deep = {'side': 'LONG', 'clv': 0.98, 'pos52': 0.95, 'move_atr': 1.0, 'range_atr': 1.0}
    long_band = {'side': 'LONG', 'clv': 0.9799, 'pos52': 0.9499, 'move_atr': -1.2, 'range_atr': 0.99}
    short_deep = {'side': 'SHORT', 'clv': 0.02, 'pos52': 0.05, 'move_atr': -1.0, 'range_atr': 2.0}
    short_band = {'side': 'SHORT', 'clv': 0.0201, 'pos52': None, 'move_atr': 0.99, 'range_atr': None}
    four = (long_deep, long_band, short_deep, short_band)
    assert [C.is_deep(e) for e in four] == [True, False, True, False]
    assert [C.at_52_extreme(e) for e in four] == [True, False, True, False]
    assert [C.big_move(e) for e in four] == [True, False, True, False]
    assert [C.wide_day(e) for e in four] == [True, False, True, False]
    assert C.big_move({'side': 'LONG', 'move_atr': None}) is False


def test_the_daily_panels_score_open_to_close_against_the_market():
    data = {'A': {'daily': [['2020-01-02', 10.0, 11.0, 9.0, 10.5, 1e3]]}, 'B': {'daily': []}}
    found = [('A', '2020-01-02', 'SHORT', 0.05), ('B', '2020-01-02', 'LONG', 0.95),
             ('A', '2020-01-03', 'LONG', 0.92)]
    ev, unscored = C.score_daily(found, data, {'2020-01-02': 1.0}.get)
    assert unscored == 2 and len(ev) == 1
    assert ev[0]['y'] == pytest.approx(-(5.0 - 1.0))


def test_the_counts_print_beside_the_registered_ones():
    primary = [('A', 's1', 'LONG', 0.99), ('B', 's1', 'SHORT', 0.05), ('A', 's2', 'LONG', 0.91)]
    got = C.counts_now(primary, primary[:1], [])
    assert set(got) == set(C.REGISTERED)
    assert got['primary_setups'] == {'now': 3, 'registered': 24180}
    assert got['primary_deep']['now'] == 1 and got['sp500_setups']['now'] == 0


def test_the_run_gets_one_look(tmp_path):
    out = tmp_path / 'close_location_day162.json'
    out.write_text('{}')
    with pytest.raises(SystemExit, match='one look'):
        C.run(out=out)


def eod(rows):
    return [{'date': r[0], 'adjOpen': r[1], 'adjHigh': r[2], 'adjLow': r[3], 'adjClose': r[4],
             'volume': r[5]} for r in rows]


def test_the_live_record_classifies_nominations(tmp_path):
    cal = [d.date().isoformat() for d in pd.bdate_range('2025-01-01', periods=270)]
    at_high = [[d, 99.5, 100.0, 99.0, 100.0, 1e3] for d in cal]     # clv 1
    at_low = [[d, 99.5, 100.0, 99.0, 99.0, 1e3] for d in cal]       # clv 0
    middle = [[d, 99.5, 100.0, 99.0, 99.5, 1e3] for d in cal]       # clv 0.5
    data = {C.MARKET: middle, 'UP': at_high, 'DN': at_low, 'MID': middle}
    fetch = lambda endpoint, symbol, **kw: eod(data[symbol]) if symbol in data else None
    d = cal[260]                                                  # its prior session is row 259
    picks = tmp_path / 'picks.csv'
    with open(picks, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['session', 'model', 'kind', 'ticker', 'side', 'r_pct'])
        w.writerow([d, 'claude', 'nominated', 'UP', 'LONG', '0.5'])         # the close's own side
        w.writerow([d, 'claude', 'nominated', 'DN', 'SHORT', '0.4'])        # the close's own side
        w.writerow([d, 'claude', 'nominated', 'UP', 'SHORT', '-0.3'])       # against it
        w.writerow([d, 'claude', 'nominated', 'DN', 'LONG', '-0.2'])        # against it: NA.TO's case
        w.writerow([d, 'claude', 'nominated', 'MID', 'LONG', '0.2'])        # neither
        w.writerow([d, 'claude', 'nominated', 'ZZ', 'LONG', '1.0'])         # no bars: unread
        w.writerow([cal[100], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # under 252 bars: unread
        w.writerow([cal[240], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # 240 bars: unread
        w.writerow([d, 'deepseek', 'nominated', 'UP', 'LONG', '0.5'])       # not Claude's
        w.writerow([d, 'claude', 'nominated', 'MID', 'SHORT', ''])          # not scored yet
    got = C.live(fetch=fetch, path=picks, first=cal[0], today=cal[-1])
    assert got['nominations_scored'] == 8
    assert got['on_the_closes_own_side'] == {'n': 2, 'right': 2, 'mean_r_pct': 0.45}
    assert got['against_the_close'] == {'n': 2, 'right': 0, 'mean_r_pct': -0.25}
    assert got['neither'] == {'n': 1, 'right': 1, 'mean_r_pct': 0.2}
    assert got['prior_session_unread'] == 3 and got['names_without_bars'] == ['ZZ']


def test_the_placebo_counts_a_tie_as_at_least_the_observed_mean_and_the_secondaries_bind():
    # session means alternate 0.25 and 0.75: the mean is exactly 0.5, with a spread
    vals = [0.25 if (i // 2) % 2 == 0 else 0.75 for i in range(400)]
    ev = events(vals, SIDES)
    tie = C.verdict(ev, np.full(2000, 0.5), [0.1, 0.2])
    assert tie['primary']['mean_pct'] == pytest.approx(0.5)
    assert tie['placebo']['p_one_sided_follows'] == 1.0          # a draw equal to the mean counts
    assert tie['bar']['follows']['placebo_p_under_0.01'] is False
    neg = events([-v for v in vals], SIDES)
    assert C.verdict(neg, np.full(2000, -0.5), [-0.1, -0.2])['bar']['reverses']['placebo_p_under_0.01'] is False
    rng = np.random.default_rng(3)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert C.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    assert C.verdict(both, np.zeros(2000), [0.1, -0.2])['verdict'] == 'NULL'      # a secondary disagrees
    assert C.verdict(both, np.zeros(2000), [None, 0.2])['verdict'] == 'NULL'      # a secondary is missing
