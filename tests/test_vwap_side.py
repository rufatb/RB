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
