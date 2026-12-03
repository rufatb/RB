"""Day-158, lab item 20: the counting code of the 52-week-extreme test, and its
scoring (added before the one look).

Offline: synthetic bars only; no network, no return read."""
import csv
import datetime as dt

import numpy as np
import pandas as pd
import pytest

import daily_technicals as DT
import range52_extreme as R


def days(n, start=dt.date(2025, 1, 1)):
    return [(start + dt.timedelta(days=i)).isoformat() for i in range(n)]


def rows_from(closes, dates):
    return [[d, c, c, c, c, 1000.0] for d, c in zip(dates, closes)]


def test_the_position_uses_the_252_closes_ending_at_the_prior_session_and_lands_on_the_next():
    dates = days(260)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    closes = [10.0 + i * 0.01 for i in range(260)]       # a steady rise: every close a new high
    closes[100] = 50.0                                   # one spike inside the window of the last rows
    pos = R.positions(rows_from(closes, dates), nx, dates[0], dates[-1])
    assert dates[251] not in pos                         # d-1 = row 250: only 251 rows up to it
    assert dates[252] in pos                             # d-1 = row 251: the first with 252 rows
    # d-1 = row 251 holds the spike in its window, so its close sits well below the high
    lo, hi = min(closes[0:252]), max(closes[0:252])
    assert abs(pos[dates[252]] - (closes[251] - lo) / (hi - lo)) < 1e-12
    # row 259 is the last row, and there is no next session for it in nx
    assert dates[-1] in pos and len(pos) == 259 - 251


def test_a_flat_range_has_no_position_and_rows_with_a_bad_price_are_dropped():
    dates = days(255)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    pos = R.positions(rows_from([20.0] * 255, dates), nx, dates[0], dates[-1])
    assert pos and all(v is None for v in pos.values())
    bad = rows_from([20.0 + i for i in range(255)], dates)
    bad[10][4] = 0.0                                     # a zero close is dropped, so 254 rows remain
    # rows 251..253 of the 254 qualify; the last one (dates[254]) has no next session
    assert len(R.positions(bad, nx, dates[0], dates[-1])) == 2


def test_the_window_bounds_the_session_d_not_the_prior_session():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    pos = R.positions(rows_from([10.0 + i for i in range(300)], dates), nx, dates[280], dates[285])
    assert sorted(pos) == dates[280:286]


def test_setups_take_the_band_at_both_ends_and_follow_the_trend():
    pos = {'A.TO': {'2025-06-02': 1.0, '2025-06-03': 0.95, '2025-06-04': 0.949, '2025-06-05': None},
           'B.TO': {'2025-06-02': 0.0, '2025-06-03': 0.05, '2025-06-04': 0.051, '2025-06-05': 0.5}}
    ev = R.setups(pos)
    assert [(t, d, s) for t, d, s, _ in ev] == [
        ('A.TO', '2025-06-02', 'LONG'), ('B.TO', '2025-06-02', 'SHORT'),
        ('A.TO', '2025-06-03', 'LONG'), ('B.TO', '2025-06-03', 'SHORT')]
    assert R.exact(ev) == 2
    only_a = R.setups(pos, member=lambda d, t: t == 'A.TO')
    assert {t for t, _, _, _ in only_a} == {'A.TO'}


# ── the scoring ──────────────────────────────────────────────────────────────

def ohlc(n, seed=3, start='2024-01-01'):
    """n business days of synthetic [[date, o, h, l, c, vol]] rows."""
    rng = np.random.default_rng(seed)
    dates = [d.date().isoformat() for d in pd.bdate_range(start, periods=n)]
    closes = 50 * np.exp(np.cumsum(0.01 * rng.standard_normal(n)))
    rows = []
    for d, c in zip(dates, closes):
        o = c * (1 + 0.003 * rng.standard_normal())
        h = max(o, c) * (1 + abs(0.004 * rng.standard_normal()))
        lo = min(o, c) * (1 - abs(0.004 * rng.standard_normal()))
        rows.append([d, float(o), float(h), float(lo), float(c), float(1000 + 500 * rng.random())])
    return rows


def test_the_position_and_the_move_are_the_briefs_own_on_the_same_bars():
    rows = ohlc(300)
    nx = {rows[i][0]: rows[i + 1][0] for i in range(len(rows) - 1)}
    pos = R.positions(rows, nx, rows[0][0], rows[-1][0])
    ctx = R.context_by_d(rows, nx, rows[0][0], rows[-1][0])
    for i in (251, 270, 298):                            # d-1 is row i, d is row i+1
        frame = pd.DataFrame(rows[:i + 1], columns=['date', 'open', 'high', 'low', 'close', 'volume'])
        closes = frame['close'].astype(float).reset_index(drop=True)
        want = DT.context(frame, closes, float(closes.iloc[-1]), float(closes.iloc[-2]))
        d = rows[i + 1][0]
        assert pos[d] == pytest.approx(want['range52_pos'], abs=1e-12)
        assert ctx[d]['move_atr'] == pytest.approx(want['move_atr'], rel=1e-12)
        vols = [r[5] for r in rows[i - 20:i]]
        assert ctx[d]['rvol'] == pytest.approx(rows[i][5] / (sum(vols) / 20), rel=1e-12)


def bars_on(d, open_, at945, noon, close):
    return {d: [open_, at945, noon, close]}


def test_the_outcome_is_against_xiu_from_0945_and_a_missing_bar_is_counted():
    d = '2024-03-01'
    tsx = {'A': {'bars': bars_on(d, 100, 100, 101, 104)},   # +4% from 09:45, +1% to noon
           'B': {'bars': bars_on(d, 50, 50, 50, 49)},        # -2%
           'C': {'bars': {}},                                # no bar on d
           R.MARKET: {'bars': bars_on(d, 29.7, 30, 30.3, 30.3)}}   # +1% from 09:45, +1% to noon
    found = [('A', d, 'LONG', 1.0), ('B', d, 'SHORT', 0.03), ('C', d, 'LONG', 0.97)]
    ctx = {'A': {d: {'move_atr': 1.2, 'rvol': 1.7}}}
    ev, unscored = R.score(found, tsx, {'A': 'X', 'B': 'X'}.get, {('X', d, 'close'): 1.5}, ctx)
    assert unscored == 1 and [e['ticker'] for e in ev] == ['A', 'B']
    a, b = ev
    assert a['y'] == pytest.approx(4.0 - 1.0) and a['raw'] == pytest.approx(4.0)
    assert a['sector'] == pytest.approx(4.0 - 1.5)
    assert a['noon'] == pytest.approx(1.0 - 1.0)
    assert a['pre'] == pytest.approx(0.0 - (30 / 29.7 - 1) * 100)
    assert (a['move_atr'], a['rvol']) == (1.2, 1.7)
    assert b['y'] == pytest.approx(-(-2.0 - 1.0))            # SHORT: +3 against XIU
    assert b['move_atr'] is None and b['rvol'] is None
    no_market = {**tsx, R.MARKET: {'bars': {}}}
    assert R.score(found[:1], no_market, lambda t: None, {}, {}) == ([], 1)


def test_the_placebo_draws_from_the_same_name_and_keeps_the_side():
    cal = [d.date().isoformat() for d in pd.bdate_range('2024-01-01', periods=30)]
    # A beats XIU by 1% after 09:45 every session: a drift its placebo shares
    tsx = {'A': {'bars': {d: [100, 100, 100, 101.0] for d in cal}},
           R.MARKET: {'bars': {d: [100, 100, 100, 100.0] for d in cal}}}
    outs, pos = R.outcomes(tsx, ['A'], cal)
    ps, vs = outs['A']
    assert len(ps) == 30 and np.allclose(vs, 1.0)
    longs = [{'ticker': 'A', 'session': cal[k], 'side': 'LONG', 'y': 1.0} for k in (5, 15, 25)]
    draws, skipped = R.placebo(longs, outs, pos, draws=200, seed=R.SEED)
    assert skipped == 0 and np.allclose(draws, 1.0)
    # the drift is the placebo's too, so a LONG-only setup on it never passes
    assert R.verdict(longs * 40, draws, [0.1, 0.2])['bar']['follows']['placebo_p_under_0.01'] is False
    mixed = longs[:1] + [{'ticker': 'A', 'session': cal[20], 'side': 'SHORT', 'y': -1.0}]
    draws, _ = R.placebo(mixed, outs, pos, draws=200, seed=R.SEED)
    assert np.allclose(draws, 0.0)                           # (+1 - 1) / 2


def events(values, sides):
    return [{'ticker': 'T%d' % (i % 7), 'session': '2024-%03d' % (i // 2), 'side': s, 'y': v}
            for i, (v, s) in enumerate(zip(values, sides))]


SIDES = ['SHORT' if i % 5 == 0 else 'LONG' for i in range(400)]     # 80% LONG, as the population leans


def test_the_verdict_needs_both_legs():
    rng = np.random.default_rng(1)
    both = events(list(0.5 + 0.3 * rng.standard_normal(400)), SIDES)
    assert R.verdict(both, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    # a drift on the long side alone, as a survivor list makes: the pooled mean
    # clears t >= 3, the cost and every block, and the SHORT leg loses
    drift = events([(0.8 if s == 'LONG' else -0.8) + 0.3 * rng.standard_normal() for s in SIDES], SIDES)
    got = R.verdict(drift, np.zeros(2000), [0.1, 0.2])
    assert got['primary']['t'] >= 3 and got['primary']['mean_pct'] > R.COST_PER_PICK
    assert all(x > 0 for x in got['block_means_pct'])
    assert got['bar']['follows']['both_legs_positive'] is False
    assert got['verdict'] == 'NULL' and got['rejection_75']
    assert got['legs']['LONG at or near the 52-week high']['mean_pct'] > 0
    assert got['legs']['SHORT at or near the 52-week low']['mean_pct'] < 0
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
    assert abs(got['primary']['t']) < 3 and got['verdict'] == 'NULL' and got['rejection_75']
    assert got['control']['t_planted'] == pytest.approx(0.20 / got['primary']['se'], rel=1e-2)
    few = events(list(5 * rng.standard_normal(10)), SIDES[:10])
    assert R.verdict(few, np.zeros(2000), [0.1, 0.2])['verdict'] == 'UNDERPOWERED'


def test_the_tiers_compare_on_the_position_itself():
    evs = [{'ticker': 'A', 'session': 's%d' % i, 'side': 'LONG', 'pos': p, 'y': 1.0}
           for i, p in enumerate((1.0, 0.98, 0.99, 0.95, 0.9799))]
    evs += [{'ticker': 'B', 'session': 's%d' % i, 'side': 'SHORT', 'pos': p, 'y': -1.0}
            for i, p in enumerate((0.0, 0.02, 0.01, 0.05, 0.0201))]
    assert [R.tier(e) for e in evs] == ['at_the_extreme', 'within_0.02', 'within_0.02',
                                       '0.02_to_0.05_away', '0.02_to_0.05_away'] * 2
    got = R.tiers(evs)
    assert got['at_the_extreme']['n'] == 2 and got['rest_of_the_band']['n'] == 8
    assert got['within_0.02']['n'] == 4 and got['0.02_to_0.05_away']['n'] == 4


def test_the_daily_panels_score_open_to_close_against_the_market():
    data = {'A': {'daily': [['2020-01-02', 10.0, 11.0, 9.0, 10.5, 1e3]]}, 'B': {'daily': []}}
    found = [('A', '2020-01-02', 'SHORT', 0.01), ('B', '2020-01-02', 'LONG', 0.99),
             ('A', '2020-01-03', 'LONG', 1.0)]
    ev, unscored = R.score_daily(found, data, {'2020-01-02': 1.0}.get)
    assert unscored == 2 and len(ev) == 1
    assert ev[0]['y'] == pytest.approx(-(5.0 - 1.0))


def test_the_counts_print_beside_the_registered_ones():
    primary = [('A', 's1', 'LONG', 1.0), ('B', 's1', 'SHORT', 0.03), ('A', 's2', 'LONG', 0.97)]
    got = R.counts_now(primary, primary[:1], [])
    assert set(got) == set(R.REGISTERED)
    assert got['primary_setups'] == {'now': 3, 'registered': 25466}
    assert got['primary_exact']['now'] == 1 and got['sp500_setups']['now'] == 0


def test_the_run_gets_one_look(tmp_path):
    out = tmp_path / 'range52_day158.json'
    out.write_text('{}')
    with pytest.raises(SystemExit, match='one look'):
        R.run(out=out)


def eod(rows):
    return [{'date': r[0], 'adjOpen': r[1], 'adjHigh': r[2], 'adjLow': r[3], 'adjClose': r[4],
             'volume': r[5]} for r in rows]


def test_the_live_record_classifies_nominations(tmp_path):
    cal = [d.date().isoformat() for d in pd.bdate_range('2025-01-01', periods=270)]
    line = lambda c: [[d, x, x, x, x, 1e3] for d, x in zip(cal, c)]
    data = {R.MARKET: line([50.0] * 270),
            'UP': line([10.0 + i for i in range(270)]),           # every close a new high
            'DN': line([500.0 - i for i in range(270)]),          # every close a new low
            'MID': line([110.0 if i == 259 else 100.0 + 20 * (i % 2) for i in range(270)])}
    fetch = lambda endpoint, symbol, **kw: eod(data[symbol]) if symbol in data else None
    d = cal[260]                                                  # its prior session is row 259
    picks = tmp_path / 'picks.csv'
    with open(picks, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['session', 'model', 'kind', 'ticker', 'side', 'r_pct'])
        w.writerow([d, 'claude', 'nominated', 'UP', 'LONG', '0.5'])         # follows
        w.writerow([d, 'claude', 'nominated', 'DN', 'SHORT', '0.4'])        # follows
        w.writerow([d, 'claude', 'nominated', 'UP', 'SHORT', '-0.3'])       # against
        w.writerow([d, 'claude', 'nominated', 'MID', 'LONG', '0.2'])        # pos 0.5: no setup
        w.writerow([d, 'claude', 'nominated', 'ZZ', 'LONG', '1.0'])         # no bars: unread
        w.writerow([cal[100], 'claude', 'nominated', 'UP', 'LONG', '0.1'])  # under 252 bars: unread
        w.writerow([d, 'deepseek', 'nominated', 'UP', 'LONG', '0.5'])       # not Claude's
        w.writerow([d, 'claude', 'nominated', 'DN', 'LONG', ''])            # not scored yet
    got = R.live(fetch=fetch, path=picks, first=cal[0], today=cal[-1])
    assert got['nominations_scored'] == 6
    assert got['follows_a_52_week_extreme'] == {'n': 2, 'right': 2, 'mean_r_pct': 0.45}
    assert got['against_a_52_week_extreme'] == {'n': 1, 'right': 0, 'mean_r_pct': -0.3}
    assert got['the_other_nominations']['n'] == 2                 # against + no setup
    assert got['prior_session_unread'] == 2 and got['names_without_bars'] == ['ZZ']
