"""Day-157 (PREREGISTER_day157_volume_relative.md): the registration's counting
code. The move, rvol and the sector-relative move use prior-session bars only,
the sector median includes the name and needs three members, and the setup is
|rel| >= 1 on rvol >= 1.5, following rel. Synthetic bars only; no network."""
import pandas as pd
import pytest

import volume_relative as V

CAL = [d.date().isoformat() for d in pd.bdate_range('2024-01-01', periods=40)]
NX = V.next_session([[d] for d in CAL])


def flat(n=40, vol=1000.0, last_vol=None, last_close=None, skip=()):
    """[[date, o, h, l, c, vol]] on CAL: close 100 every session, volume `vol`,
    the session at index `n-1` with `last_vol` / `last_close` when given, and
    the sessions in `skip` missing."""
    rows = []
    for i, d in enumerate(CAL[:n]):
        if i in skip:
            continue
        c = last_close if (i == n - 1 and last_close is not None) else 100.0
        v = last_vol if (i == n - 1 and last_vol is not None) else vol
        rows.append([d, 100.0, max(c, 100.0) + 1, min(c, 100.0) - 1, c, v])
    return rows


def test_move_and_rvol_come_from_the_prior_session():
    rows = flat(n=30, last_vol=3000.0, last_close=103.0)
    d1 = CAL[29]
    d = NX[d1]
    move, rvol, clv = V.prior(rows, NX, CAL[0], CAL[-1])[d]
    assert move == pytest.approx(3.0)
    assert rvol == pytest.approx(3.0)          # 3000 / mean of the 20 sessions before, 1000
    assert clv == pytest.approx((103.0 - 99.0) / (104.0 - 99.0))


def test_rvol_needs_twenty_consecutive_sessions_before():
    short = flat(n=15)
    got = V.prior(short, NX, CAL[0], CAL[-1])
    assert got and all(r is None for _, r, _ in got.values())
    holed = flat(n=30, skip=(20,))              # a missing session inside the window
    d = NX[CAL[29]]
    assert V.prior(holed, NX, CAL[0], CAL[-1])[d][1] is None
    assert V.prior(holed, NX, CAL[0], CAL[-1])[d][0] == pytest.approx(0.0)


def test_a_missing_prior_session_gives_no_move():
    rows = flat(n=30, skip=(28,))               # d-2 missing for d after CAL[29]
    d = NX[CAL[29]]
    assert d not in V.prior(rows, NX, CAL[0], CAL[-1])


def test_the_session_itself_is_never_read():
    rows = flat(n=31, last_vol=5000.0, last_close=97.0)
    d = CAL[29]                                  # d-1 is CAL[28]; CAL[29] and CAL[30] come after
    before = V.prior(rows, NX, CAL[0], CAL[-1])[d]
    changed = [r[:] for r in rows]
    changed[29] = [CAL[29], 1.0, 500.0, 0.5, 400.0, 9e9]
    changed[30] = [CAL[30], 2.0, 600.0, 0.5, 300.0, 1.0]
    assert V.prior(changed, NX, CAL[0], CAL[-1])[d] == before


def test_the_sector_median_includes_the_name_and_needs_three():
    d = '2024-02-01'
    pr = {'A': {d: (5.0, 2.0, 1.0)}, 'B': {d: (1.0, 1.0, 0.5)}, 'C': {d: (0.0, 1.0, 0.5)},
          'D': {d: (4.0, 3.0, 0.0)}, 'E': {d: (-2.0, 3.0, 0.0)}}
    group = {'A': 'X', 'B': 'X', 'C': 'X', 'D': 'Y', 'E': 'Y'}.get
    rel = V.relative(pr, group)
    assert rel[('A', d)] == pytest.approx(4.0)   # 5 - median(5, 1, 0) = 5 - 1
    assert rel[('C', d)] == pytest.approx(-1.0)
    assert ('D', d) not in rel and ('E', d) not in rel   # sector Y has two members


def test_the_setup_follows_rel_on_heavy_volume_only():
    d = '2024-02-01'
    pr = {'A': {d: (5.0, 2.0, 1.0)}, 'B': {d: (1.0, 1.4, 0.5)}, 'C': {d: (-3.0, 1.5, 0.1)},
          'D': {d: (1.0, None, 0.5)}}
    rel = {('A', d): 4.0, ('B', d): 2.0, ('C', d): -1.0, ('D', d): 1.5}
    got = V.setups(pr, rel)
    assert [(t, s) for t, _, s, *_ in got] == [('A', 'LONG'), ('C', 'SHORT')]
    parent = V.setups(pr, rel, rvol_min=None)
    assert [t for t, *_ in parent] == ['A', 'B', 'C', 'D']
    small = {('A', d): 0.99}
    assert V.setups(pr, small) == []


def test_membership_filters_the_survivor_panel():
    d = '2024-02-01'
    pr = {'A': {d: (5.0, 2.0, 1.0)}, 'B': {d: (-5.0, 2.0, 0.0)}}
    rel = V.market_relative(pr, {d: (1.0, 1.0, 0.5)})
    assert rel[('A', d)] == pytest.approx(4.0) and rel[('B', d)] == pytest.approx(-6.0)
    got = V.setups(pr, rel, member=lambda day, t: t == 'B')
    assert [t for t, *_ in got] == ['B']


# ── the scoring (added before the run) ───────────────────────────────────────

import csv

import numpy as np


def bars_on(d, open_, at945, noon, close):
    return {d: [open_, at945, noon, close]}


def test_the_outcome_is_against_the_sector_median_with_the_name_included():
    d = '2024-03-01'
    tsx = {'A': {'bars': bars_on(d, 100, 100, 101, 104)}, 'B': {'bars': bars_on(d, 50, 50, 50, 51)},
           'C': {'bars': bars_on(d, 20, 20, 20, 20)}, 'D': {'bars': bars_on(d, 10, 10, 10, 11)},
           'E': {'bars': bars_on(d, 10, 10, 10, 10)}, V.MARKET: {'bars': bars_on(d, 30, 30, 30, 30.3)}}
    group = {'A': 'X', 'B': 'X', 'C': 'X', 'D': 'Y', 'E': 'Y'}.get
    med = V.sector_medians(tsx, ['A', 'B', 'C', 'D', 'E'], group, [d])
    assert med[('X', d, 'close')] == pytest.approx(2.0)           # median(4, 2, 0)
    assert ('Y', d, 'close') not in med                           # two members
    found = [('A', d, 'SHORT', -2.0, 2.0, 0.1), ('D', d, 'LONG', 2.0, 2.0, 0.9)]
    ev, unscored = V.score(found, tsx, group, med)
    assert unscored == 1 and len(ev) == 1
    assert ev[0]['y'] == pytest.approx(-(4.0 - 2.0))
    assert ev[0]['raw'] == pytest.approx(-4.0)
    assert ev[0]['xiu'] == pytest.approx(-(4.0 - 1.0))
    assert ev[0]['noon'] == pytest.approx(-(1.0 - 0.0))           # median noon of (1, 0, 0) is 0


def events(values, per_session=2):
    return [{'ticker': 'T%d' % (i % 7), 'session': '2024-%03d' % (i // per_session), 'side': 'LONG', 'y': v}
            for i, v in enumerate(values)]


def test_the_verdict_labels():
    rng = np.random.default_rng(1)
    strong = events(list(0.5 + 0.3 * rng.standard_normal(400)))
    assert V.verdict(strong, np.zeros(2000), [0.1, 0.2])['verdict'] == 'FOLLOWS'
    assert V.verdict(strong, np.zeros(2000), [0.1, -0.2])['verdict'] == 'NULL'   # a secondary disagrees
    reverse = events(list(-0.5 + 0.3 * rng.standard_normal(400)))
    assert V.verdict(reverse, np.zeros(2000), [-0.1, -0.2])['verdict'] == 'REVERSES'
    noise = events(list(0.3 * rng.standard_normal(400)))
    got = V.verdict(noise, np.zeros(2000), [0.1, 0.2])
    assert abs(got['primary']['t']) < 3
    assert got['verdict'] == 'NULL' and got['rejection_74']
    few = events(list(5 * rng.standard_normal(10)))
    assert V.verdict(few, np.zeros(2000), [0.1, 0.2])['verdict'] == 'UNDERPOWERED'
    assert got['control']['t_planted'] == pytest.approx(0.20 / got['primary']['se'], rel=1e-2)


def test_the_run_gets_one_look(tmp_path):
    out = tmp_path / 'volume_relative_day157.json'
    out.write_text('{}')
    with pytest.raises(SystemExit, match='one look'):
        V.run(out=out)


def eod(rows):
    return [{'date': r[0], 'adjOpen': r[1], 'adjHigh': r[2], 'adjLow': r[3], 'adjClose': r[4],
             'volume': r[5]} for r in rows]


def test_the_live_record_classifies_nominations(tmp_path):
    cal = CAL[:27]
    d = cal[25]                                                   # prior session cal[24]
    base = flat(n=27)
    heavy = [r[:] for r in base]
    heavy[24] = [cal[24], 100.0, 104.0, 99.0, 103.0, 3000.0]      # +3% on 3x volume
    data = {V.MARKET: base, 'A': heavy, 'B': base, 'C': base}
    fetch = lambda endpoint, symbol, **kw: eod(data[symbol]) if symbol in data else None
    picks = tmp_path / 'picks.csv'
    with open(picks, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['session', 'model', 'kind', 'ticker', 'side', 'r_pct'])
        w.writerow([d, 'claude', 'nominated', 'A', 'LONG', '0.5'])
        w.writerow([d, 'claude', 'nominated', 'A', 'SHORT', '-0.5'])
        w.writerow([d, 'claude', 'nominated', 'B', 'SHORT', '0.2'])
        w.writerow([d, 'claude', 'nominated', 'Z', 'LONG', '1.0'])     # no bars: unread
        w.writerow([d, 'deepseek', 'nominated', 'A', 'LONG', '0.5'])   # not Claude's
    got = V.live(fetch=fetch, path=picks, first=cal[0], today=cal[-1], names=['A', 'B', 'C'],
                 sector_of=lambda t: 'X')
    assert got['follows_a_heavy_volume_move'] == {'n': 1, 'right': 1, 'mean_r_pct': 0.5}
    assert got['against_a_heavy_volume_move']['n'] == 1
    assert got['the_other_nominations']['n'] == 2                  # against + no setup
    assert got['prior_session_unread'] == 1 and got['names_without_bars'] == ['Z']
