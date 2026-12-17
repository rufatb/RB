"""Day-164 (PREREGISTER_day164_vwap.md, council lab item 25): the counting code.

The prior session's VWAP and last close from FMP fifteen-minute bars, the
setup's side, the daily one-bar proxy, the resumable fetch and the brief check.
No network: every FMP call is a fake."""
import json

import pytest

import vwap_side as V


def bar(d, t, h, l, c, v):
    return {'date': '%s %s' % (d, t), 'open': c, 'high': h, 'low': l, 'close': c, 'volume': v}


def full_day(d, closes, vols=None, last=None):
    """26 bars at 09:30 ... 15:45; bar i closes at closes[i] with a range of 0
    unless given. `last` overrides the 15:45 bar's close."""
    vols = vols or [100] * len(V.GRID)
    rows = []
    for i, t in enumerate(V.GRID):
        c = closes[i]
        if i == len(V.GRID) - 1 and last is not None:
            c = last
        rows.append(bar(d, t, c, c, c, vols[i]))
    return rows


def test_the_grid_is_the_regular_sessions_fifteen_minute_starts():
    assert V.GRID[0] == '09:30:00' and V.GRID[-1] == '15:45:00' and len(V.GRID) == 26


def test_the_vwap_is_metrics_vwap_typical_price_weighted_by_volume():
    import pandas as pd
    import metrics
    rows = [bar('2024-01-02', t, 10 + i * 0.1, 9.5 + i * 0.1, 9.8 + i * 0.1, 100 + 10 * i)
            for i, t in enumerate(V.GRID)]
    n, vw, last, vol = V.day_stats(rows)['2024-01-02']
    frame = pd.DataFrame({'High': [r['high'] for r in rows], 'Low': [r['low'] for r in rows],
                          'Close': [r['close'] for r in rows], 'Volume': [r['volume'] for r in rows]})
    assert n == 26 and vol == sum(r['volume'] for r in rows)
    assert vw == pytest.approx(metrics.vwap(frame, None)['vwap'], rel=1e-12)
    assert last == rows[-1]['close']


def test_bars_outside_the_grid_and_zero_volume_do_not_count():
    rows = full_day('2024-01-02', [10.0] * 26)
    rows.append(bar('2024-01-02', '16:00:00', 50, 50, 50, 10 ** 6))   # after the close
    rows.append(bar('2024-01-02', '09:15:00', 50, 50, 50, 10 ** 6))   # before the open
    rows[3] = bar('2024-01-02', V.GRID[3], 99, 99, 99, 0)             # no volume: not in the VWAP
    n, vw, last, vol = V.day_stats(rows)['2024-01-02']
    assert n == 26 and vw == pytest.approx(10.0) and vol == 2500


def test_the_side_is_the_close_against_its_vwap():
    up = V.day_stats(full_day('2024-01-02', [10.0] * 26, last=12.0))['2024-01-02']
    down = V.day_stats(full_day('2024-01-02', [10.0] * 26, last=8.0))['2024-01-02']
    at = V.day_stats(full_day('2024-01-02', [10.0] * 26))['2024-01-02']
    assert V.side(up) == 'LONG' and V.side(down) == 'SHORT' and V.side(at) is None


def test_an_incomplete_session_is_no_setup():
    rows = full_day('2024-01-02', [10.0] * 26, last=12.0)
    holed = V.day_stats(rows[:5] + rows[6:])['2024-01-02']
    no_last = V.day_stats(rows[:-1])['2024-01-02']
    assert holed[0] == 25 and V.side(holed) is None
    assert V.side(no_last) is None and V.side(None) is None
    assert V.side([26, None, 12.0, 0]) is None


def test_sides_are_keyed_by_the_next_session_inside_the_window():
    by_day = {'2024-01-02': V.day_stats(full_day('2024-01-02', [10.0] * 26, last=11.0))['2024-01-02'],
              '2024-01-03': V.day_stats(full_day('2024-01-03', [10.0] * 26, last=9.0))['2024-01-03'],
              '2024-01-04': V.day_stats(full_day('2024-01-04', [10.0] * 26, last=11.0))['2024-01-04']}
    nx = {'2024-01-02': '2024-01-03', '2024-01-03': '2024-01-04', '2024-01-04': '2024-01-05'}
    out = V.sides(by_day, nx, '2024-01-03', '2024-01-04')
    assert set(out) == {'2024-01-03', '2024-01-04'}           # d = 01-05 is outside
    vw = (25 * 10.0 + 11.0) / 26                              # the 15:45 bar counts in the VWAP
    assert out['2024-01-03'][0] == 'LONG' and out['2024-01-03'][1] == pytest.approx(100 * (11.0 / vw - 1))
    assert out['2024-01-04'][0] == 'SHORT'


def test_setups_keep_members_only_and_sort_by_session():
    s = {'B': {'2024-01-03': ('LONG', 1.0)}, 'A': {'2024-01-03': ('SHORT', -1.0),
                                                   '2024-01-02': ('LONG', 0.5)}}
    assert [e[:3] for e in V.setups(s)] == [('A', '2024-01-02', 'LONG'),
                                            ('A', '2024-01-03', 'SHORT'),
                                            ('B', '2024-01-03', 'LONG')]
    only_a = V.setups(s, member=lambda d, t: t == 'A')
    assert {e[0] for e in only_a} == {'A'}


def test_the_daily_proxy_is_the_close_against_the_one_bar_typical_price():
    assert V.proxy_side(['2024-01-02', 10, 12, 8, 11, 1]) == 'LONG'    # 11 > 31/3
    assert V.proxy_side(['2024-01-02', 10, 12, 8, 9, 1]) == 'SHORT'
    assert V.proxy_side(['2024-01-02', 10, 12, 8, 10, 1]) is None      # at the middle
    assert V.proxy_side(['2024-01-02', 10, 10, 10, 10, 1]) is None     # no range
    nx = {'2024-01-02': '2024-01-03'}
    out = V.proxy_sides([['2024-01-02', 10, 12, 8, 11, 1]], nx, '2024-01-03', '2024-01-03')
    assert out['2024-01-03'][0] == 'LONG'


def test_fetch_reduces_each_month_and_resumes(tmp_path):
    calls = []

    def fmp(path, **params):
        calls.append((path, params['symbol'], params['from']))
        if params['symbol'] == 'BAD.TO' and params['from'].startswith('2024-02'):
            return None
        return full_day(params['from'], [10.0] * 26, last=11.0)

    n = V.fetch(['A.TO', 'BAD.TO'], fmp=fmp, cache=tmp_path, log=lambda s: None)
    months = len(V.months(V.FETCH_FROM, V.END))
    assert n == 2 and len(calls) == 2 * months
    assert all(c[0] == 'historical-chart/15min' for c in calls)
    a = json.loads((tmp_path/'A.TO.json').read_text())
    bad = json.loads((tmp_path/'BAD.TO.json').read_text())
    assert a['failed_months'] == 0 and bad['failed_months'] == 1
    assert len(a['days']) == months and a['days']['2023-12-01'][0] == 26
    V.fetch(['A.TO', 'BAD.TO'], fmp=fmp, cache=tmp_path, log=lambda s: None)
    assert len(calls) == 2 * months                           # resumed: nothing asked again


def test_the_brief_check_compares_sides_on_inputs_only(tmp_path):
    brief = tmp_path/'claude_brief.json'
    brief.write_text(json.dumps({'payload': {
        'data_dates': {'rows_describe': '2026-12-16'},
        'candidates': [{'ticker': 'UP.TO', 'vwap': 10.0, 'last': 11.0},
                       {'ticker': 'FLIP.TO', 'vwap': 10.0, 'last': 9.0},
                       {'ticker': 'THIN.TO', 'vwap': 10.0, 'last': 11.0},
                       {'ticker': 'NOVWAP.TO', 'vwap': None, 'last': 11.0}]}}))
    asked = []

    def fmp(path, **params):
        asked.append((params['symbol'], params['from'], params['to']))
        if params['symbol'] == 'THIN.TO':
            return full_day('2026-12-16', [10.0] * 26, last=11.0)[:20]
        return full_day('2026-12-16', [10.0] * 26, last=11.0)

    out = V.brief_check(brief, fmp=fmp)
    assert {a[0] for a in asked} == {'UP.TO', 'FLIP.TO', 'THIN.TO'}
    assert all(a[1] == a[2] == '2026-12-16' for a in asked)
    assert out['names_with_both'] == 3 and out['compared'] == 2
    assert out['same_side'] == 1 and out['other_side'] == 1 and out['not_comparable'] == 1
    assert out['disagreements'][0]['ticker'] == 'FLIP.TO'


# ── the scoring (its own commit, before the one look) ──────────────────────

import csv

import numpy as np
import pandas as pd


def bars_on(d, o, e, n, c):
    return {d: [o, e, n, c]}


def test_the_outcome_is_against_xiu_from_0945_and_a_missing_bar_is_counted():
    d = '2024-03-01'
    tsx = {'A': {'bars': bars_on(d, 100, 100, 101, 104)},   # +4% from 09:45, +1% to noon
           'B': {'bars': bars_on(d, 50, 50, 50, 49)},        # -2%
           'C': {'bars': {}},                                # no bar on d
           V.MARKET: {'bars': bars_on(d, 29.7, 30, 30.3, 30.3)}}   # +1% from 09:45, +1% to noon
    found = [('A', d, 'LONG', 2.9), ('B', d, 'SHORT', -0.3), ('C', d, 'LONG', 0.1)]
    ctx = {'A': {d: {'move_atr': 1.2, 'rvol': 1.6}}}
    clv = {'A': {d: 0.97}}
    official = {('A', d): 'LONG', ('B', d): 'LONG'}
    ev, unscored = V.score(found, tsx, {'A': 'X', 'B': 'X'}.get, {('X', d, 'close'): 1.5},
                           ctx, clv, official)
    assert unscored == 1 and [e['ticker'] for e in ev] == ['A', 'B']
    a, b = ev
    assert a['y'] == pytest.approx(4.0 - 1.0) and a['raw'] == pytest.approx(4.0)
    assert a['sector'] == pytest.approx(4.0 - 1.5)
    assert a['noon'] == pytest.approx(1.0 - 1.0)
    assert a['pre'] == pytest.approx(0.0 - (30 / 29.7 - 1) * 100)
    assert (a['dist'], a['move_atr'], a['rvol'], a['clv'], a['official']) == (2.9, 1.2, 1.6, 0.97, 'LONG')
    assert b['y'] == pytest.approx(-(-2.0 - 1.0))            # SHORT: +3 against XIU
    assert b['move_atr'] is None and b['clv'] is None and b['official'] == 'LONG'
    no_market = {**tsx, V.MARKET: {'bars': {}}}
    assert V.score(found[:1], no_market, lambda t: None, {}, {}, {}, {}) == ([], 1)


def test_the_placebo_draws_from_the_same_name_and_keeps_the_side():
    cal = [x.date().isoformat() for x in pd.bdate_range('2024-01-01', periods=30)]
    tsx = {'A': {'bars': {d: [100, 100, 100, 101.0] for d in cal}},
           V.MARKET: {'bars': {d: [100, 100, 100, 100.0] for d in cal}}}
    outs, pos = V.outcomes(tsx, ['A'], cal)
    shorts = [{'ticker': 'A', 'session': cal[k], 'side': 'SHORT', 'y': -1.0} for k in (5, 15, 25)]
    draws, skipped = V.placebo(shorts, outs, pos, draws=200, seed=V.SEED)
    assert skipped == 0 and np.allclose(draws, -1.0)


def events(values, sides):
    return [{'ticker': 'T%d' % (i % 7), 'session': '2024-%03d' % (i // 2), 'side': s, 'y': v}
            for i, (v, s) in enumerate(zip(values, sides))]


SIDES = ['SHORT' if i % 2 else 'LONG' for i in range(400)]          # about half each, as the population


def test_the_verdict_needs_both_legs():
    rng = np.random.default_rng(1)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert V.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    drift = events([(1.0 if s == 'LONG' else -0.2) + 0.3 * rng.standard_normal() for s in SIDES], SIDES)
    got = V.verdict(drift, np.zeros(2000), [0.1, 0.2])
    assert got['primary']['t'] >= 3 and got['primary']['mean_pct'] > V.COST_PER_PICK
    assert got['bar']['follows']['both_legs_positive'] is False
    assert got['verdict'] == 'NULL' and got['rejection_83']
    assert got['legs']['LONG after a close above the VWAP']['mean_pct'] > 0
    assert got['legs']['SHORT after a close below the VWAP']['mean_pct'] < 0
    down = events([(-1.0 if s == 'LONG' else 0.2) + 0.3 * rng.standard_normal() for s in SIDES], SIDES)
    neg = V.verdict(down, np.zeros(2000), [-0.1, -0.2])
    assert neg['primary']['t'] <= -3 and all(x < 0 for x in neg['block_means_pct'])
    assert neg['bar']['reverses']['both_legs_negative'] is False and neg['verdict'] == 'NULL'


def test_the_verdict_labels():
    rng = np.random.default_rng(2)
    reverse = events(list(-0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert V.verdict(reverse, np.zeros(2000), [-0.1, -0.2])['verdict'] == 'REVERSES'
    assert V.verdict(reverse, np.zeros(2000), [-0.1, 0.2])['verdict'] == 'NULL'    # a secondary disagrees
    assert V.verdict(reverse, np.full(2000, -0.6), [-0.1, -0.2])['verdict'] == 'NULL'  # placebo as low
    strong = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert V.verdict(strong, np.full(2000, 0.6), [0.1, 0.2])['verdict'] == 'NULL'  # the placebo drifts as much
    small = events(list(0.1 + 0.3 * rng.standard_normal(400)), SIDES)
    got_small = V.verdict(small, np.zeros(2000), [0.1, 0.2])
    assert got_small['primary']['t'] >= 3 and got_small['verdict'] == 'NULL'        # below the 0.13% cost
    noise = events(list(0.3 * rng.standard_normal(400)), SIDES)
    got = V.verdict(noise, np.zeros(2000), [0.1, 0.2])
    assert abs(got['primary']['t']) < 3 and got['verdict'] == 'NULL' and got['rejection_83']
    assert got['control']['t_planted'] == pytest.approx(0.20 / got['primary']['se'], rel=1e-2)
    assert got['control']['mde80_pct'] == pytest.approx(2.8 * got['primary']['se'], rel=1e-2)
    few = events(list(5 * rng.standard_normal(10)), SIDES[:10])
    assert V.verdict(few, np.zeros(2000), [0.1, 0.2])['verdict'] == 'UNDERPOWERED'


def test_the_placebo_counts_a_tie_and_the_secondaries_bind():
    vals = [0.25 if (i // 2) % 2 == 0 else 0.75 for i in range(400)]
    tie = V.verdict(events(vals, SIDES), np.full(2000, 0.5), [0.1, 0.2])
    assert tie['primary']['mean_pct'] == pytest.approx(0.5)
    assert tie['placebo']['p_one_sided_follows'] == 1.0          # a draw equal to the mean counts
    assert tie['bar']['follows']['placebo_p_under_0.01'] is False
    neg = events([-v for v in vals], SIDES)
    assert V.verdict(neg, np.full(2000, -0.5), [-0.1, -0.2])['bar']['reverses']['placebo_p_under_0.01'] is False
    rng = np.random.default_rng(3)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert V.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    assert V.verdict(both, np.zeros(2000), [0.1, -0.2])['verdict'] == 'NULL'      # a secondary disagrees
    assert V.verdict(both, np.zeros(2000), [None, 0.2])['verdict'] == 'NULL'      # a secondary is missing
    assert V.verdict(both, np.zeros(2000), [0.1, 0.2])['placebo']['seed'] == 164


def test_the_descriptive_splits_read_the_side():
    long_in = {'side': 'LONG', 'dist': 1.0, 'clv': 0.90, 'rvol': 1.5, 'move_atr': 1.0}
    long_out = {'side': 'LONG', 'dist': 0.99, 'clv': 0.8999, 'rvol': 1.49, 'move_atr': -1.2}
    short_in = {'side': 'SHORT', 'dist': -1.0, 'clv': 0.10, 'rvol': 3.0, 'move_atr': -1.0}
    short_out = {'side': 'SHORT', 'dist': -0.5, 'clv': None, 'rvol': None, 'move_atr': 0.99}
    four = (long_in, long_out, short_in, short_out)
    assert [V.far(e) for e in four] == [True, False, True, False]
    assert [V.at_range_tenth(e) for e in four] == [True, False, True, False]
    assert [V.heavy(e) for e in four] == [True, False, True, False]
    assert [V.big_move(e) for e in four] == [True, False, True, False]
    assert V.big_move({'side': 'LONG', 'move_atr': None}) is False


def test_the_daily_panels_score_open_to_close_against_the_market():
    data = {'A': {'daily': [['2020-01-02', 10.0, 11.0, 9.0, 10.5, 1e3]]}, 'B': {'daily': []}}
    found = [('A', '2020-01-02', 'SHORT', -0.5), ('B', '2020-01-02', 'LONG', 0.5),
             ('A', '2020-01-03', 'LONG', 0.5)]
    ev, unscored = V.score_daily(found, data, {'2020-01-02': 1.0}.get)
    assert unscored == 2 and len(ev) == 1
    assert ev[0]['y'] == pytest.approx(-(5.0 - 1.0)) and ev[0]['dist'] == -0.5


def test_the_official_close_is_read_against_the_same_vwap():
    nx = {'2024-01-02': '2024-01-03', '2024-01-03': '2024-01-04'}
    got = {'A': {'days': {'2024-01-02': [26, 10.0, 10.5, 1e4],          # 15:45 above, official below
                          '2024-01-03': [25, 10.0, 10.5, 1e4]}},        # incomplete: no setup
           'B': {'days': {'2024-01-02': [26, 10.0, 10.5, 1e4]}}}        # official above the VWAP, below last
    tsx = {'A': {'eod': [['2024-01-02', 10, 11, 9, 9.9, 1e4], ['2024-01-03', 10, 11, 9, 10.6, 1e4]]},
           'B': {'eod': [['2024-01-02', 10, 11, 9, 10.2, 1e4]]}}
    assert V.official_sides(tsx, ['A', 'B'], got, nx) == {('A', '2024-01-03'): 'SHORT',
                                                         ('B', '2024-01-03'): 'LONG'}


def test_the_counts_print_beside_the_registered_ones():
    primary = [('A', 's1', 'LONG', 1.2), ('B', 's1', 'SHORT', -1.5), ('A', 's2', 'LONG', 0.3)]
    got = V.counts_now(primary, primary[:1], [])
    assert set(got) == set(V.REGISTERED)
    assert got['primary_setups']['now'] == 3
    assert got['primary_setups']['registered'] == V.REGISTERED['primary_setups']
    assert got['primary_far']['now'] == 2 and got['sp500_setups']['now'] == 0
    assert got['primary_long']['now'] == 2 and got['primary_short']['now'] == 1


def test_the_run_gets_one_look(tmp_path):
    out = tmp_path / 'vwap_side_day164.json'
    out.write_text('{}')
    with pytest.raises(SystemExit, match='one look'):
        V.run(out=out)


def test_the_live_record_classifies_nominations(tmp_path):
    cal = ['2026-10-13', '2026-10-14', '2026-10-15', '2026-10-16']
    daily = [{'date': d, 'open': 1, 'high': 1, 'low': 1, 'close': 1, 'volume': 1} for d in cal]
    day = {'UP': full_day('2026-10-14', [10.0] * 26, last=11.0),
           'DN': full_day('2026-10-14', [10.0] * 26, last=9.0),
           'AT': full_day('2026-10-14', [10.0] * 26),
           'HOLE': full_day('2026-10-14', [10.0] * 26, last=11.0)[:-3]}
    asked = []

    def fmp(path, **kw):
        asked.append((path, kw['symbol'], kw['from'], kw['to']))
        if path == 'historical-price-eod/full':
            return daily if kw['symbol'] == V.MARKET else None
        return day.get(kw['symbol'])

    picks = tmp_path / 'picks.csv'
    d = '2026-10-15'                                              # its prior session is 10-14
    with open(picks, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['session', 'model', 'kind', 'ticker', 'side', 'r_pct'])
        w.writerow([d, 'claude', 'nominated', 'UP', 'LONG', '0.5'])         # the close's own side
        w.writerow([d, 'claude', 'nominated', 'DN', 'SHORT', '0.4'])        # the close's own side
        w.writerow([d, 'claude', 'nominated', 'UP', 'SHORT', '-0.3'])       # against it
        w.writerow([d, 'claude', 'nominated', 'AT', 'LONG', '0.2'])         # at the VWAP: unread
        w.writerow([d, 'claude', 'nominated', 'HOLE', 'LONG', '0.2'])       # incomplete: unread
        w.writerow([d, 'claude', 'nominated', 'ZZ', 'LONG', '1.0'])         # no bars: unread
        w.writerow(['2026-10-13', 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # no prior session
        w.writerow([d, 'deepseek', 'nominated', 'UP', 'LONG', '0.5'])       # not Claude's
        w.writerow([d, 'claude', 'nominated', 'DN', 'LONG', ''])            # not scored yet
    got = V.live(fmp=fmp, path=picks, first='2026-10-13', today='2026-10-16')
    assert got['nominations_scored'] == 7 and got['prior_session_unread'] == 4
    assert got['on_the_closes_own_side'] == {'n': 2, 'right': 2, 'mean_r_pct': 0.45}
    assert got['against_the_closes_side'] == {'n': 1, 'right': 0, 'mean_r_pct': -0.3}
    months = {(a[1], a[2], a[3]) for a in asked if a[0] == 'historical-chart/15min'}
    assert ('UP', '2026-10-01', '2026-10-31') in months
    assert not any(a[1] == 'UP' and a[2] != '2026-10-01' for a in asked if a[0] == 'historical-chart/15min')


def test_a_t_between_2_and_3_is_not_enough():
    # session means alternate 0.17 +/- 0.92: t about 2.6, a planted 0.20% detected (t about 3.07)
    mid = events([0.17 + (0.92 if (i // 2) % 2 == 0 else -0.92) for i in range(400)], SIDES)
    got = V.verdict(mid, np.zeros(2000), [0.1, 0.2])
    assert 2.0 < got['primary']['t'] < 3.0 and got['primary']['mean_pct'] > V.COST_PER_PICK
    assert got['control']['detected'] is True
    assert got['bar']['follows']['mean_positive_t_at_least_3'] is False and got['verdict'] == 'NULL'
    neg = V.verdict([dict(e, y=-e['y']) for e in mid], np.zeros(2000), [-0.1, -0.2])
    assert neg['bar']['reverses']['mean_negative_t_at_most_minus_3'] is False and neg['verdict'] == 'NULL'


def test_every_block_must_agree():
    rng = np.random.default_rng(11)
    vals = [(-0.3 if i < 100 else 0.8) + 0.2 * rng.standard_normal() for i in range(400)]
    got = V.verdict(events(vals, SIDES), np.zeros(2000), [0.1, 0.2])
    assert got['primary']['t'] >= 3 and got['block_means_pct'][0] < 0 < min(got['block_means_pct'][1:])
    assert got['bar']['follows']['all_four_blocks_positive'] is False and got['verdict'] == 'NULL'
    neg = V.verdict(events([-v for v in vals], SIDES), np.zeros(2000), [-0.1, -0.2])
    assert neg['bar']['reverses']['all_four_blocks_negative'] is False and neg['verdict'] == 'NULL'


def test_the_run_end_to_end_on_a_small_synthetic_panel(tmp_path, monkeypatch):
    """The one look's wiring, on made-up bars: no real price is read."""
    cal = [x.date().isoformat() for x in pd.bdate_range('2024-01-02', periods=40)]
    rng = np.random.default_rng(5)

    def name(base):
        closes = [float(x) for x in base * np.exp(np.cumsum(0.01 * rng.standard_normal(len(cal))))]
        # every fourth session closes at its high (clv 1.0), on a LONG setup's day
        daily = [[d, c * 0.995, c * (1.0 if i % 4 == 0 else 1.01), c * 0.99, c, 1e5 * (1 + i % 3)]
                 for i, (d, c) in enumerate(zip(cal, closes))]
        bars = {d: [c * 0.995, c, c * 1.002, c * 1.004] for d, c in zip(cal, closes)}
        days = {d: [26, c * (1.002 if i % 2 else 0.998), c, 1e5] for i, (d, c) in enumerate(zip(cal, closes))}
        return {'daily': daily, 'eod': daily, 'bars': bars}, {'days': days}

    tsx, vdays = {}, {}
    for t, base in ((V.MARKET, 30.0), ('A.TO', 50.0), ('B.TO', 20.0), ('C.TO', 10.0)):
        tsx[t], vdays[t] = name(base)
    us = {V.US_MARKET: name(400.0)[0], 'U': name(80.0)[0]}
    names = tmp_path / 'names.json'
    names.write_text(json.dumps({'names': ['A.TO', 'B.TO', 'C.TO']}))
    sectors = tmp_path / 'sectors.json'
    sectors.write_text(json.dumps({'sectors': {t: {'sector': 'X'} for t in ('A.TO', 'B.TO', 'C.TO')}}))
    (tmp_path / 'sp500_membership.json').write_text(json.dumps({'intervals': {'U': [['2000-01-01', '2100-01-01']]}}))
    monkeypatch.setattr(V, 'NAMES', names)
    monkeypatch.setattr(V, 'SECTORS', sectors)
    monkeypatch.setattr(V, 'CACHE', tmp_path)
    monkeypatch.setattr(V, 'load', lambda kind: tsx if kind == 'tsx' else us)
    monkeypatch.setattr(V, 'load_days', lambda t, cache=None: vdays.get(t))
    out = tmp_path / 'result.json'
    got = V.run(live_fmp=lambda *a, **k: None, out=out)
    assert out.exists() and json.loads(out.read_text())['verdict'] == got['verdict']
    assert got['verdict'] in ('FOLLOWS', 'REVERSES', 'NULL', 'UNDERPOWERED')
    n = got['counts']['primary_setups']['now']
    assert n == 3 * (len(cal) - 1) and got['unscored']['primary'] == 0      # every d-1 complete
    assert got['primary']['n'] == n and got['placebo']['draws'] == V.DRAWS
    assert got['secondary']['point_in_time_sp500_daily_vs_spy']['counted'] > 0
    assert got['live_record'] == {'error': 'no %s daily bars' % V.MARKET}
    assert got['descriptive']['also_in_the_ranges_tenth']['n'] > 0           # no year of bars needed
    assert set(got['descriptive']) >= {'far_from_the_vwap', 'also_in_the_ranges_tenth', 'heavy_volume',
                                       'big_move_the_closes_way', 'official_close_on_the_other_side',
                                       'open_to_0945_before_the_entry', '0945_to_noon', 'by_year'}
    with pytest.raises(SystemExit, match='one look'):
        V.run(live_fmp=lambda *a, **k: None, out=out)
