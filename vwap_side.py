#!/usr/bin/env python3
"""Day-164 (PREREGISTER_day164_vwap.md, council lab item 25): the prior close
against its VWAP, the council's "closed above VWAP" reading.

On the prior session d-1, with the brief's own arithmetic (`metrics.vwap`, the
volume-weighted typical price (H + L + C) / 3 over the regular session's bars,
and `last`, the regular session's last bar's close), from FMP fifteen-minute
bars:

    LONG  when d-1's last close is above d-1's VWAP (a pick on the close's side)
    SHORT when it is below

The brief's `vwap` exists only for a name whose prior session has the complete
bar grid (day-98's rule; day-133), so a setup needs all 26 fifteen-minute bars
of d-1, 09:30 through 15:45. On d

    y = side x (the name's 09:45 -> close - XIU's 09:45 -> close), in %.

FOLLOWS (y above zero) is the members' reading: a close above the VWAP is
buying that carries on after the open, and a close below it is selling that
does. REVERSES (y below zero) is the opposite.

  primary    the 150 names; d-1's VWAP from FMP 15-minute bars (with volume),
             fetched for this test (--fetch, .rb-state/vwap_day164); the outcome
             from day-143's cache (.rb-state/report_day_cache), 2024-01-02 ->
             2026-10-29
  secondary  daily bars carry one bar a day, so the VWAP's only version there is
             the one-bar typical price (H + L + C) / 3, and its side is the
             close against the middle of the day's range:
             (a) the same names, daily open -> close against XIU's, 2016-01-04 ->
             (b) the point-in-time S&P 500, open -> close against SPY's

The counting code (fetch, day_stats, sides, setups, proxy_sides, count,
brief_check) is the registration's, committed with it; it reads prior-session
bars only, and no price on d. The scoring is added in its own commit before
the one look. No model.

    python vwap_side.py --fetch      # the fifteen-minute bars, reduced per day
    python vwap_side.py --count      # the registration's counts
    python vwap_side.py --brief      # the brief's own vwap against this file's
    python vwap_side.py --run        # the one look: data/vwap_side_day164.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

from replay_chasing import months
from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, START, US_MARKET,
                             describe, load, next_session)

ROOT = Path(__file__).resolve().parent
VCACHE = ROOT/'.rb-state'/'vwap_day164'
FETCH_FROM = '2023-12-01'              # d-1 of the window's first session is 2023-12-29
GRID = tuple('%02d:%02d:00' % divmod(m, 60) for m in range(9 * 60 + 30, 16 * 60, 15))
CAP_BARS = 800                         # replay_chasing: at the cap FMP truncated a month
FAR = 1.0                              # a close 1% or more from its VWAP: a descriptive tier


def day_stats(rows):
    """{date: [n, vwap, last, volume]} from FMP fifteen-minute rows, stamped at
    their start. Only the regular session's grid (09:30 ... 15:45) counts. The
    VWAP is metrics.vwap's: sum((H + L + C) / 3 x V) / sum(V) over bars with
    volume; `last` is the 15:45 bar's close. n is the number of grid bars."""
    by = {}
    for b in rows or []:
        stamp = str(b.get('date') or '')
        if ' ' not in stamp:
            continue
        d, t = stamp.split(' ', 1)
        if t in GRID:
            by.setdefault(d, {})[t] = b
    out = {}
    for d, bs in by.items():
        num = den = 0.0
        for b in bs.values():
            h, l, c, v = (b.get(k) for k in ('high', 'low', 'close', 'volume'))
            if not all(isinstance(x, (int, float)) for x in (h, l, c)) or min(h, l, c) <= 0:
                continue
            if isinstance(v, (int, float)) and v > 0:
                num += (h + l + c) / 3.0 * v
                den += v
        last = (bs.get(GRID[-1]) or {}).get('close')
        last = float(last) if isinstance(last, (int, float)) and last > 0 else None
        out[d] = [len(bs), num / den if den > 0 else None, last, den]
    return out


def side(stats):
    """LONG (the close above the VWAP), SHORT (below) or None: no complete grid,
    no volume, no last close, or the close at the VWAP itself."""
    if not stats:
        return None
    n, vw, last, vol = stats
    if n != len(GRID) or not vw or not last or not vol:
        return None
    if last > vw:
        return 'LONG'
    if last < vw:
        return 'SHORT'
    return None


def sides(by_day, nx, lo, hi):
    """{d: (side, last / vwap - 1 in %)} for each session d in [lo, hi] whose prior
    session d-1 (nx maps d-1 to d) has a complete grid in `by_day`."""
    out = {}
    for s, st in by_day.items():
        d = nx.get(s)
        if d is None or not (lo <= d <= hi):
            continue
        sd = side(st)
        if sd is not None:
            out[d] = (sd, 100.0 * (st[2] / st[1] - 1))
    return out


def setups(side_by_name, member=None):
    """[(ticker, d, side, distance %)] in (d, ticker) order."""
    out = []
    for t, by_d in side_by_name.items():
        for d, (sd, dist) in by_d.items():
            if member is not None and not member(d, t):
                continue
            out.append((t, d, sd, dist))
    return sorted(out, key=lambda e: (e[1], e[0]))


def proxy_side(row):
    """The one-bar VWAP on a daily bar [date, o, h, l, c, vol]: LONG when the close
    is above (H + L + C) / 3, SHORT below, None at it or without a range."""
    h, l, c = row[2], row[3], row[4]
    if not all(x and x > 0 for x in (h, l, c)) or h <= l:
        return None
    tp = (h + l + c) / 3.0
    return 'LONG' if c > tp else 'SHORT' if c < tp else None


def proxy_sides(rows, nx, lo, hi):
    """{d: (side, close / typical - 1 in %)} from daily rows, d-1's one-bar VWAP."""
    out = {}
    for r in rows or []:
        d = nx.get(r[0])
        if d is None or not (lo <= d <= hi):
            continue
        sd = proxy_side(r)
        if sd is not None:
            tp = (r[2] + r[3] + r[4]) / 3.0
            out[d] = (sd, 100.0 * (r[4] / tp - 1))
    return out


def _fmp(path, **params):
    import tradelist_replay
    return tradelist_replay._fmp(path, **params)


def fetch(names=None, fmp=_fmp, cache=VCACHE, log=print):
    """Each name's fifteen-minute bars, FETCH_FROM -> END a month at a time,
    reduced per day by day_stats and cached whole per name; a run resumes. A
    month that fails or reaches the cap is counted in the name's file."""
    names = names or json.loads(NAMES.read_text())['names']
    cache.mkdir(parents=True, exist_ok=True)
    done = 0
    for t in names:
        f = cache/(t + '.json')
        if f.exists():
            done += 1
            continue
        days, failed, capped = {}, 0, 0
        for a, b in months(FETCH_FROM, END):
            rows = fmp('historical-chart/15min', symbol=t, **{'from': a, 'to': b})
            if not isinstance(rows, list):
                failed += 1
                continue
            if len(rows) >= CAP_BARS:
                capped += 1
            days.update(day_stats(rows))
        tmp = f.with_suffix('.tmp')
        tmp.write_text(json.dumps({'ticker': t, 'days': days, 'failed_months': failed,
                                   'capped_months': capped}))
        os.replace(tmp, f)
        done += 1
        log('%s %d/%d days=%d failed=%d capped=%d' % (t, done, len(names), len(days),
                                                      failed, capped))
    return done


def load_days(t, cache=VCACHE):
    f = cache/(t + '.json')
    return json.loads(f.read_text()) if f.exists() else None


def count():
    """The registration's counts: setups from prior-session bars only."""
    names = json.loads(NAMES.read_text())['names']
    tsx = load('tsx')
    missing = [t for t in [MARKET] + names if t not in tsx]
    if missing:
        raise SystemExit('the cache is incomplete: %d names missing (%s)'
                         % (len(missing), ', '.join(missing[:5])))
    us = load('us')
    if US_MARKET not in us:
        raise SystemExit('the cache is incomplete: no %s' % US_MARKET)
    got = {t: load_days(t) for t in names}
    absent = [t for t, x in got.items() if x is None]
    if absent:
        raise SystemExit('the fifteen-minute fetch is incomplete: %d names (%s)'
                         % (len(absent), ', '.join(absent[:5])))

    nx = next_session(tsx[MARKET]['daily'])
    window = sorted(d for d in nx.values() if START <= d <= END)
    sd = {t: sides(got[t]['days'], nx, START, END) for t in names}
    primary = setups(sd)
    in_window = lambda s: nx.get(s) is not None and START <= nx[s] <= END
    grid_days = sum(1 for t in names for s, st in got[t]['days'].items() if in_window(s))
    complete = sum(1 for t in names for s, st in got[t]['days'].items()
                   if in_window(s) and st[0] == len(GRID))
    far = sum(1 for e in primary if abs(e[3]) >= FAR)

    # the one-bar proxy beside the fifteen-minute VWAP, on the primary's name-days
    agree = total = 0
    for t in names:
        eod = {r[0]: r for r in tsx[t].get('eod') or []}
        for s, st in got[t]['days'].items():
            if not in_window(s) or side(st) is None or s not in eod:
                continue
            p = proxy_side(eod[s])
            if p is None:
                continue
            total += 1
            agree += p == side(st)

    ps_a = {t: proxy_sides(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a = setups(ps_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    ps_b = {t: proxy_sides(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b = setups(ps_b, member=member)

    first = lambda ev: ev[0][1] if ev else None
    fetched = [got[t] for t in names]
    return {'registered': 'PREREGISTER_day164_vwap.md',
            'rule': {'grid_bars': len(GRID), 'far_pct': FAR},
            'fetch': {'names': len(fetched),
                      'failed_months': sum(x['failed_months'] for x in fetched),
                      'capped_months': sum(x['capped_months'] for x in fetched)},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        'prior_sessions_fetched': grid_days,
                        'prior_sessions_complete': complete, **describe(primary),
                        'far_tier': far},
            'proxy_agreement_on_primary': {'name_days': total, 'same_side': agree,
                                           'share': round(agree / total, 4) if total else None},
            'secondary_tsx_daily': {'window': [DAILY_START, END], 'first_setup': first(a),
                                    **describe(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END],
                                              'first_setup': first(b), **describe(b)}}


def brief_check(brief=ROOT/'.rb-state'/'claude_brief.json', fmp=_fmp):
    """The brief's own `vwap` and `last` (Yahoo five-minute bars of its prior
    session) against this file's arithmetic on FMP fifteen-minute bars of the same
    session, for every name the brief carries both for. Inputs only: no outcome."""
    payload = json.loads(Path(brief).read_text()).get('payload') or {}
    prior = (payload.get('data_dates') or {}).get('rows_describe')
    if not prior:
        raise SystemExit('the brief names no prior session')
    pairs = []
    for r in payload.get('candidates') or []:
        t, vw, last = r.get('ticker'), r.get('vwap'), r.get('last')
        if t and isinstance(vw, (int, float)) and isinstance(last, (int, float)):
            pairs.append((t, float(vw), float(last)))
    out, same, diff, missing = [], 0, 0, 0
    for t, vw, last in pairs:
        rows15 = fmp('historical-chart/15min', symbol=t, **{'from': prior, 'to': prior})
        st = day_stats(rows15 if isinstance(rows15, list) else []).get(prior)
        mine = side(st)
        theirs = 'LONG' if last > vw else 'SHORT' if last < vw else None
        if mine is None or theirs is None:
            missing += 1
            continue
        same += mine == theirs
        diff += mine != theirs
        out.append({'ticker': t, 'brief_vwap': round(vw, 4), 'brief_last': round(last, 4),
                    'fmp_vwap': round(st[1], 4), 'fmp_last': round(st[2], 4),
                    'brief_side': theirs, 'fmp_side': mine})
    return {'prior_session': prior, 'names_with_both': len(pairs), 'compared': same + diff,
            'same_side': same, 'other_side': diff, 'not_comparable': missing,
            'largest_vwap_gap_pct': max((abs(x['fmp_vwap'] / x['brief_vwap'] - 1) * 100
                                         for x in out), default=None),
            'disagreements': [x for x in out if x['brief_side'] != x['fmp_side']]}


# ── the scoring (added before the run; the counting code above is unchanged) ─

import concurrent.futures as cf
import csv

import numpy as np

from close_location import locations as clv_locations
from faded_gap import blocks, placebo, stat
from range52_extreme import context_by_d, outcomes
from replay_fmp_analyst import clustered
from volume_relative import PICKS, SECTORS, legs, sector_medians, sign

OUT = ROOT/'data'/'vwap_side_day164.json'
LIVE_FIRST = '2026-10-14'
COST_PER_PICK = 0.13                   # the measured round trip, day-132b
PLANTED, DRAWS, SEED = 0.20, 2000, 164
BAR_T, BAR_P = 3.0, 0.01
BIG_MOVE_ATR = 1.0                     # a d-1 move of a normal day or more the close's way
HEAVY_RVOL = 1.5                       # d-1's volume against its prior 20 sessions' mean
CLV_HIGH, CLV_LOW = 0.90, 0.10         # item 23's tenths, for the overlap split
REGISTERED = {'primary_setups': 99442, 'primary_long': 51971, 'primary_short': 47471,
              'primary_sessions': 709, 'primary_names': 150, 'primary_far': 12010,
              'tsx_daily_setups': 384045, 'tsx_daily_sessions': 2717,
              'sp500_setups': 1348718, 'sp500_sessions': 2722, 'sp500_names': 677}


def score(found, tsx, sector_of, med, ctx, clv_by, official):
    """(events, unscored): each setup's outcomes on d. `y` is the registered
    outcome, against XIU's 09:45 -> close; `sector`, `raw`, `pre` and `noon` are
    descriptive, as are `dist` (d-1's close against its VWAP, %), `move_atr`,
    `rvol`, `clv` and `official` (the side d-1's daily close sat on, against the
    same VWAP). A setup whose name or XIU has no 09:45 -> close on d is not
    scored."""
    xb = tsx[MARKET]['bars']
    ev, unscored = [], 0
    for t, d, side, dist in found:
        own, mk = legs(tsx[t]['bars'].get(d)), legs(xb.get(d))
        if own.get('close') is None or mk.get('close') is None:
            unscored += 1
            continue
        s, c, g = sign(side), (ctx.get(t) or {}).get(d) or {}, sector_of(t)
        m = med.get((g, d, 'close')) if g else None
        e = {'ticker': t, 'session': d, 'side': side, 'dist': dist,
             'move_atr': c.get('move_atr'), 'rvol': c.get('rvol'),
             'clv': (clv_by.get(t) or {}).get(d), 'official': official.get((t, d)),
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
    for t, d, side, dist in found:
        if t not in rows_of:
            rows_of[t] = {r[0]: r for r in data[t].get('daily') or []}
        r, m = rows_of[t].get(d), ref(d)
        if not (r and r[1] and r[4] and r[1] > 0 and r[4] > 0) or m is None:
            unscored += 1
            continue
        ev.append({'ticker': t, 'session': d, 'side': side, 'dist': dist,
                   'y': sign(side) * (100 * (r[4] / r[1] - 1) - m)})
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def legs_of(evs):
    return {'LONG after a close above the VWAP': stat([e for e in evs if e['side'] == 'LONG']),
            'SHORT after a close below the VWAP': stat([e for e in evs if e['side'] == 'SHORT'])}


def leg_mean(evs, side):
    """One leg's mean y, unrounded; None with fewer than two events."""
    ys = [e['y'] for e in evs if e['side'] == side]
    return float(np.mean(ys)) if len(ys) >= 2 else None


def verdict(evs, draws, secondary_means):
    """Items 20 to 24's bar (trend_align.verdict), at seed 164; rejection #83."""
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
    return {'primary': stat(evs), 'legs': legs_of(evs), 'block_means_pct': [r(x) for x in qs],
            'cost_per_pick_pct': COST_PER_PICK,
            'placebo': {'draws': int(draws.size), 'seed': SEED, 'away_sessions': 5,
                        'p_one_sided_follows': p_up, 'p_one_sided_reverses': p_down,
                        'mean_of_draws_pct': r(draws.mean()) if draws.size else None,
                        'sd_of_draws_pct': r(draws.std()) if draws.size else None},
            'control': {'planted_pct': PLANTED, 't_planted': r(planted_t, 2), 'detected': detected,
                        'mde80_pct': r(2.8 * se) if se else None},
            'bar': {'follows': follows, 'reverses': reverses},
            'verdict': name, 'rejection_83': name not in ('FOLLOWS', 'REVERSES')}


def far(e):
    """A close 1% or more from its VWAP."""
    return abs(e['dist']) >= FAR


def at_range_tenth(e):
    """Also item 23's setup on the same side: clv >= 0.90 LONG, <= 0.10 SHORT."""
    v = e.get('clv')
    if v is None:
        return False
    return v >= CLV_HIGH if e['side'] == 'LONG' else v <= CLV_LOW


def heavy(e):
    """d-1's relative volume of 1.5 or more."""
    return e.get('rvol') is not None and e['rvol'] >= HEAVY_RVOL


def big_move(e):
    """d-1 moved a normal day or more the close's way."""
    return e.get('move_atr') is not None and sign(e['side']) * e['move_atr'] >= BIG_MOVE_ATR


def split(evs, test):
    """The events that pass `test`, and the rest."""
    return stat([e for e in evs if test(e)]), stat([e for e in evs if not test(e)])


def official_sides(tsx, names, got, nx):
    """{(ticker, d): the side d-1's daily close (the official close, FMP's
    unadjusted daily bar) sat on against d-1's fifteen-minute VWAP}."""
    out = {}
    for t in names:
        eod = {r[0]: r for r in tsx[t].get('eod') or []}
        for s, st in got[t]['days'].items():
            d = nx.get(s)
            if d is None or not (START <= d <= END) or side(st) is None or s not in eod:
                continue
            c = eod[s][4]
            out[(t, d)] = 'LONG' if c > st[1] else 'SHORT' if c < st[1] else None
    return out


def live(fmp=None, path=PICKS, first=LIVE_FIRST, today=None):
    """Claude's scored council nominations since `first`, by their prior
    session's close against its VWAP (the same definitions, on FMP's
    fifteen-minute bars of each nominated name's prior session, fetched now). A
    count only."""
    fmp = fmp or _fmp
    with open(path, newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['model'] == 'claude' and r['kind'] == 'nominated'
                and r['session'] >= first and r.get('r_pct') not in (None, '')]
    today = today or dt.date.today().isoformat()
    lo = (dt.date.fromisoformat(first) - dt.timedelta(days=10)).isoformat()
    mk = fmp('historical-price-eod/full', symbol=MARKET, **{'from': lo, 'to': today})
    if not isinstance(mk, list) or not mk:
        return {'error': 'no %s daily bars' % MARKET}
    cal = sorted({str(r['date'])[:10] for r in mk if r.get('date')})
    prev = {cal[i]: cal[i - 1] for i in range(1, len(cal))}
    want = {}
    for r in rows:
        p = prev.get(r['session'])
        if p:
            want.setdefault(r['ticker'], set()).add(p[:7])

    def fetch_one(t):
        days = {}
        for ym in sorted(want[t]):
            y, m = int(ym[:4]), int(ym[5:])
            a = dt.date(y, m, 1)
            b = (a.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
            got = fmp('historical-chart/15min', symbol=t, **{'from': a.isoformat(), 'to': b.isoformat()})
            if isinstance(got, list):
                days.update(day_stats(got))
        return t, days

    with cf.ThreadPoolExecutor(4) as pool:
        stats = dict(pool.map(fetch_one, sorted(want)))
    groups, unread = {'own': [], 'against': []}, 0
    for r in rows:
        p = prev.get(r['session'])
        sd = side((stats.get(r['ticker']) or {}).get(p)) if p else None
        if sd is None:
            unread += 1                    # no prior session, no complete grid, or at the VWAP
            continue
        groups['own' if sd == r['side'] else 'against'].append(r)

    def summ(rs_):
        ys = [float(r['r_pct']) for r in rs_]
        return {'n': len(ys), 'right': sum(y > 0 for y in ys),
                'mean_r_pct': round(float(np.mean(ys)), 3) if ys else None}

    return {'window': [first, today], 'nominations_scored': len(rows), 'names_fetched': len(want),
            'prior_session_unread': unread,
            'on_the_closes_own_side': summ(groups['own']),
            'against_the_closes_side': summ(groups['against']),
            'against_detail': ['%s %s %s %+.2f%%' % (r['session'], r['side'], r['ticker'], float(r['r_pct']))
                               for r in groups['against']],
            'note': 'far too few to judge; a count, never a verdict'}


def counts_now(primary, a_found, b_found):
    now = {'primary_setups': len(primary), 'primary_long': sum(e[2] == 'LONG' for e in primary),
           'primary_short': sum(e[2] == 'SHORT' for e in primary),
           'primary_sessions': len({e[1] for e in primary}), 'primary_names': len({e[0] for e in primary}),
           'primary_far': sum(1 for e in primary if abs(e[3]) >= FAR),
           'tsx_daily_setups': len(a_found), 'tsx_daily_sessions': len({e[1] for e in a_found}),
           'sp500_setups': len(b_found), 'sp500_sessions': len({e[1] for e in b_found}),
           'sp500_names': len({e[0] for e in b_found})}
    return {k: {'now': now[k], 'registered': REGISTERED[k]} for k in REGISTERED}


def run(live_fmp=None, out=OUT, force=False):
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
    got = {t: load_days(t) for t in names}
    absent = [t for t, x in got.items() if x is None]
    if absent:
        raise SystemExit('the fifteen-minute fetch is incomplete: %d names (%s)'
                         % (len(absent), ', '.join(absent[:5])))

    nx = next_session(tsx[MARKET]['daily'])
    primary = setups({t: sides(got[t]['days'], nx, START, END) for t in names})
    ctx = {t: context_by_d(tsx[t].get('daily') or [], nx, START, END) for t in names}
    clv_by = {t: clv_locations(tsx[t].get('daily') or [], nx, START, END, min_bars=1) for t in names}
    official = official_sides(tsx, names, got, nx)
    cal = sorted(d for d in tsx[MARKET]['bars'] if START <= d <= END)
    med = sector_medians(tsx, names, sector_of, cal)
    ev, unscored = score(primary, tsx, sector_of, med, ctx, clv_by, official)
    outs, cal_pos = outcomes(tsx, names, cal)
    draws, skipped = placebo(ev, outs, cal_pos, draws=DRAWS, seed=SEED)

    a_found = setups({t: proxy_sides(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names})
    xiu_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in tsx[MARKET]['daily'] if r[1] and r[4]}
    ev_a, unscored_a = score_daily(a_found, tsx, xiu_oc.get)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    b_found = setups({t: proxy_sides(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names},
                     member=member)
    spy_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in us[US_MARKET]['daily'] if r[1] and r[4]}
    ev_b, unscored_b = score_daily(b_found, us, spy_oc.get)

    sec_a, sec_b = stat(ev_a), stat(ev_b)
    v = verdict(ev, draws, [sec_a['mean_pct'], sec_b['mean_pct']])
    far_in, far_out = split(ev, far)
    x23, n23 = split(ev, at_range_tenth)
    with_vol = [e for e in ev if e.get('rvol') is not None]
    moved = [e for e in ev if e.get('move_atr') is not None]
    result = {
        'registered': 'PREREGISTER_day164_vwap.md', 'run_on': dt.date.today().isoformat(),
        'window': [START, END], 'names': len(names), 'seed': SEED,
        'rule': {'grid_bars': len(GRID), 'far_pct': FAR},
        'counts': counts_now(primary, a_found, b_found),
        'unscored': {'primary': unscored, 'tsx_daily': unscored_a, 'sp500': unscored_b},
        'placebo_events_without_a_session': skipped,
        **v,
        'secondary': {
            'tsx_daily_open_to_close_vs_xiu': {'window': [DAILY_START, END], 'counted': len(a_found),
                                               'scored': len(ev_a), **sec_a, 'sides': legs_of(ev_a)},
            'point_in_time_sp500_daily_vs_spy': {'window': [DAILY_START, END], 'counted': len(b_found),
                                                 'scored': len(ev_b), **sec_b, 'sides': legs_of(ev_b)}},
        'descriptive': {
            'far_from_the_vwap': far_in, 'nearer_the_vwap': far_out,
            'also_in_the_ranges_tenth': x23, 'not_in_the_ranges_tenth': n23,
            'heavy_volume': stat([e for e in with_vol if heavy(e)]),
            'not_heavy_volume': stat([e for e in with_vol if not heavy(e)]),
            'big_move_the_closes_way': stat([e for e in moved if big_move(e)]),
            'no_big_move': stat([e for e in moved if not big_move(e)]),
            'official_close_on_the_other_side': sum(1 for e in ev if e.get('official')
                                                    and e['official'] != e['side']),
            'against_the_sector_median': stat(ev, key='sector'), 'raw': stat(ev, key='raw'),
            'open_to_0945_before_the_entry': stat(ev, key='pre'),
            '0945_to_noon': stat(ev, key='noon'),
            'by_year': {y: stat([e for e in ev if e['session'][:4] == y])
                        for y in sorted({e['session'][:4] for e in ev})}},
    }
    try:
        result['live_record'] = live(live_fmp)
    except Exception as exc:                       # descriptive only; named, never silent
        result['live_record'] = {'error': '%s: %s' % (type(exc).__name__, str(exc)[:120])}
    out.write_text(json.dumps(result, indent=1) + '\n')
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--fetch', action='store_true')
    g.add_argument('--count', action='store_true')
    g.add_argument('--brief', action='store_true')
    g.add_argument('--run', action='store_true', help='the one registered look')
    args = ap.parse_args(argv)
    if args.fetch:
        t0 = time.monotonic()
        n = fetch(log=lambda s: print(s, flush=True))
        print(json.dumps({'names': n, 'seconds': round(time.monotonic() - t0, 1)}))
    elif args.count:
        print(json.dumps(count(), indent=1))
    elif args.brief:
        print(json.dumps(brief_check(), indent=1))
    else:
        got = run()
        shown = {k: got[k] for k in ('verdict', 'counts', 'unscored', 'primary', 'legs',
                                     'block_means_pct', 'placebo', 'control', 'bar')}
        print(json.dumps(shown, indent=1))
        print(json.dumps({'secondary_means': {k: v['mean_pct'] for k, v in got['secondary'].items()}}))
        print(json.dumps({k: v for k, v in got['live_record'].items() if k != 'against_detail'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
