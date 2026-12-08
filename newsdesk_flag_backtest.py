"""Descriptive, IN-SAMPLE backtest of the day-160 news-desk flag (material and
own confidence >= 0.60, never a closed takeover) on the FULL arm's ledger, the
population of news_desk.bar_record, asked by the owner on the evening of
2026-12-08: what the flagged calls made, and the P&L of 100 random flagged
picks at $10,000 each, 09:45 bar -> close, raw, less a 0.13% round trip.
"The top two rows" are the first two material calls in the email's order (the
rows the owner trades). The flag was chosen on this record, so this flatters
it; the registered forward test (PREREGISTER_day160_newsdesk_bar.md) decides.
No registration, no rule change, nothing live.

    python newsdesk_flag_backtest.py   # writes data/newsdesk_flag_backtest_day160b.json
"""
import json, math, sys
import numpy as np
import news_desk as nd

SIZE, COST = 10_000.0, nd.COST          # $ a pick; 0.13% round trip (day-132b)
rows = {}
for r in nd.read(nd.LEDGER):
    if r.get('arm') != 'full' or nd.deal_closed(r.get('title')):
        continue
    rows.setdefault(r['session'], {}).setdefault(r['ticker'], r)

def num(r, k): return nd._num(r.get(k))
calls = []
for s in sorted(rows):
    ordered = sorted(rows[s].values(), key=nd.order_key)
    mat_rank = {id(r): k for k, r in enumerate(x for x in ordered if nd._is_material(x.get('material')))}
    for i, r in enumerate(ordered):
        if num(r, 'w945_raw') is None:
            continue
        calls.append(dict(session=s, ticker=r['ticker'], side=r['side'], conf=float(r['confidence']),
                          material=nd._is_material(r.get('material')), flagged=nd.clears_bar(r),
                          row=i, top2=mat_rank.get(id(r), 99) < 2, title=r.get('title', '')[:90],
                          w945=num(r, 'w945'), w945_raw=num(r, 'w945_raw'),
                          wday=num(r, 'w_day'), wday_raw=num(r, 'w_day_raw')))

def stat(v):
    v = [x for x in v if x is not None]
    if not v: return None
    m = sum(v) / len(v); sd = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** .5 if len(v) > 1 else 0
    return dict(n=len(v), right=sum(x > 0 for x in v), pct_right=round(100 * sum(x > 0 for x in v) / len(v), 1),
                mean=round(m, 3), median=round(float(np.median(v)), 3), sd=round(sd, 3),
                pnl_gross=round(sum(v) / 100 * SIZE), pnl_net=round(sum(v) / 100 * SIZE - COST / 100 * SIZE * len(v)))

def groups(cs):
    return {'flagged': [c for c in cs if c['flagged']], 'not flagged': [c for c in cs if not c['flagged']],
            'top two rows': [c for c in cs if c['top2']], 'all calls': cs}

out = {'size_per_pick': SIZE, 'cost_pct': COST, 'first': calls[0]['session'], 'last': calls[-1]['session']}
for label, cs in (('through 12-07', [c for c in calls if c['session'] < '2026-12-08']), ('through 12-08', calls)):
    out[label] = {g: {k: stat([c[k] for c in v]) for k in ('w945_raw', 'w945', 'wday_raw', 'wday')}
                  | {'sessions': len({c['session'] for c in v})} for g, v in groups(cs).items()}

fl = [c for c in calls if c['flagged']]
out['flagged_by_month'] = {m: stat([c['w945_raw'] for c in fl if c['session'][:7] == m]) for m in sorted({c['session'][:7] for c in fl})}
out['flagged_by_side'] = {s: stat([c['w945_raw'] for c in fl if c['side'] == s]) for s in ('LONG', 'SHORT')}
srt = sorted(fl, key=lambda c: c['w945_raw'])
out['flagged_worst'] = [(c['session'], c['side'], c['ticker'], c['w945_raw']) for c in srt[:5]]
out['flagged_best'] = [(c['session'], c['side'], c['ticker'], c['w945_raw']) for c in srt[-5:]]
out['flagged_without_best3'] = stat([c['w945_raw'] for c in srt[:-3]])

# random 100 picks
rng = np.random.default_rng(160)
def pnl(v): return sum(v) / 100 * SIZE - COST / 100 * SIZE * len(v)
def draws(cs, k='w945_raw', n=100, reps=10_000):
    one = rng.choice([c[k] for c in cs], size=min(n, len(cs)), replace=False)
    by = {}
    for c in cs: by.setdefault(c['session'], []).append(c[k])
    sess = list(by)
    sets = []
    for _ in range(reps):
        acc = []
        while len(acc) < n:
            acc += by[sess[rng.integers(len(sess))]]
        sets.append(pnl(acc[:n]))
    iid = [pnl(list(rng.choice([c[k] for c in cs], size=n, replace=True))) for _ in range(reps)]
    q = lambda a: {p: round(float(np.percentile(a, p))) for p in (5, 25, 50, 75, 95)} | {'loss_share': round(float(np.mean(np.array(a) < 0)), 3)}
    return {'pool': len(cs), 'one_random_100_without_replacement': round(pnl(list(one))),
            'by_session': q(sets), 'by_pick': q(iid)}
out['random100'] = {g: draws(v) for g, v in groups(calls).items() if g != 'not flagged'}
out['random100_vs_xiu'] = {'flagged': draws(fl, 'w945')}
path = sys.argv[1] if len(sys.argv) > 1 else 'data/newsdesk_flag_backtest_day160b.json'
json.dump(out, open(path, 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
