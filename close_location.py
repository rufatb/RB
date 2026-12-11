#!/usr/bin/env python3
"""Day-162 (PREREGISTER_day162_close_location.md, council lab item 23): the
close at the session's high or low, the council's "closed at its low" objection.

On the prior session d-1, from dividend-adjusted daily bars, with the brief's
own levels (daily_technicals.context: `prev_high`, `prev_low` and the close,
`prev_close`, of the last completed session):

    clv = (close - low) / (high - low)          (None when high == low)

The name needs 252 daily bars up to and including d-1 (the brief holds about a
year; items 20 and 22 used the same eligibility), and d-1 must be the market's
session before d. A setup is clv >= 0.90 (the close in the top tenth of the
day's range: LONG, a pick on the close's own side) or clv <= 0.10 (the bottom
tenth: SHORT). On d

    y = side x (the name's 09:45 -> close - XIU's 09:45 -> close), in %.

FOLLOWS (y above zero) is the members' reading: a close at the low means
weakness that carries on after the open, so a pick against the close's side
(as Claude's LONG NA.TO on 2026-12-11, which closed at its low) loses.
REVERSES (y below zero) is the opposite.

  primary    the 150 names, FMP 15-minute session prices 2024-01-02 -> 2026-10-29
  secondary  (a) the same names, daily open -> close against XIU's, 2016-01-04 ->
             (b) the point-in-time S&P 500, open -> close against SPY's

The counting code (locations, setups, deep, count) is the registration's,
committed with it; it reads prior-session daily bars only, and no price on d.
The scoring is added in its own commit before the one look. Bars are read from
day-143's cache (.rb-state/report_day_cache). No model.

    python close_location.py --count      # the registration's counts
"""
from __future__ import annotations

import argparse
import json
import sys

from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, START, US_MARKET,
                             describe, load, next_session)

MIN_BARS = 252                         # items 20 and 22: a year of bars up to d-1
HIGH, LOW = 0.90, 0.10                 # the close in the top (bottom) tenth of d-1's range
DEEP_HIGH, DEEP_LOW = 0.98, 0.02       # "at its high" / "at its low": a descriptive tier only


def location(row):
    """The close's place in its own session's range, 0 at the low and 1 at the
    high; None for a bar with no range. `row` is [date, o, h, l, c, vol]."""
    h, l, c = row[2], row[3], row[4]
    return (c - l) / (h - l) if h > l else None


def locations(rows, nx, lo, hi, min_bars=MIN_BARS):
    """{d: clv} for each session d in [lo, hi] whose prior session d-1 is a row
    of `rows` ([[date, o, h, l, c, vol]] ascending) with at least `min_bars`
    rows up to and including it; `nx` maps a market session to the next one.
    clv is None for a bar with no range."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    out = {}
    for i in range(min_bars - 1, len(rows)):
        d = nx.get(rows[i][0])
        if d is None or not (lo <= d <= hi):
            continue
        out[d] = location(rows[i])
    return out


def setups(clv_by_name, high=HIGH, low=LOW, member=None):
    """[(ticker, d, side, clv)] in (d, ticker) order: LONG at clv >= high,
    SHORT at clv <= low. `member(d, ticker)` keeps only members on d."""
    out = []
    for t, by_d in clv_by_name.items():
        for d, v in by_d.items():
            if v is None:
                continue
            if v >= high:
                side = 'LONG'
            elif v <= low:
                side = 'SHORT'
            else:
                continue
            if member is not None and not member(d, t):
                continue
            out.append((t, d, side, v))
    return sorted(out, key=lambda e: (e[1], e[0]))


def deep(ev):
    """Setups at the deep tier: clv >= 0.98 (LONG) or <= 0.02 (SHORT)."""
    return sum(1 for e in ev if (e[3] >= DEEP_HIGH if e[2] == 'LONG' else e[3] <= DEEP_LOW))


def count():
    """The registration's counts: setups from prior-session daily bars only."""
    names = json.loads(NAMES.read_text())['names']
    tsx = load('tsx')
    missing = [t for t in [MARKET] + names if t not in tsx]
    if missing:
        raise SystemExit('the cache is incomplete: %d names missing (%s)'
                         % (len(missing), ', '.join(missing[:5])))
    us = load('us')
    if US_MARKET not in us:
        raise SystemExit('the cache is incomplete: no %s' % US_MARKET)

    nx = next_session(tsx[MARKET]['daily'])
    cl = {t: locations(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(cl)
    window = sorted(d for d in nx.values() if START <= d <= END)
    eligible = sum(1 for by_d in cl.values() for v in by_d.values() if v is not None)

    cl_a = {t: locations(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a = setups(cl_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    cl_b = {t: locations(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b = setups(cl_b, member=member)

    first = lambda ev: ev[0][1] if ev else None
    return {'registered': 'PREREGISTER_day162_close_location.md',
            'rule': {'min_bars': MIN_BARS, 'high': HIGH, 'low': LOW},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        'name_days_with_a_range': eligible, **describe(primary),
                        'deep_tier': deep(primary)},
            'secondary_tsx_daily': {'window': [DAILY_START, END], 'first_setup': first(a),
                                    **describe(a), 'deep_tier': deep(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END],
                                              'first_setup': first(b), **describe(b),
                                              'deep_tier': deep(b)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--count', action='store_true', required=True,
                   help="the registration's counts (no outcome read)")
    p.parse_args(argv)
    json.dump(count(), sys.stdout, indent=1)
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
