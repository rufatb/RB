#!/usr/bin/env python3
"""Day-158 (PREREGISTER_day158_range52.md, council lab item 20): a close at the
52-week extreme, Claude's trend-persistence thesis.

On the prior session d-1, from dividend-adjusted daily bars, with the brief's
own arithmetic (daily_technicals.context, `range52_pos`):

    pos = (close(d-1) - the lowest close of the 252 sessions ending at d-1)
          / (the highest close of those sessions - the lowest)

The name needs 252 daily bars up to and including d-1, and d-1 must be the
market's session before d. A setup is pos >= 0.95 (at or near the 52-week
high: LONG) or pos <= 0.05 (at or near the 52-week low: SHORT). It follows the
trend. On d

    y = side x (the name's 09:45 -> close - XIU's 09:45 -> close), in %.

  primary    the 150 names, FMP 15-minute session prices 2024-01-02 -> 2026-10-29
  secondary  (a) the same names, daily open -> close against XIU's, 2016-01-04 ->
             (b) the point-in-time S&P 500, open -> close against SPY's

This file holds the counting code, committed with the registration on
2026-12-03; it reads prior-session closes only, and no price on d. The scoring
is added in its own commit before the one look, next weekday. Bars are read
from day-143's cache (.rb-state/report_day_cache). No model.

    python range52_extreme.py --count      # the registration's counts
"""
from __future__ import annotations

import argparse
import json
import sys

from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, START, US_MARKET,
                             describe, load, next_session)

RANGE_WINDOW = 252                     # daily_technicals.context: closes.iloc[-252:]
BAND = 0.05                            # the top (bottom) twentieth of the 52-week range


def positions(rows, nx, lo, hi, window=RANGE_WINDOW):
    """{d: pos} for each session d in [lo, hi] whose prior session d-1 is a row
    of `rows` ([[date, o, h, l, c, vol]] ascending) with at least `window` rows
    up to and including it; `nx` maps a market session to the next one. pos is
    d-1's close within the range of the last `window` closes, or None when
    that range is flat."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    closes = [r[4] for r in rows]
    out = {}
    for i in range(window - 1, len(rows)):
        d = nx.get(rows[i][0])
        if d is None or not (lo <= d <= hi):
            continue
        tail = closes[i - window + 1:i + 1]
        high, low = max(tail), min(tail)
        out[d] = (closes[i] - low) / (high - low) if high > low else None
    return out


def setups(pos_by_name, band=BAND, member=None):
    """[(ticker, d, side, pos)] in (d, ticker) order: LONG at pos >= 1 - band,
    SHORT at pos <= band. `member(d, ticker)` keeps only members on d."""
    out = []
    for t, by_d in pos_by_name.items():
        for d, p in by_d.items():
            if p is None:
                continue
            if p >= 1 - band:
                side = 'LONG'
            elif p <= band:
                side = 'SHORT'
            else:
                continue
            if member is not None and not member(d, t):
                continue
            out.append((t, d, side, p))
    return sorted(out, key=lambda e: (e[1], e[0]))


def exact(ev):
    """Setups whose close IS the 52-week closing high (LONG) or low (SHORT)."""
    return sum(1 for e in ev if e[3] == (1.0 if e[2] == 'LONG' else 0.0))


def count():
    """The registration's counts: setups from prior-session closes only."""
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
    pos = {t: positions(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(pos)
    window = sorted(d for d in nx.values() if START <= d <= END)
    eligible = sum(1 for by_d in pos.values() for p in by_d.values() if p is not None)

    pos_a = {t: positions(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a = setups(pos_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    pos_b = {t: positions(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b = setups(pos_b, member=member)

    first = lambda ev: ev[0][1] if ev else None
    return {'registered': 'PREREGISTER_day158_range52.md',
            'rule': {'range_window': RANGE_WINDOW, 'band': BAND},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        'name_days_with_pos': eligible, **describe(primary),
                        'exact_extreme': exact(primary)},
            'secondary_tsx_daily': {'window': [DAILY_START, END], 'first_setup': first(a),
                                    **describe(a), 'exact_extreme': exact(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END],
                                              'first_setup': first(b), **describe(b),
                                              'exact_extreme': exact(b)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--count', action='store_true', help="the registration's counts (no outcome read)")
    a = p.parse_args(argv)
    if not a.count:
        p.error('nothing to do: --count (the scoring is added before the run)')
    json.dump(count(), sys.stdout, indent=1)
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
