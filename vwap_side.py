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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--fetch', action='store_true')
    g.add_argument('--count', action='store_true')
    g.add_argument('--brief', action='store_true')
    args = ap.parse_args(argv)
    if args.fetch:
        t0 = time.monotonic()
        n = fetch(log=lambda s: print(s, flush=True))
        print(json.dumps({'names': n, 'seconds': round(time.monotonic() - t0, 1)}))
    elif args.count:
        print(json.dumps(count(), indent=1))
    else:
        print(json.dumps(brief_check(), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
