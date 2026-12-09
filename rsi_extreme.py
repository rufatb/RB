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
registration's, committed with it on 2026-12-09 (7851667); it reads
prior-session closes only, and no price on d. The scoring below was added in
its own commit before the one look. Bars are read from day-143's cache
(.rb-state/report_day_cache); the live record's prior sessions come from FMP
daily bars fetched at the run. No model.

    python rsi_extreme.py --count      # the registration's counts
    python rsi_extreme.py --run        # the one look: data/rsi_extreme_day161.json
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


# ── the scoring (added before the run; the counting code above is unchanged) ─

import concurrent.futures as cf
import csv
import datetime as dt

from faded_gap import blocks, placebo, stat
from range52_extreme import context_by_d, outcomes, positions as range52_positions
from replay_fmp_analyst import clustered
from volume_relative import PICKS, ROOT, SECTORS, legs, sector_medians, sign

OUT = ROOT/'data'/'rsi_extreme_day161.json'
LIVE_FIRST = '2026-10-14'
COST_PER_PICK = 0.13                   # the measured round trip, day-132b
PLANTED, DRAWS, SEED = 0.20, 2000, 161
BAR_T, BAR_P = 3.0, 0.01
BIG_MOVE_ATR = 1.0                     # a d-1 move of a normal day or more the extreme's way
BAND52 = 0.05                          # item 20's band, for the overlap split
REGISTERED = {'primary_setups': 13108, 'primary_long': 10714, 'primary_short': 2394,
              'primary_sessions': 711, 'primary_names': 149, 'primary_deep': 1581,
              'tsx_daily_setups': 44491, 'tsx_daily_sessions': 2609,
              'sp500_setups': 140152, 'sp500_sessions': 2616, 'sp500_names': 655}


def score(found, tsx, sector_of, med, ctx, pos52):
    """(events, unscored): each setup's outcomes on d. `y` is the registered
    outcome, against XIU's 09:45 -> close; `sector`, `raw`, `pre` and `noon` are
    descriptive, as are `move_atr` and `pos52` (d-1's 52-week position). A
    setup whose name or XIU has no 09:45 -> close on d is not scored."""
    xb = tsx[MARKET]['bars']
    ev, unscored = [], 0
    for t, d, side, v in found:
        own, mk = legs(tsx[t]['bars'].get(d)), legs(xb.get(d))
        if own.get('close') is None or mk.get('close') is None:
            unscored += 1
            continue
        s, c, g = sign(side), (ctx.get(t) or {}).get(d) or {}, sector_of(t)
        m = med.get((g, d, 'close')) if g else None
        e = {'ticker': t, 'session': d, 'side': side, 'rsi': v,
             'move_atr': c.get('move_atr'), 'pos52': (pos52.get(t) or {}).get(d),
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
        ev.append({'ticker': t, 'session': d, 'side': side, 'rsi': v,
                   'y': sign(side) * (100 * (r[4] / r[1] - 1) - m)})
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def sides(evs):
    return {'LONG at RSI >= 70 (overbought)': stat([e for e in evs if e['side'] == 'LONG']),
            'SHORT at RSI <= 30 (oversold)': stat([e for e in evs if e['side'] == 'SHORT'])}


def leg_mean(evs, side):
    """One leg's mean y, unrounded; None with fewer than two events."""
    ys = [e['y'] for e in evs if e['side'] == side]
    return float(np.mean(ys)) if len(ys) >= 2 else None


def verdict(evs, draws, secondary_means):
    """Item 20's bar (range52_extreme.verdict), at seed 161; rejection #77."""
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
            'verdict': name, 'rejection_77': name not in ('FOLLOWS', 'REVERSES')}


def is_deep(e):
    """The deep tier: RSI >= 80 for a LONG, <= 20 for a SHORT."""
    return e['rsi'] >= DEEP_HIGH if e['side'] == 'LONG' else e['rsi'] <= DEEP_LOW


def at_52_extreme(e):
    """Also item 20's setup on the same side: pos52 >= 0.95 LONG, <= 0.05 SHORT."""
    p = e.get('pos52')
    if p is None:
        return False
    return p >= 1 - BAND52 if e['side'] == 'LONG' else p <= BAND52


def big_move(e):
    """d-1 moved a normal day or more the extreme's way."""
    return e.get('move_atr') is not None and sign(e['side']) * e['move_atr'] >= BIG_MOVE_ATR


def live(fetch=None, path=PICKS, first=LIVE_FIRST, today=None):
    """Claude's scored council nominations since `first`: those on an RSI
    extreme's own side on the prior session (the same definitions, on FMP daily
    bars for the nominated names fetched now), against the rest. A count only."""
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
    rs = {t: readings(b or [], nx, first, today) for t, b in got.items()}
    found = {(t, d): side for t, d, side, _ in setups(rs)}
    groups, unread = {'on': [], 'against': [], 'no_setup': []}, 0
    for r in rows:
        if r['session'] not in rs.get(r['ticker'], {}):
            unread += 1                    # no bars, too little history, or no prior session
            continue
        side = found.get((r['ticker'], r['session']))   # an undefined RSI is no setup
        groups['no_setup' if side is None else 'on' if side == r['side'] else 'against'].append(r)

    def summ(rs_):
        ys = [float(r['r_pct']) for r in rs_]
        return {'n': len(ys), 'right': sum(y > 0 for y in ys),
                'mean_r_pct': round(float(np.mean(ys)), 3) if ys else None}

    return {'window': [first, today], 'nominations_scored': len(rows), 'names_fetched': len(tickers),
            'names_without_bars': sorted(t for t, b in got.items() if not b),
            'prior_session_unread': unread,
            'on_an_rsi_extremes_own_side': summ(groups['on']),
            'the_other_nominations': summ(groups['against'] + groups['no_setup']),
            'fading_an_rsi_extreme': summ(groups['against']),
            'on_side_detail': ['%s %s %s %+.2f%%' % (r['session'], r['side'], r['ticker'], float(r['r_pct']))
                               for r in groups['on']],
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
    rs = {t: readings(tsx[t].get('daily') or [], nx, START, END) for t in names}
    primary = setups(rs)
    ctx = {t: context_by_d(tsx[t].get('daily') or [], nx, START, END) for t in names}
    pos52 = {t: range52_positions(tsx[t].get('daily') or [], nx, START, END) for t in names}
    cal = sorted(d for d in tsx[MARKET]['bars'] if START <= d <= END)
    med = sector_medians(tsx, names, sector_of, cal)
    ev, unscored = score(primary, tsx, sector_of, med, ctx, pos52)
    outs, cal_pos = outcomes(tsx, names, cal)
    draws, skipped = placebo(ev, outs, cal_pos, draws=DRAWS, seed=SEED)

    rs_a = {t: readings(tsx[t].get('daily') or [], nx, DAILY_START, END) for t in names}
    a_found = setups(rs_a)
    xiu_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in tsx[MARKET]['daily'] if r[1] and r[4]}
    ev_a, unscored_a = score_daily(a_found, tsx, xiu_oc.get)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    rs_b = {t: readings(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    b_found = setups(rs_b, member=member)
    spy_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in us[US_MARKET]['daily'] if r[1] and r[4]}
    ev_b, unscored_b = score_daily(b_found, us, spy_oc.get)

    sec_a, sec_b = stat(ev_a), stat(ev_b)
    v = verdict(ev, draws, [sec_a['mean_pct'], sec_b['mean_pct']])
    result = {
        'registered': 'PREREGISTER_day161_rsi_extreme.md', 'run_on': dt.date.today().isoformat(),
        'window': [START, END], 'names': len(names), 'seed': SEED,
        'rule': {'rsi_period': RSI_PERIOD, 'min_bars': MIN_BARS, 'high': HIGH, 'low': LOW},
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
            'also_at_the_52_week_extreme': stat([e for e in ev if at_52_extreme(e)]),
            'not_at_the_52_week_extreme': stat([e for e in ev if not at_52_extreme(e)]),
            'big_move_the_extremes_way': stat([e for e in ev if big_move(e)]),
            'no_big_move': stat([e for e in ev if e.get('move_atr') is not None and not big_move(e)]),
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
    print(json.dumps({k: v for k, v in got['live_record'].items() if k != 'on_side_detail'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
