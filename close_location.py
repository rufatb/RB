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

The counting code (location, locations, setups, deep, count) is the
registration's, committed with it on 2026-12-11 (6b4b3cc); it reads
prior-session daily bars only, and no price on d. The scoring below was added
in its own commit before the one look. Bars are read from day-143's cache
(.rb-state/report_day_cache); the live record's prior sessions come from FMP
daily bars fetched at the run. No model.

    python close_location.py --count      # the registration's counts
    python close_location.py --run        # the one look: data/close_location_day162.json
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


# ── the scoring (added before the run; the counting code above is unchanged) ─

import concurrent.futures as cf
import csv
import datetime as dt

import numpy as np

from daily_technicals import ATR_WINDOW
from faded_gap import blocks, placebo, stat
from range52_extreme import context_by_d, outcomes, positions as range52_positions
from replay_fmp_analyst import clustered
from volume_relative import PICKS, ROOT, SECTORS, legs, sector_medians, sign

OUT = ROOT/'data'/'close_location_day162.json'
LIVE_FIRST = '2026-10-14'
COST_PER_PICK = 0.13                   # the measured round trip, day-132b
PLANTED, DRAWS, SEED = 0.20, 2000, 162
BAR_T, BAR_P = 3.0, 0.01
BIG_MOVE_ATR = 1.0                     # a d-1 move of a normal day or more the close's way
WIDE_ATR = 1.0                         # a d-1 range of a normal day or more
BAND52 = 0.05                          # item 20's band, for the overlap split
REGISTERED = {'primary_setups': 24180, 'primary_long': 13502, 'primary_short': 10678,
              'primary_sessions': 711, 'primary_names': 149, 'primary_deep': 5498,
              'tsx_daily_setups': 87334, 'tsx_daily_sessions': 2613,
              'sp500_setups': 309734, 'sp500_sessions': 2619, 'sp500_names': 662}


def ranges(rows, nx, lo, hi):
    """{d: d-1's range (high - low) in ATR14}, the ATR as daily_technicals
    computes it over the 14 true ranges ending at d-1; None when it is zero."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    out = {}
    for i in range(ATR_WINDOW, len(rows)):
        d = nx.get(rows[i][0])
        if d is None or not (lo <= d <= hi):
            continue
        trs = [max(rows[k][2] - rows[k][3], abs(rows[k][2] - rows[k - 1][4]),
                   abs(rows[k][3] - rows[k - 1][4])) for k in range(i - ATR_WINDOW + 1, i + 1)]
        atr = sum(trs) / ATR_WINDOW
        out[d] = (rows[i][2] - rows[i][3]) / atr if atr > 0 else None
    return out


def score(found, tsx, sector_of, med, ctx, pos52, rng_atr):
    """(events, unscored): each setup's outcomes on d. `y` is the registered
    outcome, against XIU's 09:45 -> close; `sector`, `raw`, `pre` and `noon` are
    descriptive, as are `move_atr`, `pos52` and `range_atr` (on d-1). A setup
    whose name or XIU has no 09:45 -> close on d is not scored."""
    xb = tsx[MARKET]['bars']
    ev, unscored = [], 0
    for t, d, side, v in found:
        own, mk = legs(tsx[t]['bars'].get(d)), legs(xb.get(d))
        if own.get('close') is None or mk.get('close') is None:
            unscored += 1
            continue
        s, c, g = sign(side), (ctx.get(t) or {}).get(d) or {}, sector_of(t)
        m = med.get((g, d, 'close')) if g else None
        e = {'ticker': t, 'session': d, 'side': side, 'clv': v,
             'move_atr': c.get('move_atr'), 'pos52': (pos52.get(t) or {}).get(d),
             'range_atr': (rng_atr.get(t) or {}).get(d),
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
        ev.append({'ticker': t, 'session': d, 'side': side, 'clv': v,
                   'y': sign(side) * (100 * (r[4] / r[1] - 1) - m)})
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def sides(evs):
    return {'LONG after a close in the top tenth': stat([e for e in evs if e['side'] == 'LONG']),
            'SHORT after a close in the bottom tenth': stat([e for e in evs if e['side'] == 'SHORT'])}


def leg_mean(evs, side):
    """One leg's mean y, unrounded; None with fewer than two events."""
    ys = [e['y'] for e in evs if e['side'] == side]
    return float(np.mean(ys)) if len(ys) >= 2 else None


def verdict(evs, draws, secondary_means):
    """Items 20 and 22's bar (range52_extreme.verdict), at seed 162; rejection #78."""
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
            'verdict': name, 'rejection_78': name not in ('FOLLOWS', 'REVERSES')}


def is_deep(e):
    """The deep tier: clv >= 0.98 for a LONG, <= 0.02 for a SHORT."""
    return e['clv'] >= DEEP_HIGH if e['side'] == 'LONG' else e['clv'] <= DEEP_LOW


def wide_day(e):
    """d-1's range was a normal day (ATR14) or more."""
    return e.get('range_atr') is not None and e['range_atr'] >= WIDE_ATR


def at_52_extreme(e):
    """Also item 20's setup on the same side: pos52 >= 0.95 LONG, <= 0.05 SHORT."""
    p = e.get('pos52')
    if p is None:
        return False
    return p >= 1 - BAND52 if e['side'] == 'LONG' else p <= BAND52


def big_move(e):
    """d-1 moved a normal day or more the close's way."""
    return e.get('move_atr') is not None and sign(e['side']) * e['move_atr'] >= BIG_MOVE_ATR


def live(fetch=None, path=PICKS, first=LIVE_FIRST, today=None):
    """Claude's scored council nominations since `first`, by their prior
    session's close: on its own side, against it (NA.TO's case on 12-11), or
    neither (the same definitions, on FMP daily bars for the nominated names
    fetched now). A count only."""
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
    cl = {t: locations(b or [], nx, first, today) for t, b in got.items()}
    found = {(t, d): side for t, d, side, _ in setups(cl)}
    groups, unread = {'own': [], 'against': [], 'neither': []}, 0
    for r in rows:
        if r['session'] not in cl.get(r['ticker'], {}):
            unread += 1                    # no bars, too little history, or no prior session
            continue
        side = found.get((r['ticker'], r['session']))   # a bar with no range is no setup
        groups['neither' if side is None else 'own' if side == r['side'] else 'against'].append(r)

    def summ(rs_):
        ys = [float(r['r_pct']) for r in rs_]
        return {'n': len(ys), 'right': sum(y > 0 for y in ys),
                'mean_r_pct': round(float(np.mean(ys)), 3) if ys else None}

    return {'window': [first, today], 'nominations_scored': len(rows), 'names_fetched': len(tickers),
            'names_without_bars': sorted(t for t, b in got.items() if not b),
            'prior_session_unread': unread,
            'on_the_closes_own_side': summ(groups['own']),
            'against_the_close': summ(groups['against']),
            'neither': summ(groups['neither']),
            'against_detail': ['%s %s %s %+.2f%%' % (r['session'], r['side'], r['ticker'], float(r['r_pct']))
                               for r in groups['against']],
            'fetch_failures': getattr(fetch, 'failures', None),
            'note': 'far too few to judge; a count, never a verdict'}


def counts_now(primary, a_found, b_found):
    now = {'primary_setups': len(primary), 'primary_long': sum(e[2] == 'LONG' for e in primary),
           'primary_short': sum(e[2] == 'SHORT' for e in primary),
           'primary_sessions': len({e[1] for e in primary}), 'primary_names': len({e[0] for e in primary}),
           'primary_deep': deep(primary),
           'tsx_daily_setups': len(a_found), 'tsx_daily_sessions': len({e[1] for e in a_found}),
           'sp500_setups': len(b_found), 'sp500_sessions': len({e[1] for e in b_found}),
           'sp500_names': len({e[0] for e in b_found})}
    return {k: {'now': now[k], 'registered': REGISTERED[k]} for k in REGISTERED}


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
    cl = {t: locations(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(cl)
    ctx = {t: context_by_d(tsx[t].get('daily') or [], nx, START, END) for t in names}
    pos52 = {t: range52_positions(tsx[t].get('daily') or [], nx, START, END) for t in names}
    rng_atr = {t: ranges(tsx[t].get('daily') or [], nx, START, END) for t in names}
    cal = sorted(d for d in tsx[MARKET]['bars'] if START <= d <= END)
    med = sector_medians(tsx, names, sector_of, cal)
    ev, unscored = score(primary, tsx, sector_of, med, ctx, pos52, rng_atr)
    outs, cal_pos = outcomes(tsx, names, cal)
    draws, skipped = placebo(ev, outs, cal_pos, draws=DRAWS, seed=SEED)

    cl_a = {t: locations(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a_found = setups(cl_a)
    xiu_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in tsx[MARKET]['daily'] if r[1] and r[4]}
    ev_a, unscored_a = score_daily(a_found, tsx, xiu_oc.get)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    cl_b = {t: locations(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b_found = setups(cl_b, member=member)
    spy_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in us[US_MARKET]['daily'] if r[1] and r[4]}
    ev_b, unscored_b = score_daily(b_found, us, spy_oc.get)

    sec_a, sec_b = stat(ev_a), stat(ev_b)
    v = verdict(ev, draws, [sec_a['mean_pct'], sec_b['mean_pct']])
    result = {
        'registered': 'PREREGISTER_day162_close_location.md', 'run_on': dt.date.today().isoformat(),
        'window': [START, END], 'names': len(names), 'seed': SEED,
        'rule': {'min_bars': MIN_BARS, 'high': HIGH, 'low': LOW},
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
            'deep_tier': stat([e for e in ev if is_deep(e)]),
            'rest_of_the_band': stat([e for e in ev if not is_deep(e)]),
            'deep_tier_by_side': {s: stat([e for e in ev if e['side'] == s and is_deep(e)])
                                  for s in ('LONG', 'SHORT')},
            'a_wide_day': stat([e for e in ev if wide_day(e)]),
            'a_narrower_day': stat([e for e in ev if e.get('range_atr') is not None and not wide_day(e)]),
            'big_move_the_closes_way': stat([e for e in ev if big_move(e)]),
            'no_big_move': stat([e for e in ev if e.get('move_atr') is not None and not big_move(e)]),
            'also_at_the_52_week_extreme': stat([e for e in ev if at_52_extreme(e)]),
            'not_at_the_52_week_extreme': stat([e for e in ev if not at_52_extreme(e)]),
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
