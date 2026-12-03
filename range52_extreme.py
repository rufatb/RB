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

The counting code (positions, setups, exact, count) is the registration's,
committed with it on 2026-12-03; it reads prior-session closes only, and no
price on d. The scoring below was added in its own commit before the one look.
Bars are read from day-143's cache (.rb-state/report_day_cache); the live
record's prior sessions come from FMP daily bars fetched at the run. No model.

    python range52_extreme.py --count      # the registration's counts
    python range52_extreme.py --run        # the one look: data/range52_day158.json
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import json
import sys

import numpy as np

from faded_gap import blocks, placebo, stat
from replay_fmp_analyst import clustered
from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, PICKS, ROOT, SECTORS, START,
                             US_MARKET, describe, legs, load, next_session, prior,
                             sector_medians, sign)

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


# ── the scoring (added before the run; the counting code above is unchanged) ─

OUT = ROOT/'data'/'range52_day158.json'
LIVE_FIRST = '2026-10-14'
COST_PER_PICK = 0.13                   # the measured round trip, day-132b
PLANTED, DRAWS, SEED = 0.20, 2000, 158
BAR_T, BAR_P = 3.0, 0.01
ATR_WINDOW = 14                        # daily_technicals.ATR_WINDOW
BIG_MOVE_ATR = 1.0                     # a d-1 move of a normal day or more the trend's way
HEAVY_RVOL = 1.5                       # rvol of 1.5 or more on d-1
TIER_EDGE = 0.02                       # the band's tiers: 0.95-0.98, 0.98-below 1.0, and 1.0
REGISTERED = {'primary_setups': 25466, 'primary_long': 22584, 'primary_short': 2882,
              'primary_sessions': 711, 'primary_names': 149, 'primary_exact': 10817,
              'tsx_daily_setups': 77727, 'tsx_daily_sessions': 2613,
              'sp500_setups': 267283, 'sp500_sessions': 2620, 'sp500_names': 655}


def context_by_d(rows, nx, lo, hi):
    """{d: {'move_atr', 'rvol'}} on d-1, for the descriptive splits. move_atr is
    the brief's (close(d-1) - close(d-2)) / ATR14 (daily_technicals.context);
    rvol is day-157's (volume_relative.prior)."""
    vr = prior(rows, nx, lo, hi)
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    out = {}
    for i in range(ATR_WINDOW, len(rows)):
        d = nx.get(rows[i][0])
        if d is None or not (lo <= d <= hi):
            continue
        trs = [max(rows[k][2] - rows[k][3], abs(rows[k][2] - rows[k - 1][4]),
                   abs(rows[k][3] - rows[k - 1][4])) for k in range(i - ATR_WINDOW + 1, i + 1)]
        atr = sum(trs) / ATR_WINDOW
        out[d] = {'move_atr': (rows[i][4] - rows[i - 1][4]) / atr if atr > 0 else None,
                  'rvol': (vr.get(d) or (None, None, None))[1]}
    return out


def score(found, tsx, sector_of, med, ctx):
    """(events, unscored): each setup's outcomes on d. `y` is the registered
    outcome, against XIU's 09:45 -> close; `sector`, `raw`, `pre` and `noon` are
    descriptive. A setup whose name or XIU has no 09:45 -> close on d is not
    scored."""
    xb = tsx[MARKET]['bars']
    ev, unscored = [], 0
    for t, d, side, p in found:
        own, mk = legs(tsx[t]['bars'].get(d)), legs(xb.get(d))
        if own.get('close') is None or mk.get('close') is None:
            unscored += 1
            continue
        s, c, g = sign(side), (ctx.get(t) or {}).get(d) or {}, sector_of(t)
        m = med.get((g, d, 'close')) if g else None
        e = {'ticker': t, 'session': d, 'side': side, 'pos': p,
             'move_atr': c.get('move_atr'), 'rvol': c.get('rvol'),
             'y': s * (own['close'] - mk['close']), 'raw': s * own['close'],
             'sector': s * (own['close'] - m) if m is not None else None}
        for k in ('pre', 'noon'):
            e[k] = s * (own[k] - mk[k]) if own.get(k) is not None and mk.get(k) is not None else None
        ev.append(e)
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def outcomes(tsx, names, cal):
    """({ticker: (positions, values)}, {session: position}): each name's 09:45 ->
    close against XIU's on every session of the window where both exist, at its
    position on XIU's 15-minute calendar. The placebo draws from these."""
    pos = {d: i for i, d in enumerate(cal)}
    xb = tsx[MARKET]['bars']
    out = {}
    for t in names:
        bars, ps, vs = tsx[t]['bars'], [], []
        for d in cal:
            own, mk = legs(bars.get(d)).get('close'), legs(xb.get(d)).get('close')
            if own is not None and mk is not None:
                ps.append(pos[d])
                vs.append(own - mk)
        out[t] = (np.asarray(ps, int), np.asarray(vs, float))
    return out, pos


def score_daily(found, data, ref):
    """(events, unscored): open -> close on d against `ref(d)` (the market's
    open -> close; None leaves it unscored)."""
    rows_of, ev, unscored = {}, [], 0
    for t, d, side, p in found:
        if t not in rows_of:
            rows_of[t] = {r[0]: r for r in data[t].get('daily') or []}
        r, m = rows_of[t].get(d), ref(d)
        if not (r and r[1] and r[4] and r[1] > 0 and r[4] > 0) or m is None:
            unscored += 1
            continue
        ev.append({'ticker': t, 'session': d, 'side': side, 'pos': p,
                   'y': sign(side) * (100 * (r[4] / r[1] - 1) - m)})
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def sides(evs):
    return {'LONG at or near the 52-week high': stat([e for e in evs if e['side'] == 'LONG']),
            'SHORT at or near the 52-week low': stat([e for e in evs if e['side'] == 'SHORT'])}


def leg_mean(evs, side):
    """One leg's mean y, unrounded; None with fewer than two events."""
    ys = [e['y'] for e in evs if e['side'] == side]
    return float(np.mean(ys)) if len(ys) >= 2 else None


def verdict(evs, draws, secondary_means):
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
            'verdict': name, 'rejection_75': name not in ('FOLLOWS', 'REVERSES')}


def tier(e):
    """The setup's tier in the band, by its position: LONG at 1.0, at 0.98 to
    below 1.0, or at 0.95 to below 0.98; SHORT the mirror (0.0, above 0 to 0.02,
    above 0.02 to 0.05). Compared on the position itself, never on 1 - pos."""
    p = e['pos']
    if e['side'] == 'LONG':
        return 'at_the_extreme' if p == 1.0 else 'within_0.02' if p >= 1 - TIER_EDGE else '0.02_to_0.05_away'
    return 'at_the_extreme' if p == 0.0 else 'within_0.02' if p <= TIER_EDGE else '0.02_to_0.05_away'


def tiers(evs):
    """The band by tier, and the exact extreme against the rest of the band."""
    out = {k: stat([e for e in evs if tier(e) == k])
           for k in ('at_the_extreme', 'within_0.02', '0.02_to_0.05_away')}
    out['rest_of_the_band'] = stat([e for e in evs if tier(e) != 'at_the_extreme'])
    return out


def live(fetch=None, path=PICKS, first=LIVE_FIRST, today=None):
    """Claude's scored council nominations since `first`: those whose side
    follows a 52-week extreme on the prior session (the same definitions, on
    FMP daily bars for the nominated names fetched now), against the rest. A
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
    pos = {t: positions(b or [], nx, first, today) for t, b in got.items()}
    found = {(t, d): side for t, d, side, _ in setups(pos)}
    groups, unread = {'follows': [], 'against': [], 'no_setup': []}, 0
    for r in rows:
        if r['session'] not in pos.get(r['ticker'], {}):
            unread += 1                    # no bars, too little history, or no prior session
            continue
        side = found.get((r['ticker'], r['session']))   # a flat range has no position: no setup
        groups['no_setup' if side is None else 'follows' if side == r['side'] else 'against'].append(r)

    def summ(rs):
        ys = [float(r['r_pct']) for r in rs]
        return {'n': len(ys), 'right': sum(y > 0 for y in ys),
                'mean_r_pct': round(float(np.mean(ys)), 3) if ys else None}

    return {'window': [first, today], 'nominations_scored': len(rows), 'names_fetched': len(tickers),
            'names_without_bars': sorted(t for t, b in got.items() if not b),
            'prior_session_unread': unread,
            'follows_a_52_week_extreme': summ(groups['follows']),
            'the_other_nominations': summ(groups['against'] + groups['no_setup']),
            'against_a_52_week_extreme': summ(groups['against']),
            'follows_detail': ['%s %s %s %+.2f%%' % (r['session'], r['side'], r['ticker'], float(r['r_pct']))
                               for r in groups['follows']],
            'fetch_failures': getattr(fetch, 'failures', None),
            'note': 'far too few to judge; a count, never a verdict'}


def counts_now(primary, a_found, b_found):
    now = {'primary_setups': len(primary), 'primary_long': sum(e[2] == 'LONG' for e in primary),
           'primary_short': sum(e[2] == 'SHORT' for e in primary),
           'primary_sessions': len({e[1] for e in primary}), 'primary_names': len({e[0] for e in primary}),
           'primary_exact': exact(primary),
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
    pos = {t: positions(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(pos)
    ctx = {t: context_by_d(tsx[t].get('daily') or [], nx, START, END) for t in names}
    cal = sorted(d for d in tsx[MARKET]['bars'] if START <= d <= END)
    med = sector_medians(tsx, names, sector_of, cal)
    ev, unscored = score(primary, tsx, sector_of, med, ctx)
    outs, cal_pos = outcomes(tsx, names, cal)
    draws, skipped = placebo(ev, outs, cal_pos, draws=DRAWS, seed=SEED)

    pos_a = {t: positions(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a_found = setups(pos_a)
    xiu_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in tsx[MARKET]['daily'] if r[1] and r[4]}
    ev_a, unscored_a = score_daily(a_found, tsx, xiu_oc.get)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    pos_b = {t: positions(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b_found = setups(pos_b, member=member)
    spy_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in us[US_MARKET]['daily'] if r[1] and r[4]}
    ev_b, unscored_b = score_daily(b_found, us, spy_oc.get)

    sec_a, sec_b = stat(ev_a), stat(ev_b)
    v = verdict(ev, draws, [sec_a['mean_pct'], sec_b['mean_pct']])
    big = lambda e: e['move_atr'] is not None and sign(e['side']) * e['move_atr'] >= BIG_MOVE_ATR
    heavy = lambda e: e['rvol'] is not None and e['rvol'] >= HEAVY_RVOL
    result = {
        'registered': 'PREREGISTER_day158_range52.md', 'run_on': dt.date.today().isoformat(),
        'window': [START, END], 'names': len(names), 'seed': SEED,
        'rule': {'range_window': RANGE_WINDOW, 'band': BAND},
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
            'band_by_tier': tiers(ev),
            'band_by_tier_and_side': {s: tiers([e for e in ev if e['side'] == s]) for s in ('LONG', 'SHORT')},
            'big_move_the_trend_way': stat([e for e in ev if big(e)]),
            'no_big_move': stat([e for e in ev if e['move_atr'] is not None and not big(e)]),
            'heavy_volume': stat([e for e in ev if heavy(e)]),
            'not_heavy_volume': stat([e for e in ev if e['rvol'] is not None and not heavy(e)]),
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
    print(json.dumps({k: v for k, v in got['live_record'].items() if k != 'follows_detail'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
