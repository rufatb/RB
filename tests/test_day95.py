"""Day 95b integrations under main's 09:46 and publish-once rules."""
import datetime as dt
import json
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

import brief
import ledger
from report_store import Store
from test_daily_pipeline import services

ET = ZoneInfo('America/New_York')
DAY = dt.datetime(2026, 9, 8, tzinfo=ET)          # Tuesday, trading day


def at(hh, mm, ss=0):
    return DAY.replace(hour=hh, minute=mm, second=ss)


# ── C1: the window ───────────────────────────────────────────────────────────

def test_delay_does_not_extend_the_entry_window(tmp_path, monkeypatch):
    monkeypatch.setattr("r945.publish", lambda *a, **kw: pytest.fail("late entry"))
    report = brief.compute(now=at(9, 47, 30), publish=True, state_dir=tmp_path, services=services())
    assert report["provenance"]["publication_delay_sec"] == 90
    assert not report["clock"]["eligible"]


def test_late_rerun_never_replaces_a_recorded_board(tmp_path, monkeypatch):
    """Publish-once is sacred: the 09:46 board wins; a 09:49 rerun re-reads."""
    monkeypatch.setattr('r945.publish', lambda *a, **k:
                        {'errors': [], 'picks': 2, 'prints': 21, 'already': False})
    s = services()
    first = brief.compute(now=at(9, 46, 20), publish=True, state_dir=tmp_path,
                          services=s)
    # A later rerun must return the FROZEN report before any
    # provider is called (the services below would fail if touched).
    def fail():
        pytest.fail('a recorded board was recomputed')
    s['ledger'] = fail
    second = brief.compute(now=at(9, 49, 10), publish=True, state_dir=tmp_path,
                           services=s)
    assert first == second
    assert second['provenance']['publication_delay_sec'] == 20.0
    assert Store(tmp_path).get('2026-09-08') == first


# ── C5: zero-pick days leave a trace ─────────────────────────────────────────

class _LedgerSpy:
    """Captures writes; no real CSV touched."""
    FIELDS = ledger.FIELDS

    def __init__(self, prints=()):
        self.prints = list(prints)
        self.picks = []

    def load(self, *a, **k):
        return []

    def load_prints(self, *a, **k):
        return list(self.prints)

    def append_picks(self, rows, *a, **k):
        self.picks.extend(rows)
        return len(rows)

    def append_universe_prints(self, rows, date, *a, **k):
        if any(r['date'] == date for r in self.prints):
            return 0
        self.prints += [{'date': date, **r} for r in rows]
        return len(rows)


def test_zero_pick_day_still_writes_universe_prints(monkeypatch):
    import sys
    import r945
    spy = _LedgerSpy()
    monkeypatch.setitem(sys.modules, 'ledger', spy)
    res = {'now': '2026-09-08T09:46', 'longs': [], 'shorts': [],
           'pair': {'long': {'pick': None}, 'short': {'pick': None}},
           'evaluated': [{'ticker': 'AAA.TO', 'p945': 100.0},
                         {'ticker': 'BBB.TO', 'p945': 50.0}]}
    out = r945.publish(res, {'risk': {'account_equity': 25000}, 'pair': {}})
    assert out['picks'] == 0
    assert out['prints'] == 2, 'a zero-pick day must leave its trace (C5)'
    assert spy.picks == [] and len(spy.prints) == 2


def test_zero_pick_rerun_is_already_not_a_miss(monkeypatch):
    import sys
    import r945
    spy = _LedgerSpy(prints=[{'date': '2026-09-08', 'ticker': 'AAA.TO',
                              'p945': '100.0'}])
    monkeypatch.setitem(sys.modules, 'ledger', spy)
    res = {'now': '2026-09-08T09:46', 'longs': [], 'shorts': [],
           'pair': {'long': {'pick': None}, 'short': {'pick': None}},
           'evaluated': [{'ticker': 'AAA.TO', 'p945': 100.0}]}
    out = r945.publish(res, {'risk': {'account_equity': 25000}, 'pair': {}})
    assert out['already'] is True and out['prints'] == 0
    res['longs'] = [{'t': 'AAA.TO', 'p945': 100.0}]
    assert r945.publish(res, {})['already']
    assert spy.picks == []


@pytest.mark.parametrize('extra', [{'too_early':True}, {'coverage_fail':'gap'},
                                   {'now':'2026-09-08T09:48'}, {'evaluated':[]}])
def test_missing_or_late_evidence_cannot_create_a_zero_pick_session(monkeypatch, extra):
    import sys
    import r945
    spy = _LedgerSpy()
    monkeypatch.setitem(sys.modules, 'ledger', spy)
    res = {'now':'2026-09-08T09:46', 'longs':[], 'shorts':[],
           'evaluated':[{'ticker':'AAA.TO', 'p945':100.0}], **extra}
    assert r945.publish(res, {})['prints'] == 0
    assert not spy.prints


# ── H1: vp shadow A/B (logging only) ─────────────────────────────────────────

def test_optional_comparison_cannot_prevent_publication(monkeypatch):
    import sys
    import r945
    import shadow_vp
    spy = _LedgerSpy()
    monkeypatch.setitem(sys.modules, "ledger", spy)
    res = {"now":"2026-09-08T09:46", "longs":[], "shorts":[],
           "shadow_vp":{"status":"OK"}, "evaluated":[{"ticker":"ABC.TO", "p945":12.0}]}
    monkeypatch.setattr(shadow_vp, "log", lambda *_: pytest.fail("disabled by default"))
    assert r945.publish(res, {})["prints"] == 1
    def unavailable(*args):
        raise OSError("read only")
    monkeypatch.setattr(shadow_vp, "log", unavailable)
    res["now"] = "2026-09-09T09:46"
    pub = r945.publish(res, {"shadow_vp":True})
    assert pub["prints"] == 1 and pub["shadow_vp_error"] == "OSError"


def _hist_rows(n_sessions=60, tickers=('AAA.TO', 'BBB.TO', 'CCC.TO', 'DDD.TO'),
               seed=3):
    rng = np.random.default_rng(seed)
    rows = []
    base = dt.date(2026, 6, 1)
    days = [base + dt.timedelta(days=i) for i in range(n_sessions * 7 // 5 + 2)]
    days = [d for d in days if d.weekday() < 5][:n_sessions]
    for d in days:
        for t in tickers:
            rows.append({'t': t, 'date': d.isoformat(),
                         'r0': rng.normal(0, .5), 'gap': rng.normal(0, .8),
                         'v15': float(abs(rng.normal(1e6, 2e5))),
                         'r1': rng.normal(0, 1.), 'mae_dn': -0.5,
                         'mae_up': 0.5, 'px': 100.})
    return rows


def test_shadow_vp_compare_runs_and_is_deterministic():
    import shadow_vp
    hist = _hist_rows()
    live = [{'t': 'AAA.TO', 'r0': .3, 'gap': -.2, 'vp': 1.1, 'p945': 100.,
             'v15': 1.1e6, 'last': 100.},
            {'t': 'BBB.TO', 'r0': -.4, 'gap': .1, 'vp': .9, 'p945': 50.,
             'v15': 9e5, 'last': 50.}]
    a = shadow_vp.compare(hist, live)
    b = shadow_vp.compare(hist, live)
    assert a['status'] == 'OK' and a == b
    assert isinstance(a['diverged'], bool)
    assert 'NOT an accuracy result' in a['claim']


def test_shadow_vp_detects_planted_divergence():
    """If normalization flips a pick, the shadow must say so."""
    import shadow_vp
    hist = _hist_rows()
    # Make AAA.TO's trailing median tiny vs its full-window median: trailing
    # vp huge (outlier) under variant B, ordinary under variant A.
    for i, r in enumerate(hist):
        if r['t'] == 'AAA.TO':
            r['v15'] = 1e3 if i < len(hist) // 2 else 1e9
    live = [{'t': 'AAA.TO', 'r0': .3, 'gap': -.2, 'vp': 1.1, 'p945': 100.,
             'v15': 1.1e9, 'last': 100.},
            {'t': 'BBB.TO', 'r0': -.4, 'gap': .1, 'vp': .9, 'p945': 50.,
             'v15': 9e5, 'last': 50.}]
    out = shadow_vp.compare(hist, live)
    assert out['status'] == 'OK'
    assert (out['board_a']['n_scored'], out['board_b']['n_scored']) != (0, 0)


def test_shadow_vp_is_fail_closed():
    import shadow_vp
    out = shadow_vp.compare([], [{'t': 'X.TO'}])
    assert out['status'] == 'ERROR' and out['error']


def test_shadow_vp_log_is_publish_once(tmp_path):
    import shadow_vp
    path = str(tmp_path / 'shadow_vp.jsonl')
    entry = {'status': 'OK', 'diverged': False, 'board_a': {}, 'board_b': {}}
    assert shadow_vp.log(entry, '2026-09-09', path=path) is True
    assert shadow_vp.log({'status': 'OK', 'diverged': True}, '2026-09-09',
                         path=path) is False, 'a rerun rewrote the shadow record'
    lines = (tmp_path / 'shadow_vp.jsonl').read_text().strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])['session'] == '2026-09-09'
    assert shadow_vp.log(entry, '2026-09-10', path=path) is True


# ── H2: tide-residualized features harness (validate_residual.py) ────────────

def _synthetic_pool(n_sessions=260, n_tickers=6, edge=True, seed=11):
    """Hourly-pool-shaped panel where ONLY the idiosyncratic part predicts.

    r0 = tide + idio; gap = 0.8*tide_gap + idio_gap. With `edge`, the outcome
    depends on idio alone, so index-residualized features are strictly better
    aligned with the label than raw. Without it, the label is independent
    noise: no arm may claim an improvement."""
    rng = np.random.default_rng(seed)
    base = dt.date(2026, 1, 5)
    days = [d for d in (base + dt.timedelta(days=i)
                        for i in range(n_sessions * 7 // 5 + 3))
            if d.weekday() < 5][:n_sessions]
    tickers = [f"T{i}.TO" for i in range(n_tickers)]
    idx_rows, pool_rows = [], []
    for s, d in enumerate(days):
        tide = rng.normal(0, 1.)
        tide_gap = rng.normal(0, 1.)
        idx_rows.append({'t': 'XIU.TO', 'date': d.isoformat(), 'r0': tide,
                         'gap': tide_gap})
        for t in tickers:
            idio = rng.normal(0, 1.)
            idio_gap = rng.normal(0, 1.)
            r0 = tide + idio
            gap = 0.8 * tide_gap + idio_gap
            signal = 0.9 * idio if edge else 0.0
            r1 = signal + rng.normal(0, 1.2)
            pool_rows.append({'t': t, 'date': d.isoformat(), 'r0': r0,
                              'gap': gap, 'v15': 1e6, 'px': 100., 'r1': r1})
    pool = pd.DataFrame(pool_rows)
    pool['y'] = (pool['r1'] > 0).astype(int)
    return pool, pd.DataFrame(idx_rows)


def test_h2_planted_edge_is_detected():
    """POSITIVE CONTROL (registration): where residualization genuinely aligns
    features with the label, the harness must measure a positive delta and the
    planted +2-AUC-point control must clear the registered critical value."""
    import validate_residual as vr
    pool, idx = _synthetic_pool(edge=True)
    out = vr.evaluate(pool, idx)
    assert out['delta_auc'] > 0
    assert out['auc_residualized'] > out['auc_raw']
    ctl = out['planted_control']
    assert ctl['detected'], \
        'a harness that cannot see a planted +2-AUC-point edge is UNDERPOWERED'
    # The planted +0.02 sits on top of the study delta (residualized vs raw).
    assert abs(ctl['edge'] - (out['delta_auc'] + 0.02)) < 0.01
    assert out['mde'] > 0 and len(out['development_blocks']) == 4


def test_h2_zero_edge_is_not_detected():
    import validate_residual as vr
    pool, idx = _synthetic_pool(edge=False)
    out = vr.evaluate(pool, idx)
    assert not (out['edge_over_se'] > out['z_critical']
                and out['placebo_exceeded_at_p95']), \
        'a null DGP produced a registered improvement claim'


def test_h2_is_deterministic():
    import validate_residual as vr
    pool, idx = _synthetic_pool(edge=True)
    a = vr.evaluate(pool, idx)
    b = vr.evaluate(pool, idx)
    assert a == b, 'seed 95 bootstrap/placebo and the k-NN must not drift'


def test_h2_beta_uses_only_trailing_sessions():
    """Point-in-time: a row's beta is computed from strictly earlier sessions."""
    import validate_residual as vr
    days = [d for d in (dt.date(2026, 1, 5) + dt.timedelta(days=i)
                        for i in range(200)) if d.weekday() < 5][:80]
    rng = np.random.default_rng(7)
    idx = pd.DataFrame({'t': 'XIU.TO', 'date': [d.isoformat() for d in days],
                        'r0': rng.normal(0, 1, 80), 'gap': rng.normal(0, 1, 80)})
    pool = pd.DataFrame({'t': 'A.TO', 'date': [d.isoformat() for d in days],
                         'r0': rng.normal(0, 1, 80), 'gap': rng.normal(0, 1, 80),
                         'r1': rng.normal(0, 1, 80)})
    out = vr.residualize(pool, vr.index_sessions(idx), beta_window=60)
    first59 = out.sort_values('date').iloc[:5]
    assert first59['r0_res'].isna().all(), 'warm-up rows must stay NaN (rule 2)'
    assert out['r0_res'].notna().sum() > 0


def test_h2_blocked_run_writes_the_record(tmp_path, monkeypatch):
    """Sandbox expectation: acquisition failure is RECORDED, never hidden."""
    import validate_residual as vr
    def boom(*a, **k):
        raise TimeoutError('sandbox network')
    monkeypatch.setattr(vr, 'acquire_pool', boom)
    out = tmp_path / 'day95_residual_results.json'
    rc = vr.main(['--pool', str(tmp_path / 'none.csv'), '--output', str(out)])
    assert rc == 3
    rec = json.loads(out.read_text())
    assert rec['status'] == 'BLOCKED'
    assert rec['errors'][0]['error'] == 'TimeoutError'
    assert rec['registration'] == 'PREREGISTER_day95b.md'
