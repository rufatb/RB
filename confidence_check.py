"""Run: python confidence_check.py (prints the tables; reads the ledgers and cached bars).

Descriptive (owner, 2026-12-16): does a call's own confidence go with being right?
Every record on disk, no model call. Not a registered test; nothing changes from it."""
import collections, csv, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
import news_desk as N
import tradelist_replay as T

def ols_slope(xs):
    """Slope of y on x with session-clustered (CR1) errors: xs = [(session, x, y, w)]."""
    if len(xs) < 5 or len({x for _, x, _, _ in xs}) < 2:
        return None, None
    w = np.array([r[3] for r in xs]); x = np.array([r[1] for r in xs]); y = np.array([r[2] for r in xs])
    X = np.column_stack([np.ones_like(x), x]); W = np.diag(w)
    XtWX_inv = np.linalg.inv(X.T @ W @ X); b = XtWX_inv @ X.T @ W @ y; e = y - X @ b
    by = collections.defaultdict(list)
    for i, r in enumerate(xs): by[r[0]].append(i)
    meat = np.zeros((2, 2))
    for idx in by.values():
        u = X[idx].T @ (w[idx] * e[idx]); meat += np.outer(u, u)
    G, n = len(by), len(xs)
    V = XtWX_inv @ meat @ XtWX_inv * G / (G - 1) * (n - 1) / (n - 2)
    se = math.sqrt(V[1, 1]) if V[1, 1] > 0 else None
    return float(b[1]), (float(b[1]) / se if se else None)

def spearman(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1]) if len(a) > 2 else None

def report(name, rows, buckets):
    """rows: dicts with session, conf, ret, w (weight)."""
    rows = [r for r in rows if r['ret'] is not None and r['conf'] is not None]
    if not rows:
        print(name, 'no rows'); return
    out = []
    for lo, hi, lab in buckets:
        b = [r for r in rows if lo - 1e-9 <= r['conf'] < hi - 1e-9]
        W = sum(r['w'] for r in b)
        if not b: continue
        hit = sum(r['w'] for r in b if r['ret'] > 0) / W
        m = sum(r['w'] * r['ret'] for r in b) / W
        out.append(f"{lab}: {len(b)} calls, {hit*100:.0f}% right, {m:+.2f}%")
    s, t = ols_slope([(r['session'], r['conf'] * 10, r['ret'], r['w']) for r in rows])
    hs, ht = ols_slope([(r['session'], r['conf'] * 10, 1.0 if r['ret'] > 0 else 0.0, r['w']) for r in rows])
    rho = spearman([r['conf'] for r in rows], [r['ret'] for r in rows])
    print(f"== {name}: {len(rows)} calls, {len({r['session'] for r in rows})} sessions")
    for line in out: print('   ', line)
    print(f"    per +0.10 confidence: return {s:+.2f}% (t = {t:.2f}); hit rate {hs*100:+.1f} points (t = {ht:.2f}); rank correlation {rho:+.3f}")

NEWS_BUCKETS = [(0.5, 0.6, '0.50-0.55'), (0.6, 0.65, '0.60'), (0.65, 0.7, '0.65'), (0.7, 1.01, '0.70+')]

# 1. the news desk, live (Oct 2 -> Dec 16), one call per name and session, deal-closed out
ledger = N.read()
def arm(name, material_only=False, key='w945'):
    by = {}
    for r in ledger:
        if r.get('arm') != name or N.deal_closed(r.get('title')) or r.get(key) in ('', None):
            continue
        if material_only and not N._is_material(r.get('material')):
            continue
        by.setdefault((r['session'], r['ticker']), r)
    return [{'session': s, 'conf': float(r['confidence']), 'ret': float(r[key]), 'w': 1.0} for (s, _), r in by.items()]

report('News desk, 09:32 read (the trade list), live, 09:45 -> close vs XIU', arm('full'), NEWS_BUCKETS)
report('   the same, material calls only', arm('full', True), NEWS_BUCKETS)
report('News desk, 09:20 read, live from 10-27', arm('preopen'), NEWS_BUCKETS)
report('   the same, material calls only', arm('preopen', True), NEWS_BUCKETS)
report('News desk, titles-only read, live', arm('headline'), NEWS_BUCKETS)
report('   the same, material calls only', arm('headline', True), NEWS_BUCKETS)

# 2. the July-September replay: the three pinned reads, each weighted a third, from the cached bars
pinned = json.load(open(ROOT / 'data' / 'tradelist_day163c_calls.json'))
rows, mat = [], []
for s, v in pinned['sessions'].items():
    mk = T.legs(T.bars(T.MARKET, s))
    for e in v['events']:
        if e['deal_closed']: continue
        st = T.legs(T.bars(e['ticker'], s))
        for a in T.ASKS:
            c = v['asks'][a]['calls'].get(e['id'])
            if not c: continue
            o = T.outcomes(c['side'], st, mk).get('w945')
            r = {'session': s, 'conf': float(c['confidence']), 'ret': o, 'w': 1 / 3}
            rows.append(r)
            if c.get('material'): mat.append(r)
report('News desk replay, Jul-Sep (never used to pick the flag), three reads', rows, NEWS_BUCKETS)
report('   the same, material calls only', mat, NEWS_BUCKETS)

# 3. the desks' own picks (09:45 -> close, raw, as the scoreboard scores them)
mp = list(csv.DictReader(open(ROOT / 'data' / 'model_picks.csv')))
DESK_BUCKETS = [(0.0, 0.5, 'under 0.50'), (0.5, 0.55, '0.50'), (0.55, 0.6, '0.55'), (0.6, 0.7, '0.60-0.65'), (0.7, 1.01, '0.70+')]
for model in ('claude', 'deepseek', 'gemini'):
    by = {}
    for r in mp:
        if r.get('model') != model or r.get('kind') not in ('selected', 'nominated') or r.get('r_pct') in ('', None):
            continue
        try: conf = float(r['confidence'])
        except (TypeError, ValueError): continue
        by.setdefault((r['session'], r['ticker'], r['side']), {'session': r['session'], 'conf': conf, 'ret': float(r['r_pct']), 'w': 1.0})
    report(f"{model.capitalize()}'s own picks and nominations (09:45 -> close, raw)", list(by.values()), DESK_BUCKETS)
