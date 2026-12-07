#!/usr/bin/env python3
"""Day-159 (PREREGISTER_day159_riskoff_beta.md, council lab item 21): a risk-off
morning and beta, Claude's VIX thesis.

The brief shows every model the VIX's pre-market move (`macro.vix`, read at
about 08:44 ET). FMP serves no VIX bar before 09:30, so the registered risk read
is SPY's pre-market move at the same minute:

    spy_pre = 100 x ((SPY's close of the 08:40 extended-hours 5-minute bar on d,
                      plus the dividend on an ex-date)
                     / SPY's last regular-session 5-minute close on the US
                       session before d  -  1)

    risk-off when spy_pre <= -0.40;  risk-on when spy_pre >= +0.40

Each name's beta is the slope of its daily close-to-close returns on XIU's over
the 60 market sessions ending at d-1 (50 pairs or more). Of the names with a
beta on d, the low fifth and the high fifth are the setups:

    risk-off  the low fifth LONG, the high fifth SHORT
    risk-on   the high fifth LONG, the low fifth SHORT

    y = side x (the name's 09:45 -> close - XIU's 09:45 -> close), in %

A positive y follows the morning's risk read through beta: the thesis.

  primary    the 150 names, FMP 15-minute session prices 2024-01-02 -> 2026-10-29
  beside     the VIX's move from its last regular 5-minute close to its 09:35
             close (>= +5 risk-off, <= -5 risk-on)
  secondary  (a) the same names over ten years, daily open -> close, SPY's
             opening gap the risk read; (b) the point-in-time S&P 500, beta
             on SPY, against SPY's open -> close

The counting code (the fetch, the reads, the betas, the setups and the counts)
is the registration's, committed with it on 2026-12-07. It reads the risk read
and prior-session closes only, and no price on d after the open. The scoring is
added in its own commit before the one look. No model.

    python riskoff_beta.py --fetch     # SPY's and the VIX's 5-minute bars, cached
    python riskoff_beta.py --count     # the registration's counts
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
import threading
import time

import numpy as np

from volume_relative import (CACHE, DAILY_START, END, MARKET, NAMES, ROOT, START, US_MARKET,
                             load)

BARS = ROOT/'.rb-state'/'riskoff_cache'
SPY, VIX = 'SPY', '^VIX'
PRE_FROM, PRE_AT = '08:00', '08:40'        # the 08:40 bar closes at 08:45, as the brief's read
OPEN_BAR = '09:30'                          # the VIX's first bar closes at 09:35
RISK = 0.40                                 # |spy_pre| and |SPY's gap|, in %
VIX_RISK = 5.0                              # the VIX's move, in %
BETA_WINDOW, BETA_MIN = 60, 50
FIFTH = 5
FETCH_RATE = 8.0                            # FMP calls a second, at most
WORKERS = 6


def stamp(row):
    """(date, 'HH:MM') of an FMP intraday row, Eastern time as served."""
    text = str(row.get('date') or '')
    return text[:10], text[11:16]


_CLOSES = {}


def regular_close(day):
    """'HH:MM' of the NYSE's regular close on `day`: '13:00' on an early close
    (after Thanksgiving, Christmas Eve, the eve of July 4), else '16:00'."""
    if not _CLOSES:
        import pandas_market_calendars as mcal
        s = mcal.get_calendar('NYSE').schedule(start_date='2015-01-01', end_date='2027-12-31')
        for d, c in s['market_close'].dt.tz_convert('America/New_York').items():
            _CLOSES[str(d.date())] = c.strftime('%H:%M')
    return _CLOSES.get(day, '16:00')


def last_regular(rows, close='16:00'):
    """The close of a session's last regular-hours 5-minute bar: stamped from
    09:30 to before `close` (the session's regular close; FMP serves after-hours
    bars past an early close too), or None."""
    closes = [r['close'] for r in sorted(rows, key=stamp)
              if OPEN_BAR <= stamp(r)[1] < close and _price(r.get('close'))]
    return closes[-1] if closes else None


def _price(x):
    return isinstance(x, (int, float)) and x > 0


def spy_pre(rows_d, rows_prior, dividend=0.0, prior_close='16:00'):
    """SPY's pre-market move on d in %, from d's last extended-hours bar stamped
    08:00 to 08:40 and the prior US session's last regular close; None when
    either is missing. On an ex-date the dividend is added back to the price."""
    pre = [r['close'] for r in sorted(rows_d, key=stamp)
           if PRE_FROM <= stamp(r)[1] <= PRE_AT and _price(r.get('close'))]
    prior = last_regular(rows_prior, prior_close)
    if not pre or prior is None:
        return None
    return 100 * ((pre[-1] + dividend) / prior - 1)


def vix_move(rows_d, rows_prior, prior_close='16:00'):
    """The VIX's move in % from the prior US session's last regular close to the
    close of d's 09:30 bar (09:35); None when either is missing."""
    first = [r['close'] for r in rows_d if stamp(r)[1] == OPEN_BAR and _price(r.get('close'))]
    prior = last_regular(rows_prior, prior_close)
    if not first or prior is None:
        return None
    return 100 * (first[0] / prior - 1)


def risk(move, cut):
    """'off', 'on' or None for SPY's move (or gap) and its threshold: a fall is
    risk-off."""
    if move is None:
        return None
    if move <= -cut:
        return 'off'
    if move >= cut:
        return 'on'
    return None


def vix_risk(move, cut=VIX_RISK):
    """'off', 'on' or None for the VIX's move: a rise is risk-off."""
    return risk(None if move is None else -move, cut)


def betas(closes, market, calendar, window=BETA_WINDOW, minimum=BETA_MIN):
    """{name: {d: beta}} for each session d of `calendar` (ascending) from the
    returns on the `window` sessions ending at d-1. `closes` is {name: {date:
    close}}, `market` {date: close}. A return needs the close of its session and
    of the calendar's session before it; a beta needs `minimum` pairs."""
    cal = list(calendar)
    m = np.array([market.get(d, np.nan) for d in cal], dtype=float)
    with np.errstate(invalid='ignore', divide='ignore'):
        rm = m[1:] / m[:-1] - 1                 # rm[j]: the market's return on cal[j + 1]
    ks = np.arange(window + 1, len(cal))
    lo, hi = ks - 1 - window, ks - 1            # the returns on cal[k - window] .. cal[k - 1]
    cs = lambda v: np.concatenate([[0.0], np.cumsum(v)])
    out = {}
    for name, by_d in closes.items():
        c = np.array([by_d.get(d, np.nan) for d in cal], dtype=float)
        with np.errstate(invalid='ignore', divide='ignore'):
            r = c[1:] / c[:-1] - 1
        ok = np.isfinite(r) & np.isfinite(rm)
        x, y = np.where(ok, rm, 0.0), np.where(ok, r, 0.0)
        n, sx, sy, sxx, sxy = cs(ok.astype(float)), cs(x), cs(y), cs(x * x), cs(x * y)
        cnt = n[hi] - n[lo]
        with np.errstate(invalid='ignore', divide='ignore'):
            mx, my = (sx[hi] - sx[lo]) / cnt, (sy[hi] - sy[lo]) / cnt
            var = (sxx[hi] - sxx[lo]) / cnt - mx * mx
            beta = ((sxy[hi] - sxy[lo]) / cnt - mx * my) / var
        good = (cnt >= minimum) & (var > 1e-12) & np.isfinite(beta)
        out[name] = {cal[k]: float(b) for k, b, g in zip(ks, beta, good) if g}
    return out


def setups(beta_by_name, reads, member=None):
    """[(name, d, side, beta)] on each session d whose read is risk-off or risk-on:
    the low and high fifths of the names with a beta on d (members only when
    `member` is given), sided by the read."""
    by_d = {}
    for name, per_d in beta_by_name.items():
        for d, b in per_d.items():
            if reads.get(d) in ('off', 'on') and (member is None or member(d, name)):
                by_d.setdefault(d, []).append((b, name))
    out = []
    for d, rows in by_d.items():
        rows.sort()
        n = len(rows) // FIFTH
        if not n:
            continue
        low, high = rows[:n], rows[-n:]
        long_, short = (low, high) if reads[d] == 'off' else (high, low)
        out += [(t, d, 'LONG', b) for b, t in long_] + [(t, d, 'SHORT', b) for b, t in short]
    return sorted(out, key=lambda e: (e[1], e[0]))


# ── the fetch (FMP 5-minute bars, one session a call; the cache is resumable) ─

class Pace:
    def __init__(self, rate):
        self.gap, self.next, self.lock = 1 / rate, 0.0, threading.Lock()

    def wait(self):
        with self.lock:
            now = time.monotonic()
            delay = max(0.0, self.next - now)
            self.next = max(now, self.next) + self.gap
        if delay:
            time.sleep(delay)


def us_sessions(lo, hi):
    us = json.loads((CACHE/'us'/f'{US_MARKET}.json').read_text())
    return [r[0] for r in us['daily'] if lo <= r[0] <= hi]


def fetch(lo='2023-12-01', hi=END, get=None):
    """Each US session's 5-minute bars for SPY (extended hours) and the VIX, one
    file a symbol and session. A file is written only for a whole answer (SPY:
    a bar at or before 08:40 and one at 15:55 or an early close's last; the
    VIX: its 09:30 bar), so a failed call is asked again on the next run."""
    import fmp_client
    key = fmp_client.load_key(ROOT/'.rb-state')
    read = get or fmp_client.get
    pace, counts, lock = Pace(FETCH_RATE), {}, threading.Lock()

    def one(job):
        sym, day = job
        path = BARS/('spy' if sym == SPY else 'vix')/f'{day}.json'
        if path.exists():
            return 'cached'
        pace.wait()
        try:
            rows = read('historical-chart/5min', key=key, timeout=30, retries=1, symbol=sym,
                        **{'from': day, 'to': day, 'extended': 'true'}) or []
        except Exception as exc:                    # counted, asked again next run
            return f'failed {type(exc).__name__}'
        rows = sorted((r for r in rows if isinstance(r, dict) and stamp(r)[0] == day), key=stamp)
        times = [stamp(r)[1] for r in rows]
        whole = (any(t <= PRE_AT for t in times) and last_regular(rows, regular_close(day)) is not None) \
            if sym == SPY \
            else (OPEN_BAR in times)
        if not whole:
            return 'incomplete'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows))
        return 'fetched'

    jobs = [(sym, day) for day in us_sessions(lo, hi) for sym in (SPY, VIX)]
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for result in pool.map(one, jobs):
            with lock:
                counts[result] = counts.get(result, 0) + 1
    return {'sessions': len(jobs) // 2, 'results': counts}


def dividends(get=None):
    """{ex-date: SPY's dividend}, from FMP, cached beside the bars."""
    path = BARS/'spy_dividends.json'
    if not path.exists():
        import fmp_client
        rows = (get or fmp_client.get)('dividends', key=fmp_client.load_key(ROOT/'.rb-state'),
                                       timeout=30, retries=1, symbol=SPY) or []
        BARS.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({r['date']: r['dividend'] for r in rows
                                    if isinstance(r, dict) and r.get('date') and _price(r.get('dividend'))}))
    return json.loads(path.read_text())


def bars(sym, day):
    path = BARS/('spy' if sym == SPY else 'vix')/f'{day}.json'
    return json.loads(path.read_text()) if path.exists() else None


def morning_reads(sessions, divs):
    """{d: (spy_pre, vix move)} for each TSX session d that is also a US session
    with the US session before it in the cache; either value may be None."""
    us = us_sessions('2015-01-01', END)
    before = {us[i]: us[i - 1] for i in range(1, len(us))}
    out = {}
    for d in sessions:
        p = before.get(d)
        if p is None:
            continue
        sd, sp, vd, vp = bars(SPY, d), bars(SPY, p), bars(VIX, d), bars(VIX, p)
        s = spy_pre(sd, sp, divs.get(d, 0.0), regular_close(p)) if sd and sp else None
        v = vix_move(vd, vp, regular_close(p)) if vd and vp else None
        out[d] = (s, v)
    return out


def closes_of(rows):
    return {r[0]: r[4] for r in rows if len(r) > 4 and _price(r[4])}


def gap_reads(lo, hi):
    """{d: SPY's opening gap in %}: d's open on the prior US session's close
    (dividend-adjusted daily bars)."""
    rows = [r for r in json.loads((CACHE/'us'/f'{US_MARKET}.json').read_text())['daily']
            if _price(r[1]) and _price(r[4])]
    return {rows[i][0]: 100 * (rows[i][1] / rows[i - 1][4] - 1)
            for i in range(1, len(rows)) if lo <= rows[i][0] <= hi}


def describe(ev):
    return {'setups': len(ev), 'long': sum(e[2] == 'LONG' for e in ev),
            'short': sum(e[2] == 'SHORT' for e in ev), 'sessions': len({e[1] for e in ev}),
            'names': len({e[0] for e in ev})}


def count():
    """The registration's counts: the risk reads and prior-session closes only."""
    names = json.loads(NAMES.read_text())['names']
    tsx = load('tsx')
    missing = [t for t in [MARKET] + names if t not in tsx]
    if missing:
        raise SystemExit('the cache is incomplete: %d names missing (%s)'
                         % (len(missing), ', '.join(missing[:5])))
    calendar = [r[0] for r in tsx[MARKET]['daily']]
    window = [d for d in calendar if START <= d <= END]
    reads = morning_reads(window, dividends())
    spy_risk = {d: risk(s, RISK) for d, (s, _) in reads.items()}
    vix_risks = {d: vix_risk(v) for d, (_, v) in reads.items()}
    closes = {t: closes_of(tsx[t].get('daily') or []) for t in names}
    beta = betas(closes, closes_of(tsx[MARKET]['daily']), calendar)
    primary = setups(beta, spy_risk)
    beside = setups(beta, vix_risks)

    gaps = gap_reads(DAILY_START, END)
    gap_risk = {d: risk(g, RISK) for d, g in gaps.items()}
    a = setups(beta, {d: r for d, r in gap_risk.items() if d >= DAILY_START})

    us = load('us')
    if US_MARKET not in us:
        raise SystemExit('the cache is incomplete: no %s' % US_MARKET)
    us_cal = [r[0] for r in us[US_MARKET]['daily']]
    intervals = {t: [tuple(x) for x in iv] for t, iv in
                 json.loads((CACHE/'sp500_membership.json').read_text())['intervals'].items()}
    member = lambda d, t: any(x <= d < y for x, y in intervals.get(t, ()))
    us_beta = betas({t: closes_of(us[t]['daily']) for t in us if t != US_MARKET and us[t].get('daily')},
                    closes_of(us[US_MARKET]['daily']), us_cal)
    b = setups(us_beta, gap_risk, member=member)

    tally = lambda r: {'risk_off': sum(v == 'off' for v in r.values()),
                       'risk_on': sum(v == 'on' for v in r.values())}
    read_days = [d for d, (s, _) in reads.items() if s is not None]
    spy_vals = [reads[d][0] for d in read_days]
    return {'registered': 'PREREGISTER_day159_riskoff_beta.md',
            'rule': {'risk': RISK, 'vix_risk': VIX_RISK, 'beta_window': BETA_WINDOW,
                     'beta_min': BETA_MIN, 'fifth': FIFTH, 'pre_bar': PRE_AT},
            'primary': {'window': [START, END], 'market_sessions': len(window),
                        'us_sessions_too': len(reads), 'with_spy_read': len(read_days),
                        'spy_pre_quartiles': [round(float(q), 3) for q in
                                              np.percentile(spy_vals, [25, 50, 75])] if spy_vals else None,
                        **tally({d: r for d, r in spy_risk.items() if r}), **describe(primary)},
            'beside_vix': {'with_vix_read': sum(v is not None for _, v in reads.values()),
                           **tally({d: r for d, r in vix_risks.items() if r}), **describe(beside),
                           'agree_with_spy': sum(1 for d in reads if vix_risks.get(d) and
                                                 vix_risks[d] == spy_risk.get(d)),
                           'disagree_with_spy': sum(1 for d in reads if vix_risks.get(d) and spy_risk.get(d)
                                                    and vix_risks[d] != spy_risk[d])},
            'secondary_tsx_daily': {'window': [DAILY_START, END], **tally(
                {d: r for d, r in gap_risk.items() if r}), **describe(a)},
            'secondary_sp500_point_in_time': {'window': [DAILY_START, END], **describe(b)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--fetch', action='store_true', help="cache SPY's and the VIX's 5-minute bars")
    g.add_argument('--count', action='store_true', help="the registration's counts")
    a = p.parse_args(argv)
    if a.fetch:
        result = fetch()
        result['dividends'] = len(dividends())
    else:
        result = count()
    print(json.dumps(result, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
