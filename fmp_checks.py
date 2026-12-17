#!/usr/bin/env python3
"""Day-163d (owner, 2026-12-16): two FMP checks on the news desk's calls.
Runs PREREGISTER_day163d_fmp_checks.md exactly.

    python fmp_checks.py --count   # the groups, from FMP's earnings rows and pre-market bars: no outcome read
    python fmp_checks.py --run     # the one look; refuses a second

H1a  results releases: the desk's calls that agree with FMP's reported EPS surprise, against those
     that do not.
H1b  results releases: the surprise's own side (LONG a beat, SHORT a miss), whatever the desk said.
H2   names that also trade in New York: the desk's calls the New York pre-market moved their way
     (net of SPY), against those it moved the other way.

The populations are the live 09:32 read (2026-10-02 -> 12-16, `data/news_calls.csv`) and the
July-September replay's three pinned reads (`data/tradelist_day163c_calls.json`), weighted a
third each. Outcomes are 09:45 -> close against XIU (the ledger's yardstick); 09:31 -> close is
beside it. FMP calls only, cached under .rb-state/fmp_checks_day163d/ (never committed).
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import math
import random
import re
import sys
from pathlib import Path

import news_desk as N
import tradelist_replay as T

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / '.rb-state' / 'fmp_checks_day163d'
OUT = ROOT / 'data' / 'fmp_checks_day163d.json'
REGISTERED = 'PREREGISTER_day163d_fmp_checks.md'
TWINS = ROOT / '.rb-state' / 'tradelist_day163c' / 'twins_all.json'
LIVE = ('2026-10-02', '2026-12-16')
SAMPLES = ('live', 'replay')
SEED = 1634
DRAWS = 10_000
PLANT_DIFF = 0.50          # H1a, H2: a planted 0.50% between the groups must show at t >= 3
PLANT_MEAN = 0.25          # H1b: a planted 0.25% on the mean must show at t >= 3
ALPHA = 0.05
P_PLACEBO = 0.05
MIN_GROUP = 10             # fewer rows in a group, or fewer sessions: TOO_FEW
AGREE_FLOOR = 0.75         # Toronto and New York rows must agree on the surprise's sign this often
AGREE_MIN = 10             # ... checked only when this many events carry both
SPY = 'SPY'
PREMARKET = (dt.time(4, 0), dt.time(9, 30))
BIG_MOVE = 1.0             # descriptive: a pre-market move of 1% or more, net of SPY

RESULTS = re.compile(r'\b(results|earnings|(?:quarter|quarterly|annual|interim) report)\b', re.I)
NOTICE = re.compile(r'\b(dates?|timing|notice|advisory|invitation|conference call|webcast|meeting|voting|vote|election'
                    r'|to (?:report|release|announce|issue|host|hold|discuss|present)'
                    r'|to be (?:announced|released|reported|issued)'
                    r'|will (?:report|release|announce|issue|host|hold))\b', re.I)


def is_results(titles):
    """A results release among the event's titles: results words, and none of a notice's."""
    return any(RESULTS.search(t or '') and not NOTICE.search(t or '') for t in titles)


# ── FMP inputs (cached) ──────────────────────────────────────────────────────

def _cached(name, fetch):
    path = CACHE / (name + '.json')
    if path.exists():
        return json.loads(path.read_text())
    got = fetch()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(got))
    return got


def earnings(symbol):
    rows = _cached('earnings_' + symbol, lambda: T._fmp('earnings', symbol=symbol, limit=16, timeout=30))
    return rows if isinstance(rows, list) else []


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def window_dates(session):
    """The calendar dates of the session's overnight window: the prior weekday through the session."""
    import newswire
    start, _ = newswire.window(dt.date.fromisoformat(session))
    return start.astimezone(N.ET).date(), dt.date.fromisoformat(session)


def report_row(rows, session):
    """FMP's latest report dated inside the session's window with an actual EPS posted, or None."""
    first, last = window_dates(session)
    best = None
    for r in rows or []:
        try:
            d = dt.date.fromisoformat(str(r.get('date'))[:10])
        except ValueError:
            continue
        if first <= d <= last and _num(r.get('epsActual')) is not None and (best is None or d > best[0]):
            best = (d, r)
    return best[1] if best else None


def surprise(row):
    """+1 a beat, -1 a miss, None when there is no estimate or it was met exactly."""
    a, e = _num((row or {}).get('epsActual')), _num((row or {}).get('epsEstimated'))
    if a is None or e is None or a == e:
        return None
    return 1 if a > e else -1


def eod(symbol):
    rows = _cached('eod_' + symbol, lambda: T._fmp('historical-price-eod/full', symbol=symbol, timeout=30,
                                                   **{'from': '2026-06-20', 'to': '2026-12-17'}))
    return rows if isinstance(rows, list) else []


def prev_close(rows, session):
    """The last regular-session close dated before `session`."""
    best = None
    for r in rows or []:
        d, c = str((r or {}).get('date') or '')[:10], _num((r or {}).get('close'))
        if c and c > 0 and d < session and (best is None or d > best[0]):
            best = (d, c)
    return best[1] if best else None


def premarket_bars(symbol, session):
    """[(bar end, close)] of FMP's one-minute extended-hours bars from 04:00 to 09:30 ET, oldest first."""
    rows = _cached(f'pre_{symbol}_{session}', lambda: T._fmp('historical-chart/1min', symbol=symbol, timeout=30,
                                                            **{'from': session, 'to': session, 'extended': 'true'}))
    out = []
    for r in rows if isinstance(rows, list) else []:
        try:
            start = dt.datetime.strptime(str(r.get('date')), '%Y-%m-%d %H:%M:%S').replace(tzinfo=N.ET)
        except ValueError:
            continue
        c = _num(r.get('close'))
        if c and c > 0 and start.date().isoformat() == session and PREMARKET[0] <= start.time() < PREMARKET[1]:
            out.append((start + dt.timedelta(minutes=1), c))
    return sorted(out)


def premarket_move(symbol, session, after):
    """(% from the prior regular close to the last pre-market trade before 09:30, why-not).
    That trade must end after `after` (the event's newest release), or the move did not see it."""
    bars = premarket_bars(symbol, session)
    if not bars:
        return None, 'no pre-market trade'
    end, px = bars[-1]
    if after is not None and end <= after:
        return None, 'no pre-market trade after the release'
    prev = prev_close(eod(symbol), session)
    if not prev:
        return None, 'no prior close'
    return (px / prev - 1) * 100, None


# ── the populations ──────────────────────────────────────────────────────────

_RELEASES = {}


def releases(session, ticker):
    """The event's releases as the desk read them: the newest three in the window, oldest first."""
    if session not in _RELEASES:
        _RELEASES[session] = N.candidates(dt.date.fromisoformat(session))
    return (_RELEASES[session].get(ticker) or [])[-N.MAX_RELEASES:]


def calls():
    """[{sample, session, ticker, side, flag, w, read}]: the live read one row per name and
    session (scored, not a closed takeover); the replay's three reads of every event."""
    out, by = [], {}
    for r in N.read():
        if (r.get('arm') == 'full' and LIVE[0] <= r.get('session', '') <= LIVE[1]
                and not N.deal_closed(r.get('title')) and r.get('w945') not in ('', None)):
            by.setdefault((r['session'], r['ticker']), r)
    for (s, t), r in sorted(by.items()):
        out.append({'sample': 'live', 'session': s, 'ticker': t, 'side': r['side'], 'flag': N.clears_bar(r),
                    'w': 1.0, 'read': 'live', '_w945': float(r['w945'])})
    pinned = json.loads(T.CALLS.read_text())
    for s, v in sorted(pinned['sessions'].items()):
        for e in v['events']:
            if e['deal_closed'] in (True, 'True'):
                continue
            for a in T.ASKS:
                c = v['asks'][a]['calls'].get(e['id'])
                if c:
                    out.append({'sample': 'replay', 'session': s, 'ticker': e['ticker'], 'side': c['side'],
                                'flag': N.clears_bar(c), 'w': 1 / len(T.ASKS), 'read': a})
    return out


def label(rows, twins):
    """Attach each call's results surprise (H1) and New York pre-market move (H2): inputs only.
    Returns the Toronto/New York agreement on the surprise's sign, each event once."""
    names = {r['ticker'] for r in rows}
    earn = {t: earnings(t) for t in sorted(names)}
    us_earn = {twins[t]['us']: earnings(twins[t]['us']) for t in sorted(names) if t in twins}
    spy, quality = {}, collections.Counter()
    for r in rows:
        rel = releases(r['session'], r['ticker'])
        newest = max((dt.datetime.fromisoformat(x['published_at']) for x in rel), default=None)
        r['results'] = is_results([x.get('title') for x in rel])
        twin = (twins.get(r['ticker']) or {}).get('us')
        if r['results']:
            tsx_row = report_row(earn.get(r['ticker']), r['session'])
            us_row = report_row(us_earn.get(twin), r['session']) if twin else None
            a, b = surprise(tsx_row), surprise(us_row)
            if a is not None and b is not None and r['read'] in ('live', 'A1'):
                quality['agree' if a == b else 'differ'] += 1
            r['surprise'], r['surprise_from'] = (a, 'tsx') if a is not None else (b, 'us') if b is not None else (None, None)
        if twin:
            if r['session'] not in spy:
                spy[r['session']] = premarket_move(SPY, r['session'], None)
            mv, why = premarket_move(twin, r['session'], newest)
            sm, swhy = spy[r['session']]
            if mv is not None and sm is not None:
                r['premarket'] = round((1 if r['side'] == 'LONG' else -1) * (mv - sm), 4)
            else:
                r['premarket_why'] = why or ('SPY: ' + str(swhy))
    return dict(quality)


def groups(rows):
    """The three tests' rows, before any outcome: (H1a calls, H1b events, H2 calls)."""
    h1a = [r for r in rows if r.get('results') and r.get('surprise') is not None]
    for r in h1a:
        r['agrees'] = 1 if (1 if r['side'] == 'LONG' else -1) == r['surprise'] else 0
    seen, h1b = set(), []
    for r in h1a:                                   # each results event once
        key = (r['sample'], r['session'], r['ticker'])
        if key not in seen:
            seen.add(key)
            h1b.append(r)
    h2 = [r for r in rows if r.get('premarket') not in (None, 0)]
    for r in h2:
        r['pre_agrees'] = 1 if r['premarket'] > 0 else 0
    return h1a, h1b, h2


def _load():
    twins = json.loads(TWINS.read_text())['twins']
    rows = calls()
    quality = label(rows, twins)
    return rows, quality


def counts(rows, quality):
    h1a, h1b, h2 = groups(rows)

    def per(sample, xs, key):
        sub = [r for r in xs if r['sample'] == sample]
        return {'calls': round(sum(r['w'] for r in sub if r[key]), 2),
                'other': round(sum(r['w'] for r in sub if not r[key]), 2),
                'sessions': len({r['session'] for r in sub})}
    return {'calls': {s: round(sum(r['w'] for r in rows if r['sample'] == s), 2) for s in SAMPLES},
            'results_calls': {s: round(sum(r['w'] for r in rows if r['sample'] == s and r.get('results')), 2)
                              for s in SAMPLES},
            'h1a_agree_vs_not': {s: per(s, h1a, 'agrees') for s in SAMPLES},
            'h1b_events': {s: sum(1 for r in h1b if r['sample'] == s) for s in SAMPLES},
            'surprise_from': dict(collections.Counter(r['surprise_from'] for r in h1b)),
            'h2_agree_vs_against': {s: per(s, h2, 'pre_agrees') for s in SAMPLES},
            'h2_not_measured': dict(collections.Counter(r['premarket_why'] for r in rows
                                                        if r.get('premarket_why') and r['read'] in ('live', 'A1'))),
            'surprise_sign_tsx_vs_ny': quality}


def count():
    rows, quality = _load()
    out = counts(rows, quality)
    out['results_titles'] = sorted({(r['session'], r['ticker'], releases(r['session'], r['ticker'])[-1]['title'][:100])
                                    for r in rows if r.get('surprise') is not None and r['read'] in ('live', 'A1')})[:12]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


# ── statistics ───────────────────────────────────────────────────────────────

def wdiff(xs):
    """(b, se, t): weighted mean of group 1 minus group 0, by WLS with session-clustered (CR1)
    errors. xs = [(session, value, group, weight)]."""
    import numpy as np
    if len(xs) < 4 or len({g for _, _, g, _ in xs}) < 2:
        return None, None, None
    y = np.array([v for _, v, _, _ in xs], float)
    w = np.array([wt for _, _, _, wt in xs], float)
    X = np.column_stack([np.ones(len(xs)), [float(g) for _, _, g, _ in xs]])
    A = np.linalg.inv(X.T @ (X * w[:, None]))
    beta = A @ X.T @ (w * y)
    e = y - X @ beta
    by = collections.defaultdict(list)
    for i, (s, _, _, _) in enumerate(xs):
        by[s].append(i)
    meat = np.zeros((2, 2))
    for idx in by.values():
        u = X[idx].T @ (w[idx] * e[idx])
        meat += np.outer(u, u)
    G, n = len(by), len(xs)
    if G < 2:
        return float(beta[1]), None, None
    V = A @ meat @ A * (G / (G - 1)) * ((n - 1) / (n - 2))
    se = math.sqrt(V[1, 1]) if V[1, 1] > 0 else None
    return float(beta[1]), se, (float(beta[1]) / se if se else None)


def _wdiff_fast(xs, labels):
    one = [(v, w) for (_, v, _, w), g in zip(xs, labels) if g]
    zero = [(v, w) for (_, v, _, w), g in zip(xs, labels) if not g]
    if not one or not zero:
        return None
    return (sum(v * w for v, w in one) / sum(w for _, w in one)
            - sum(v * w for v, w in zero) / sum(w for _, w in zero))


def wpermute_p(xs, observed, rng, draws=DRAWS):
    """Group labels shuffled within each session; one-sided in the observed direction."""
    by = collections.defaultdict(list)
    for i, (s, _, _, _) in enumerate(xs):
        by[s].append(i)
    labels, hits, n = [g for _, _, g, _ in xs], 0, 0
    for _ in range(draws):
        lab = labels[:]
        for idx in by.values():
            sub = [lab[i] for i in idx]
            rng.shuffle(sub)
            for i, g in zip(idx, sub):
                lab[i] = g
        b = _wdiff_fast(xs, lab)
        if b is not None:
            n += 1
            hits += (b >= observed) if observed >= 0 else (b <= observed)
    return round(hits / n, 4) if n else None


def halves_split(xs):
    """(earlier, later) sessions: each sample's sessions split at its own median."""
    early, late = set(), set()
    for sample in SAMPLES:
        days = sorted({x[0] for x in xs if x[-1] == sample})
        h = len(days) // 2
        early |= set(days[:h])
        late |= set(days[h:])
    return early, late


def _r(v):
    return None if v is None else round(v, 4)


def diff_test(xs, rng, draws=DRAWS):
    """xs = [(session, value, group, weight, sample)]."""
    core = [x[:4] for x in xs]
    n1 = sum(1 for x in xs if x[2])
    if n1 < MIN_GROUP or len(xs) - n1 < MIN_GROUP or len({x[0] for x in xs}) < MIN_GROUP:
        return {'n': len(xs), 'group1': n1, 'status': 'TOO_FEW'}
    b, se, t = wdiff(core)
    if se is None:
        return {'n': len(xs), 'group1': n1, 'status': 'TOO_FEW'}
    early, late = halves_split(xs)
    return {'n': len(xs), 'group1_weight': round(sum(x[3] for x in xs if x[2]), 2),
            'group0_weight': round(sum(x[3] for x in xs if not x[2]), 2),
            'sessions': len({x[0] for x in xs}), 'estimate': round(b, 4), 'se': round(se, 4), 't': round(t, 2),
            'placebo_p': wpermute_p(core, b, rng, draws),
            'halves': [_r(wdiff([x for x in core if x[0] in early])[0]), _r(wdiff([x for x in core if x[0] in late])[0])],
            'by_sample': {s: _r(wdiff([x[:4] for x in xs if x[4] == s])[0]) for s in SAMPLES},
            't_planted': round(PLANT_DIFF / se, 2)}


def mean_test(xs, rng):
    """xs = [(session, value, weight, sample)]: a weighted mean clustered by session."""
    core = [x[:3] for x in xs]
    if len(xs) < MIN_GROUP or len({x[0] for x in xs}) < MIN_GROUP:
        return {'n': len(xs), 'status': 'TOO_FEW'}
    m, se, t = T.wmean(core)
    if se is None:
        return {'n': len(xs), 'status': 'TOO_FEW'}
    early, late = halves_split(xs)
    return {'n': len(xs), 'sessions': len({x[0] for x in xs}), 'estimate': round(m, 4), 'se': round(se, 4),
            't': round(t, 2), 'placebo_p': T.wflip_p(core, m, rng),
            'halves': [_r(T.wmean([x for x in core if x[0] in early])[0]), _r(T.wmean([x for x in core if x[0] in late])[0])],
            'by_sample': {s: _r(T.wmean([x[:3] for x in xs if x[3] == s])[0]) for s in SAMPLES},
            't_planted': round(PLANT_MEAN / se, 2)}


def data_reliable(quality):
    """False when the two rows disagree on the surprise's sign too often to trust either."""
    n = quality.get('agree', 0) + quality.get('differ', 0)
    return True if n < AGREE_MIN else quality.get('agree', 0) / n >= AGREE_FLOOR


def verdicts(tests, h1_reliable=True):
    """Holm over the three, then the registered conditions, in this order: TOO_FEW,
    UNDERPOWERED, DATA_UNRELIABLE (H1 only), PROPOSE / REVERSES, else NOT_SHOWN."""
    live = {k: v for k, v in tests.items() if v.get('status') != 'TOO_FEW'}
    p = {k: T.two_sided_p(v.get('t')) for k, v in live.items()}
    order, rejected = sorted(live, key=lambda k: p[k]), set()
    for i, k in enumerate(order):
        if p[k] <= ALPHA / (len(order) - i):
            rejected.add(k)
        else:
            break
    out = {}
    for k, v in tests.items():
        if v.get('status') == 'TOO_FEW':
            out[k] = 'TOO_FEW'
            continue
        if v['t_planted'] < 3:
            out[k] = 'UNDERPOWERED'
            continue
        if k.startswith('H1') and not h1_reliable:
            out[k] = 'DATA_UNRELIABLE'
            continue
        sign = 1 if v['estimate'] > 0 else -1
        ok = (k in rejected and v['placebo_p'] is not None and v['placebo_p'] < P_PLACEBO
              and all(h is not None and h * sign > 0 for h in v['halves'])
              and all(b is not None and b * sign > 0 for b in v['by_sample'].values()))
        out[k] = ('PROPOSE' if sign > 0 else 'REVERSES') if ok else 'NOT_SHOWN'
    return out, sorted(rejected)


# ── the one look ─────────────────────────────────────────────────────────────

def attach_outcomes(rows):
    """w945 for every call (the ledger's for the live read, the cached five-minute bars for the
    replay), and 09:31 -> close against XIU from one-minute bars, beside it."""
    for r in rows:
        if r['sample'] == 'live':
            r['w945'] = r['_w945']
        else:
            r['w945'] = T.outcomes(r['side'], T.legs(T.bars(r['ticker'], r['session'])),
                                   T.legs(T.bars(T.MARKET, r['session']))).get('w945')
        st, mk = T.marks(T.bars1(r['ticker'], r['session'])), T.marks(T.bars1(T.MARKET, r['session']))
        r['e0931'] = T.entry_outcomes(r['side'], st, mk).get('e0931')


def describe(rows, key='w945', cond=lambda r: True):
    xs = [(r['session'], r[key], r['w']) for r in rows if cond(r) and r.get(key) is not None]
    m, se, t = T.wmean(xs)
    W = sum(w for _, _, w in xs)
    return {'n': len(xs), 'weight': round(W, 2), 'hit': round(sum(w for _, v, w in xs if v > 0) / W, 3) if W else None,
            'mean': _r(m), 't': None if t is None else round(t, 2)}


def _own(r, key):
    """A results event's outcome on the surprise's own side."""
    v = r.get(key)
    return None if v is None else v * (1 if (1 if r['side'] == 'LONG' else -1) == r['surprise'] else -1)


def run():
    if OUT.exists():
        sys.exit(f'{OUT.name} exists: the one look was taken')
    rows, quality = _load()
    h1a, h1b, h2 = groups(rows)
    attach_outcomes(rows)
    rng = random.Random(SEED)
    x1a = [(r['session'], r['w945'], r['agrees'], r['w'], r['sample']) for r in h1a if r.get('w945') is not None]
    x1b = [(r['session'], _own(r, 'w945'), 1.0, r['sample']) for r in h1b if r.get('w945') is not None]
    x2 = [(r['session'], r['w945'], r['pre_agrees'], r['w'], r['sample']) for r in h2 if r.get('w945') is not None]
    tests = {'H1a_agrees_with_surprise': diff_test(x1a, rng), 'H1b_surprise_side': mean_test(x1b, rng),
             'H2_premarket_agrees': diff_test(x2, rng)}
    reliable = data_reliable(quality)
    verdict, rejected = verdicts(tests, reliable)
    by = lambda xs, s: [r for r in xs if r['sample'] == s]
    events = [dict(r, w=1.0, own945=_own(r, 'w945'), own0931=_own(r, 'e0931')) for r in h1b]
    desc = {
        'h1a_agree': {s: describe(by(h1a, s), cond=lambda r: r['agrees']) for s in SAMPLES},
        'h1a_disagree': {s: describe(by(h1a, s), cond=lambda r: not r['agrees']) for s in SAMPLES},
        'h1a_flagged_agree': describe(h1a, cond=lambda r: r['flag'] and r['agrees']),
        'h1a_flagged_disagree': describe(h1a, cond=lambda r: r['flag'] and not r['agrees']),
        'h1a_0931_agree': describe(h1a, 'e0931', lambda r: r['agrees']),
        'h1a_0931_disagree': describe(h1a, 'e0931', lambda r: not r['agrees']),
        'h1b_by_sample': {s: describe(by(events, s), 'own945') for s in SAMPLES},
        'h1b_0931': describe(events, 'own0931'),
        'h2_agree': {s: describe(by(h2, s), cond=lambda r: r['pre_agrees']) for s in SAMPLES},
        'h2_against': {s: describe(by(h2, s), cond=lambda r: not r['pre_agrees']) for s in SAMPLES},
        'h2_flagged_agree': describe(h2, cond=lambda r: r['flag'] and r['pre_agrees']),
        'h2_flagged_against': describe(h2, cond=lambda r: r['flag'] and not r['pre_agrees']),
        'h2_0931_agree': describe(h2, 'e0931', lambda r: r['pre_agrees']),
        'h2_0931_against': describe(h2, 'e0931', lambda r: not r['pre_agrees']),
        'h2_big_agree': describe(h2, cond=lambda r: r['premarket'] >= BIG_MOVE),
        'h2_big_against': describe(h2, cond=lambda r: r['premarket'] <= -BIG_MOVE),
        'results_calls': describe([r for r in rows if r.get('results')]),
        'other_calls': describe([r for r in rows if not r.get('results')]),
    }
    result = {'registered': REGISTERED, 'run_at': dt.datetime.now(N.ET).isoformat(timespec='seconds'),
              'counts': counts(rows, quality), 'h1_data_reliable': reliable, 'tests': tests,
              'holm_rejected': rejected, 'verdicts': verdict, 'descriptive': desc}
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({'tests': tests, 'verdicts': verdict, 'h1_data_reliable': reliable}, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--count', action='store_true')
    g.add_argument('--run', action='store_true')
    a = p.parse_args(argv)
    count() if a.count else run()


if __name__ == '__main__':
    main()
