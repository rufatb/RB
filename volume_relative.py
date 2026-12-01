#!/usr/bin/env python3
"""Day-157 (PREREGISTER_day157_volume_relative.md, council lab item 19): a
heavy-volume move against the sector, Claude's recurring thesis.

On the prior session d-1 (d-2 the session before it), from dividend-adjusted
daily bars:

    move  = 100 x (close(d-1) / close(d-2) - 1)              day-137's arithmetic
    rel   = move - the median move of the name's sector that session, the name
            included, over the members with a move (at least 3), the sector
            labels of data/tsx_sectors.json  (prepare_factor_pool.sector_context)
    rvol  = volume(d-1) / the mean volume of the 20 sessions before d-1
                                                 (daily_technicals.from_series)

A setup is |rel| >= 1.0 and rvol >= 1.5. It follows the relative move: LONG
when rel > 0, SHORT when rel < 0. The bars d-21 .. d-1 must be the market's
consecutive sessions, and d the market's next session.

This commit holds the registration's counting code only. It reads prior-session
prices and volumes; no price on d is read. The scoring is added in its own
commit before the run, next weekday.

    python volume_relative.py --count      # the registration's counts
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT/'.rb-state'/'report_day_cache'
NAMES = ROOT/'data'/'report_day143_names.json'
SECTORS = ROOT/'data'/'tsx_sectors.json'
START, END = '2024-01-02', '2026-10-29'
DAILY_START = '2016-01-04'
MARKET, US_MARKET = 'XIU.TO', 'SPY'
REL_MIN, RVOL_MIN, RVOL_HIGH = 1.0, 1.5, 2.0
RVOL_WINDOW = 20                       # daily_technicals.RVOL_WINDOW
MIN_SECTOR_MEMBERS = 3                 # prepare_factor_pool.MIN_SECTOR_MEMBERS
RVOL_TIERS = ((0.0, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, float('inf')))


def next_session(daily):
    """{session: the next session} on a market's daily calendar."""
    ds = sorted(r[0] for r in daily)
    return {ds[i]: ds[i + 1] for i in range(len(ds) - 1)}


def prior(rows, nx, lo, hi):
    """{d: (move %, rvol or None, close location)} for each session d in
    [lo, hi] whose prior session d-1 is a row of `rows` ([[date, o, h, l, c,
    vol]] ascending) with d-2 the row before it, both the market's consecutive
    sessions. rvol needs the 20 rows before d-1 to be the market's consecutive
    sessions too, and a positive volume. The close location is
    (close - low) / (high - low) on d-1, or None for a bar with no range."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    out = {}
    for i in range(1, len(rows)):
        d1, d2 = rows[i], rows[i - 1]
        if nx.get(d2[0]) != d1[0]:
            continue
        d = nx.get(d1[0])
        if d is None or not (lo <= d <= hi):
            continue
        move = 100 * (d1[4] / d2[4] - 1)
        rvol = None
        if i >= RVOL_WINDOW:
            win = rows[i - RVOL_WINDOW:i + 1]
            if all(nx.get(win[k][0]) == win[k + 1][0] for k in range(RVOL_WINDOW)):
                vols = [r[5] for r in win[:-1]]
                if all(v is not None and v >= 0 for v in vols) and d1[5]:
                    mean = sum(vols) / RVOL_WINDOW
                    rvol = d1[5] / mean if mean > 0 else None
        clv = (d1[4] - d1[3]) / (d1[2] - d1[3]) if d1[2] > d1[3] else None
        out[d] = (move, rvol, clv)
    return out


def relative(prior_by_name, group_of):
    """{(ticker, d): rel}: each name's move against the median move of its
    group on the same d-1 (the name included), where the group has at least
    MIN_SECTOR_MEMBERS members with a move. `group_of` maps a ticker to its
    group label, or None to leave it out."""
    groups = {}
    for t, by_d in prior_by_name.items():
        g = group_of(t)
        if not g:
            continue
        for d, (move, _, _) in by_d.items():
            groups.setdefault((g, d), []).append((t, move))
    rel = {}
    for (_, d), members in groups.items():
        if len(members) < MIN_SECTOR_MEMBERS:
            continue
        median = statistics.median(m for _, m in members)
        for t, m in members:
            rel[(t, d)] = m - median
    return rel


def market_relative(prior_by_name, market_prior):
    """{(ticker, d): rel}: each name's move against the market's move on the
    same d-1. For the S&P 500 panel, which has no sector labels."""
    return {(t, d): move - market_prior[d][0]
            for t, by_d in prior_by_name.items()
            for d, (move, _, _) in by_d.items() if d in market_prior}


def setups(prior_by_name, rel, rel_min=REL_MIN, rvol_min=RVOL_MIN, member=None):
    """[(ticker, d, side, rel, rvol, clv)] in (d, ticker) order: |rel| >=
    rel_min and rvol >= rvol_min (rvol_min None: any rvol, the parent
    population of day-137 H1). Side follows rel."""
    out = []
    for (t, d), r in rel.items():
        if abs(r) < rel_min or r == 0:
            continue
        _, rvol, clv = prior_by_name[t][d]
        if rvol_min is not None and (rvol is None or rvol < rvol_min):
            continue
        if member is not None and not member(d, t):
            continue
        out.append((t, d, 'LONG' if r > 0 else 'SHORT', r, rvol, clv))
    return sorted(out, key=lambda e: (e[1], e[0]))


def load(kind):
    d = CACHE/kind
    if not d.exists():
        raise SystemExit('no cache: run `python report_day.py --fetch` first')
    return {f.stem: json.loads(f.read_text()) for f in d.glob('*.json')}


def describe(ev):
    return {'setups': len(ev), 'short': sum(e[2] == 'SHORT' for e in ev),
            'long': sum(e[2] == 'LONG' for e in ev),
            'sessions': len({e[1] for e in ev}), 'names': len({e[0] for e in ev})}


def tiers(parent):
    """Counts of the parent population (|rel| >= 1, any rvol) by rvol tier."""
    out = {}
    for lo, hi in RVOL_TIERS:
        k = '%.1f-%s' % (lo, 'up' if hi == float('inf') else '%.1f' % hi)
        out[k] = sum(1 for e in parent if e[4] is not None and lo <= e[4] < hi)
    out['no_rvol'] = sum(1 for e in parent if e[4] is None)
    return out


def tsx_panel(tsx, names, sector_of, lo, hi):
    nx = next_session(tsx[MARKET]['daily'])
    pr = {t: prior(tsx[t].get('daily') or [], nx, lo, hi) for t in names}
    return pr, relative(pr, sector_of)


def count():
    """The registration's counts: setups from prior-session data only."""
    names = json.loads(NAMES.read_text())['names']
    labels = json.loads(SECTORS.read_text())['sectors']
    sector_of = lambda t: (labels.get(t) or {}).get('sector')
    tsx = load('tsx')
    missing = [t for t in [MARKET] + names if t not in tsx]
    if missing:
        raise SystemExit('the cache is incomplete: %d names missing (%s)'
                         % (len(missing), ', '.join(missing[:5])))
    us = load('us')
    if US_MARKET not in us:
        raise SystemExit('the cache is incomplete: no %s' % US_MARKET)

    pr, rel = tsx_panel(tsx, names, sector_of, START, END)
    primary, parent = setups(pr, rel), setups(pr, rel, rvol_min=None)
    window = sorted(d for d in next_session(tsx[MARKET]['daily']).values() if START <= d <= END)

    pr_a, rel_a = tsx_panel(tsx, names, sector_of, DAILY_START, END)
    a = setups(pr_a, rel_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    pr_b = {t: prior(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    spy = prior(us[US_MARKET]['daily'], nx_us, DAILY_START, END)
    b = setups(pr_b, market_relative(pr_b, spy), member=member)

    return {'registered': 'PREREGISTER_day157_volume_relative.md',
            'rule': {'rel_min_pct': REL_MIN, 'rvol_min': RVOL_MIN, 'rvol_window': RVOL_WINDOW,
                     'min_sector_members': MIN_SECTOR_MEMBERS},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        **describe(primary),
                        'rvol_2_or_more': sum(1 for e in primary if e[4] >= RVOL_HIGH),
                        'rel_2_or_more': sum(1 for e in primary if abs(e[3]) >= 2.0)},
            'parent_any_rvol': {**describe(parent), 'by_rvol': tiers(parent)},
            'secondary_tsx_daily': {'window': [DAILY_START, END], **describe(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END], 'market_relative': True,
                                              **describe(b)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--count', action='store_true', help="the registration's counts (no outcome read)")
    a = p.parse_args(argv)
    if not a.count:
        p.error('only --count exists in this commit; the run is added before it runs')
    print(json.dumps(count(), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
