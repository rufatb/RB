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

The counting code (trend_series, readings, setups, is_stacked, stacked,
seed_check, count) is the registration's, committed with it on 2026-12-15
(36357b5); it reads prior-session closes only, and no price on d. The scoring
below was added in its own commit before the one look. Bars are read from
day-143's cache (.rb-state/report_day_cache), as items 17, 19, 20, 22 and 23;
the live record's prior sessions come from FMP daily bars fetched at the run.
No model.

    python trend_align.py --count      # the registration's counts
    python trend_align.py --run        # the one look: data/trend_align_day163.json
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


# ── the scoring (added before the run; the counting code above is unchanged) ─

import concurrent.futures as cf
import csv
import datetime as dt

from faded_gap import blocks, placebo, stat
from range52_extreme import context_by_d, outcomes, positions as range52_positions
from replay_fmp_analyst import clustered
from rsi_extreme import readings as rsi_readings
from volume_relative import PICKS, ROOT, SECTORS, legs, sector_medians, sign

OUT = ROOT/'data'/'trend_align_day163.json'
LIVE_FIRST = '2026-10-14'
COST_PER_PICK = 0.13                   # the measured round trip, day-132b
PLANTED, DRAWS, SEED = 0.20, 2000, 163
BAR_T, BAR_P = 3.0, 0.01
BIG_MOVE_ATR = 1.0                     # a d-1 move of a normal day or more the trend's way
FAR_200 = 20.0                         # |sma200_pct| of 20% or more (SHOP.TO's +28%)
BAND52 = 0.05                          # item 20's band, for the overlap split
RSI_HIGH, RSI_LOW = 70.0, 30.0         # item 22's extremes, for the overlap split
REGISTERED = {'primary_setups': 46935, 'primary_long': 34638, 'primary_short': 12297,
              'primary_sessions': 711, 'primary_names': 149, 'primary_stacked': 37331,
              'tsx_daily_setups': 162499, 'tsx_daily_sessions': 2613,
              'sp500_setups': 567990, 'sp500_sessions': 2620, 'sp500_names': 662}


def score(found, tsx, sector_of, med, ctx, pos52, rsi_by):
    """(events, unscored): each setup's outcomes on d. `y` is the registered
    outcome, against XIU's 09:45 -> close; `sector`, `raw`, `pre` and `noon` are
    descriptive, as are `move_atr`, `pos52` and `rsi` (on d-1). A setup whose
    name or XIU has no 09:45 -> close on d is not scored."""
    xb = tsx[MARKET]['bars']
    ev, unscored = [], 0
    for t, d, side, v in found:
        own, mk = legs(tsx[t]['bars'].get(d)), legs(xb.get(d))
        if own.get('close') is None or mk.get('close') is None:
            unscored += 1
            continue
        s, c, g = sign(side), (ctx.get(t) or {}).get(d) or {}, sector_of(t)
        m = med.get((g, d, 'close')) if g else None
        e = {'ticker': t, 'session': d, 'side': side, 's50': v[0], 's200': v[1], 'hist': v[2],
             'move_atr': c.get('move_atr'), 'pos52': (pos52.get(t) or {}).get(d),
             'rsi': (rsi_by.get(t) or {}).get(d),
             'y': s * (own['close'] - mk['close']), 'raw': s * own['close'],
             'sector': s * (own['close'] - m) if m is not None else None}
        for k in ('pre', 'noon'):
            e[k] = s * (own[k] - mk[k]) if own.get(k) is not None and mk.get(k) is not None else None
        ev.append(e)
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def score_daily(found, data, ref):
    """(events, unscored): open -> close on d against `ref(d)` (the market's
    open -> close; None leaves it unscored)."""
    rows_of, ev, unscored = {}, [], 0
    for t, d, side, v in found:
        if t not in rows_of:
            rows_of[t] = {r[0]: r for r in data[t].get('daily') or []}
        r, m = rows_of[t].get(d), ref(d)
        if not (r and r[1] and r[4] and r[1] > 0 and r[4] > 0) or m is None:
            unscored += 1
            continue
        ev.append({'ticker': t, 'session': d, 'side': side, 's50': v[0], 's200': v[1], 'hist': v[2],
                   'y': sign(side) * (100 * (r[4] / r[1] - 1) - m)})
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def sides(evs):
    return {'LONG in an uptrend': stat([e for e in evs if e['side'] == 'LONG']),
            'SHORT in a downtrend': stat([e for e in evs if e['side'] == 'SHORT'])}


def leg_mean(evs, side):
    """One leg's mean y, unrounded; None with fewer than two events."""
    ys = [e['y'] for e in evs if e['side'] == side]
    return float(np.mean(ys)) if len(ys) >= 2 else None


def verdict(evs, draws, secondary_means):
    """Items 20, 22 and 23's bar (close_location.verdict), at seed 163;
    rejection #79."""
    pairs = [(e['session'], e['y']) for e in evs]
    mean, se, t = clustered(pairs) if len(pairs) >= 2 else (None, None, None)
    qs = blocks(evs)
    leg_means = [leg_mean(evs, s) for s in ('LONG', 'SHORT')]
    have = draws.size and mean is not None
    p_up = float(np.mean(draws >= mean)) if have else None
    p_down = float(np.mean(draws <= mean)) if have else None
    planted_t = PLANTED / se if se else None          # 0.20 / se, never (mean + 0.20) / se
    follows = {'mean_positive_t_at_least_3': mean is not None and mean > 0 and t is not None and t >= BAR_T,
               'all_four_blocks_positive': all(x is not None and x > 0 for x in qs),
               'placebo_p_under_0.01': p_up is not None and p_up < BAR_P,
               'mean_above_the_0.13_cost': mean is not None and mean - COST_PER_PICK > 0,
               'both_legs_positive': all(m is not None and m > 0 for m in leg_means),
               'both_secondary_means_positive': all(m is not None and m > 0 for m in secondary_means)}
    reverses = {'mean_negative_t_at_most_minus_3': mean is not None and mean < 0 and t is not None and t <= -BAR_T,
                'all_four_blocks_negative': all(x is not None and x < 0 for x in qs),
                'placebo_p_under_0.01': p_down is not None and p_down < BAR_P,
                'both_legs_negative': all(m is not None and m < 0 for m in leg_means),
                'both_secondary_means_negative': all(m is not None and m < 0 for m in secondary_means)}
    detected = planted_t is not None and planted_t >= BAR_T
    if not detected:
        name = 'UNDERPOWERED'
    else:
        name = 'FOLLOWS' if all(follows.values()) else 'REVERSES' if all(reverses.values()) else 'NULL'
    r = lambda x, k=4: None if x is None else round(float(x), k)
    return {'primary': stat(evs), 'legs': sides(evs), 'block_means_pct': [r(x) for x in qs],
            'cost_per_pick_pct': COST_PER_PICK,
            'placebo': {'draws': int(draws.size), 'seed': SEED, 'away_sessions': 5,
                        'p_one_sided_follows': p_up, 'p_one_sided_reverses': p_down,
                        'mean_of_draws_pct': r(draws.mean()) if draws.size else None,
                        'sd_of_draws_pct': r(draws.std()) if draws.size else None},
            'control': {'planted_pct': PLANTED, 't_planted': r(planted_t, 2), 'detected': detected,
                        'mde80_pct': r(2.8 * se) if se else None},
            'bar': {'follows': follows, 'reverses': reverses},
            'verdict': name, 'rejection_79': name not in ('FOLLOWS', 'REVERSES')}


def in_stack(e):
    """The full stack: a LONG with the 50-day above the 200-day, a SHORT with
    it below (is_stacked on the event's readings)."""
    return is_stacked(e['side'], (e['s50'], e['s200'], e['hist']))


def far_from_200(e):
    """|sma200_pct| of 20% or more (SHOP.TO's +28% on 12-14)."""
    return abs(e['s200']) >= FAR_200


def at_52_extreme(e):
    """Also item 20's setup on the same side: pos52 >= 0.95 LONG, <= 0.05 SHORT."""
    p = e.get('pos52')
    if p is None:
        return False
    return p >= 1 - BAND52 if e['side'] == 'LONG' else p <= BAND52


def at_rsi_extreme(e):
    """Also item 22's setup on the same side: RSI >= 70 LONG, <= 30 SHORT."""
    v = e.get('rsi')
    if v is None:
        return False
    return v >= RSI_HIGH if e['side'] == 'LONG' else v <= RSI_LOW


def big_move(e):
    """d-1 moved a normal day or more the trend's way."""
    return e.get('move_atr') is not None and sign(e['side']) * e['move_atr'] >= BIG_MOVE_ATR


def live(fetch=None, path=PICKS, first=LIVE_FIRST, today=None):
    """Claude's scored council nominations since `first`, by their prior
    session's trend: on its own side, against it, or neither (the same
    definitions, on FMP daily bars for the nominated names fetched now). A
    count only."""
    with open(path, newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['model'] == 'claude' and r['kind'] == 'nominated'
                and r['session'] >= first and r.get('r_pct') not in (None, '')]
    today = today or dt.date.today().isoformat()
    if fetch is None:
        import fmp_client as F
        import replay_weeks as W
        from replay_drift import Fetch
        F.load_key(str(ROOT/'.rb-state'))
        fetch = W.robust(Fetch(None))
    import report_day as RD
    lo = (dt.date.fromisoformat(first) - dt.timedelta(days=420)).isoformat()

    def bars(t):
        got = fetch('historical-price-eod/dividend-adjusted', symbol=t, **{'from': lo, 'to': today})
        return None if got is None else RD._eod(got, prefix='adj')

    mk = bars(MARKET)
    if not mk:
        return {'error': 'no %s daily bars' % MARKET}
    nx = next_session(mk)
    tickers = sorted({r['ticker'] for r in rows})
    with cf.ThreadPoolExecutor(8) as pool:
        got = dict(zip(tickers, pool.map(bars, tickers)))
    rd = {t: readings(b or [], nx, first, today) for t, b in got.items()}
    found = {(t, d): side for t, d, side, _ in setups(rd)}
    groups, unread = {'own': [], 'against': [], 'neither': []}, 0
    for r in rows:
        if r['session'] not in rd.get(r['ticker'], {}):
            unread += 1                    # no bars, too little history, or no prior session
            continue
        side = found.get((r['ticker'], r['session']))   # mixed readings are no setup
        groups['neither' if side is None else 'own' if side == r['side'] else 'against'].append(r)

    def summ(rs_):
        ys = [float(r['r_pct']) for r in rs_]
        return {'n': len(ys), 'right': sum(y > 0 for y in ys),
                'mean_r_pct': round(float(np.mean(ys)), 3) if ys else None}

    return {'window': [first, today], 'nominations_scored': len(rows), 'names_fetched': len(tickers),
            'names_without_bars': sorted(t for t, b in got.items() if not b),
            'prior_session_unread': unread,
            'on_the_trends_own_side': summ(groups['own']),
            'against_the_trend': summ(groups['against']),
            'neither': summ(groups['neither']),
            'against_detail': ['%s %s %s %+.2f%%' % (r['session'], r['side'], r['ticker'], float(r['r_pct']))
                               for r in groups['against']],
            'fetch_failures': getattr(fetch, 'failures', None),
            'note': 'far too few to judge; a count, never a verdict'}


def counts_now(primary, a_found, b_found):
    now = {'primary_setups': len(primary), 'primary_long': sum(e[2] == 'LONG' for e in primary),
           'primary_short': sum(e[2] == 'SHORT' for e in primary),
           'primary_sessions': len({e[1] for e in primary}), 'primary_names': len({e[0] for e in primary}),
           'primary_stacked': stacked(primary),
           'tsx_daily_setups': len(a_found), 'tsx_daily_sessions': len({e[1] for e in a_found}),
           'sp500_setups': len(b_found), 'sp500_sessions': len({e[1] for e in b_found}),
           'sp500_names': len({e[0] for e in b_found})}
    return {k: {'now': now[k], 'registered': REGISTERED[k]} for k in REGISTERED}


def split(evs, test):
    """The events that pass `test`, and the rest."""
    return stat([e for e in evs if test(e)]), stat([e for e in evs if not test(e)])


def run(live_fetch=None, out=OUT, force=False):
    if out.exists() and not force:
        raise SystemExit('%s exists: the registered test gets one look' % out.name)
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

    nx = next_session(tsx[MARKET]['daily'])
    rd = {t: readings(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(rd)
    ctx = {t: context_by_d(tsx[t].get('daily') or [], nx, START, END) for t in names}
    pos52 = {t: range52_positions(tsx[t].get('daily') or [], nx, START, END) for t in names}
    rsi_by = {t: rsi_readings(tsx[t].get('daily') or [], nx, START, END) for t in names}
    cal = sorted(d for d in tsx[MARKET]['bars'] if START <= d <= END)
    med = sector_medians(tsx, names, sector_of, cal)
    ev, unscored = score(primary, tsx, sector_of, med, ctx, pos52, rsi_by)
    outs, cal_pos = outcomes(tsx, names, cal)
    draws, skipped = placebo(ev, outs, cal_pos, draws=DRAWS, seed=SEED)

    rd_a = {t: readings(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a_found = setups(rd_a)
    xiu_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in tsx[MARKET]['daily'] if r[1] and r[4]}
    ev_a, unscored_a = score_daily(a_found, tsx, xiu_oc.get)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    rd_b = {t: readings(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b_found = setups(rd_b, member=member)
    spy_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in us[US_MARKET]['daily'] if r[1] and r[4]}
    ev_b, unscored_b = score_daily(b_found, us, spy_oc.get)

    sec_a, sec_b = stat(ev_a), stat(ev_b)
    v = verdict(ev, draws, [sec_a['mean_pct'], sec_b['mean_pct']])
    stack_in, stack_out = split(ev, in_stack)
    far, near = split(ev, far_from_200)
    x52, n52 = split(ev, at_52_extreme)
    xrsi, nrsi = split(ev, at_rsi_extreme)
    moved = [e for e in ev if e.get('move_atr') is not None]
    result = {
        'registered': 'PREREGISTER_day163_trend.md', 'run_on': dt.date.today().isoformat(),
        'window': [START, END], 'names': len(names), 'seed': SEED,
        'rule': {'min_bars': MIN_BARS, 'sma': [SHORT_SMA, LONG_SMA], 'macd': [FAST, SLOW, SIGNAL]},
        'counts': counts_now(primary, a_found, b_found),
        'unscored': {'primary': unscored, 'tsx_daily': unscored_a, 'sp500': unscored_b},
        'placebo_events_without_a_session': skipped,
        **v,
        'secondary': {
            'tsx_daily_open_to_close_vs_xiu': {'window': [DAILY_START, END], 'counted': len(a_found),
                                               'scored': len(ev_a), **sec_a, 'sides': sides(ev_a)},
            'point_in_time_sp500_daily_vs_spy': {'window': [DAILY_START, END], 'counted': len(b_found),
                                                 'scored': len(ev_b), **sec_b, 'sides': sides(ev_b)}},
        'descriptive': {
            'the_full_stack': stack_in, 'not_the_full_stack': stack_out,
            'the_full_stack_by_side': {s: stat([e for e in ev if e['side'] == s and in_stack(e)])
                                       for s in ('LONG', 'SHORT')},
            'far_from_the_200_day': far, 'nearer_the_200_day': near,
            'also_at_the_52_week_extreme': x52, 'not_at_the_52_week_extreme': n52,
            'also_at_an_rsi_extreme': xrsi, 'not_at_an_rsi_extreme': nrsi,
            'big_move_the_trends_way': stat([e for e in moved if big_move(e)]),
            'no_big_move': stat([e for e in moved if not big_move(e)]),
            'against_the_sector_median': stat(ev, key='sector'), 'raw': stat(ev, key='raw'),
            'open_to_0945_before_the_entry': stat(ev, key='pre'),
            '0945_to_noon': stat(ev, key='noon'),
            'by_year': {y: stat([e for e in ev if e['session'][:4] == y])
                        for y in sorted({e['session'][:4] for e in ev})}},
    }
    try:
        result['live_record'] = live(live_fetch)
    except Exception as exc:                       # descriptive only; named, never silent
        result['live_record'] = {'error': '%s: %s' % (type(exc).__name__, str(exc)[:120])}
    out.write_text(json.dumps(result, indent=1) + '\n')
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--count', action='store_true', help="the registration's counts (no outcome read)")
    g.add_argument('--run', action='store_true', help='the one registered look')
    a = p.parse_args(argv)
    if a.count:
        json.dump(count(), sys.stdout, indent=1)
        print()
        return 0
    got = run()
    shown = {k: got[k] for k in ('verdict', 'counts', 'unscored', 'primary', 'legs', 'block_means_pct',
                                 'placebo', 'control', 'bar')}
    print(json.dumps(shown, indent=1))
    print(json.dumps({'secondary_means': {k: v['mean_pct'] for k, v in got['secondary'].items()}}))
    print(json.dumps({k: v for k, v in got['live_record'].items() if k != 'against_detail'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
