#!/usr/bin/env python3
"""Day-161 (PREREGISTER_day161_rsi_extreme.md, council lab item 22): an RSI
extreme at the prior close, the council's overbought objection.

On the prior session d-1, from dividend-adjusted daily bars, with the brief's
own arithmetic (daily_technicals.from_series calls metrics.rsi: Wilder's
14-session RSI, pandas ewm with alpha 1/14, adjust=False):

    rsi = metrics.rsi(the name's closes up to and including d-1)

The name needs 252 daily bars up to and including d-1 (the brief holds about a
year), and d-1 must be the market's session before d. A setup is rsi >= 70
(overbought: LONG, a pick on the extreme's own side, as Claude's LONG CAE.TO at
74.7 on 2026-12-09) or rsi <= 30 (oversold: SHORT). On d

    y = side x (the name's 09:45 -> close - XIU's 09:45 -> close), in %.

REVERSES (y below zero) is the members' reading: a pick on the extreme's own
side loses after the entry. FOLLOWS (y above zero) is the opposite.

  primary    the 150 names, FMP 15-minute session prices 2024-01-02 -> 2026-10-29
  secondary  (a) the same names, daily open -> close against XIU's, 2016-01-04 ->
             (b) the point-in-time S&P 500, open -> close against SPY's

The counting code (rsi_series, readings, setups, deep, count) is the
registration's, committed with it on 2026-12-09; it reads prior-session closes
only, and no price on d. Bars are read from day-143's cache
(.rb-state/report_day_cache). No model.

    python rsi_extreme.py --count      # the registration's counts
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd

from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, START, US_MARKET,
                             describe, load, next_session)

RSI_PERIOD = 14                        # metrics.rsi's default, as daily_technicals calls it
MIN_BARS = 252                         # range52_extreme's eligibility: a year of bars up to d-1
HIGH, LOW = 70.0, 30.0                 # the members' "overbought" and "oversold"
DEEP_HIGH, DEEP_LOW = 80.0, 20.0       # a descriptive tier only


def rsi_series(closes, period=RSI_PERIOD):
    """Wilder's RSI at every close: metrics.rsi's arithmetic run once over the
    series. Being causal, value i is exactly metrics.rsi(closes[:i + 1]); NaN
    where metrics.rsi would return None (too few closes, or no loss yet)."""
    s = pd.Series(closes, dtype=float)
    delta = s.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    out = (100 - (100 / (1 + rs))).to_numpy(dtype=float, copy=True)
    out[:period] = np.nan              # metrics.rsi needs period + 1 closes
    return out


def readings(rows, nx, lo, hi, min_bars=MIN_BARS):
    """{d: rsi} for each session d in [lo, hi] whose prior session d-1 is a row
    of `rows` ([[date, o, h, l, c, vol]] ascending) with at least `min_bars`
    rows up to and including it; `nx` maps a market session to the next one.
    rsi is None where it is undefined."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    values = rsi_series([r[4] for r in rows])
    out = {}
    for i in range(min_bars - 1, len(rows)):
        d = nx.get(rows[i][0])
        if d is None or not (lo <= d <= hi):
            continue
        v = values[i]
        out[d] = float(v) if v == v else None
    return out


def setups(rsi_by_name, high=HIGH, low=LOW, member=None):
    """[(ticker, d, side, rsi)] in (d, ticker) order: LONG at rsi >= high,
    SHORT at rsi <= low. `member(d, ticker)` keeps only members on d."""
    out = []
    for t, by_d in rsi_by_name.items():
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
    """Setups at the deep tier: rsi >= 80 (LONG) or <= 20 (SHORT)."""
    return sum(1 for e in ev if (e[3] >= DEEP_HIGH if e[2] == 'LONG' else e[3] <= DEEP_LOW))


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
    rs = {t: readings(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(rs)
    window = sorted(d for d in nx.values() if START <= d <= END)
    eligible = sum(1 for by_d in rs.values() for v in by_d.values() if v is not None)

    rs_a = {t: readings(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a = setups(rs_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    rs_b = {t: readings(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b = setups(rs_b, member=member)

    first = lambda ev: ev[0][1] if ev else None
    return {'registered': 'PREREGISTER_day161_rsi_extreme.md',
            'rule': {'rsi_period': RSI_PERIOD, 'min_bars': MIN_BARS, 'high': HIGH, 'low': LOW},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        'name_days_with_rsi': eligible, **describe(primary),
                        'deep_tier': deep(primary)},
            'secondary_tsx_daily': {'window': [DAILY_START, END], 'first_setup': first(a),
                                    **describe(a), 'deep_tier': deep(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END],
                                              'first_setup': first(b), **describe(b),
                                              'deep_tier': deep(b)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--count', action='store_true', help="the registration's counts (no outcome read)")
    a = p.parse_args(argv)
    if a.count:
        json.dump(count(), sys.stdout, indent=1)
        print()
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
