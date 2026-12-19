#!/usr/bin/env python3
"""
r945.py — the 9:45→close engine (run at/after 9:45 ET).

CURRENT EVIDENCE — DAY91: no demonstrated directional edge. The dated research
notes below preserve the sequence of claims and reversals, not current expected
win probabilities. Old 53–55%, 52–56% and "real, thin edge" descriptions were
superseded by later studies. Sided-P is a diagnostic score; density is a
calmness/familiarity tag. p945 is a completed-bar reference, not an exact fill.
Production scoring and selection arithmetic are unchanged by this clarification.

WHY THIS EXISTS: the user's actual trade is "enter ~9:45, exit by close", so
the prediction must be P(close > price@9:45) conditioned on what the first 15
minutes DID — not open→close conditioned on yesterday. Built on 60 days of
5-minute bars pooled across the whole universe (~1,240 ticker-sessions) and
validated WALK-FORWARD on a blind holdout before shipping:

    baseline P(rest-of-day up): 48.6%  (true coin flip)
    model @0.55 bar:  ~53-55% hit on ~40% of days   Brier ≈0.250
    REFUTED (day-14 deep validation): "ramps >+0.5% fade 61%" did NOT hold
    on 1 year of US-twin data — fade rate was 42.7-50.5% across all four
    independent quarters (ramps mildly CONTINUE). Another 60d-window mirage.
    The 0.55 qualification bar itself is UNPROVEN at the pool level: the
    qualified pool beat its naive-side base in only 3 of 4 quarters (and
    LOST to it in one). Do not quote a pool-level edge.
    WALKED BACK (day-6 replication): an early "≥0.60 signals hit ~67%" read
    did NOT replicate (n=9-18 bucket flipped 67%→44% across splits). There is
    NO reliable hit-rate gradient above the 0.55 bar. The then-stated 53-55%
    lean was a historical estimate, superseded by later near-chance evidence;
    do not overweight the "strongest" pick.
    Shorts hit slightly less often but capture ~2.7x more per win (asymmetric
    down-moves). DAY-22 CORRECTION: this asymmetry is NOT present at scale.
    On 809 walk-forward pair legs (2yr/20 US twin lines) the avg-win/avg-loss
    ratio is 1.00x for shorts and 0.98x for longs, and per-quarter capture
    flips sign on both sides. The 2.7x was another 60-day artifact — do not
    size, select, or justify a leg with it.

    DAY-22 (validate_twins.py — the deep set is now FREE and 2x bigger):
    a 2-year / 20-US-twin / 9,651-ticker-session dataset is rebuildable from
    Yahoo hourly bars with no paid key, replacing the TwelveData dependency.
    Its entry is 10:30 (first hourly bar), so it PROXIES the mechanism and
    cannot certify 9:45 levels. On it, NO selector separates from placebo
    (densest 50.1%, max-P 48.3%, 2nd-densest 50.7%, random 50.2% — all inside
    one standard error), and four further candidate edges were REJECTED:
    beta-matched pairing, a tide-removed (cross-sectional) training target,
    the two combined, and a one-legged-day penalty. Cross-sectional reversal
    measured corr -0.11 on 60 days and -0.016 on 486 sessions with quarters
    flipping sign — the sixth independent confirmation that a 60-day window
    manufactures effects that do not exist. The pair is ALREADY ~tide-neutral
    (beta +0.12 to the cross-sectional median; calm vs windy days differ by
    0.02%), so the misses are idiosyncratic, not market exposure: there is
    nothing left for a smarter selector to remove.

    DAY-9 (validate_pair.py): the densest estimate (smallest k-NN neighbour
    distance) beat every top-1 selector on every split — 68.0%/69.2%
    chronological, 70.5%/66.7% odd/even, placebo 53.9%, "p≈0.0007".
    DAY-12 WALKBACK (re-run after the 60d window rolled by just THREE
    sessions): densest collapsed to 52.7% full-period (z=0.21, p=0.42),
    the placebo beat it on two splits, and max-P was equally unstable
    (50%/68% odd/even). The original significance was inflated: legs are
    serially correlated (two per day, shared market direction) and every
    "independent" split shared the same training window — the effective
    sample was far smaller than n=89. CONCLUSION (mirrors day-6): there is
    NO validated gradient among qualified picks. Densest is retained as the
    deterministic tie-break (some rule must pick the leg; its live PAIR
    ledger record keeps accruing either way). The then-stated qualified-pick
    base rate ~52-56% was later superseded; it is not a current forecast. Do not restore the
    old claim without it surviving a WINDOW-ROLL test, not just a split.
    CROWDING (>=3 same-group same-direction picks): 44%/33% on day-9 splits,
    44% (8/18) on the day-12 window, 61% (11/18) one session later (day-13)
    — unstable at these sample sizes; the warning stays printed, gates
    nothing.

    DAY-14 DEEP VALIDATION (validate_deep.py, 1 yr / 20 US twins / 5,160
    ticker-sessions, pre-registered all-four-quarters rule): the ONE claim
    that survived is the densest pair leg — it beat both the qualified pool
    and max-P in ALL FOUR quarters: 54.7/54.3/56.0/52.9% hit, capture
    positive every quarter, pooled 239/439 = 54.4% (z=1.86, p≈0.03),
    weighted capture +0.094%/leg PRE-COST (≈$23/leg/day at $25k). That is
    what day14 then called a real, thin edge. Later larger studies did not
    establish it, and day91 identifies research-harness differences. Preserve
    this result as history, not a current edge or a universal ceiling.

HONESTY (do not strip): pooled k-NN + Beta smoothing, presentation bar
inherited from report.min_sided_p, hard [0.35,0.65] clamp on stated numbers,
sample sizes shown, STAND DOWN when nothing clears.

    DAY-29 CORRECTION — "SELECTIVITY IS THE EDGE" IS REFUTED. That claim stood
    here unmeasured from the start, because the qualification bar had never
    actually been VARIED. Tested on 479 deep sessions across bars 0.55 -> 0.65:
        bar   sessions  legs   hit     capture    pair NET/day
        0.55    476      809  50.1%   -0.0047%     +0.0004%
        0.58    452      611  47.6%   -0.0024%     +0.0080%
        0.60    376      437  48.7%   -0.0196%     -0.0111%
        0.62    245      258  51.2%   -0.0294%     -0.0402%
        0.65     91       91  52.7%   -0.0762%     -0.0762%
    Capture DEGRADES monotonically as the bar rises, and NO bar produces
    positive capture in all four quarters. Hit rate creeps up (50.1 -> 52.7%)
    while capture falls — the higher-conviction picks are right slightly more
    often on SMALLER moves, which is worse after costs, not better. Being more
    selective does not help this machine; there is no bar at which it earns.
    The 0.55 bar is retained ONLY as the candidate-generation mechanism, never
    as a claimed edge. Do not restore the old sentence.
"""

from __future__ import annotations

import argparse
import datetime as dt
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from adapters import YahooDirectAdapter, build_adapter
from dashboard import load_config, parse_hhmm

FEATS = ["r0", "gap", "vp"]
K, M = 60, 20                       # neighbours / Beta-prior strength
HARD_FLOOR, HARD_CAP = 0.35, 0.65


def session_rows(bars: pd.DataFrame, ticker: str, drop_date: str | None = None,
                 min_bars: int = 10) -> list:
    """Legacy research extractor, retained for reproducibility, not live training.

    It does not certify the session grid or terminal close. Production uses
    intraday_history.completed_history; old studies are not silently rewritten.

    `drop_date` (day-25, external audit): a session is only an OUTCOME once it
    has closed, but this function accepted any day with >= `min_bars` bars and
    treated its last bar as the close. Run intraday — which every research
    script does when invoked during a session — the CURRENT partial day was
    scored as a completed outcome, contaminating the training pool with a
    label that does not exist yet. The live engine filtered today by hand;
    the research scripts did not. Callers must now pass the session to drop
    (normally today) rather than remember to filter downstream."""
    rows, prev_close = [], None
    for d, day in bars.groupby(bars.index.date):
        day = day.sort_index()
        if drop_date is not None and str(d) == drop_date:
            if len(day):
                prev_close = day["Close"].iloc[-1]
            continue
        if len(day) < min_bars:
            if len(day):
                prev_close = day["Close"].iloc[-1]
            continue
        o, p945, c = day["Open"].iloc[0], day["Close"].iloc[2], day["Close"].iloc[-1]
        gap = (o / prev_close - 1) * 100 if prev_close else None
        prev_close = c
        if not o or not p945:
            continue
        # Path statistics (day-12): worst excursion each way AFTER the 9:45
        # entry. The engine predicts the destination, not the road — these
        # quantify the road so a normal mid-day swing against a correct call
        # (seen live: −1.3% dip on a leg that closed flat) reads as normal.
        after = day.iloc[3:]
        rows.append({"t": ticker, "date": str(d), "gap": gap,
                     "r0": (p945 / o - 1) * 100,
                     "v15": float(day["Volume"].iloc[:3].sum()),
                     "r1": (c / p945 - 1) * 100,
                     "mae_dn": (after["Low"].min() / p945 - 1) * 100 if len(after) else None,
                     "mae_up": (after["High"].max() / p945 - 1) * 100 if len(after) else None})
    return rows


def validate_signal_bars(tb: pd.DataFrame, open_t: dt.time, tz: str,
                         now: dt.datetime | None = None) -> tuple:
    """Are these really the completed 09:30 / 09:35 / 09:40 bars?

    DAY-25 (external audit): the engine took `tb["Close"].iloc[2]` — the third
    row bearing today's date — and called it the 9:45 print, proving nothing
    about WHICH bars those were. A halt, a missing opening bar, a provider
    gap or a duplicate silently shifts iloc[2] to a different time, and the
    whole prediction is then computed on bars the model was never validated
    on, with no visible failure. Every downstream guard (fill bound, disaster
    line, entry window) is denominated in a price that would be wrong.

    Returns (ok, reason). Checks, all fail-closed:
      * at least 3 bars for the session
      * first bar starts exactly at the open
      * the first three are on an exact 5-minute grid, sorted and unique
      * the third bar is COMPLETE (its 09:40-09:44:59 span has elapsed)
      * OHLC sanity and non-negative volume on those bars
    Pure given `now`; testable without a network."""
    if tb is None or len(tb) < 3:
        return False, f"only {0 if tb is None else len(tb)} bars for today (need 3)"
    idx = tb.index[:3]
    if list(idx) != sorted(set(idx)):
        return False, "duplicate or unsorted timestamps in the first three bars"
    first = idx[0]
    if (first.hour, first.minute) != (open_t.hour, open_t.minute):
        return False, (f"first bar is {first:%H:%M}, expected the {open_t.strftime('%H:%M')} "
                       "opening bar (missing/halted open?)")
    for i in (1, 2):
        gap_min = (idx[i] - idx[i - 1]).total_seconds() / 60.0
        if abs(gap_min - 5.0) > 1e-6:
            return False, (f"bar {i} is {gap_min:.0f} min after bar {i-1}, not 5 "
                           "(missing bar or wrong interval)")
    now = now or dt.datetime.now(ZoneInfo(tz))
    bar3_end = idx[2] + dt.timedelta(minutes=5)
    if now < bar3_end:
        return False, (f"the {idx[2]:%H:%M} bar closes at {bar3_end:%H:%M} and is still "
                       "IN PROGRESS — its close is the live price, not the 9:45 print")
    from intraday_history import ohlcv_error
    reason = ohlcv_error(tb.iloc[:3])
    if reason:
        return False, ('High < Low or open/close outside [Low, High]' if reason == 'INCONSISTENT_OHLC'
                       else 'invalid signal OHLCV: '+reason)
    return True, "ok"


def extrapolation_check(train: pd.DataFrame, today: dict) -> tuple:
    """Is this name INSIDE the range the model has actually seen?

    DAY-26. Tomorrow's motivating case: Telus's US line closed -12.58% on the
    TSX holiday, so T.TO gaps enormously at the open. The live 60-day pool's
    largest |gap| is 6.85% and it holds ZERO rows beyond 8% — yet k-NN takes
    the 60 nearest neighbours no matter how far away they are, so it returns a
    confident-looking P for a setup it has never observed. The `sparse` tag
    hints at this but gates nothing.

    Measured: a live row outside the pool's per-feature range occurs on only
    0.82% of rows (deep set; 1.75% true set) and those rows move **1.89x**
    further by the close. Rare and violent — the exact profile where an
    unsupported extrapolation does most damage.

    HONEST SCOPE: this is NOT an accuracy claim. It has not been shown to
    raise the hit rate. It refuses to predict where the model has no basis,
    which is a data-validity guarantee like the day-25 bar checks, not alpha.
    Parameter-free by design — the bound is the training pool's own observed
    range, so there is nothing to tune or overfit. Pure + testable."""
    tr = train.dropna(subset=FEATS) if len(train) else train
    if len(tr) < 200:
        return True, "ok"
    lo, hi = tr[FEATS].min(), tr[FEATS].max()
    for f in FEATS:
        v = today.get(f)
        if v is None:
            continue
        if v < lo[f] or v > hi[f]:
            return False, (f"{f}={v:+.2f} is outside everything the 60-day pool has "
                           f"seen ([{lo[f]:+.2f}, {hi[f]:+.2f}]) — the model would be "
                           "extrapolating, not predicting")
    return True, "ok"


def coverage_ok(n_evaluated: int, universe: list, groups: dict,
                excluded: dict, min_frac: float = 0.8) -> tuple:
    """Did enough of the universe survive to make a CROSS-SECTIONAL choice?

    DAY-25 (external audit): failed downloads returned an empty frame and were
    swallowed, so the engine would happily pick 'the densest long' out of
    whatever names happened to load. This selector compares names against each
    other — changing the candidate set changes the bet, silently. Below
    `min_frac` coverage the honest output is no board at all. Pure+testable."""
    n_uni = len(universe or [])
    if not n_uni:
        return False, "empty universe"
    frac = n_evaluated / n_uni
    if frac < min_frac:
        miss = ", ".join(f"{t} ({why})" for t, why in sorted(excluded.items())[:8])
        return False, (f"only {n_evaluated}/{n_uni} names ({frac:.0%}) passed data "
                       f"validation, below the {min_frac:.0%} floor — a cross-sectional "
                       f"pick from a partial board is a different bet.\n   Missing: {miss}")
    return True, f"{n_evaluated}/{n_uni} names ({frac:.0%})"


def knn_probability(train: pd.DataFrame, today: dict) -> tuple:
    """Smoothed directional analog score; not a calibrated win probability.
    Returns (p, n_train, neighbour_distance). Same distance-weighted + Beta-smoothed machinery as
    the analog engine; clamped to the hard band."""
    tr = train.dropna(subset=FEATS + ["r1"])
    if not np.isfinite(tr[FEATS + ["r1"]].to_numpy(dtype=float)).all():
        raise ValueError('nonfinite training features/labels; calibration unavailable')
    try:
        finite_today = all(today.get(f) is not None and np.isfinite(float(today[f])) for f in FEATS)
    except (TypeError, ValueError, OverflowError):
        finite_today = False
    if len(tr) < 200 or not finite_today:
        return None, len(tr), None
    mu, sd = tr[FEATS].mean(), tr[FEATS].std().replace(0, 1)
    Z = ((tr[FEATS] - mu) / sd).to_numpy()
    z = ((pd.Series(today)[FEATS] - mu) / sd).to_numpy(dtype=float)
    d2 = ((Z - z) ** 2).sum(axis=1)
    if not np.isfinite(d2).all():
        raise ValueError('nonfinite normalized distances; calibration unavailable')
    idx = np.argsort(d2)[:K]
    w = 1 / (1 + np.sqrt(d2[idx]))
    y = (tr["r1"].to_numpy()[idx] > 0).astype(float)
    g = float(np.average(y, weights=w))
    p = (g * K + 0.5 * M) / (K + M)
    nd = float(np.sqrt(d2[idx]).mean())   # neighbour distance: estimate density
    return max(HARD_FLOOR, min(HARD_CAP, round(p, 3))), len(tr), nd


def density_cutoffs(train: pd.DataFrame) -> tuple:
    """Kimi day95b sampling correction, with explicit nonfinite rejection.

    Sample size must use the same complete frame as sample(). Healthy-input
    arithmetic and seed are unchanged. Do not silently count infinity as data.
    """
    valid = train.dropna(subset=FEATS + ['r1'])
    if not np.isfinite(valid[FEATS + ['r1']].to_numpy(dtype=float)).all():
        raise ValueError('nonfinite density calibration input')
    if len(valid) < 2:
        raise ValueError('density calibration needs at least two complete rows')
    sample = valid.sample(n=min(120,len(valid)),random_state=7)
    nds = []
    for idx, row in sample.iterrows():
        score = knn_probability(train.drop(index=idx),{f:row[f] for f in FEATS})
        if score[0] is not None:
            nds.append(score[2])
    return (float(np.quantile(nds,.33)),float(np.quantile(nds,.67))) if nds else (0.0,9e9)


def allocate_book(picks: list, equity: float, max_book_pct: float,
                  min_legs: int = 2, risk_weight: bool = True,
                  weight_cap: float = 0.35) -> list:
    """Share counts for the book, total capped at max_book_pct of equity and
    divided by AT LEAST min_legs. WHY min_legs: sizing IS the entire risk
    control in the no-stop workflow — and on a one-legged day (day-18: nine
    longs, zero shorts) the missing leg must REDUCE total exposure, not double
    the surviving leg: a lone leg has no market hedge, so it gets the standard
    per-leg size and the rest of the book stays in cash.

    EQUAL-RISK WEIGHTING (day-22, the 9th candidate tested and the 2nd ever
    adopted): on a TWO-leg day the legs are weighted INVERSELY to each name's
    trailing entry->close volatility instead of equal-dollar, so a jumpy name
    cannot dominate the book's P&L. This predicts nothing new — it is a pure
    variance identity — which is why it survived where six alpha claims died.
    Validated on 333 two-legged sessions (2yr/20 US twin lines, walk-forward):
    NET std 0.587 -> 0.518 (-11.8%), LOWER IN ALL FOUR QUARTERS, worst day
    -2.22% -> -1.52%, mean return unchanged (-0.012 -> -0.005). It reduces the
    SIZE of bad days, NOT their frequency — hit rate is untouched (same picks).
    `weight_cap` bounds concentration to 35/65 so risk-weighting can never
    become a disguised single-name bet; the median split is only 58/42.
    Falls back to equal-dollar whenever vols are missing (back-compatible) or
    the book is not exactly two legs — the only case validated. Pure+testable."""
    n = len(picks)
    if n == 0 or equity <= 0:
        return picks
    book = equity * (max_book_pct / 100.0)
    # DAY-31: sides are sized independently — half the book each, equal-risk
    # WITHIN a side. Capacity is identical to the 1+1 book; extra legs split
    # the same money. A side with no legs leaves its half in cash (day-18).
    # The side must be EXPLICIT. Inferring it (e.g. from p_up) silently
    # mis-sized any caller that did not carry one, so a book with no side
    # information falls back to the pre-day-31 flat split instead of guessing.
    if not any(r.get("side_hint") for r in picks):
        allocs = [book / max(n, min_legs)] * n
        for r, alloc in zip(picks, allocs):
            px = r.get("last") or r.get("p945")
            r["shares"] = int(alloc // px) if px else 0
            r["alloc"] = round((r["shares"] * px) if px else 0, 0)
            r["adverse_2pct"] = round(r["alloc"] * 0.02, 0)
            r["risk_weighted"] = False
        return picks
    sides = {}
    for r in picks:
        sides.setdefault(r["side_hint"], []).append(r)
    allocs_by_id = {}
    per_side = book / max(len(sides), min_legs)
    for _sd, grp in sides.items():
        vols = [r.get("vol") for r in grp]
        ok = (risk_weight and len(grp) >= 2
              and all(v is not None and np.isfinite(v) and v > 0 for v in vols))
        if ok:
            w = np.array([1.0 / v for v in vols], dtype=float); w = w / w.sum()
            if weight_cap > 0 and len(grp) == 2:
                w = np.clip(w, weight_cap, 1 - weight_cap); w = w / w.sum()
        else:
            w = np.ones(len(grp)) / len(grp)
        for r, wi in zip(grp, per_side * w):
            allocs_by_id[id(r)] = wi
    allocs = [allocs_by_id[id(r)] for r in picks]
    usable = any(r.get("vol") for r in picks) and risk_weight
    for r, alloc in zip(picks, allocs):
        px = r.get("last") or r.get("p945")
        r["shares"] = int(alloc // px) if px else 0
        r["alloc"] = round((r["shares"] * px) if px else 0, 0)
        r["adverse_2pct"] = round(r["alloc"] * 0.02, 0)
        r["risk_weighted"] = bool(usable)
    return picks


def density_label(nd: float, cutoffs: tuple) -> str:
    """dense/mid/sparse tag for a pick's neighbourhood. INSTRUMENTATION ONLY.

    DAY-47 — THE PRE-REGISTERED GATE IS DECIDED, AND THE ANSWER IS NO GATE.
    The original note here claimed a holdout showed dense estimates hitting
    63% vs ~46% and left the gate pending "~20 live days". Both are now dead.
    On 40,801 qualified picks over 719 walk-forward sessions
    (validate_density.py) the three tags hit 49.5% / 49.7% / 49.6% — flat to a
    tenth of a point — and sparse beat dense on capture in only 2 of 4
    quarters, against the standing 4-of-4 bar.

    What the tag DOES measure is volatility: corr(nd, vol20) = +0.174, and
    dense names move 0.732% on the day against sparse names' 1.287%. So it
    sorts calm from jumpy, not right from wrong. It is retained as the
    deterministic tie-break (some rule must choose a leg, and choosing the
    calmer name for the same expected return is what a tie-break should do)
    and is never to be turned into a filter without new evidence at that
    sample size. Do not restore the 63% claim."""
    lo, hi = cutoffs
    return "dense" if nd <= lo else ("sparse" if nd > hi else "mid")


def clock_vs_data(today: str, latest_session: str) -> tuple:
    """Refuse to publish when the host clock disagrees with the DATA's latest
    session. Day-22 (live incident): the container clock was a WEEK behind, so
    the engine treated a completed historical session as "today", printed 9:45
    prices from that stale day, and published a full order block a week late.
    Every other guard (too-early, late-run, staleness) reads the same wrong
    clock, so none of them fired. The data's own newest session is the only
    trustworthy clock. Returns (ok, message). Pure + testable.

    RECOVERED day-93. This guard was written on 2026-08-04 and then STRANDED:
    work moved to a new branch and it was never carried across, so main, the
    session branch and the day-92 branch all shipped without it for five weeks.
    It matters most for an UNATTENDED run, where there is no human to notice
    that the printed date looks wrong.
    """
    if latest_session is None:
        return False, "no session data returned by the feed"
    if latest_session == today:
        return True, ""
    if latest_session > today:
        return False, (f"HOST CLOCK IS BEHIND: clock says {today} but the feed's "
                       f"newest session is {latest_session}. Any board built now "
                       "would price a historical day as if it were live.")
    return False, (f"FEED IS STALE: clock says {today} but the newest session is "
                   f"{latest_session}. Market closed/holiday, or the feed is late.")


def late_minutes(now: dt.datetime, open_t: dt.time) -> float:
    """Minutes elapsed past the moment the 9:45 board becomes valid (open+16).
    The validation enters AT the 9:45 print — a run 20+ minutes later is a
    different, unvalidated bet (day-11 lesson: a 10:35 run showed the long
    leg +0.66%% past its print while the fresher 10:30 lens qualified NO
    longs at all). Pure + testable."""
    ready = now.replace(hour=open_t.hour, minute=open_t.minute,
                        second=0, microsecond=0) + dt.timedelta(minutes=16)
    return (now - ready).total_seconds() / 60.0


def leg_drift(side: str, p945: float, last: float, spent_pct: float = 0.3):
    """How the move since the 9:45 print changes a LATE entry on a pair leg.
    LONG: price above the print = predicted move already partly consumed.
    SHORT: price above the print = a better entry than validated (sell
    higher), and vice versa. Returns (drift_pct, verdict). Pure + testable."""
    pct = (last / p945 - 1) * 100
    spent = pct > 0 if side == "LONG" else pct < 0
    if spent and abs(pct) >= spent_pct:
        return pct, "edge partly SPENT — do not chase this leg"
    if not spent and abs(pct) >= 0.05:
        return pct, "entry better than the 9:45 print"
    return pct, "≈ unchanged from the print"


def one_sided_warning(pair: dict) -> str:
    """Name the directional exposure a one-legged book carries. Pure + testable.

    DAY-47, and it took a WINNING day to expose the gap. The tape fell 1.334%,
    the book was short-only because no long qualified, and it closed +$73. Read
    as a win. The day-45 attribution says otherwise:

        net directional exposure  -0.4989   (a hedged book is ~0)
        TIDE component            +0.6655%
        SELECTION component       -0.5183%
        book-weighted total       +0.1472%

    Every cent came from being unhedged on a falling tape. The picks LOST half a
    percent — the worst selection day of the run — and the same exposure would
    have cost the same amount had the tape risen instead. The board already said
    "one leg is missing", which reads as a note about lost opportunity; it never
    said the surviving leg turns a market-neutral strategy into a directional
    bet whose outcome is dominated by the tape rather than by the picks.

    This states it at 9:46, when it can still inform the decision, instead of
    leaving it to be discovered in the evening post-mortem."""
    side = "SHORT" if (pair.get("long") or {}).get("status") == "NONE" else "LONG"
    legs = (pair.get("short") if side == "SHORT" else pair.get("long")) or {}
    n = len([x for x in ([legs.get("pick")] if legs.get("pick") else [])
             + (legs.get("extra") or [])])
    if not n:
        return ("  ⚠ NEITHER side qualified — the whole book stays in cash. "
                "That is the correct output, not a failure.")
    move = "falls" if side == "SHORT" else "rises"
    against = "rises" if side == "SHORT" else "falls"
    return (
        f"  ⚠ THIS BOOK IS NOT MARKET-NEUTRAL TODAY. With the {'long' if side == 'SHORT' else 'short'} "
        f"half in cash it runs ~50% net {side} exposure,\n"
        f"    so today's P&L will be dominated by the TAPE, not by the picks: it "
        f"profits if the market {move}\n"
        f"    and loses by the same amount if it {against}, whether or not the "
        f"{n} leg{'s' if n > 1 else ''} {'are' if n > 1 else 'is'} well chosen.\n"
        f"    Day-45 measured residual exposure at ~0 on two-sided days; that "
        f"protection is absent here.")


def fill_bound(side: str, decision_px: float, max_chase_pct: float = 0.04) -> float:
    """Worst acceptable fill for a pair leg, measured from the DECISION PRICE
    (the 9:45 print), never from the live market. LONG: no higher than
    decision * (1+c); SHORT: no lower than decision * (1-c). A fill past the
    bound has consumed the edge before the position opens (day-11: a CP short
    decided at 128.98 was a WINNING call — close 128.54, +0.34% — but a chased
    fill AT 128.54 captured exactly zero of it).

    DAY-25 BUG FIX (external audit): render() was passing r["last"] — the LIVE
    price — so the "bound" drifted with the market and enforced nothing. On a
    leg running away from the print it silently authorised an unbounded chase,
    which is the precise failure the bound exists to prevent. It now takes
    r["p945"].

    DAY-25 TIGHTENING: the default was 0.15%, which EXCEEDS the deep study's
    entire +0.094%/leg pre-cost edge — a fill at the old bound could pay away
    more than the edge before costs. Tolerance must be a fraction of the edge,
    not a round number, so the default is now 0.04% (under half the measured edge)
    pending a proper executable-cost study. Config `pair.max_chase_pct` still
    governs. This is deliberately fail-closed: it produces MORE no-trades.
    Pure + testable."""
    c = max_chase_pct / 100.0
    return decision_px * (1 + c) if side == "LONG" else decision_px * (1 - c)


def disaster_level(side: str, p945: float, pct: float = 2.5) -> float:
    """Price at `pct` percent against the leg from the 9:45 print. Day-16
    year-test (stop_test, four-quarter): exiting beyond -2.5% was EV-NEUTRAL
    in all four quarters (max diff 1.4bp) and cut the worst leg -3.88% ->
    -2.55%; tighter stops (-2.0%/-1.5%) FAILED (they stop out the V-day
    winners). Strictly the pre-registered adoption bar failed by 0.2bp, so
    hold-to-close stays the validated DEFAULT — this line is printed as an
    optional, exactly-quantified circuit-breaker, never a silent contract
    change. Pure + testable."""
    return p945 * (1 - pct / 100.0) if side == "LONG" else p945 * (1 + pct / 100.0)


def peer_gate(longs: list, shorts: list, groups: dict, min_opposed: int = 3):
    """Exclude any qualified pick whose direction opposes >= min_opposed
    qualified picks in its own peer group (day-8 lesson: TD short 0.55 against
    six qualified financial longs — the lone laggard got pulled up +1.22%).
    Restrictive-only: it removes picks, never adds. Pure + testable."""
    g_of = {t: g for g, members in (groups or {}).items() for t in members}
    long_n, short_n = {}, {}
    for r in longs:
        g = g_of.get(r["t"]);  long_n[g] = long_n.get(g, 0) + 1 if g else long_n.get(g, 0)
    for r in shorts:
        g = g_of.get(r["t"]); short_n[g] = short_n.get(g, 0) + 1 if g else short_n.get(g, 0)
    excluded = []

    def keep(picks, opposing):
        kept = []
        for r in picks:
            g = g_of.get(r["t"])
            n_op = opposing.get(g, 0) if g else 0
            if g and n_op >= min_opposed:
                r["excluded_reason"] = (f"contradicts {n_op} qualified {g} picks "
                                        "— lone laggard/leader in a moving sector")
                excluded.append(r)
            else:
                kept.append(r)
        return kept

    return keep(longs, short_n), keep(shorts, long_n), excluded


def group_alignment(ticker: str, same_side: list, opp_side: list,
                    groups: dict) -> tuple:
    """(n_agreeing_incl_self, n_opposing, group_size) for a ticker's peer group.
    Returns (0,0,0) when the ticker has no group. Pure + testable."""
    g_of = {t: g for g, ms in (groups or {}).items() for t in ms}
    g = g_of.get(ticker)
    if not g:
        return 0, 0, 0
    same = sum(1 for o in same_side if g_of.get(o["t"]) == g)
    opp = sum(1 for o in opp_side if g_of.get(o["t"]) == g)
    return same, opp, len((groups or {}).get(g, []))


def book_concentration(legs: list, groups: dict) -> list:
    """Peer-group concentration of the SIZED BOOK, per side. Warning, never gate.

    THE GAP THIS CLOSES, and it cost a real day. `sector_warning` measures the
    QUALIFIED POOL's alignment: it fires when an entire group qualifies one way,
    or on 4+ same-group picks. On 2026-09-09 the book's two longs were TRP.TO
    and ENB.TO -- both in `energy`, which has five members -- so `same == size`
    was false (2 of 5) and `same - 1 >= 3` was false (1). Neither condition
    fired. The book held two pipelines on one side, they fell together
    (-0.353% and -0.745%), and nothing on the page said they were the same bet.

    The pool's alignment and the BOOK's concentration are different questions.
    This asks the second one: of the legs actually sized, do any share a group?

    NOT A GATE. Day-34 tested forcing the two legs of a side apart across
    sectors (rejection #23) and it bought nothing: NET std unchanged at
    0.517 -> 0.517, the mean got WORSE, and only 2 of 4 quarters improved. The
    reason is visible once stated -- the book is long AND short, so a
    same-sector long pair is still hedged by the short side. So this informs
    and must never block. Telling the reader is not the rule day-34 refused.
    """
    g_of = {t: g for g, ms in (groups or {}).items() for t in ms}
    out = []
    for side in ("long", "short"):
        names = [l["t"] for l in legs
                 if (l.get("side_hint") or "").lower() == side and l.get("t")]
        seen: dict = {}
        for t in names:
            g = g_of.get(t)
            if g:
                seen.setdefault(g, []).append(t)
        for g, members in sorted(seen.items()):
            if len(members) > 1:
                out.append(
                    f"BOTH {side.upper()} legs are {g}: {', '.join(members)} — "
                    f"one bet, not two. Sizing treats them as independent. "
                    f"Day-34 tested forcing them apart and it changed nothing "
                    f"(std 0.517 -> 0.517), so this is disclosure, not a rule.")
    return out


def sector_warning(ticker: str, same_side: list, opp_side: list, groups: dict,
                   crowd_warn: int = 3) -> str | None:
    """Sector-concentration warning for a pair leg — WARNING ONLY, never a gate.

    WHY FRACTION AND NOT COUNT (day-24): the count rule needs >=3 same-group
    picks, but gold, telecom and rail have only TWO members each, so 6 of the
    21 names could never trigger any peer machinery at all. Both times a
    two-name sector moved as one it went unflagged — day-15 (BCE and T both
    long, both collapsed) and day-24 (BCE and T both SHORT, both ripped, the
    two strongest names in the universe against our short). A group that is
    100%% aligned is maximal sector concentration whatever its size.

    NOT A GATE — measured and REJECTED as one: fully-aligned legs hit 38.7%%
    vs 50.7%% (n=62, deep set) but only in 3 of 4 quarters, failing the
    pre-registered all-four bar exactly as the day-13 crowding stat did. The
    placebo grouping did NOT reproduce it (56.6%%), so the signal may be real
    — it is simply not proven, so it informs and never blocks. Pure+testable."""
    same, opp, size = group_alignment(ticker, same_side, opp_side, groups)
    if not size:
        return None
    g_of = {t: g for g, ms in (groups or {}).items() for t in ms}
    g = g_of[ticker]
    if size >= 2 and same == size and opp == 0:
        return (f"ENTIRE {g} sector ({size}/{size} names) is qualified this way — "
                f"maximal sector concentration.\n        Measured 38.7% hit vs 50.7% "
                "(n=62) but only 3 of 4 quarters — a WARNING, not a gate.")
    if same - 1 >= crowd_warn:
        return (f"{same - 1} other {g} picks point the same way — crowded "
                "sector direction hit only 44%/33% in validation")
    return None


def pair_of_day(longs: list, shorts: list, groups: dict = None,
                selector: str = "densest", crowd_warn: int = 3,
                legs_per_side: int = 1) -> dict:
    """Reproducible hypothetical legs, up to the configured count on each side.

    SELECTION: each leg is the DENSEST qualified pick (smallest k-NN
    neighbour distance). Day-12 honesty: the day-9 evidence for this
    (68%/69% both splits) did NOT survive a 3-session window roll (52.7%,
    z=0.21) — densest is now a deterministic TIE-BREAK among equivalent
    diagnostic qualifiers, not calibrated win probabilities (see module header). It stays
    because a daily pair needs one reproducible rule and its live ledger
    record is accruing. Only 'densest' and 'max_p' are accepted — an
    unknown selector raises rather than silently picking something new.

    The density tag (DENSE/MID/SPARSE) describes familiarity/calmness, not
    directional quality. Neither that tag nor sided-P is a calibrated win rate.
    A missing leg is stated as NONE — the tool never invents a leg to satisfy
    the habit. A leg with >= crowd_warn same-group same-direction picks gets
    a crowding warning (44%/33% hit in validation) — noted, not yet a gate."""
    assert selector in ("densest", "max_p"), f"unvalidated pair selector: {selector}"
    g_of = {t: g for g, ms in (groups or {}).items() for t in ms}

    def leg(picks, side, opp_picks):
        if not picks:
            return {"status": "NONE", "note": f"no qualified {side} — forcing one is a coin flip"}
        if selector == "densest":
            r = min(picks, key=lambda x: x["nd"] if x.get("nd") is not None else 9e9)
        else:
            r = picks[0]                      # lists arrive sorted by sided P
        sided = r["p_up"] if side == "LONG" else 1 - r["p_up"]
        out = {"status": (r.get("confidence") or "?").upper(), "pick": r, "sided": sided,
               "rank_by_p": 1 + sum(1 for o in picks
                                    if (o["p_up"] if side == "LONG" else 1 - o["p_up"]) > sided)}
        w = sector_warning(r["t"], picks, opp_picks, groups, crowd_warn)
        if w:
            out["warning"] = w
        # DAY-31: additional legs beyond the first, densest-ordered. Book
        # CAPACITY IS UNCHANGED — half per side, split across that side's legs
        # — so this spreads the same money, it does not add exposure.
        if legs_per_side > 1:
            ordered = (sorted(picks, key=lambda x: x["nd"] if x.get("nd") is not None else 9e9)
                       if selector == "densest" else picks)
            out["extra"] = [x for x in ordered if x is not r][:legs_per_side - 1]
        return out
    return {"long": leg(longs, "LONG", shorts), "short": leg(shorts, "SHORT", longs)}


def run(cfg, workers=None, *, require_cache=False):
    import os
    import time
    from bounded import progress
    progress('intraday_started')
    # A missing cache DEGRADES acquisition; it does not cancel the morning.
    # This used to raise, and since daily_job passes require_cache=True, two
    # consecutive sessions (2026-09-14, 09-15) published a board with zero
    # names evaluated and emailed "SCAN UNAVAILABLE" while the feed was
    # healthy and the live path took 4.9s of a 22s budget. The cache is an
    # acquisition optimisation, not an input to features or rules, so the
    # live path produces the same board. Counted and reported, never silent.
    cache_degraded = None
    if require_cache and not os.getenv('RB_INTRADAY_CACHE_DIR'):
        cache_degraded = 'no prepared cache directory configured'
        progress('cache_unavailable')
    tz = cfg["exchange_tz"]
    now = dt.datetime.now(ZoneInfo(tz))
    # HARD too-early guard (bug found live at 9:38): between open+10 and
    # open+15 the third 5m bar EXISTS but is IN-PROGRESS — its close is the
    # live price, not the 9:45 print, so features cover ~8 of the validated 15
    # minutes. Refuse to evaluate until the bar is complete (open + 16 min).
    open_t = parse_hhmm(cfg.get("market_open", "09:30"))
    ready = now.replace(hour=open_t.hour, minute=open_t.minute, second=0,
                        microsecond=0) + dt.timedelta(minutes=16)
    if now < ready and now.date() == ready.date():
        # Carry the degradation out of this branch too. Every other exit
        # reports it; this one computed `cache_degraded` above and then threw
        # it away, so a pre-open caller was told nothing about a missing cache
        # — silent degradation, which is exactly what house rule 1 forbids and
        # what day-103 was written to stop. The test that was meant to guard
        # this read the wall clock, so it only ever ran the post-09:46 path and
        # passed every afternoon while this branch went unchecked.
        return {"now": now.isoformat(timespec="seconds"), "n_names": 0,
                "longs": [], "shorts": [], "min_p": 0.55, "too_early": True,
                "cache_degraded": cache_degraded, "cache_fallbacks": {},
                "ready_at": ready.strftime("%H:%M")}
    # DAY-25 (external audit): the 9:46 path hard-coded YahooDirectAdapter and
    # ignored `data_sources.primary` entirely, so the configured source — and
    # any paid/real-time upgrade — could never reach the one command that
    # actually places the day's bet. Honour the config, and say out loud which
    # source produced the board. Falls back only for sources that cannot serve
    # 5-minute bars, and reports that it did.
    src = (cfg.get("data_sources") or {}).get("primary", "yahoo_direct")
    src_note = ""
    try:
        a = build_adapter(src, exchange_tz=tz)
        if not hasattr(a, "_chart"):
            raise TypeError(f"{src} cannot serve 5m intraday bars")
    except Exception as e:
        a = YahooDirectAdapter(exchange_tz=tz)
        src_note = f"configured source '{src}' unusable ({e}); fell back to yahoo_direct"
        src = "yahoo_direct"
    uni = cfg.get("scan", {}).get("universe") or []
    # Ask whether the cache can actually SERVE this session and source, not
    # merely whether the env var is set. A stale manifest means every name
    # falls back to a 60-day live fetch, and the tightened budget below would
    # then be sized for responses that are not the ones being requested.
    # Reach these through the module, never `from bar_cache import get_bars`:
    # a local binding is captured at call time and silently defeats every test
    # that patches `bar_cache.get_bars`.
    import bar_cache
    cache_usable, cache_why = bar_cache.cache_ready(a, now)
    if cache_degraded is None and cache_why:
        cache_degraded = cache_why
    cached_yahoo = cache_usable and isinstance(a, YahooDirectAdapter)
    # Measured host responses exceed the former 2s cutoff even when healthy.
    # A bounded single wave avoids making half the universe wait for earlier
    # sockets to time out. Each symbol gets 16s INCLUDING failover, all chart
    # work shares 18s, and the
    # enclosing process still enforces 22s including unchanged calibration.
    # These are acquisition limits, not model parameters or a delivery SLA.
    if cached_yahoo:
        a.timeout = min(a.timeout, 14)
        a.chart_budget_seconds = 16
        a.chart_deadline = time.monotonic() + 18
    if workers is None:
        workers = max(1, min(24, len(uni))) if cached_yahoo else 8
    progress('fetch_started', count=len(uni))
    min_p = (cfg.get("report") or {}).get("min_sided_p", 0.55)
    fetch_errors: dict = {}
    cache_fallbacks: dict = {}

    def fetch(t):
        try:
            bars = bar_cache.get_bars(a, t, now, on_fallback=cache_fallbacks.__setitem__)
            progress('symbol_received', ticker=t, count=len(bars))
            return t, bars
        except Exception as e:
            # Day-25: never swallow silently — a missing name changes the
            # cross-sectional choice and must be visible and counted.
            fetch_errors[t] = f"{type(e).__name__}"
            progress('symbol_failed', ticker=t, error_class=type(e).__name__)
            return t, pd.DataFrame()

    with ThreadPoolExecutor(max_workers=workers) as ex:
        fetched = dict(ex.map(fetch, uni))
    progress('fetch_completed', count=sum(not bars.empty for bars in fetched.values()))

    # Pooled history EXCLUDING today (today's close is the future — no leakage).
    today_str = str(now.date())
    # DATA-VS-CLOCK INTEGRITY (day-22, recovered day-93): BEFORE anything is
    # priced. Every other guard reads the host clock, so a wrong clock defeats
    # all of them at once; the feed's newest session is the only trustworthy one.
    seen = {str(d) for bars in fetched.values()
            if not bars.empty for d in bars.index.date}
    latest_session = max(seen) if seen else None
    _ok, _why = clock_vs_data(today_str, latest_session)
    if not _ok:
        return {"now": now.isoformat(timespec="seconds"), "n_names": 0,
                "longs": [], "shorts": [], "excluded": [], "pair": None,
                "min_p": min_p, "too_early": False, "clock_error": _why,
                "latest_session": latest_session, "coverage_fail": _why,
                "source": src, "source_note": src_note, "fetch_errors": fetch_errors,
                "cache_degraded": cache_degraded, "cache_fallbacks": cache_fallbacks}
    hist_rows, live, history_diagnostics = [], [], []
    progress('features_started')
    from intraday_history import completed_history
    for t, bars in fetched.items():
        if bars.empty:
            continue
        try:
            history = completed_history(bars, t, now, timezone=tz)
        except (ValueError, TypeError) as exc:
            fetch_errors[t] = 'historical input validation: '+str(exc)
            continue
        rows = history['rows']
        history_diagnostics.append(history['diagnostics'])
        hist_rows += rows
        tb = bars[[str(d) == today_str for d in bars.index.date]]
        ok, why = validate_signal_bars(tb, open_t, tz, now)
        if not ok:
            fetch_errors[t] = why
        if ok:
            o = tb["Open"].iloc[0]; p945 = tb["Close"].iloc[2]
            v15 = float(tb["Volume"].iloc[:3].sum())
            prior = rows
            med_v = np.median([r["v15"] for r in prior]) if prior else None
            prior_close = history['prior_close']
            if prior_close is None:
                fetch_errors[t] = 'immediately prior exchange-session close unavailable'
                continue
            gap = (o / prior_close - 1) * 100
            live.append({"t": t, "o": o, "p945": p945, "last": float(tb["Close"].iloc[-1]),
                         "r0": (p945 / o - 1) * 100, "gap": gap,
                         "vp": (v15 / med_v) if med_v else None})
    train = pd.DataFrame(hist_rows)
    progress('features_completed', count=len(train))
    # NO TRAINING DATA AT ALL. Under a dead feed `hist_rows` is empty, so this
    # is a DataFrame with no columns and `groupby("t")` raises KeyError: 't'.
    # DAY-83: that propagated out of `run()` and out of `brief.build()` -- the
    # one path the report is guaranteed never to show the PM. A total fetch
    # failure is a coverage failure, which this file already knows how to
    # report; it is not an exception (rule 1, rule 2).
    if train.empty or "t" not in train.columns:
        # `live` is the rows fetched for TODAY; `out` is built further down and
        # is not in scope yet.
        return {"now": now.isoformat(timespec="seconds"), "n_names": len(live),
                "longs": [], "shorts": [], "excluded": [], "pair": None,
                "min_p": min_p, "too_early": False,
                "coverage_fail": (
                    f"NO TRAINING HISTORY could be fetched for any of the "
                    f"{len(uni)} names — the model cannot be fitted, so no "
                    f"board is published. This is a data outage, not a "
                    f"judgement about the names."),
                "source": src, "source_note": src_note,
                "fetch_errors": fetch_errors, "training_history": history_diagnostics,
                 "cache_degraded": cache_degraded, "cache_fallbacks": cache_fallbacks}
    train["vp"] = train.groupby("t")["v15"].transform(lambda s: s / (s.median() or 1))

    # Pooled path expectations: the normal worst swing AGAINST each side
    # between 9:45 and the close. LONG adversity = the dip (mae_dn, negative);
    # SHORT adversity = the pop (mae_up, positive). Median and worse-quartile.
    dn = train["mae_dn"].dropna() if "mae_dn" in train else pd.Series(dtype=float)
    up = train["mae_up"].dropna() if "mae_up" in train else pd.Series(dtype=float)
    path_stats = None
    if len(dn) >= 100 and len(up) >= 100:
        path_stats = {"n": int(min(len(dn), len(up))),
                      "long": (float(dn.quantile(0.5)), float(dn.quantile(0.25))),
                      "short": (float(up.quantile(0.5)), float(up.quantile(0.75)))}

    # Density cutoffs from a sample of the training rows' own neighbourhoods.
    # BUG FIX (day-22): the sampled row must be REMOVED from the training set
    # before measuring its neighbourhood. Left in, it matches itself at
    # distance 0 and drags the mean neighbour distance down — measured bias
    # -2.4%, pushing both cutoffs ~2.3% low, so LIVE picks (which never match
    # themselves) were tagged "sparse" more often than they had earned. Labels
    # only — selection compares nd between live picks and is unaffected — but
    # the dense tag is the pre-registered candidate for a future gate, so a
    # biased label would corrupt the very evidence meant to decide it.
    progress('density_started')
    cutoffs = density_cutoffs(train)
    progress('density_completed')

    # Per-name trailing volatility of the entry->close move, from the training
    # window only (today is excluded upstream, so this cannot peek). Feeds the
    # equal-risk leg weighting in allocate_book — see its docstring.
    vol_by_t = train.groupby("t")["r1"].std() if len(train) else pd.Series(dtype=float)

    out, extrapolated = [], []
    for r in live:
        # Day-26: refuse to predict outside the model's observed support.
        ok_x, why_x = extrapolation_check(train, r)
        if not ok_x:
            r["excluded_reason"] = why_x
            extrapolated.append(r)
            continue
        res = knn_probability(train, r)
        p, n = res[0], res[1]
        if p is None:
            r['excluded_reason'] = 'Unscorable — missing/nonfinite features or insufficient training'
            extrapolated.append(r)
            continue
        v = vol_by_t.get(r["t"])
        r.update({"p_up": p, "n_train": n, "nd": res[2],
                  "vol": float(v) if v is not None and np.isfinite(v) else None,
                  "confidence": density_label(res[2], cutoffs)})
        out.append(r)
    longs = sorted([r for r in out if r["p_up"] >= min_p], key=lambda r: -r["p_up"])
    shorts = sorted([r for r in out if 1 - r["p_up"] >= min_p], key=lambda r: r["p_up"])
    longs, shorts, excluded = peer_gate(
        longs, shorts, cfg.get("peer_groups"),
        cfg.get("peer_contradiction_min", 3))
    # Day-26: names refused for extrapolation are reported alongside peer-gate
    # exclusions — a silently dropped name is how a partial board hides.
    for r in extrapolated:
        excluded.append({"t": r["t"], "excluded_reason": r["excluded_reason"]})
    # Too-early detection: no live rows because today has <3 completed 5m bars.
    too_early = (len(out) == 0 and now.time() < dt.time(9, 46))
    # Day-25 coverage gate — fail closed rather than pick from a partial board.
    cov_ok, cov_msg = coverage_ok(len(out), uni, cfg.get("peer_groups"), fetch_errors,
                                  (cfg.get("scan") or {}).get("min_coverage_frac", 0.8))
    if not cov_ok and not too_early:
        return {"now": now.isoformat(timespec="seconds"), "n_names": len(out),
                "longs": [], "shorts": [], "excluded": excluded, "pair": None,
                "min_p": min_p, "too_early": False, "coverage_fail": cov_msg,
                "source": src, "source_note": src_note, "fetch_errors": fetch_errors,
                 "cache_degraded": cache_degraded, "cache_fallbacks": cache_fallbacks,
                "training_history": history_diagnostics}
    pcfg = cfg.get("pair") or {}
    # This historical comparison requires two extra fits. Keep it off the
    # scheduled publication path unless explicitly enabled for research.
    research = {}
    if cfg.get("shadow_vp") is True and not too_early:
        try:
            import shadow_vp
            research["shadow_vp"] = shadow_vp.compare(
                hist_rows, out, min_p=min_p, groups=cfg.get("peer_groups"),
                selector=pcfg.get("selector", "densest"),
                legs_per_side=pcfg.get("legs_per_side", 2))
        except Exception as exc:
            research["shadow_vp"] = {"status": "ERROR", "error": type(exc).__name__}
    return {**research, "now": now.isoformat(timespec="seconds"), "n_names": len(out),
            "longs": longs, "shorts": shorts, "excluded": excluded,
            "pair": pair_of_day(longs, shorts, cfg.get("peer_groups"),
                                pcfg.get("selector", "densest"),
                                pcfg.get("crowded_conf_warn", 3),
                                pcfg.get("legs_per_side", 2)),
            "min_p": min_p, "too_early": too_early,
            # Day-29: every evaluated name's 9:45 print, so the tide can be
            # reconstructed at scoring time (see ledger.append_universe_prints).
            "evaluated": [{"ticker": r["t"], "p945": r["p945"]} for r in out],
            # Read-only inputs for the preregistered factor experiment. Never
            # re-run fitting or substitute these shadow ranks for pair_of_day.
            "factor_candidates": [{k: r.get(k) for k in
                                   ("t", "p_up", "r0", "gap", "vp", "p945")}
                                  for r in out],
            "source": src, "source_note": src_note, "fetch_errors": fetch_errors,
                 "cache_degraded": cache_degraded, "cache_fallbacks": cache_fallbacks,
            "coverage": cov_msg, "training_history": history_diagnostics,
            "late_min": round(late_minutes(now, open_t), 1),
            "stale_after_min": pcfg.get("stale_after_min", 20),
            "spent_drift_pct": pcfg.get("spent_drift_pct", 0.3),
            "max_chase_pct": pcfg.get("max_chase_pct", 0.15),
            "disaster_stop_pct": pcfg.get("disaster_stop_pct", 2.5),
            "entry_window_min": pcfg.get("entry_window_min", 10),
            "legs_per_side": pcfg.get("legs_per_side", 2),
            # Anchor includes a one-minute visibility buffer after the first
            # 15-minute window closes; it is not the signal bar's closing time.
            "ready_at_iso": ready.isoformat(timespec="seconds"),
            "path_stats": path_stats}


def render(res, book=False):
    print("=" * 74)
    print(f"9:45 → CLOSE ENGINE   ({res['now']})   {res['n_names']} names evaluated")
    print("=" * 74)
    if res.get("source"):
        note = f"  [{res['source_note']}]" if res.get("source_note") else ""
        print(f"source: {res['source']}   coverage: {res.get('coverage', 'n/a')}{note}")
    if res.get("clock_error"):
        print("⛔ REFUSING TO PUBLISH — data/clock integrity failure")
        print(f"   {res['clock_error']}")
        print("   No orders, no ledger rows. Fix the clock (or wait for the feed)")
        print("   and re-run. A board priced off the wrong session is not a trade.")
        return
    if res.get("too_early"):
        print(f"⏰ TOO EARLY — the engine needs the full 9:30–9:45 bars COMPLETE.")
        print(f"   Ready at {res.get('ready_at', '09:46')} ET. A run before then reads the")
        print("   in-progress bar as the 9:45 print — an unvalidated trade. REFUSING.")
        return
    if res.get("coverage_fail"):
        # Day-25: a cross-sectional pick from a partial board is a different
        # bet than the one that was validated. No board, no orders.
        print("⛔ INSUFFICIENT DATA COVERAGE — NO BOARD, NO ORDERS TODAY.")
        print(f"   {res['coverage_fail']}")
        print("   This is fail-closed by design: the pair is chosen by comparing names")
        print("   against each other, so a missing name silently changes the bet.")
        return
    print("Horizon: from the 9:45 price to the 4:00 close. Honest expectation: every")
    print("qualified pick is a research candidate; no validated win probability or selector edge.")
    lr = res.get("live_record")
    if lr:
        print(f"LIVE RECORD (no hindsight): all picks {lr['all_hits']}/{lr['all_n']} "
              f"({lr['all_hits']/lr['all_n']*100:.0f}%) · PAIR {lr['pair_hits']}/{lr['pair_n']} · "
              f"last {lr['recent_n']}: {lr['recent_hits']}/{lr['recent_n']}.")
        if lr.get("short_n"):
            import ledger as _l
            for side in ("long", "short"):
                n, h = lr[f"{side}_n"], lr[f"{side}_hits"]
                if not n:
                    continue
                lo, hi = _l.wilson(h, n)
                print(f"  {side + 's':<7} {h}/{n} ({h/n*100:.0f}%)  95% CI "
                      f"{lo*100:.0f}-{hi*100:.0f}% — "
                      f"{'inside' if lo <= 0.5 <= hi else 'OUTSIDE'} a coin flip")
        # Day-42: the record printed here is only as complete as the local
        # ledger file. A stale clone made this line overstate the pair by 4pp.
        try:
            import ledger as _lg, dashboard as _db, datetime as _dt
            _g = _lg.gap_line(_lg.missing_sessions(_lg.load(), _dt.date.today(),
                                                   _db.is_trading_day))
            if _g:
                print(_g)
        except Exception as _e:
            print(f"  (session-gap check unavailable: {type(_e).__name__})")
        if lr["all_n"] >= 30 and lr["all_hits"] / lr["all_n"] < 0.54:
            print("⚠ The live record has NOT yet demonstrated an edge over a coin flip.")
            print("  Trade the printed size or do not trade — the edge, if real, is thin.")
    pair = res.get("pair")
    late = res.get("late_min") or 0
    if late > res.get("stale_after_min", 20) and pair:
        print(f"\n  🕐 LATE RUN — this board reads the 9:45 bar but it is now {late:.0f} min")
        print("  later. The validation enters AT the 9:45 print; drift since then has")
        print("  changed each bet (day-11: a late long was +0.66% past its print while")
        print("  a fresh 10:30 read qualified NO longs). Per-leg drift:")
        for side in ("long", "short"):
            lg = pair[side]
            if lg.get("pick"):
                r = lg["pick"]
                pct, verdict = leg_drift(side.upper(), r["p945"], r["last"],
                                         res.get("spent_drift_pct", 0.3))
                print(f"      {side.upper():<6} {r['t']}: {pct:+.2f}% since the print — {verdict}")
        print("  Treat SPENT legs as NO TRADE. Next time run at 9:46.")
    if pair:
        print("\n" + "═" * 74)
        n_ls = res.get("legs_per_side", 1)
        print(f"THE BOOK — trade these and nothing else "
              f"({'one long + one short' if n_ls == 1 else f'up to {n_ls} per side'}, daily)")
        print("═" * 74)
        for side in ("long", "short"):
            lg = pair[side]
            if lg["status"] == "NONE":
                print(f"  {side.upper():<6}: ⛔ "
                      f"{lg.get('note') or 'no leg on the published board'}")
                continue
            r = lg["pick"]
            # A RESTORED board carries only what was PUBLISHED. `last`, `r0`
            # and `gap` are live intraday measurements that the ledger does not
            # store, and filling them from the fresh run would print today's
            # tape beside yesterday's instruction -- the two-sources mixing
            # this restore exists to stop. Say unavailable instead.
            sided = f"{lg['sided']:.2f}" if lg.get("sided") is not None else "n/a"
            print(f"  {side.upper():<6}: {r['t']}  sided-P {sided}  "
                  f"[estimate: {lg['status']}]  9:45 px {r['p945']:.2f}"
                  + (f"  last {r['last']:.2f}" if r.get("last") is not None
                     else "  last n/a (restored board)"))
            if r.get("r0") is not None and r.get("gap") is not None:
                print(f"          first-15m {r['r0']:+.2f}% · gap {r['gap']:+.2f}% · "
                      f"board rank by P: #{lg.get('rank_by_p', '?')} "
                      "(tie-broken by DENSITY — a CALMNESS sort, not an edge: day-47)")
            else:
                print("          intraday diagnostics not stored on the "
                      "published board — re-read, not a fresh computation")
            stale = late > res.get("stale_after_min", 20)
            if res.get("shadow"):
                # Day-26: PAPER mode. The prediction is still published and
                # scored, but no order line exists to act on. WHY a mode and
                # not a note: a printed share count IS the instruction (day-25)
                # — "paper trade this" written above a BUY line loses.
                print("      📄 SHADOW — paper only. No order, no size. "
                      "The ledger still records this leg.")
            elif stale:
                # Day-11 close: a warning banner NEXT TO a live order line loses
                # — the order line is the instruction, so on a stale board it
                # must not exist at all.
                print("      ⛔ NO ORDER — stale board: the decision price has expired.")
            elif book and r.get("shares") is not None:
                # Day-25: bound is anchored to the DECISION price (p945), never
                # the live price — see fill_bound's docstring.
                bound = fill_bound(side.upper(), r["p945"],
                                   res.get("max_chase_pct", 0.04))
                print(f"      ➤ {'BUY' if side == 'long' else 'SELL SHORT'} {r['shares']} sh "
                      f"@ market now (≈${r['alloc']:,.0f}; a 2% adverse move ≈ −${r['adverse_2pct']:,.0f})")
                if r.get("risk_weighted"):
                    print(f"      sized EQUAL-RISK (trailing vol {r['vol']:.2f}%/day): the legs hold "
                          "different\n      dollar amounts so neither name dominates the book's P&L.")
                print(f"      fill bound: {'≤' if side == 'long' else '≥'} {bound:.2f} — "
                      "past that the edge is spent before entry: NO TRADE")
                # Day-19: TIME bounds the order too — price can wander back
                # inside the bound an hour later, but that is a different,
                # unvalidated bet (a +0.06% winning call became a -0.41% ride
                # via a chased 60.92 fill during the 9:50-10:55 pop).
                ew = res.get("entry_window_min")
                if ew and res.get("ready_at_iso"):
                    # Day-25 (external audit): the window used to start at
                    # RUN time, so a first run at 09:55 minted an order valid
                    # to 10:05 — 20 minutes past the validated print, an
                    # entirely different bet (the day-11 lesson). It is now
                    # anchored to the SIGNAL BAR's availability, so running
                    # late shortens the window instead of extending it.
                    import datetime as _dt
                    t0 = _dt.datetime.fromisoformat(res["ready_at_iso"])
                    tend = t0 + _dt.timedelta(minutes=ew)
                    now_t = _dt.datetime.fromisoformat(res["now"])
                    if now_t >= tend:
                        print(f"      ⛔ ORDER WINDOW CLOSED at {tend.strftime('%H:%M')} ET "
                              f"({(now_t - tend).total_seconds()/60:.0f} min ago) — NO TRADE today.")
                    else:
                        print(f"      order window: until {tend.strftime('%H:%M')} ET "
                              f"({(tend - now_t).total_seconds()/60:.0f} min left, measured from the "
                              "9:45 print) —\n      unfilled by then (or bound broken): NO TRADE today")
                ps = res.get("path_stats")
                if ps:
                    med, worse = ps[side]
                    print(f"      normal swing AGAINST this leg before close: median {med:+.1f}% / "
                          f"worse-quartile {worse:+.1f}% (n={ps['n']} sessions).")
                    print("      A mid-day move of that size is the ROAD, not the verdict — hold to 3:59.")
                dpct = res.get("disaster_stop_pct")
                if dpct:
                    dl_px = disaster_level(side.upper(), r["p945"], dpct)
                    print(f"      disaster line {dl_px:.2f} ({'-' if side == 'long' else '+'}{dpct}% from print): "
                          "beyond it the day is a tail event. Year-tested: exiting")
                    print("      there cost ~nothing in EV and capped the worst leg at -2.6% vs -3.9%.")
                    print("      OPTIONAL circuit-breaker; historical tests use official close, current contract is 3:59.")
            else:
                print(f"      entry ~now · flat by 3:59")
            for x in (lg.get("extra") or []):
                sd = 1 if side == "long" else -1
                px = x.get("last") or x.get("p945")
                bnd = fill_bound(side.upper(), x["p945"], res.get("max_chase_pct", 0.04))
                line = (f"      + {x['t']}  sided-P "
                        f"{(x['p_up'] if side == 'long' else 1 - x['p_up']):.2f}  "
                        f"[{x.get('confidence','?')}]  9:45 px {x['p945']:.2f}")
                if book and x.get("shares") is not None and not stale and not res.get("shadow"):
                    line += (f"\n        ➤ {'BUY' if side == 'long' else 'SELL SHORT'} "
                             f"{x['shares']} sh (≈${x['alloc']:,.0f})  fill bound "
                             f"{'≤' if side == 'long' else '≥'} {bnd:.2f}")
                print(line)
            if lg.get("warning"):
                print(f"      ⚠ {lg['warning']}")
        if pair["long"]["status"] == "NONE" or pair["short"]["status"] == "NONE":
            print("  → One leg is missing: trade the other leg ONLY. A forced leg has no edge.")
            for ln in one_sided_warning(pair).splitlines():
                print(ln)
    for side, picks in (("LONG", res["longs"]), ("SHORT", res["shorts"])):
        print(f"\nCONTEXT — qualified {side}S (sided P ≥ {res['min_p']:.2f}, NOT sized, "
              "logged for learning):")
        if not picks:
            print(f"  ⛔ NO QUALIFIED {side} — do not force one.")
            continue
        for r in picks:
            sided = r["p_up"] if side == "LONG" else 1 - r["p_up"]
            print(f"  {r['t']:<9} P({'up' if side=='LONG' else 'down'}) {sided:.2f}  "
                  f"9:45 px {r['p945']:.2f}  first-15m {r['r0']:+.2f}%  gap {r['gap']:+.2f}%  "
                  f"[{r.get('confidence','?')}]")
    for r in res.get("excluded", []):
        print(f"\n  ⛔ EXCLUDED: {r['t']} — {r['excluded_reason']}")
    if book and res.get("shadow"):
        print("\n  SHADOW MODE: the board above is a PAPER record. It is published and")
        print("  scored identically to a live day, so the ledger keeps accruing toward a")
        print("  decisive sample — but no capital is at risk and no order is implied.")
        print("  Switch back by dropping --shadow. CLOSE NOTHING; there is nothing open.")
    elif book:
        n_ls = res.get("legs_per_side", 1)
        print(f"\n  BOOK MODE: only the printed legs are sized — up to {n_ls} per side,")
        print("  HALF THE BOOK PER SIDE, equal-RISK within a side. More legs SPLIT the")
        print("  same money; they do not add exposure. A missing side leaves its half in")
        print("  cash. The book is ~market-neutral but each leg carries full single-name")
        print("  risk with no intraday stop — sizing IS the risk control.")
        print("  THE SHARE COUNTS ARE THE RISK MODEL: trading a larger size multiplies")
        print("  every loss by the same factor and voids the stated risk numbers")
        print("  (day-13: 4x the printed size turned a ~$425 day into -$1,669).")
        print("  CLOSE EVERY LEG BY 3:59.")
        # Day-24: the temptation to hold a losing pair overnight arrives on the
        # exact days the numbers are worst, so the measurement belongs HERE,
        # next to the order — not in a document nobody opens at 3:50.
        print("\n  HISTORICAL CLOSE VS OVERNIGHT PROXIES (439 legs, walk-forward, per quarter):")
        print("    hold to close : capture +0.094%  hit 54.4%  std 1.09%  worst leg -3.9%")
        print("    hold 1 night  : capture +0.143%  hit 53.4%  std 2.07%  worst leg -8.8%")
        print("  One night nearly DOUBLES volatility and worsens the tail 2.3x. At 5")
        print("  days longs made +0.62% while shorts made -0.39% — the multi-day gain")
        print("  is market drift, not signal: this engine's edge lasts ONE session.")
        print("  A held SHORT additionally pays borrow and carries open-ended gap")
        print("  risk, and this tool has NO earnings/dividend/news feed to price it.")
        # Day-36: the symmetric question — "why not exit EARLIER?" — used to
        # have no answer here at all. The exit time was inherited, never
        # chosen, which made it the largest untested parameter in the strategy.
        print("\n  WHY NOT EARLIER EITHER (944 legs / 288 sessions, validate_exit.py):")
        print("    11:30 -0.020%  12:30 -0.008%  13:30 +0.007%  15:30 -0.004%  close -0.004%")
        print("  The whole curve is flat inside 0.02% — best-vs-close is +0.011% against")
        print("  a 1-se bar of 0.025%. Correlation between the move so far and the rest")
        print("  of the day is ~0 at EVERY exit, so the tape does not hand back what it")
        print("  gave: there is no peak to exit at. Early exits that look good in small")
        print("  samples are one bad half-hour, not a decay curve — and a 0.03-0.06%")
        print("  'edge' is under the round-trip cost anyway.")
    print("\n  Research candidates: old 52-56% claims were superseded (see module history —")
    print("  the 68% selector claim did not survive a window roll). The ledger's PAIR")
    print("  line is the arbiter. No 5-minute outlooks — this is close-horizon only.")


def _make_output_safe() -> None:
    """Windows console default is cp1252, which raises UnicodeEncodeError on the
    arrows/box-drawing this report prints — the DAILY ENTRY POINT crashed
    outright on Windows unless PYTHONUTF8=1 was set (day-25, external audit).
    Reconfigure to UTF-8 where supported, and fall back to a replacing writer
    so the report degrades to visible placeholders instead of dying mid-order."""
    import io
    import sys as _sys
    for name in ("stdout", "stderr"):
        stream = getattr(_sys, name, None)
        if stream is None:
            continue
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            try:
                setattr(_sys, name, io.TextIOWrapper(
                    stream.buffer, encoding="utf-8", errors="replace", line_buffering=True))
            except Exception as exc:
                __import__('logging').getLogger(__name__).warning('Console encoding fallback unavailable: %s', type(exc).__name__)


def main(argv=None):
    _make_output_safe()
    p = argparse.ArgumentParser(description="9:45-to-close prediction engine")
    p.add_argument("--config", default="config.yaml")
    p.add_argument("--workers", type=int, default=None,
                   help="fetch workers (default: up to 24 with prepared Yahoo cache, otherwise 8)")
    p.add_argument("--book", action="store_true",
                   help="once-daily workflow: exact share counts, enter at market now, flat by 3:59")
    p.add_argument("--html", metavar="PATH",
                   help="also write the visual board to PATH. Rendered from the "
                        "same result object the terminal prints, so the two can "
                        "never disagree.")
    p.add_argument("--shadow", action="store_true",
                   help="PAPER mode: publish and score the board exactly as usual, "
                        "but print NO order lines and NO share counts. The ledger "
                        "keeps accruing toward a decisive n with no money at risk.")
    args = p.parse_args(argv)
    cfg = load_config(args.config)
    res = run(cfg, args.workers)
    res["shadow"] = bool(args.shadow)
    # Accountability header: the tool faces its own live record every morning.
    try:
        import ledger
        res["live_record"] = ledger.live_summary(ledger.load())
    except Exception:
        res["live_record"] = None
    if args.book:
        st = publish(res, cfg)
        for e in st["errors"]:
            print(f"\n  ⚠ {e}")
        if st["already"]:
            # DAY-25: a re-run must not print fresh order lines for a REVISED
            # board. A printed order line IS the instruction; the disclaimer
            # above it loses.
            date = res["now"][:10]
            print(f"\n  [ledger: {date} already published — this re-run is "
                  "informational ONLY; the first board of the day stands.")
            print("   Order lines are SUPPRESSED: the published board is the "
                  "only tradeable one.]")
            render(res, book=False)
            _write_html(res, args, book=False)
            return
        if st["picks"]:
            print(f"\n  [ledger: {st['picks']} picks recorded for "
                  f"{res['now'][:10]} ({st['pair']} pair / "
                  f"{st['picks'] - st['pair']} board) — score after close with "
                  "`python ledger.py --score`]")
    render(res, book=args.book)
    _write_html(res, args, book=args.book)


def _restore_published(res: dict, pair_picks: list, todays: list,
                       book_cap: float) -> tuple:
    """Replace the displayed pair with the one the board actually PUBLISHED.

    DAY-81, SECOND PASS. The first version patched published SHARE COUNTS onto
    whatever the fresh run had picked, which fixed the sizes and left the names
    wrong. Run at 10:40 the engine published SHORT CP.TO; run again at 10:43 it
    picked SHORT RY.TO, and the page printed RY.TO -- a name the ledger will
    never score, because the board is written once and RY.TO is not on it.

    The 9:46 board IS the instruction. Everything about it is fixed at publish:
    the names, the sides, the sizes. A later run reads it back; it does not get
    a vote. So the pair structure is rebuilt from the ledger rows and the fresh
    computation is discarded for display purposes.

    Where a row cannot be restored the size is CLEARED rather than left as the
    re-computation -- a blank is honest, a silently different number is not.

    `shares` and `leg` are stored from day-81 on. Older boards carry only
    `weight`: the ALLOCATION is exact (weight x book_cap) but the share count is
    not, because the original divisor was the live price at publish and is
    gone, and the primary leg is inferred from ledger order. Those say so.
    """
    rows = [r for r in todays if r.get("role") == "pair"]
    if not rows:
        return False, "no pair legs on the published board"
    approx = any(not (r.get("shares") or "").strip() for r in rows)
    inferred = any(not (r.get("leg") or "").strip() for r in rows)

    by_side: dict = {}
    for r in rows:
        by_side.setdefault((r.get("side") or "").upper(), []).append(r)

    rebuilt: dict = {}
    for side, key in (("LONG", "long"), ("SHORT", "short")):
        legs = by_side.get(side) or []
        if not legs:
            rebuilt[key] = {"status": "NONE", "pick": None, "extra": []}
            continue
        # Explicit when stored; otherwise the first row for the side, which is
        # publish order and was the top-ranked name.
        prim = next((r for r in legs if (r.get("leg") or "") == "primary"),
                    legs[0])
        made = []
        for r in legs:
            try:
                w = float(r.get("weight") or 0) or None
            except ValueError:
                w = None
            sh = (r.get("shares") or "").strip()
            p945 = float(r.get("p945") or 0) or None
            alloc = round(w * book_cap) if w else None
            if sh:
                shares = int(sh)
            elif w and p945:
                shares = int(w * book_cap // p945)
            else:
                shares = None
            made.append({"t": r["ticker"], "p945": p945, "shares": shares,
                         "alloc": alloc, "confidence": r.get("confidence"),
                         "restored": True})
        pick = next(m for m, r in zip(made, legs) if r is prim)
        rebuilt[key] = {"status": "OK", "pick": pick,
                        "extra": [m for m in made if m is not pick],
                        "sided": float(prim.get("p_sided") or 0) or None}
    res["pair"] = rebuilt
    # Keep the caller's list pointing at what is now displayed.
    pair_picks[:] = [rebuilt[k]["pick"] for k in ("long", "short")
                     if rebuilt[k].get("pick")]

    if approx and inferred:
        return True, ("board predates day-81: sizes re-derived from the "
                      "published allocation (±1 sh) and the primary leg "
                      "inferred from ledger order")
    if approx:
        return True, "board predates day-81: sizes re-derived (±1 sh)"
    return True, "restored exactly from the published board"


def publish(res: dict, cfg: dict, assessed_costs=None) -> dict:
    """Size the pair and write the day's permanent record. ONE publish path.

    DAY-59. This was inline in `main()`, which was fine while `--book` was the
    only caller. `brief.py` then began calling `run()` directly to render the
    morning page — and a brief wired to replace the old command would have
    printed a board while writing NOTHING to the ledger. The learning record
    would have stopped accruing silently on the day the new report shipped,
    which is the day-29 and day-42 failure mode exactly: a thing that looks
    right and quietly records nothing.

    Extracted rather than copied, deliberately. Two implementations of the
    publish path would drift, and the one that drifts is the one holding the
    only evidence this system has about itself.

    Returns a status dict; the caller decides what to print. `already` means
    the publish-once guard fired (day-18: a re-run minutes later sees REVISED
    early bars and would produce a DIFFERENT board — the first board of the day
    is the publication, and later runs must never add or alter rows).
    """
    import ledger
    rcfg = cfg.get("risk", {})
    pcfg = cfg.get("pair") or {}
    out = {"already": False, "picks": 0, "pair": 0, "prints": 0, "errors": [],
           "not_trading": False}

    # CLOCK/DATA MISMATCH — fail closed on the WRITE path (day-93).
    # run() already refuses, but publish() is callable independently and is the
    # only thing that writes. A guard that lives only in the caller is not a
    # guard on the record.
    if res.get("clock_error"):
        out["clock_error"] = res["clock_error"]
        out["errors"].append(
            f"NOTHING PUBLISHED — {res['clock_error']}")
        return out

    # NON-TRADING DAY — fail closed on the WRITE path (rule 2).
    #
    # `too_early` guards the clock but nothing guarded the calendar, so on a
    # holiday this would fetch stale quotes, build a board and write it into
    # the permanent record dated a day that never traded. Those rows can never
    # be scored -- there is no close to score them against -- so they would sit
    # in the ledger forever as unresolvable picks, and `missing_sessions`
    # would keep reporting a gap that cannot be filled.
    #
    # Found before 2026-09-07, which is Labour Day: TSX and NYSE both shut.
    try:
        import datetime as _dt

        import dashboard as _db
        _day = _dt.date.fromisoformat(str(res.get("now", ""))[:10])
        if not _db.is_trading_day(_day):
            out["not_trading"] = True
            out["errors"].append(
                f"{_day} ({_day:%A}) is NOT a trading day — the exchange is "
                f"closed. Nothing was published: a board built from stale "
                f"quotes and dated a day that never traded could never be "
                f"scored. Re-run on the next session.")
            return out
    except Exception as _e:                      # noqa: BLE001 — reported
        out["errors"].append(
            f"trading-day check unavailable ({type(_e).__name__}) — publication refused")
        return out

    pair = res.get("pair") or {}
    pair_picks = []
    for side in ("long", "short"):
        lg = pair.get(side) or {}
        prim = [lg["pick"]] if lg.get("pick") else []
        for i, r in enumerate(prim + (lg.get("extra") or [])):
            r["side_hint"] = side.upper()
            # Which name the board INSTRUCTED, versus the leg that splits the
            # same half. A re-read cannot reconstruct the order without it.
            r["leg_hint"] = "primary" if (prim and i == 0) else "extra"
            pair_picks.append(r)
    allocate_book(pair_picks, rcfg.get("account_equity", 0),
                  rcfg.get("max_position_pct", 50),
                  risk_weight=pcfg.get("risk_weight", True),
                  weight_cap=pcfg.get("weight_cap", 0.35))
    res["_allocation_done"] = True
    out["pair"] = len(pair_picks)

    picks = res["longs"] + res["shorts"]
    if res.get("too_early") or res.get("coverage_fail"):
        return out
    date = res["now"][:10]
    book_cap = (rcfg.get("account_equity", 0)
                * rcfg.get("max_position_pct", 50) / 100.0)
    todays = [r for r in ledger.load() if r["date"] == date]
    if todays:
        out["already"] = True
        # RESTORE THE PUBLISHED BOARD instead of showing the re-computation.
        #
        # DAY-81. `allocate_book` above sizes off `r.get("last") or p945` -- the
        # LIVE price -- and it runs before this guard, so every re-read re-sized
        # the board against the current tape while the report printed "share
        # counts shown are from that board, not a re-computation." SU.TO was
        # published at 135 shares and read back at 136 forty minutes later. The
        # note was false, and a reader acting on the later number would have
        # traded a size the ledger does not score.
        out["restored"], out["restore_note"] = _restore_published(
            res, pair_picks, todays, book_cap)
        return out

    # A previous, fully evaluated zero-pick board is also final. Never
    # append selections from a later run to its already recorded prices.
    if any(r.get("date") == date for r in ledger.load_prints()):
        out["already"] = True
        return out
    if (cfg.get("shadow_vp") is True and res["now"][11:16] == "09:46"
            and (res.get("shadow_vp") or {}).get("status") == "OK"):
        try:
            import shadow_vp
            out["shadow_vp_logged"] = shadow_vp.log(res["shadow_vp"], date)
        except Exception as exc:
            out["shadow_vp_error"] = type(exc).__name__
    if not picks:
        evaluated = res.get("evaluated") or []
        if evaluated and res["now"][11:16] == "09:46":
            try:
                out["prints"] = ledger.append_universe_prints(evaluated, date)
            except Exception as exc:
                out["errors"].append(f"Universe prices could not be saved ({type(exc).__name__})")
        return out

    # MEASURE THE SPREAD AT PUBLISH, because it cannot be recovered later
    # (ACCURACY.md §2). Without this, net-of-cost accuracy over the record is
    # uncomputable and every reported hit rate stays gross of a cost that is
    # paid with certainty. Never fatal: a leg with no quote stores blank and is
    # excluded from the net figure rather than defaulting to zero cost.
    # EVERY QUALIFIED NAME, not just the ones the book took. Day-82's H2 asks
    # what SELECTION costs in spread: the chosen leg's spread minus the
    # cheapest qualified alternative's. Measuring only the chosen legs -- which
    # is what this did from day-82 to day-88 -- means the question can never be
    # answered no matter how many sessions accrue. It is one wider quote call,
    # and it is the difference between a study that resolves and one that does
    # not. A name with no quote still stores blank, never zero (rule 2).
    try:
        import cost as _cost
        _all = pair_picks + [r for r in (res["longs"] + res["shorts"])
                             if id(r) not in {id(x) for x in pair_picks}]
        if assessed_costs is None:
            assessed_costs = _cost.assess([{"ticker": p["t"], "shares": p.get("shares"),
                                           "price": p.get("p945")} for p in _all if p.get("t")])
        _sp = {r["ticker"]: (r.get("cost") or {}).get("bps") for r in assessed_costs}
        for p in _all:
            p["spread_bps"] = _sp.get(p.get("t"))
    except Exception as e:
        out["errors"].append(
            f"spread NOT measured ({type(e).__name__}: {e}) — net-of-cost "
            "accuracy is unavailable for this session's legs")

    pair_ids = {id(r) for r in pair_picks}
    lrows = [{"ticker": r["t"],
              "side": "LONG" if r["p_up"] >= 0.5 else "SHORT",
              "p_sided": r["p_up"] if r["p_up"] >= 0.5 else 1 - r["p_up"],
              "confidence": r.get("confidence", "n/a"),
              "p945": r["p945"],
              "role": "pair" if id(r) in pair_ids else "board",
              "leg": (r.get("leg_hint", "") if id(r) in pair_ids else ""),
              # Stored for BOARD rows too (day-88): without the alternatives'
              # spreads, day-82's H2 -- what selection costs in spread -- is
              # not computable from this ledger at any sample size.
              "spread_bps": r.get("spread_bps"),
              "weight": ((r.get("alloc") or 0) / book_cap
                         if (id(r) in pair_ids and book_cap) else None),
              # Stored so a re-read can show THIS board rather than a fresh
              # one sized against a price that has since moved (day-81).
              "shares": (r.get("shares") if id(r) in pair_ids else None)}
             for r in picks]
    try:
        out["prints"] = ledger.append_universe_prints(res.get("evaluated") or [],
                                                      date)
    except Exception as e:
        out["errors"].append(f"universe prints NOT saved ({type(e).__name__}: {e})"
                             " — relative capture is lost for this session")
    out["picks"] = ledger.append_picks(lrows, date)
    return out


def _write_html(res: dict, args, book: bool) -> None:
    """Emit the visual board, if asked. Never raises into the trading path.

    A rendering bug must not be able to take down the 9:46 run: the terminal
    report has already printed by the time this is called, and that report is
    the instruction. Failures are reported and swallowed HERE and nowhere else
    — see the day-29 rule against bare excepts.
    """
    if not getattr(args, "html", None):
        return
    try:
        import report_html
        line = ""
        try:
            import ledger
            rows = ledger.load()
            line = ledger.decisive_line([r for r in rows if r.get("role") == "pair"])
            line = line.split(":", 1)[1].strip() if ":" in line else line
        except Exception as exc:
            line = 'Record unavailable: ' + type(exc).__name__
        with open(args.html, "w", encoding="utf-8") as fh:
            fh.write(report_html.render_html(res, book=book, record_line=line))
        print(f"\n  [visual board written to {args.html}]")
    except Exception as e:
        print(f"\n  ⚠ visual board NOT written ({type(e).__name__}: {e}) — "
              "the terminal report above is unaffected and stands.")


if __name__ == "__main__":
    main()
