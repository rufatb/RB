#!/usr/bin/env python3
"""Day-157 (PREREGISTER_day157_volume_relative.md, council lab item 19): a
heavy-volume move against the sector, Claude's recurring thesis.

On the prior session d-1 (d-2 the session before it), from dividend-adjusted
daily bars:

    move  = 100 x (close(d-1) / close(d-2) - 1)              day-137's arithmetic
    rel   = move - the median move of the name's sector that session, the name
            included, over the members with a move (at least 3), the sector
            labels of data/tsx_sectors.json  (prepare_factor_pool.sector_context)
    rvol  = volume(d-1) / the mean volume of the 20 sessions before d-1
                                                 (daily_technicals.from_series)

A setup is |rel| >= 1.0 and rvol >= 1.5. It follows the relative move: LONG
when rel > 0, SHORT when rel < 0. The bars d-21 .. d-1 must be the market's
consecutive sessions, and d the market's next session. On d

    y = side x (the name's 09:45 -> close - its sector's median 09:45 -> close), in %,

the median over the sector's names with a bar on d, the name included (at least
3).

  primary    the 150 names, FMP 15-minute session prices 2024-01-02 -> 2026-10-29
  secondary  (a) the same names, daily open -> close against the sector's median
                 open -> close, 2016-01-04 ->
             (b) the point-in-time S&P 500, the move and the outcome against
                 SPY's (no sector labels on that panel)

The counting code (prior, relative, market_relative, setups) is the
registration's, committed with it on 2026-12-01 (d177eae); it reads
prior-session prices and volumes only. The scoring below was added in its own
commit before the run. Bars are read from day-143's cache
(.rb-state/report_day_cache); the live record's prior sessions come from FMP
daily bars fetched at the run. No model.

    python volume_relative.py --count      # the registration's counts
    python volume_relative.py --run        # the one look: data/volume_relative_day157.json
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import json
import statistics
import sys
from pathlib import Path

import numpy as np

from faded_gap import blocks, placebo, stat
from replay_fmp_analyst import clustered

ROOT = Path(__file__).resolve().parent
CACHE = ROOT/'.rb-state'/'report_day_cache'
NAMES = ROOT/'data'/'report_day143_names.json'
SECTORS = ROOT/'data'/'tsx_sectors.json'
PICKS = ROOT/'data'/'model_picks.csv'
OUT = ROOT/'data'/'volume_relative_day157.json'
START, END = '2024-01-02', '2026-10-29'
DAILY_START = '2016-01-04'
LIVE_FIRST = '2026-10-14'
MARKET, US_MARKET = 'XIU.TO', 'SPY'
REL_MIN, RVOL_MIN, RVOL_HIGH = 1.0, 1.5, 2.0
RVOL_WINDOW = 20                       # daily_technicals.RVOL_WINDOW
MIN_SECTOR_MEMBERS = 3                 # prepare_factor_pool.MIN_SECTOR_MEMBERS
RVOL_TIERS = ((0.0, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, float('inf')))
LOW_RVOL = 1.0                         # the low-volume complement: rvol below 1.0
EXTREME = 0.2                          # the close in the top (bottom) fifth of d-1's range
COST_PER_PICK = 0.13                   # the measured round trip, day-132b
PLANTED, DRAWS, SEED = 0.20, 2000, 157
BAR_T, BAR_P = 3.0, 0.01
REGISTERED = {'primary_setups': 7580, 'primary_short': 3594, 'primary_long': 3986,
              'primary_sessions': 698, 'primary_names': 149, 'parent_setups': 40566,
              'tsx_daily_setups': 29864, 'tsx_daily_sessions': 2683,
              'sp500_setups': 93056, 'sp500_sessions': 2701, 'sp500_names': 674}


def next_session(daily):
    """{session: the next session} on a market's daily calendar."""
    ds = sorted(r[0] for r in daily)
    return {ds[i]: ds[i + 1] for i in range(len(ds) - 1)}


def prior(rows, nx, lo, hi):
    """{d: (move %, rvol or None, close location)} for each session d in
    [lo, hi] whose prior session d-1 is a row of `rows` ([[date, o, h, l, c,
    vol]] ascending) with d-2 the row before it, both the market's consecutive
    sessions. rvol needs the 20 rows before d-1 to be the market's consecutive
    sessions too, and a positive volume. The close location is
    (close - low) / (high - low) on d-1, or None for a bar with no range."""
    rows = [r for r in rows if all(x and x > 0 for x in r[1:5])]
    out = {}
    for i in range(1, len(rows)):
        d1, d2 = rows[i], rows[i - 1]
        if nx.get(d2[0]) != d1[0]:
            continue
        d = nx.get(d1[0])
        if d is None or not (lo <= d <= hi):
            continue
        move = 100 * (d1[4] / d2[4] - 1)
        rvol = None
        if i >= RVOL_WINDOW:
            win = rows[i - RVOL_WINDOW:i + 1]
            if all(nx.get(win[k][0]) == win[k + 1][0] for k in range(RVOL_WINDOW)):
                vols = [r[5] for r in win[:-1]]
                if all(v is not None and v >= 0 for v in vols) and d1[5]:
                    mean = sum(vols) / RVOL_WINDOW
                    rvol = d1[5] / mean if mean > 0 else None
        clv = (d1[4] - d1[3]) / (d1[2] - d1[3]) if d1[2] > d1[3] else None
        out[d] = (move, rvol, clv)
    return out


def relative(prior_by_name, group_of):
    """{(ticker, d): rel}: each name's move against the median move of its
    group on the same d-1 (the name included), where the group has at least
    MIN_SECTOR_MEMBERS members with a move. `group_of` maps a ticker to its
    group label, or None to leave it out."""
    groups = {}
    for t, by_d in prior_by_name.items():
        g = group_of(t)
        if not g:
            continue
        for d, (move, _, _) in by_d.items():
            groups.setdefault((g, d), []).append((t, move))
    rel = {}
    for (_, d), members in groups.items():
        if len(members) < MIN_SECTOR_MEMBERS:
            continue
        median = statistics.median(m for _, m in members)
        for t, m in members:
            rel[(t, d)] = m - median
    return rel


def market_relative(prior_by_name, market_prior):
    """{(ticker, d): rel}: each name's move against the market's move on the
    same d-1. For the S&P 500 panel, which has no sector labels."""
    return {(t, d): move - market_prior[d][0]
            for t, by_d in prior_by_name.items()
            for d, (move, _, _) in by_d.items() if d in market_prior}


def setups(prior_by_name, rel, rel_min=REL_MIN, rvol_min=RVOL_MIN, member=None):
    """[(ticker, d, side, rel, rvol, clv)] in (d, ticker) order: |rel| >=
    rel_min and rvol >= rvol_min (rvol_min None: any rvol, the parent
    population of day-137 H1). Side follows rel."""
    out = []
    for (t, d), r in rel.items():
        if abs(r) < rel_min or r == 0:
            continue
        _, rvol, clv = prior_by_name[t][d]
        if rvol_min is not None and (rvol is None or rvol < rvol_min):
            continue
        if member is not None and not member(d, t):
            continue
        out.append((t, d, 'LONG' if r > 0 else 'SHORT', r, rvol, clv))
    return sorted(out, key=lambda e: (e[1], e[0]))


def load(kind):
    d = CACHE/kind
    if not d.exists():
        raise SystemExit('no cache: run `python report_day.py --fetch` first')
    return {f.stem: json.loads(f.read_text()) for f in d.glob('*.json')}


def describe(ev):
    return {'setups': len(ev), 'short': sum(e[2] == 'SHORT' for e in ev),
            'long': sum(e[2] == 'LONG' for e in ev),
            'sessions': len({e[1] for e in ev}), 'names': len({e[0] for e in ev})}


def tiers(parent):
    """Counts of the parent population (|rel| >= 1, any rvol) by rvol tier."""
    out = {}
    for lo, hi in RVOL_TIERS:
        k = '%.1f-%s' % (lo, 'up' if hi == float('inf') else '%.1f' % hi)
        out[k] = sum(1 for e in parent if e[4] is not None and lo <= e[4] < hi)
    out['no_rvol'] = sum(1 for e in parent if e[4] is None)
    return out


def tsx_panel(tsx, names, sector_of, lo, hi):
    nx = next_session(tsx[MARKET]['daily'])
    pr = {t: prior(tsx[t].get('daily') or [], nx, lo, hi) for t in names}
    return pr, relative(pr, sector_of)


def count():
    """The registration's counts: setups from prior-session data only."""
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

    pr, rel = tsx_panel(tsx, names, sector_of, START, END)
    primary, parent = setups(pr, rel), setups(pr, rel, rvol_min=None)
    window = sorted(d for d in next_session(tsx[MARKET]['daily']).values() if START <= d <= END)

    pr_a, rel_a = tsx_panel(tsx, names, sector_of, DAILY_START, END)
    a = setups(pr_a, rel_a)

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    pr_b = {t: prior(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    spy = prior(us[US_MARKET]['daily'], nx_us, DAILY_START, END)
    b = setups(pr_b, market_relative(pr_b, spy), member=member)

    return {'registered': 'PREREGISTER_day157_volume_relative.md',
            'rule': {'rel_min_pct': REL_MIN, 'rvol_min': RVOL_MIN, 'rvol_window': RVOL_WINDOW,
                     'min_sector_members': MIN_SECTOR_MEMBERS},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        **describe(primary),
                        'rvol_2_or_more': sum(1 for e in primary if e[4] >= RVOL_HIGH),
                        'rel_2_or_more': sum(1 for e in primary if abs(e[3]) >= 2.0)},
            'parent_any_rvol': {**describe(parent), 'by_rvol': tiers(parent)},
            'secondary_tsx_daily': {'window': [DAILY_START, END], **describe(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END], 'market_relative': True,
                                              **describe(b)}}


# ── the scoring (added before the run; the counting code above is unchanged) ─

def sign(side):
    return 1 if side == 'LONG' else -1


def legs(b):
    """{'close': 09:45 -> close, 'pre': open -> 09:45, 'noon': 09:45 -> noon}, in
    %, from a session's [open, 09:45, noon, close]; a leg whose prices are
    missing is None."""
    ok = lambda x: isinstance(x, (int, float)) and x > 0
    if not b:
        return {}
    o, e, n, c = (list(b) + [None] * 4)[:4]
    return {'close': 100 * (c / e - 1) if ok(c) and ok(e) else None,
            'pre': 100 * (e / o - 1) if ok(e) and ok(o) else None,
            'noon': 100 * (n / e - 1) if ok(n) and ok(e) else None}


def sector_medians(tsx, names, sector_of, sessions):
    """{(sector, d, leg): the median of that leg over the sector's names with it
    on d, the name included}, where at least MIN_SECTOR_MEMBERS have it."""
    acc = {}
    for t in names:
        g = sector_of(t)
        if not g:
            continue
        bars = tsx[t]['bars']
        for d in sessions:
            for k, v in legs(bars.get(d)).items():
                if v is not None:
                    acc.setdefault((g, d, k), []).append(v)
    return {key: statistics.median(vs) for key, vs in acc.items() if len(vs) >= MIN_SECTOR_MEMBERS}


def score(found, tsx, sector_of, med):
    """(events, unscored): each setup's outcomes on d. `y` is the registered
    outcome; `xiu`, `raw`, `pre` and `noon` are descriptive. A setup whose name
    has no 09:45 -> close on d, or whose sector has no median, is not scored."""
    xb = tsx[MARKET]['bars']
    ev, unscored = [], 0
    for t, d, side, rel, rvol, clv in found:
        own, g = legs(tsx[t]['bars'].get(d)), sector_of(t)
        m = med.get((g, d, 'close'))
        if own.get('close') is None or m is None:
            unscored += 1
            continue
        s, mk = sign(side), legs(xb.get(d))
        e = {'ticker': t, 'session': d, 'side': side, 'rel': rel, 'rvol': rvol, 'clv': clv,
             'y': s * (own['close'] - m), 'raw': s * own['close'],
             'xiu': s * (own['close'] - mk['close']) if mk.get('close') is not None else None}
        for k in ('pre', 'noon'):
            mm = med.get((g, d, k))
            e[k] = s * (own[k] - mm) if own.get(k) is not None and mm is not None else None
        ev.append(e)
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def outcomes(tsx, names, sector_of, med, cal):
    """({ticker: (positions, values)}, {session: position}): each name's 09:45 ->
    close against its sector's median on every session of the window where
    both exist, at its position on XIU's 15-minute calendar. The placebo draws
    from these."""
    pos = {d: i for i, d in enumerate(cal)}
    out = {}
    for t in names:
        g, bars = sector_of(t), tsx[t]['bars']
        ps, vs = [], []
        for d in cal:
            own = legs(bars.get(d)).get('close')
            m = med.get((g, d, 'close')) if g else None
            if own is not None and m is not None:
                ps.append(pos[d])
                vs.append(own - m)
        out[t] = (np.asarray(ps, int), np.asarray(vs, float))
    return out, pos


def daily_medians(data, names, sector_of, lo, hi):
    """{(sector, d): the median open -> close over the sector's names with a
    daily bar on d}, at least MIN_SECTOR_MEMBERS."""
    acc = {}
    for t in names:
        g = sector_of(t)
        if not g:
            continue
        for r in data[t].get('daily') or []:
            if lo <= r[0] <= hi and r[1] and r[4] and r[1] > 0 and r[4] > 0:
                acc.setdefault((g, r[0]), []).append(100 * (r[4] / r[1] - 1))
    return {k: statistics.median(v) for k, v in acc.items() if len(v) >= MIN_SECTOR_MEMBERS}


def score_daily(found, data, ref):
    """(events, unscored): open -> close on d against `ref(ticker, d)` (the
    sector's median or the market's open -> close; None leaves it unscored)."""
    rows_of, ev, unscored = {}, [], 0
    for t, d, side, rel, rvol, clv in found:
        if t not in rows_of:
            rows_of[t] = {r[0]: r for r in data[t].get('daily') or []}
        r, m = rows_of[t].get(d), ref(t, d)
        if not (r and r[1] and r[4] and r[1] > 0 and r[4] > 0) or m is None:
            unscored += 1
            continue
        ev.append({'ticker': t, 'session': d, 'side': side, 'rel': rel, 'rvol': rvol, 'clv': clv,
                   'y': sign(side) * (100 * (r[4] / r[1] - 1) - m)})
    return sorted(ev, key=lambda e: (e['session'], e['ticker'])), unscored


def verdict(evs, draws, secondary_means):
    pairs = [(e['session'], e['y']) for e in evs]
    mean, se, t = clustered(pairs) if len(pairs) >= 2 else (None, None, None)
    qs = blocks(evs)
    have = draws.size and mean is not None
    p_up = float(np.mean(draws >= mean)) if have else None
    p_down = float(np.mean(draws <= mean)) if have else None
    planted_t = PLANTED / se if se else None          # 0.20 / se, never (mean + 0.20) / se
    follows = {'mean_positive_t_at_least_3': mean is not None and mean > 0 and t is not None and t >= BAR_T,
               'all_four_blocks_positive': all(x is not None and x > 0 for x in qs),
               'placebo_p_under_0.01': p_up is not None and p_up < BAR_P,
               'mean_above_the_0.13_cost': mean is not None and mean - COST_PER_PICK > 0,
               'both_secondary_means_positive': all(m is not None and m > 0 for m in secondary_means)}
    reverses = {'mean_negative_t_at_most_minus_3': mean is not None and mean < 0 and t is not None and t <= -BAR_T,
                'all_four_blocks_negative': all(x is not None and x < 0 for x in qs),
                'placebo_p_under_0.01': p_down is not None and p_down < BAR_P,
                'both_secondary_means_negative': all(m is not None and m < 0 for m in secondary_means)}
    detected = planted_t is not None and planted_t >= BAR_T
    if not detected:
        name = 'UNDERPOWERED'
    else:
        name = 'FOLLOWS' if all(follows.values()) else 'REVERSES' if all(reverses.values()) else 'NULL'
    r = lambda x, k=4: None if x is None else round(float(x), k)
    return {'primary': stat(evs), 'block_means_pct': [r(x) for x in qs],
            'cost_per_pick_pct': COST_PER_PICK,
            'placebo': {'draws': int(draws.size), 'seed': SEED, 'away_sessions': 5,
                        'p_one_sided_follows': p_up, 'p_one_sided_reverses': p_down,
                        'mean_of_draws_pct': r(draws.mean()) if draws.size else None,
                        'sd_of_draws_pct': r(draws.std()) if draws.size else None},
            'control': {'planted_pct': PLANTED, 't_planted': r(planted_t, 2), 'detected': detected,
                        'mde80_pct': r(2.8 * se) if se else None},
            'bar': {'follows': follows, 'reverses': reverses},
            'verdict': name, 'rejection_74': name not in ('FOLLOWS', 'REVERSES')}


def sides(evs):
    return {'SHORT after a fall against the sector': stat([e for e in evs if e['side'] == 'SHORT']),
            'LONG after a rise against the sector': stat([e for e in evs if e['side'] == 'LONG'])}


def contrast(high, low):
    """The heavy-volume events against the low-volume complement, by session:
    on each session with both, mean(high) - mean(low); their mean and t."""
    by = {}
    for tag, evs in (('h', high), ('l', low)):
        for e in evs:
            by.setdefault(e['session'], {'h': [], 'l': []})[tag].append(e['y'])
    diffs = [(d, float(np.mean(v['h'])) - float(np.mean(v['l']))) for d, v in sorted(by.items())
             if v['h'] and v['l']]
    mean, se, t = clustered(diffs) if len(diffs) >= 2 else (None, None, None)
    r = lambda x, k=4: None if x is None else round(float(x), k)
    return {'sessions_with_both': len(diffs), 'mean_difference_pct': r(mean), 'se': r(se), 't': r(t, 2)}


def at_extreme(e):
    """The prior close in the top fifth of its range after a rise, or the bottom
    fifth after a fall (Claude's "closing near the low")."""
    if e['clv'] is None:
        return None
    return e['clv'] >= 1 - EXTREME if e['side'] == 'LONG' else e['clv'] <= EXTREME


def live(fetch=None, path=PICKS, first=LIVE_FIRST, today=None, names=(), sector_of=None):
    """Claude's scored council nominations since `first`: those whose side
    follows a heavy-volume move against the sector on the prior session (the
    same definitions, on FMP daily bars for the list and the nominated names
    fetched now), against the rest. A count only."""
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
    lo = (dt.date.fromisoformat(first) - dt.timedelta(days=60)).isoformat()

    def bars(t):
        got = fetch('historical-price-eod/dividend-adjusted', symbol=t, **{'from': lo, 'to': today})
        return None if got is None else RD._eod(got, prefix='adj')

    mk = bars(MARKET)
    if not mk:
        return {'error': 'no %s daily bars' % MARKET}
    nx = next_session(mk)
    tickers = sorted(set(names) | {r['ticker'] for r in rows})
    with cf.ThreadPoolExecutor(8) as pool:
        got = dict(zip(tickers, pool.map(bars, tickers)))
    pr = {t: prior(b or [], nx, first, today) for t, b in got.items()}
    rel = relative(pr, sector_of)
    heavy = {(t, d): side for t, d, side, *_ in setups(pr, rel)}
    groups, unread = {'follows': [], 'against': [], 'no_setup': []}, 0
    for r in rows:
        k = (r['ticker'], r['session'])
        if k not in rel or pr[r['ticker']][r['session']][1] is None:
            unread += 1                    # no prior move, no sector median or no rvol
            continue
        side = heavy.get(k)
        groups['no_setup' if side is None else 'follows' if side == r['side'] else 'against'].append(r)

    def summ(rs):
        ys = [float(r['r_pct']) for r in rs]
        return {'n': len(ys), 'right': sum(y > 0 for y in ys),
                'mean_r_pct': round(float(np.mean(ys)), 3) if ys else None}

    return {'window': [first, today], 'nominations_scored': len(rows), 'names_fetched': len(tickers),
            'names_without_bars': sorted(t for t, b in got.items() if not b),
            'prior_session_unread': unread,
            'follows_a_heavy_volume_move': summ(groups['follows']),
            'the_other_nominations': summ(groups['against'] + groups['no_setup']),
            'against_a_heavy_volume_move': summ(groups['against']),
            'follows_detail': ['%s %s %s %+.2f%%' % (r['session'], r['side'], r['ticker'], float(r['r_pct']))
                               for r in groups['follows']],
            'fetch_failures': getattr(fetch, 'failures', None),
            'note': 'far too few to judge; a count, never a verdict'}


def counts_now(primary, parent, a_found, b_found):
    now = {'primary_setups': len(primary), 'primary_short': sum(e[2] == 'SHORT' for e in primary),
           'primary_long': sum(e[2] == 'LONG' for e in primary),
           'primary_sessions': len({e[1] for e in primary}), 'primary_names': len({e[0] for e in primary}),
           'parent_setups': len(parent),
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

    pr, rel = tsx_panel(tsx, names, sector_of, START, END)
    primary, parent = setups(pr, rel), setups(pr, rel, rvol_min=None)
    cal = sorted(d for d in tsx[MARKET]['bars'] if START <= d <= END)
    med = sector_medians(tsx, names, sector_of, cal)
    ev, unscored = score(primary, tsx, sector_of, med)
    outs, pos = outcomes(tsx, names, sector_of, med, cal)
    draws, skipped = placebo(ev, outs, pos, draws=DRAWS, seed=SEED)

    pr_a, rel_a = tsx_panel(tsx, names, sector_of, DAILY_START, END)
    a_found = setups(pr_a, rel_a)
    dmed = daily_medians(tsx, names, sector_of, DAILY_START, END)
    ev_a, unscored_a = score_daily(a_found, tsx, lambda t, d: dmed.get((sector_of(t), d)))

    nx_us = next_session(us[US_MARKET]['daily'])
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_names = sorted(t for t in us if t != US_MARKET and us[t].get('daily'))
    pr_b = {t: prior(us[t]['daily'], nx_us, DAILY_START, END) for t in us_names}
    spy = prior(us[US_MARKET]['daily'], nx_us, DAILY_START, END)
    b_found = setups(pr_b, market_relative(pr_b, spy), member=member)
    spy_oc = {r[0]: 100 * (r[4] / r[1] - 1) for r in us[US_MARKET]['daily'] if r[1] and r[4]}
    ev_b, unscored_b = score_daily(b_found, us, lambda t, d: spy_oc.get(d))

    sec_a, sec_b = stat(ev_a), stat(ev_b)
    v = verdict(ev, draws, [sec_a['mean_pct'], sec_b['mean_pct']])

    ev_parent, _ = score(parent, tsx, sector_of, med)
    low = [e for e in ev_parent if e['rvol'] is not None and e['rvol'] < LOW_RVOL]
    tier = lambda lo, hi: [e for e in ev_parent if e['rvol'] is not None and lo <= e['rvol'] < hi]
    extreme = [e for e in ev if at_extreme(e)]
    not_extreme = [e for e in ev if at_extreme(e) is False]
    result = {
        'registered': 'PREREGISTER_day157_volume_relative.md', 'run_on': dt.date.today().isoformat(),
        'window': [START, END], 'names': len(names), 'seed': SEED,
        'rule': {'rel_min_pct': REL_MIN, 'rvol_min': RVOL_MIN},
        'counts': counts_now(primary, parent, a_found, b_found),
        'unscored': {'primary': unscored, 'tsx_daily': unscored_a, 'sp500': unscored_b},
        'placebo_events_without_a_session': skipped,
        **v,
        'secondary': {
            'tsx_daily_open_to_close_vs_sector': {'window': [DAILY_START, END], 'counted': len(a_found),
                                                  'scored': len(ev_a), **sec_a, 'sides': sides(ev_a)},
            'point_in_time_sp500_daily_vs_spy': {'window': [DAILY_START, END], 'counted': len(b_found),
                                                 'scored': len(ev_b), **sec_b, 'sides': sides(ev_b)}},
        'descriptive': {
            'sides': sides(ev),
            'low_volume_complement': stat(low),
            'heavy_minus_low_by_session': contrast(ev, low),
            'parent_by_rvol': {'%.1f-%s' % (lo, 'up' if hi == float('inf') else '%.1f' % hi): stat(tier(lo, hi))
                               for lo, hi in RVOL_TIERS},
            'parent_all': stat(ev_parent),
            'rvol_2_or_more': stat([e for e in ev if e['rvol'] >= RVOL_HIGH]),
            'rel_2_or_more': stat([e for e in ev if abs(e['rel']) >= 2.0]),
            'close_at_the_extreme': stat(extreme), 'close_not_at_the_extreme': stat(not_extreme),
            'against_xiu': stat(ev, key='xiu'), 'raw': stat(ev, key='raw'),
            'open_to_0945_before_the_entry': stat(ev, key='pre'),
            '0945_to_noon': stat(ev, key='noon'),
            'by_year': {y: stat([e for e in ev if e['session'][:4] == y])
                        for y in sorted({e['session'][:4] for e in ev})}},
    }
    try:
        result['live_record'] = live(live_fetch, names=names, sector_of=sector_of)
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
        print(json.dumps(count(), indent=1))
        return 0
    got = run()
    shown = {k: got[k] for k in ('verdict', 'counts', 'unscored', 'primary', 'block_means_pct',
                                 'placebo', 'control', 'bar')}
    print(json.dumps(shown, indent=1))
    print(json.dumps({'secondary_means': {k: v['mean_pct'] for k, v in got['secondary'].items()}}))
    print(json.dumps({k: v for k, v in got['live_record'].items() if k != 'follows_detail'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
