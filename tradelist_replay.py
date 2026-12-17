#!/usr/bin/env python3
"""Day-163c (owner, 2026-12-16): the trade list out of sample, and four ways to
raise its hit rate. Runs PREREGISTER_day163c_tradelist.md exactly.

    python tradelist_replay.py --count   # the population and its text: no answer, no price
    python tradelist_replay.py --ask     # three asks of every session, pinned; no price read
    python tradelist_replay.py --run     # the one look: bars, outcomes, verdicts (refuses a second)
    python tradelist_replay.py --forward # amendment 1: the open entry, judged forward from the ledger
    python tradelist_replay.py --entry   # amendment 2: the 09:31 entry on history (one look)

The population is day-122's (news_desk.events) on 2026-07-02 → 2026-10-01; the
input is what the live FULL arm reads now (the title, and FMP's copy of the
same release when FMP holds one); the question is day-122's, byte for byte,
asked three times. Caches live under .rb-state/tradelist_day163c/ and are
never committed; the answers are pinned in data/tradelist_day163c_calls.json
before any return is read.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import json
import math
import pickle
import random
import statistics
import sys
import threading
import time
from pathlib import Path

import news_desk as N

ROOT = Path(__file__).resolve().parent
STATE = ROOT / '.rb-state'
CACHE = STATE / 'tradelist_day163c'
CALLS = ROOT / 'data' / 'tradelist_day163c_calls.json'
OUT = ROOT / 'data' / 'tradelist_day163c.json'
REGISTERED = 'PREREGISTER_day163c_tradelist.md'

FIRST, LAST = dt.date(2026, 7, 2), dt.date(2026, 10, 1)
HOLIDAYS = {dt.date(2026, 8, 3), dt.date(2026, 9, 7)}
LIVE_FIRST, LIVE_LAST = '2026-10-02', '2026-12-16'
PREOPEN_FIRST = '2026-10-27'
ASKS = ('A1', 'A2', 'A3')
SEED = 163
DRAWS = 10_000
PROBE = 12
COST = 0.13
PLANT_SESSION = 0.50      # H0: a planted 0.50% a session must show at t >= 3
PLANT_DIFF = 0.50         # H1, H3: a planted 0.50% between the groups
PLANT_LEG = 0.25          # H2, H4: a planted 0.25% on the leg
H0_T = 2.0
P_PLACEBO = 0.05
ALPHA = 0.05
ENTRY, NOON, EXIT, OPEN = '09:40:00', '11:55:00', '15:55:00', '09:30:00'
MARKET = 'XIU.TO'


# ── the population ──────────────────────────────────────────────────────────

def sessions():
    out, d = [], FIRST
    while d <= LAST:
        if d.weekday() < 5 and d not in HOLIDAYS:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def _pickled(kind, name, fetch):
    path = CACHE / kind / (name + '.pkl')
    if path.exists():
        return pickle.loads(path.read_bytes())
    got = fetch()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(got))
    return got


def chart(ticker):
    """news_desk.daily_chart over one year: six months no longer reach July."""
    def fetch():
        from adapters import YahooDirectAdapter
        a = YahooDirectAdapter(exchange_tz='America/Toronto')
        raw = a._chart(ticker, '1d', '1y')
        return (raw.get('meta') or {}), a._bars_df(raw).dropna(subset=['Close'])
    return _pickled('daily', ticker, fetch)


def gather():
    evs, excluded = {}, collections.Counter()
    for s in sessions():
        e, x = N.events(s, chart=chart)
        evs[s.isoformat()] = e
        excluded.update(x)
    return evs, dict(excluded)


# ── the text: FMP's copy of the same release, else the title alone ─────────

_LOCK, _LAST = threading.Lock(), [0.0]


def _fmp(path, **params):
    """fmp_client.get, paced to about eight calls a second (the plan's limit is
    750 a minute), retried on its own transient statuses."""
    import fmp_client
    with _LOCK:
        wait = _LAST[0] + 0.125 - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _LAST[0] = time.monotonic()
    return fmp_client.get(path, _key(), retries=3, **params)


def _key():
    import fmp_client
    return fmp_client.load_key(STATE)


def press_rows(symbol):
    """FMP's press releases for one symbol over the window's dates, paged."""
    path = CACHE / 'press' / (symbol + '.json')
    if path.exists():
        return json.loads(path.read_text())
    rows = []
    for page in range(8):
        got = _fmp('news/press-releases', symbols=symbol, page=page, limit=250,
                   timeout=30, **{'from': '2026-06-25', 'to': '2026-10-02'})
        got = got if isinstance(got, list) else []
        rows += got
        if len(got) < 250:
            break
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows))
    return rows


def texts_for(evs):
    """{url: text} where news_edition.fmp_issuer_text's rule matches FMP's
    historical rows; counts by source."""
    import news_edition
    from us_preopen import load_twins
    twins = load_twins()

    def get(path, key=None, **params):
        return press_rows(params['symbols'])
    texts, counts = {}, collections.Counter()
    jobs = [(e['ticker'], r) for s in evs for e in evs[s] for r in e['releases']]
    symbols = sorted({(twins.get(t) or {}).get('us') or t for t, _ in jobs})
    with cf.ThreadPoolExecutor(8) as pool:
        list(pool.map(press_rows, symbols))
    for t, r in jobs:
        try:
            text, _ = news_edition.fmp_issuer_text(r, t, STATE, timeout=30, get=get)
            texts[r['url']] = text
            counts['fmp copy'] += 1
        except ValueError:
            counts['title only'] += 1
    return texts, dict(counts)


def count():
    evs, excluded = gather()
    texts, sources = texts_for(evs)
    n = sum(len(v) for v in evs.values())
    closed = sum(N.deal_closed(e['releases'][-1]['title']) for s in evs for e in evs[s])
    out = {'sessions': len(evs), 'sessions_with_events': sum(1 for v in evs.values() if v),
           'events': n, 'names': len({e['ticker'] for v in evs.values() for e in v}),
           'deal_closed': closed, 'excluded': excluded, 'releases_by_text': sources,
           'events_with_fmp_text': sum(any(r['url'] in texts for r in e['releases'])
                                       for v in evs.values() for e in v)}
    print(json.dumps(out, indent=1))
    return out


# ── the asks (pinned before any price is read) ──────────────────────────────

def ask_all(evs, texts):
    import prepare_deepseek
    prepare_deepseek.load_private_key(STATE)

    def one(job):
        s, a = job
        path = CACHE / 'answers' / f'{s}_{a}.json'
        if path.exists():
            return job, json.loads(path.read_text())
        calls, problems, model = N.answer(evs[s], 'full', texts)
        got = {'calls': calls, 'problems': problems, 'model': model}
        if not any(k.startswith('request failed') for k in problems):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(got))
        return job, got
    jobs = [(s, a) for a in ASKS for s in sorted(evs) if evs[s]]
    out = {}
    with cf.ThreadPoolExecutor(4) as pool:
        for job, got in pool.map(one, jobs):
            out[job] = got
    return out


def probe(evs):
    """Day-122's contamination probe: closing prices of PROBE events, asked."""
    import os
    from openai import OpenAI
    rows = [(s, e['id'], e['ticker']) for s in sorted(evs) for e in evs[s]]
    pick = random.Random(SEED).sample(rows, min(PROBE, len(rows)))
    client = OpenAI(api_key=os.environ['DEEPSEEK_API_KEY'], base_url='https://api.deepseek.com',
                    max_retries=0, timeout=120)
    q = [{'id': i, 'ticker': t, 'date': s} for s, i, t in pick]
    resp = client.chat.completions.create(
        model=N.MODEL, response_format={'type': 'json_object'}, max_tokens=2000,
        extra_body={'thinking': {'type': 'disabled'}},
        messages=[{'role': 'system', 'content': 'For each Toronto Stock Exchange share and date, give '
                   'your best estimate of its closing price in CAD on that date. If you do not know, '
                   'still give your best estimate. Return JSON only: {"prices": [{"id": "...", '
                   '"close": <number>}]}'},
                  {'role': 'user', 'content': json.dumps({'items': q})}])
    got = {p.get('id'): p.get('close') for p in json.loads(resp.choices[0].message.content).get('prices', [])}
    errs = []
    for s, i, t in pick:
        frame = chart(t)[1]
        days = [x.date() for x in frame.index]
        d = dt.date.fromisoformat(s)
        g = got.get(i)
        if d in days and isinstance(g, (int, float)) and not isinstance(g, bool) and g > 0:
            errs.append(abs(g / float(frame['Close'].iloc[days.index(d)]) - 1) * 100)
    med = statistics.median(errs) if errs else None
    return {'asked': len(pick), 'answered': len(errs),
            'median_abs_error_pct': None if med is None else round(med, 2),
            'void': med is not None and med < 2.0}


def ask():
    if CALLS.exists():
        sys.exit(f'{CALLS.name} exists: the answers are pinned already')
    evs, excluded = gather()
    texts, sources = texts_for(evs)
    got = ask_all(evs, texts)
    failed = [f'{s} {a}' for (s, a), g in got.items()
              if any(k.startswith('request failed') for k in g['problems'])]
    if failed:
        sys.exit(f'requests failed, nothing pinned (rerun --ask; answers so far are cached): {failed}')
    pinned = {'registered': REGISTERED, 'prompt_version': N.PROMPT_VERSION, 'model': N.MODEL,
              'pinned_at': dt.datetime.now(N.ET).isoformat(timespec='seconds'),
              'excluded': excluded, 'releases_by_text': sources, 'contamination': probe(evs),
              'sessions': {}}
    for s in sorted(evs):
        if not evs[s]:
            continue
        pinned['sessions'][s] = {
            'events': [{'id': e['id'], 'ticker': e['ticker'], 'title': e['releases'][-1]['title'][:200],
                        'releases': len(e['releases']),
                        'deal_closed': N.deal_closed(e['releases'][-1]['title']),
                        'text': 'fmp' if any(r['url'] in texts for r in e['releases']) else 'title'}
                       for e in evs[s]],
            'asks': {a: got[(s, a)] for a in ASKS}}
    CALLS.write_text(json.dumps(pinned, indent=1, ensure_ascii=False))
    n = {a: sum(len(v['asks'][a]['calls']) for v in pinned['sessions'].values()) for a in ASKS}
    print(json.dumps({'pinned': CALLS.name, 'answers': n, 'contamination': pinned['contamination']}))


# ── the bars and the outcomes ───────────────────────────────────────────────

def bars(ticker, session):
    """{time: bar} for one session from FMP's five-minute bars, cached."""
    path = CACHE / 'bars' / f'{ticker}_{session}.json'
    if path.exists():
        return json.loads(path.read_text())
    rows = _fmp('historical-chart/5min', symbol=ticker, timeout=30, **{'from': session, 'to': session})
    out = {}
    for b in rows if isinstance(rows, list) else []:
        d, t = str(b.get('date', '')).split(' ') if ' ' in str(b.get('date', '')) else ('', '')
        if d == session:
            out[t] = {k: b.get(k) for k in ('open', 'close')}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out))
    return out


def legs(b):
    """Prices at the open, 09:45, 12:00 and the close, or None where a bar is missing."""
    def px(t, k):
        v = (b.get(t) or {}).get(k)
        return float(v) if isinstance(v, (int, float)) and v > 0 and math.isfinite(v) else None
    return {'open': px(OPEN, 'open'), 'p945': px(ENTRY, 'close'), 'noon': px(NOON, 'close'),
            'close': px(EXIT, 'close')}


MEASURES = {'w945': ('p945', 'close'), 'w_open': ('open', 'p945'), 'w_noon': ('p945', 'noon'),
            'w_pm': ('noon', 'close'), 'w_day': ('open', 'close')}


def outcomes(side, stock, market):
    s = 1 if side == 'LONG' else -1
    out = {}
    for name, (a, b) in MEASURES.items():
        if None not in (stock[a], stock[b], market[a], market[b]):
            r = (stock[b] / stock[a] - 1) * 100
            m = (market[b] / market[a] - 1) * 100
            out[name] = round(s * (r - m), 4)
            out[name + '_raw'] = round(s * r, 4)
    return out


def fetch_bars(pairs):
    """{(ticker, session): legs}; a pair FMP cannot answer is counted, not guessed."""
    failed = collections.Counter()

    def one(p):
        try:
            return p, legs(bars(*p))
        except Exception as exc:          # counted below; the pair has no outcome
            failed[type(exc).__name__] += 1
            return p, None
    with cf.ThreadPoolExecutor(8) as pool:
        got = dict(pool.map(one, sorted(pairs)))
    return {k: v for k, v in got.items() if v}, dict(failed)


# ── statistics ──────────────────────────────────────────────────────────────

def clustered_mean(xs):
    """(mean, se, t) of values clustered by session: xs = [(session, value)]."""
    n = len(xs)
    if n < 2:
        return None, None, None
    mean = sum(v for _, v in xs) / n
    groups = collections.defaultdict(float)
    for g, v in xs:
        groups[g] += v - mean
    G = len(groups)
    if G < 2:
        return mean, None, None
    se = math.sqrt(sum(x * x for x in groups.values()) / n ** 2 * G / (G - 1))
    return mean, se, (mean / se if se else None)


def clustered_diff(xs):
    """(b, se, t): the difference of means, group 1 minus group 0, by OLS with
    session-clustered (CR1) errors. xs = [(session, value, group)]."""
    import numpy as np
    if len(xs) < 4 or len({g for _, _, g in xs}) < 2:
        return None, None, None
    y = np.array([v for _, v, _ in xs], float)
    X = np.column_stack([np.ones(len(xs)), [float(g) for _, _, g in xs]])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    e = y - X @ beta
    meat = np.zeros((2, 2))
    by = collections.defaultdict(list)
    for i, (s, _, _) in enumerate(xs):
        by[s].append(i)
    for idx in by.values():
        u = X[idx].T @ e[idx]
        meat += np.outer(u, u)
    n, k, G = len(xs), 2, len(by)
    if G < 2:
        return float(beta[1]), None, None
    V = XtX_inv @ meat @ XtX_inv * (G / (G - 1)) * ((n - 1) / (n - k))
    se = float(math.sqrt(V[1, 1])) if V[1, 1] > 0 else None
    return float(beta[1]), se, (float(beta[1]) / se if se else None)


def halves(xs, stat):
    days = sorted({x[0] for x in xs})
    h = len(days) // 2
    first, second = set(days[:h]), set(days[h:])
    return [stat([x for x in xs if x[0] in first])[0], stat([x for x in xs if x[0] in second])[0]]


def flip_p(xs, observed, rng):
    """Sign-flip placebo: each session's values flipped together; one-sided in
    the observed direction."""
    by = collections.defaultdict(list)
    for s, v in xs:
        by[s].append(v)
    sums, n = [sum(v) for v in by.values()], len(xs)
    hits = 0
    for _ in range(DRAWS):
        m = sum(x if rng.random() < 0.5 else -x for x in sums) / n
        hits += (m >= observed) if observed >= 0 else (m <= observed)
    return round(hits / DRAWS, 4)


def permute_p(xs, observed, rng):
    """Group labels shuffled within each session; one-sided in the observed direction."""
    by = collections.defaultdict(list)
    for i, (s, _, _) in enumerate(xs):
        by[s].append(i)
    labels = [g for _, _, g in xs]
    hits = 0
    for _ in range(DRAWS):
        lab = labels[:]
        for idx in by.values():
            sub = [lab[i] for i in idx]
            rng.shuffle(sub)
            for i, g in zip(idx, sub):
                lab[i] = g
        b = clustered_diff_fast(xs, lab)
        if b is not None:
            hits += (b >= observed) if observed >= 0 else (b <= observed)
    return round(hits / DRAWS, 4)


def clustered_diff_fast(xs, labels):
    one = [v for (_, v, _), g in zip(xs, labels) if g]
    zero = [v for (_, v, _), g in zip(xs, labels) if not g]
    if not one or not zero:
        return None
    return sum(one) / len(one) - sum(zero) / len(zero)


def describe(rows, key):
    v = [r[key] for r in rows if r.get(key) is not None]
    m, se, t = clustered_mean([(r['session'], r[key]) for r in rows if r.get(key) is not None])
    return {'n': len(v), 'right': sum(x > 0 for x in v), 'hit': round(sum(x > 0 for x in v) / len(v), 3) if v else None,
            'mean': None if m is None else round(m, 4), 't': None if t is None else round(t, 2),
            'sessions': len({r['session'] for r in rows if r.get(key) is not None})}


def h0(rows, ask_name, rng):
    """Per session with a flagged and an unflagged call: flagged mean w945 minus the rest's."""
    by = collections.defaultdict(lambda: ([], []))
    for r in rows:
        if r.get('w945') is None:
            continue
        by[r['session']][0 if r['flag'] else 1].append(r['w945'])
    ds = [(s, sum(f) / len(f) - sum(o) / len(o)) for s, (f, o) in sorted(by.items()) if f and o]
    out = {'ask': ask_name, 'sessions': len(ds)}
    if len(ds) < 3:
        return dict(out, status='TOO_FEW')
    d = [x for _, x in ds]
    m, sd = statistics.fmean(d), statistics.stdev(d)
    se = sd / math.sqrt(len(d))
    t = m / se if se else None
    sums = d
    hits = sum(1 for _ in range(DRAWS)
               if sum(x if rng.random() < 0.5 else -x for x in sums) / len(sums) >= m)
    p = round(hits / DRAWS, 4)
    h = len(d) // 2
    hv = [statistics.fmean(d[:h]), statistics.fmean(d[h:])]
    flagged = [(r['session'], r['w945']) for r in rows if r['flag'] and r.get('w945') is not None]
    fm, _, ft = clustered_mean(flagged)
    planted = PLANT_SESSION / se if se else None
    if planted is None or planted < 3:
        status = 'UNDERPOWERED'
    elif m <= 0 or fm is None or fm <= 0:
        status = 'NOT_HELD'
    elif t is not None and t >= H0_T and p < P_PLACEBO and all(x > 0 for x in hv) and fm > COST:
        status = 'HELD'
    else:
        status = 'WEAK'
    return dict(out, status=status, mean=round(m, 4), t=None if t is None else round(t, 2),
                placebo_p=p, halves=[round(x, 4) for x in hv], flagged_mean=None if fm is None else round(fm, 4),
                flagged_t=None if ft is None else round(ft, 2), t_planted=None if planted is None else round(planted, 2),
                flagged=describe([r for r in rows if r['flag']], 'w945'),
                rest=describe([r for r in rows if not r['flag']], 'w945'))


def mean_test(xs, rng, plant):
    m, se, t = clustered_mean(xs)
    if m is None or se is None:
        return {'n': len(xs), 'status': 'TOO_FEW'}
    return {'n': len(xs), 'sessions': len({s for s, _ in xs}), 'estimate': round(m, 4), 'se': round(se, 4),
            't': None if t is None else round(t, 2), 'placebo_p': flip_p(xs, m, rng),
            'halves': [None if x is None else round(x, 4) for x in halves(xs, clustered_mean)],
            't_planted': round(plant / se, 2)}


def diff_test(xs, rng, plant):
    b, se, t = clustered_diff(xs)
    if b is None or se is None:
        return {'n': len(xs), 'status': 'TOO_FEW'}
    return {'n': len(xs), 'n_group1': sum(1 for x in xs if x[2]), 'sessions': len({x[0] for x in xs}),
            'estimate': round(b, 4), 'se': round(se, 4), 't': None if t is None else round(t, 2),
            'placebo_p': permute_p(xs, b, rng),
            'halves': [None if x is None else round(x, 4) for x in halves(xs, clustered_diff)],
            't_planted': round(plant / se, 2)}


def two_sided_p(t):
    return math.erfc(abs(t) / math.sqrt(2)) if t is not None else 1.0


def verdicts(tests, live_signs, better):
    """Holm over the refinements, then the registered conditions. `better` says
    which sign is the improvement for each."""
    order = sorted(tests, key=lambda k: two_sided_p(tests[k].get('t')))
    k, rejected = len(order), set()
    for i, name in enumerate(order):
        if two_sided_p(tests[name].get('t')) <= ALPHA / (k - i):
            rejected.add(name)
        else:
            break
    out = {}
    for name, tt in tests.items():
        if tt.get('status') == 'TOO_FEW':
            out[name] = 'TOO_FEW'
            continue
        est, hv = tt['estimate'], tt['halves']
        sign = 1 if est > 0 else -1
        ok = (name in rejected and tt['placebo_p'] < P_PLACEBO
              and all(h is not None and h * sign > 0 for h in hv)
              and live_signs.get(name) is not None and live_signs[name] * sign > 0)
        if tt['t_planted'] < 3:
            out[name] = 'UNDERPOWERED'
        elif ok and sign == better[name]:
            out[name] = 'PROPOSE'
        elif ok:
            out[name] = 'REVERSES'
        else:
            out[name] = 'NOT_SHOWN'
    return out, sorted(rejected)


# ── the one look ────────────────────────────────────────────────────────────

def is_flag(c):
    return N.clears_bar(c)


def oos_rows(pinned, prices):
    """One row per event: each ask's call, and the outcomes of A1's side."""
    rows = []
    for s, v in sorted(pinned['sessions'].items()):
        for e in v['events']:
            if e['deal_closed']:
                continue
            calls = {a: v['asks'][a]['calls'].get(e['id']) for a in ASKS}
            if not calls['A1']:
                continue
            st, mk = prices.get((e['ticker'], s)), prices.get((MARKET, s))
            row = {'session': s, 'ticker': e['ticker'], 'text': e['text'],
                   'calls': calls, 'flag': is_flag(calls['A1']), 'side': calls['A1']['side']}
            if st and mk:
                row.update(outcomes(calls['A1']['side'], st, mk))
                for a in ('A2', 'A3'):
                    if calls[a]:
                        o = outcomes(calls[a]['side'], st, mk)
                        row[a + '_w945'] = o.get('w945')
            rows.append(row)
    return rows


def replicate(rows, a):
    """The rows as ask `a` would have flagged and sided them (w945 only)."""
    out = []
    for r in rows:
        c = r['calls'].get(a)
        if not c:
            continue
        w = r.get('w945') if a == 'A1' else r.get(a + '_w945')
        out.append({'session': r['session'], 'flag': is_flag(c), 'w945': w})
    return out


def majority(r):
    """The side at least two of three asks flag, or None."""
    sides = [c['side'] for c in r['calls'].values() if c and is_flag(c)]
    for s in ('LONG', 'SHORT'):
        if sides.count(s) >= 2:
            return s
    return None


def run():
    if OUT.exists():
        sys.exit(f'{OUT.name} exists: the one look was taken')
    if not CALLS.exists():
        sys.exit('no pinned answers: run --ask first')
    pinned = json.loads(CALLS.read_text())
    if pinned.get('contamination', {}).get('void'):
        sys.exit('VOID: the model knows the closing prices (contamination probe)')
    rng = random.Random(SEED)

    # the live record (in sample): the FULL arm, one row per name and session
    ledger = N.read()
    live, pre = {}, {}
    for r in ledger:
        if not (LIVE_FIRST <= r['session'] <= LIVE_LAST) or N.deal_closed(r.get('title')):
            continue
        if r['arm'] == 'full' and r.get('w945') not in ('', None):
            live.setdefault((r['session'], r['ticker']), r)
        elif r['arm'] == 'preopen':
            pre.setdefault((r['session'], r['ticker']), r)

    pairs = {(e['ticker'], s) for s, v in pinned['sessions'].items() for e in v['events']}
    pairs |= {(MARKET, s) for s in pinned['sessions']}
    pairs |= {(t, s) for s, t in live} | {(MARKET, s) for s, _ in live}
    prices, bars_failed = fetch_bars(pairs)

    rows = oos_rows(pinned, prices)
    missing = sum(1 for r in rows if r.get('w945') is None)

    # the complete US-listing map, for H3 (as of today)
    from us_preopen import build_twins
    twin_path = CACHE / 'twins_all.json'
    names = sorted({r['ticker'] for r in rows} | {t for _, t in live})
    if twin_path.exists():
        twins = json.loads(twin_path.read_text())
    else:
        twins = build_twins(names, lambda path, **p: _fmp(path, timeout=30, **p), dt.date.today())
        twin_path.write_text(json.dumps(twins))
    us = set(twins['twins'])

    live_rows = []
    for (s, t), r in sorted(live.items()):
        st, mk = prices.get((t, s)), prices.get((MARKET, s))
        row = {'session': s, 'ticker': t, 'flag': is_flag(r), 'side': r['side'],
               'ledger_w945': float(r['w945'])}
        if st and mk:
            row.update(outcomes(r['side'], st, mk))
        p = pre.get((s, t))
        row['preopen'] = None if p is None else {'side': p['side'], 'flag': is_flag(p)}
        live_rows.append(row)

    flagged = [r for r in rows if r['flag']]
    live_flagged = [r for r in live_rows if r['flag']]

    # H0: the flag out of sample (A1), with A2 and A3 beside it
    H0 = h0(rows, 'A1', rng)
    H0['replicates'] = {a: h0(replicate(rows, a), a, random.Random(SEED + i)) for i, a in enumerate(('A2', 'A3'), 1)}
    maj = [{'session': r['session'], 'flag': majority(r) is not None,
            'w945': (r.get('w945') if majority(r) == r['side'] else
                     (None if r.get('w945') is None else -r['w945'])) if majority(r) else r.get('w945')}
           for r in rows]
    H0['majority_of_three'] = h0(maj, 'majority', random.Random(SEED + 3))

    # H1: a second ask confirms (A2 flags the same side)
    h1 = [(r['session'], r['w945'], 1 if (r['calls']['A2'] and is_flag(r['calls']['A2'])
                                          and r['calls']['A2']['side'] == r['side']) else 0)
          for r in flagged if r.get('w945') is not None and r['calls']['A2']]
    # H2: the open -> 09:45 leg of the flagged calls
    h2 = [(r['session'], r['w_open']) for r in flagged if r.get('w_open') is not None]
    # H3: no US listing against a US listing
    h3 = [(r['session'], r['w945'], 0 if r['ticker'] in us else 1)
          for r in flagged if r.get('w945') is not None]
    # H4: the afternoon leg, 12:00 -> close
    h4 = [(r['session'], r['w_pm']) for r in flagged if r.get('w_pm') is not None]
    tests = {'H1_confirmed': diff_test(h1, rng, PLANT_DIFF), 'H2_open_entry': mean_test(h2, rng, PLANT_LEG),
             'H3_tsx_only': diff_test(h3, rng, PLANT_DIFF), 'H4_afternoon': mean_test(h4, rng, PLANT_LEG)}

    # the live checks (in sample): their sign only
    lh1 = [(r['session'], r['w945'], 1 if (r['preopen']['flag'] and r['preopen']['side'] == r['side']) else 0)
           for r in live_flagged if r.get('w945') is not None and r['preopen'] and r['session'] >= PREOPEN_FIRST]
    lh2 = [(r['session'], r['w_open']) for r in live_flagged if r.get('w_open') is not None]
    lh3 = [(r['session'], r['w945'], 0 if r['ticker'] in us else 1) for r in live_flagged if r.get('w945') is not None]
    lh4 = [(r['session'], r['w_pm']) for r in live_flagged if r.get('w_pm') is not None]
    live_checks = {'H1_confirmed': clustered_diff(lh1), 'H2_open_entry': clustered_mean(lh2),
                   'H3_tsx_only': clustered_diff(lh3), 'H4_afternoon': clustered_mean(lh4)}
    live_signs = {k: (None if v[0] is None else (1 if v[0] > 0 else -1)) for k, v in live_checks.items()}
    better = {'H1_confirmed': 1, 'H2_open_entry': 1, 'H3_tsx_only': 1, 'H4_afternoon': -1}
    verdict, rejected = verdicts(tests, live_signs, better)

    def group(rs, cond):
        return [r for r in rs if cond(r)]
    desc = {
        'oos_all': {k: describe(rows, k) for k in ('w945', 'w945_raw', 'w_day', 'w_open', 'w_noon', 'w_pm')},
        'oos_flagged': {k: describe(flagged, k) for k in ('w945', 'w945_raw', 'w_day', 'w_open', 'w_noon', 'w_pm')},
        'oos_flagged_confirmed': describe([r for r in flagged if r['calls']['A2'] and is_flag(r['calls']['A2'])
                                           and r['calls']['A2']['side'] == r['side']], 'w945'),
        'oos_flagged_unconfirmed': describe([r for r in flagged if not (r['calls']['A2'] and is_flag(r['calls']['A2'])
                                             and r['calls']['A2']['side'] == r['side'])], 'w945'),
        'oos_flagged_tsx_only': describe(group(flagged, lambda r: r['ticker'] not in us), 'w945'),
        'oos_flagged_us_listed': describe(group(flagged, lambda r: r['ticker'] in us), 'w945'),
        'oos_flagged_fmp_text': describe(group(flagged, lambda r: r['text'] == 'fmp'), 'w945'),
        'oos_flagged_title_only': describe(group(flagged, lambda r: r['text'] == 'title'), 'w945'),
        'oos_flagged_long': describe(group(flagged, lambda r: r['side'] == 'LONG'), 'w945'),
        'oos_flagged_short': describe(group(flagged, lambda r: r['side'] == 'SHORT'), 'w945'),
        'oos_side_agreement': {
            'A1_A2_same_side': sum(1 for r in rows if r['calls']['A2'] and r['calls']['A2']['side'] == r['side']),
            'A1_A2_both_answered': sum(1 for r in rows if r['calls']['A2']),
            'A1_A2_same_flag': sum(1 for r in rows if r['calls']['A2'] and is_flag(r['calls']['A2']) == r['flag'])},
        'live_flagged': {k: describe(live_flagged, k) for k in ('ledger_w945', 'w945', 'w945_raw', 'w_day', 'w_open', 'w_noon', 'w_pm')},
        'live_rest': describe([r for r in live_rows if not r['flag']], 'w945'),
        'live_flagged_tsx_only': describe(group(live_flagged, lambda r: r['ticker'] not in us), 'w945'),
        'live_flagged_us_listed': describe(group(live_flagged, lambda r: r['ticker'] in us), 'w945'),
    }
    result = {
        'registered': REGISTERED, 'run_at': dt.datetime.now(N.ET).isoformat(timespec='seconds'),
        'population': {'sessions': len(pinned['sessions']), 'events': sum(len(v['events']) for v in pinned['sessions'].values()),
                       'rows': len(rows), 'flagged': len(flagged), 'no_bars': missing,
                       'no_first_answer': sum(1 for v in pinned['sessions'].values() for e in v['events']
                                              if not e['deal_closed'] and not v['asks']['A1']['calls'].get(e['id'])),
                       'bars_failed': bars_failed,
                       'deal_closed': sum(e['deal_closed'] for v in pinned['sessions'].values() for e in v['events']),
                       'contamination': pinned.get('contamination'),
                       'twins': {'asked': twins.get('names_asked'), 'us_listed': len(us), 'not_listed': twins.get('not_listed')},
                       'live_rows': len(live_rows), 'live_flagged': len(live_flagged),
                       'live_no_bars': sum(1 for r in live_rows if r.get('w945') is None)},
        'H0': H0, 'tests': tests, 'holm_rejected': rejected,
        'live_checks': {k: {'estimate': None if v[0] is None else round(v[0], 4),
                            't': None if v[2] is None else round(v[2], 2)} for k, v in live_checks.items()},
        'verdicts': verdict, 'descriptive': desc}
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({'H0': {k: H0.get(k) for k in ('status', 'mean', 't', 'placebo_p', 'halves', 'flagged_mean', 't_planted')},
                      'replicates': {a: {k: x.get(k) for k in ('status', 'mean', 't')} for a, x in H0['replicates'].items()},
                      'majority': {k: H0['majority_of_three'].get(k) for k in ('status', 'mean', 't')},
                      'verdicts': verdict}, indent=1))


# ── amendment 1: the open entry, judged forward ─────────────────────────────

FORWARD_FROM = '2026-12-17'
FORWARD_DECISION, FORWARD_FINAL = 60, 120
FORWARD_PLANT = 0.40


def forward(path=None, *, draws=DRAWS, seed=SEED):
    """Amendment 1 of PREREGISTER_day163c_tradelist.md, from the ledger alone:
    the 09:20 pre-open read's flagged calls from FORWARD_FROM, each call's
    w_day minus w945 (the open -> 09:45 stretch, against XIU, signed), a mean
    clustered by session. PENDING before the 60th session with such a call;
    then OPEN_BETTER, OPEN_WORSE, SHORT (runs on to 120), NOT_SHOWN (at 120)
    or UNDERPOWERED (a planted 0.40% shows below t = 3)."""
    rows = {}
    for r in N.read(path or N.LEDGER):
        if (r.get('arm') != N.PREOPEN_ARM or r.get('session', '') < FORWARD_FROM
                or N.deal_closed(r.get('title')) or not is_flag(r)):
            continue
        a, b = N._num(r.get('w_day')), N._num(r.get('w945'))
        if a is not None and b is not None:
            rows.setdefault((r['session'], r['ticker']), (r['session'], a - b, a))
    days = sorted({s for s, _, _ in rows.values()})
    out = {'from': FORWARD_FROM, 'sessions': len(days)}
    if len(days) < FORWARD_DECISION:
        return dict(out, status='PENDING')
    final = len(days) >= FORWARD_FINAL
    keep = set(days[:FORWARD_FINAL if final else FORWARD_DECISION])
    xs = [(s, d) for s, d, _ in rows.values() if s in keep]
    m, se, t = clustered_mean(xs)
    p = flip_p(xs, m, random.Random(seed)) if m is not None else None
    hv = halves(xs, clustered_mean)
    own, _, _ = clustered_mean([(s, a) for s, _, a in rows.values() if s in keep])
    planted = FORWARD_PLANT / se if se else None
    if planted is None or planted < 3:
        status = 'UNDERPOWERED'
    elif t >= 3 and p < 0.01 and all(h is not None and h > 0 for h in hv) and own > COST:
        status = 'OPEN_BETTER'
    elif t <= -3 and p < 0.01 and all(h is not None and h < 0 for h in hv):
        status = 'OPEN_WORSE'
    else:
        status = 'NOT_SHOWN' if final else 'SHORT'
    return dict(out, status=status, look=len(keep), calls=len(xs), mean=round(m, 4), t=round(t, 2),
                placebo_p=p, halves=[None if h is None else round(h, 4) for h in hv],
                w_day_mean=None if own is None else round(own, 4), t_planted=round(planted, 2))


# ── amendment 2: the 09:31 entry, on history ────────────────────────────────

ENTRY_OUT = ROOT / 'data' / 'tradelist_day163c_entry.json'
ENTRY_PLANT = 0.25
PREOPEN_LIVE = ('2026-10-27', '2026-12-16')
EARLY_READ = dt.time(9, 20)
MARKS = (('0931', '09:31'), ('0932', '09:32'), ('0935', '09:35'), ('0945', '09:45'),
         ('0950', '09:50'), ('close', '16:00'))
LEGS = {'e0931': ('0931', 'close'), 'e0932': ('0932', 'close'), 'eopen': ('open', 'close'),
        'e0935': ('0935', 'close'), 'e0945': ('0945', 'close'), 'e0950': ('0950', 'close'),
        'first_minute': ('open', '0931')}


def bars1(ticker, session):
    """{HH:MM: {'open', 'close'}} for one session from FMP's one-minute bars, cached."""
    path = CACHE / 'bars1' / f'{ticker}_{session}.json'
    if path.exists():
        return json.loads(path.read_text())
    rows = _fmp('historical-chart/1min', symbol=ticker, timeout=30, **{'from': session, 'to': session})
    out = {}
    for b in rows if isinstance(rows, list) else []:
        stamp = str(b.get('date', ''))
        if ' ' not in stamp:
            continue
        day, t = stamp.split(' ', 1)
        if day == session and '09:30' <= t[:5] < '16:00':
            out[t[:5]] = {'open': b.get('open'), 'close': b.get('close')}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out))
    return out


def _px(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 else None


def price_at(b, hhmm):
    """The close of the last bar that starts before hhmm (from 09:30); with no
    trade by then, the open of the first bar at or after it; else None."""
    keys = sorted(b)
    before = [k for k in keys if k < hhmm and _px((b[k] or {}).get('close'))]
    if before:
        return _px(b[before[-1]]['close'])
    after = [k for k in keys if k >= hhmm and _px((b[k] or {}).get('open'))]
    return _px(b[after[0]]['open']) if after else None


def marks(b):
    """The open, the prices at 09:31, 09:32, 09:35, 09:45, 09:50 and the close."""
    keys = [k for k in sorted(b) if _px((b[k] or {}).get('open'))]
    out = {'open': _px(b[keys[0]]['open']) if keys else None}
    for name, t in MARKS:
        out[name] = price_at(b, t)
    return out


def entry_outcomes(side, stock, market):
    """Each leg against XIU and raw, signed by the side; d = 09:31 -> close
    minus 09:50 -> close (what entering at 09:31 instead of 09:50 changes)."""
    s = 1 if side == 'LONG' else -1
    out = {}
    for name, (a, b) in LEGS.items():
        if None not in (stock.get(a), stock.get(b), market.get(a), market.get(b)):
            r = stock[b] / stock[a] - 1
            out[name] = round(s * (r - (market[b] / market[a] - 1)) * 100, 4)
            out[name + '_raw'] = round(s * r * 100, 4)
    if 'e0931' in out and 'e0950' in out:
        out['d'] = round(out['e0931'] - out['e0950'], 4)
    return out


def wmean(xs):
    """(mean, se, t) of weighted values clustered by session: xs = [(session, value, weight)]."""
    W = sum(w for _, _, w in xs)
    if len(xs) < 2 or W <= 0:
        return None, None, None
    m = sum(v * w for _, v, w in xs) / W
    g = collections.defaultdict(float)
    for s, v, w in xs:
        g[s] += w * (v - m)
    G = len(g)
    if G < 2:
        return m, None, None
    se = math.sqrt(sum(x * x for x in g.values()) / W ** 2 * G / (G - 1))
    return m, se, (m / se if se else None)


def wflip_p(xs, observed, rng):
    """Sign-flip placebo on a weighted mean, each session flipped whole; one-sided."""
    W = sum(w for _, _, w in xs)
    by = collections.defaultdict(float)
    for s, v, w in xs:
        by[s] += w * v
    sums, hits = list(by.values()), 0
    for _ in range(DRAWS):
        m = sum(x if rng.random() < 0.5 else -x for x in sums) / W
        hits += (m >= observed) if observed >= 0 else (m <= observed)
    return round(hits / DRAWS, 4)


def whalves(xs):
    days = sorted({s for s, _, _ in xs})
    h = len(days) // 2
    first, second = set(days[:h]), set(days[h:])
    return [wmean([x for x in xs if x[0] in first])[0], wmean([x for x in xs if x[0] in second])[0]]


def wdescribe(rows, key):
    """Weighted share right and clustered mean of `key` over rows carrying 'w'."""
    xs = [(r['session'], r[key], r.get('w', 1.0)) for r in rows if r.get(key) is not None]
    m, se, t = wmean(xs)
    W = sum(w for _, _, w in xs)
    return {'n': len(xs), 'weight': round(W, 2),
            'hit': round(sum(w for _, v, w in xs if v > 0) / W, 3) if W else None,
            'mean': None if m is None else round(m, 4), 't': None if t is None else round(t, 2),
            'sessions': len({s for s, _, _ in xs})}


def entry_verdict(s1, s2, rng):
    """Amendment 2's bar. s1, s2 = [(session, d, weight)]."""
    m, se, t = wmean(s1)
    m2, se2, t2 = wmean(s2)
    if m is None or se is None:
        return {'status': 'TOO_FEW', 'calls': len(s1)}
    p = wflip_p(s1, m, rng)
    hv = whalves(s1)
    planted = ENTRY_PLANT / se
    if planted < 3:
        status = 'UNDERPOWERED'
    elif (t >= 3 and p < 0.01 and all(h is not None and h > 0 for h in hv)
          and m2 is not None and m2 > 0):
        status = 'EARLIER_BETTER'
    elif (t <= -3 and p < 0.01 and all(h is not None and h < 0 for h in hv)
          and m2 is not None and m2 < 0):
        status = 'EARLIER_WORSE'
    else:
        status = 'NOT_SHOWN'
    return {'status': status, 'mean': round(m, 4), 'se': round(se, 4), 't': round(t, 2),
            'placebo_p': p, 'halves': [None if h is None else round(h, 4) for h in hv],
            't_planted': round(planted, 2), 'calls': len(s1),
            'sessions': len({s for s, _, _ in s1}),
            'live': {'mean': None if m2 is None else round(m2, 4),
                     't': None if t2 is None else round(t2, 2), 'calls': len(s2),
                     'sessions': len({s for s, _, _ in s2})}}


def fetch_marks(pairs):
    """{(ticker, session): marks}; a pair FMP cannot answer is counted, not guessed."""
    failed = collections.Counter()

    def one(pair):
        try:
            return pair, marks(bars1(*pair))
        except Exception as exc:          # counted below; the pair has no outcome
            failed[type(exc).__name__] += 1
            return pair, None
    with cf.ThreadPoolExecutor(8) as pool:
        got = dict(pool.map(one, sorted(pairs)))
    return got, dict(failed)


def entry():
    """The one look of amendment 2; refuses a second."""
    if ENTRY_OUT.exists():
        sys.exit(f'{ENTRY_OUT.name} exists: the one look was taken')
    pinned = json.loads(CALLS.read_text())
    evs, _ = gather()
    first = {}
    for s in evs:
        for e in evs[s]:
            at = min(dt.datetime.fromisoformat(r['published_at']).astimezone(N.ET) for r in e['releases'])
            first[e['id']] = at
    ledger = N.read()
    live = {}
    for r in ledger:
        if (r.get('arm') in ('preopen', 'full') and not N.deal_closed(r.get('title'))
                and LIVE_FIRST <= r.get('session', '') <= LIVE_LAST):
            live.setdefault((r['arm'], r['session'], r['ticker']), r)

    pairs = {(e['ticker'], s) for s, v in pinned['sessions'].items() for e in v['events']}
    pairs |= {(t, s) for (_, s, t) in live}
    pairs |= {(MARKET, s) for s in pinned['sessions']} | {(MARKET, s) for (_, s, _) in live}
    px, failed = fetch_marks(pairs)

    def out_for(side, t, s):
        st, mk = px.get((t, s)), px.get((MARKET, s))
        return entry_outcomes(side, st, mk) if st and mk else {}

    s1_rows, per_read, all_a1, kept, dropped = [], {a: [] for a in ASKS}, [], 0, 0
    for s, v in sorted(pinned['sessions'].items()):
        cut = dt.datetime.combine(dt.date.fromisoformat(s), EARLY_READ, tzinfo=N.ET)
        for e in v['events']:
            if e['deal_closed']:
                continue
            if e['id'] not in first or first[e['id']] >= cut:
                dropped += 1
                continue
            kept += 1
            for a in ASKS:
                c = v['asks'][a]['calls'].get(e['id'])
                if not c:
                    continue
                o = out_for(c['side'], e['ticker'], s)
                row = dict(session=s, ticker=e['ticker'], side=c['side'], read=a, w=1 / len(ASKS), **o)
                if a == 'A1':
                    all_a1.append(dict(row, w=1.0))
                if is_flag(c):
                    s1_rows.append(row)
                    per_read[a].append(dict(row, w=1.0))
    s2_rows, s3_rows = [], []
    for (arm, s, t), r in sorted(live.items()):
        if not is_flag(r):
            continue
        row = dict(session=s, ticker=t, side=r['side'], w=1.0, **out_for(r['side'], t, s))
        if arm == 'preopen' and PREOPEN_LIVE[0] <= s <= PREOPEN_LIVE[1]:
            s2_rows.append(row)
        elif arm == 'full' and r.get('w945') not in ('', None):
            s3_rows.append(dict(row, ledger_w945=float(r['w945'])))

    xs1 = [(r['session'], r['d'], r['w']) for r in s1_rows if r.get('d') is not None]
    xs2 = [(r['session'], r['d'], 1.0) for r in s2_rows if r.get('d') is not None]
    verdict = entry_verdict(xs1, xs2, random.Random(SEED))

    keys = ('e0931', 'e0932', 'eopen', 'e0935', 'e0945', 'e0950', 'first_minute', 'd', 'e0931_raw', 'e0950_raw')
    oos_check = []
    for r in all_a1:
        five = legs(bars(r['ticker'], r['session'])) if (CACHE / 'bars' / f"{r['ticker']}_{r['session']}.json").exists() else None
        mk5 = legs(bars(MARKET, r['session'])) if (CACHE / 'bars' / f"{MARKET}_{r['session']}.json").exists() else None
        if five and mk5 and r.get('e0945') is not None:
            w5 = outcomes(r['side'], five, mk5).get('w945')
            if w5 is not None:
                oos_check.append(abs(w5 - r['e0945']))
    live_check = [abs(r['ledger_w945'] - r['e0945']) for r in s3_rows if r.get('e0945') is not None]
    result = {
        'registered': REGISTERED + ' (amendment 2)', 'run_at': dt.datetime.now(N.ET).isoformat(timespec='seconds'),
        'verdict': verdict,
        'population': {'s1_events_kept': kept, 's1_events_after_0920': dropped,
                       's1_flagged_rows': len(s1_rows), 's1_rows_with_d': len(xs1),
                       's2_flagged': len(s2_rows), 's2_with_d': len(xs2), 's3_flagged': len(s3_rows),
                       'bars_failed': failed,
                       'pairs_without_bars': sum(1 for k, v in px.items() if not v)},
        'data_check': {'oos_09:45_one_minute_vs_five_minute_median_abs': round(statistics.median(oos_check), 4) if oos_check else None,
                       'oos_compared': len(oos_check),
                       'live_09:45_one_minute_vs_ledger_median_abs': round(statistics.median(live_check), 4) if live_check else None,
                       'live_compared': len(live_check)},
        'descriptive': {
            's1_pooled': {k: wdescribe(s1_rows, k) for k in keys},
            's1_each_read': {a: {k: wdescribe(per_read[a], k) for k in ('e0931', 'e0950', 'd', 'first_minute')} for a in ASKS},
            's1_all_calls_A1': {k: wdescribe(all_a1, k) for k in ('e0931', 'e0950', 'd', 'first_minute')},
            's1_long': wdescribe([r for r in s1_rows if r['side'] == 'LONG'], 'd'),
            's1_short': wdescribe([r for r in s1_rows if r['side'] == 'SHORT'], 'd'),
            's2_live_preopen': {k: wdescribe(s2_rows, k) for k in keys},
            's3_live_full_in_sample': {k: wdescribe(s3_rows, k) for k in keys}}}
    ENTRY_OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({'verdict': verdict, 'population': result['population'], 'data_check': result['data_check']}, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--count', action='store_true')
    g.add_argument('--ask', action='store_true')
    g.add_argument('--run', action='store_true')
    g.add_argument('--forward', action='store_true', help='amendment 1: the open entry, from the ledger')
    g.add_argument('--entry', action='store_true', help='amendment 2: the 09:31 entry on history (one look)')
    a = p.parse_args(argv)
    if a.count:
        count()
    elif a.ask:
        ask()
    elif a.entry:
        entry()
    elif a.forward:
        print(json.dumps(forward(), indent=1))
    else:
        run()


if __name__ == '__main__':
    main()
