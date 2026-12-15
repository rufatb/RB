#!/usr/bin/env python3
"""Day-163 (PREREGISTER_day163_trend.md, council lab item 24): a pick on the
trend's own side, the council's "trend intact" reading.

On the prior session d-1, from dividend-adjusted daily bars, with the brief's
own arithmetic (daily_technicals.from_series and context, on the closes up to
and including d-1):

    sma50_pct  = 100 x (close / mean(the last 50 closes) - 1)
    sma200_pct = 100 x (close / mean(the last 200 closes) - 1)
    macd_hist  = metrics.macd(closes)['hist']   (EMA 12 - EMA 26, less its EMA 9;
                                                 pandas ewm, adjust=False)

The name needs 252 daily bars up to and including d-1 (the brief holds about a
year; items 20, 22 and 23 used the same eligibility), and d-1 must be the
market's session before d. A setup is all three above zero (the close above
both averages and the MACD histogram positive: LONG, a pick on the trend's own
side, as Claude's LONG SHOP.TO on 2026-12-15, "trend intact (rsi 65, macd_hist
+4.8, sma200 +28%)") or all three below zero (SHORT). On d

    y = side x (the name's 09:45 -> close - XIU's 09:45 -> close), in %.

FOLLOWS (y above zero) is the members' reading: the trend carries on after the
entry, so a pick against it loses. REVERSES (y below zero) is the opposite.

  primary    the 150 names, FMP 15-minute session prices 2024-01-02 -> 2026-10-29
  secondary  (a) the same names, daily open -> close against XIU's, 2016-01-04 ->
             (b) the point-in-time S&P 500, open -> close against SPY's

The counting code (trend_series, readings, setups, stacked, count) is the
registration's, committed with it on 2026-12-15; it reads prior-session closes
only, and no price on d. Bars are read from day-143's cache
(.rb-state/report_day_cache), as items 17, 19, 20, 22 and 23. No model.

    python trend_align.py --count      # the registration's counts
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd

from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, START, US_MARKET,
                             describe, load, next_session)

MIN_BARS = 252                         # items 20, 22 and 23: a year of bars up to d-1
FAST, SLOW, SIGNAL = 12, 26, 9         # metrics.macd's defaults, as daily_technicals calls it
SHORT_SMA, LONG_SMA = 50, 200          # daily_technicals.context's sma50_pct and sma200_pct


def trend_series(closes):
    """(sma50_pct, sma200_pct, macd_hist) at every close, as arrays.

    Value i uses closes[:i + 1] only. The averages are the brief's exactly
    (daily_technicals.context). The MACD is metrics.macd's arithmetic run once
    over the series; the brief seeds its EWMs about a year back instead, which
    moves the histogram by a negligible amount (measured at registration). NaN
    where the brief would have no value (fewer than 50 or 200 closes; fewer
    than 35 for the MACD)."""
    s = pd.Series(closes, dtype=float)
    s50 = (100.0 * (s / s.rolling(SHORT_SMA).mean() - 1)).to_numpy(dtype=float, copy=True)
    s200 = (100.0 * (s / s.rolling(LONG_SMA).mean() - 1)).to_numpy(dtype=float, copy=True)
    line = s.ewm(span=FAST, adjust=False).mean() - s.ewm(span=SLOW, adjust=False).mean()
    hist = (line - line.ewm(span=SIGNAL, adjust=False).mean()).to_numpy(dtype=float, copy=True)
    hist[:SLOW + SIGNAL - 1] = np.nan  # metrics.macd needs slow + signal closes
    return s50, s200, hist


def readings(rows, nx, lo, hi, min_bars=MIN_BARS):
    """{d: (sma50_pct, sma200_pct, macd_hist)} for each session d in [lo, hi]
    whose prior session d-1 is a row of `rows` ([[date, o, h, l, c, vol]]
    ascending) with at least `min_bars` rows up to and including it; `nx` maps a
    market session to the next one. A value is None where it is undefined."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    s50, s200, hist = trend_series([r[4] for r in rows])
    f = lambda v: float(v) if v == v else None
    out = {}
    for i in range(min_bars - 1, len(rows)):
        d = nx.get(rows[i][0])
        if d is None or not (lo <= d <= hi):
            continue
        out[d] = (f(s50[i]), f(s200[i]), f(hist[i]))
    return out


def setups(read_by_name, member=None):
    """[(ticker, d, side, (sma50_pct, sma200_pct, macd_hist))] in (d, ticker)
    order: LONG when all three are above zero, SHORT when all three are below.
    A reading with any value missing (or exactly zero) is no setup.
    `member(d, ticker)` keeps only members on d."""
    out = []
    for t, by_d in read_by_name.items():
        for d, v in by_d.items():
            if any(x is None for x in v):
                continue
            if all(x > 0 for x in v):
                side = 'LONG'
            elif all(x < 0 for x in v):
                side = 'SHORT'
            else:
                continue
            if member is not None and not member(d, t):
                continue
            out.append((t, d, side, v))
    return sorted(out, key=lambda e: (e[1], e[0]))


def is_stacked(side, v):
    """The full stack, a descriptive tier: for a LONG the close above the
    50-day average and the 50-day above the 200-day (sma50_pct < sma200_pct);
    for a SHORT the mirror."""
    s50, s200, _ = v
    return s200 > s50 if side == 'LONG' else s200 < s50


def stacked(ev):
    """Setups in the full stack."""
    return sum(1 for e in ev if is_stacked(e[2], e[3]))


def seed_check(daily_by_name, nx, lo, hi, every=10, window=MIN_BARS):
    """The MACD seed: the histogram run over the whole series against
    metrics.macd on the `window` closes ending at d-1 (about the brief's year),
    on every `every`-th eligible session of each name. Returns the largest
    absolute difference, the largest relative to |hist|, and the sign
    disagreements among nonzero readings."""
    from metrics import macd
    worst_abs, worst_rel, flips, checked = 0.0, 0.0, 0, 0
    for rows in daily_by_name.values():
        rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
        closes = [r[4] for r in rows]
        _, _, hist = trend_series(closes)
        for i in range(window - 1, len(rows), every):
            d = nx.get(rows[i][0])
            if d is None or not (lo <= d <= hi) or hist[i] != hist[i]:
                continue
            got = macd(pd.Series(closes[i - window + 1:i + 1], dtype=float))['hist']
            if got is None:
                continue
            checked += 1
            diff = abs(got - hist[i])
            worst_abs = max(worst_abs, diff)
            if abs(hist[i]) > 0:
                worst_rel = max(worst_rel, diff / abs(hist[i]))
            if got != 0 and hist[i] != 0 and (got > 0) != (hist[i] > 0):
                flips += 1
    return {'checked': checked, 'max_abs_diff': worst_abs, 'max_rel_diff': worst_rel,
            'sign_disagreements': flips}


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
    rd = {t: readings(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(rd)
    window = sorted(d for d in nx.values() if START <= d <= END)
    eligible = sum(1 for by_d in rd.values() for v in by_d.values() if not any(x is None for x in v))
    seed = seed_check({t: tsx[t].get('daily') or [] for t in names}, nx, START, END)

    rd_a = {t: readings(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a = setups(rd_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    rd_b = {t: readings(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b = setups(rd_b, member=member)

    first = lambda ev: ev[0][1] if ev else None
    return {'registered': 'PREREGISTER_day163_trend.md',
            'rule': {'min_bars': MIN_BARS, 'sma': [SHORT_SMA, LONG_SMA],
                     'macd': [FAST, SLOW, SIGNAL]},
            'macd_seed_check': seed,
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        'name_days_with_all_three': eligible, **describe(primary),
                        'stacked': stacked(primary)},
            'secondary_tsx_daily': {'window': [DAILY_START, END], 'first_setup': first(a),
                                    **describe(a), 'stacked': stacked(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END],
                                              'first_setup': first(b), **describe(b),
                                              'stacked': stacked(b)}}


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
