# PREREGISTER day-163d: two FMP checks on the news desk's calls (owner, 2026-12-16)

Registered on 2026-12-16 at 23:05 ET (bb84e3e; this line first said "about 23:20 ET",
corrected before the look), before any outcome of the calls below is read under
these splits.
`fmp_checks.py` and `tests/test_fmp_checks.py` (32 tests) are committed with it.
`--count` reads FMP's earnings rows and pre-market bars only (inputs: no return
after the open). `--run` takes the one look, writes `data/fmp_checks_day163d.json`
and refuses a second.

## Why

* **The owner, 2026-12-16,** after the website's own top-two test: "what else can
  we leverage FMP feed for to test improving the accuracy of top two picks?"
* **Proposed the same evening:** (1) FMP's earnings expectations on results
  releases; (2) the New York pre-market as a check on calls on names that also
  trade in New York. **The owner: "yes".**
* **What they trade:** the trade list (day-163), the news desk research arm's
  flagged calls, entered after the 09:48 email (from 12-17 also at 09:31) and
  left at 15:55.

## Seen before writing this, said plainly

* **The record says the open prices a release.**
  * Day-122: the model calls the overnight gap a release causes (t = 2.7) and
    nothing after 09:45.
  * Day-125: analyst changes are priced by the open.
  * Day-151 (#66): by 08:15 the US pre-market has traded the release.
* **Earnings surprises on this list.**
  * Day-135b: since 2012, an EPS surprise carries nothing after the event on
    dates the volume confirms (+0.019%, t = 0.13).
  * Day-138: following the previous surprise was null (E2); following the
    peers' was underpowered (E3).
  * Day-148b: the surprise's sign matched the report day's reaction 61% of the
    time, on a day chosen with hindsight.
  * Day-149: FMP's Toronto and New York revenue estimates of one company agree
    on the surprise on 269 of 606 quarters.
* **Day-163c:** the flag out of sample was UNDERPOWERED with its estimate near
  zero.
* **Not computed before:** no split of these calls by an EPS surprise or by the
  New York pre-market.
* **FMP's earnings rows, read before writing (inputs only).**
  * The Toronto row is usually the New York row in Canadian dollars: BMO on
    12-02 reads 3.74 against 3.73 on one and 2.67 against 2.66 on the other.
  * It is not always: CP's July quarter reads a beat on the Toronto row (1.27
    against 1.24) and a miss on the New York row (0.816 against 0.874).
* **The release titles, read before writing (titles only).**
  * A loose results rule caught date notices ("BCE Q3 2026 results to be
    announced November 5"), meeting results and dividend notices.
  * The rule below leaves them out, and FMP's report must be dated inside the
    release's own window.

## The populations

* **L, live:** the 09:32 read (arm `full`), 2026-10-02 → 12-16.
  * One call per name and session (the ledger's first row), scored (`w945`).
  * A closed takeover is left out (`news_desk.deal_closed`).
  * 319 calls over 50 sessions.
* **O, out of sample:** day-163c's July–September replay
  (`data/tradelist_day163c_calls.json`).
  * The three pinned reads (A1–A3) of every event that is not a closed
    takeover, each weighted a third.
  * 415 events over 63 sessions.

## The definitions (inputs only)

* **A results event.** One of the event's releases (the newest three in its
  window, as the desk read them) qualifies.
  * Its title has "results", "earnings" or "quarter / quarterly / annual /
    interim report".
  * Its title has none of a notice's words:
    * date(s), timing, notice, advisory, invitation;
    * conference call, webcast, meeting, voting, vote, election;
    * "to report / release / announce / issue / host / hold / discuss /
      present";
    * "to be announced / released / reported / issued";
    * "will report / release / announce / issue / host / hold".
* **The surprise.**
  * FMP's `earnings` row dated inside the session's window (the prior weekday
    through the session), with `epsActual` posted.
  * +1 when the actual is above the estimate, −1 below. Met exactly, or no
    estimate: no surprise.
  * The Toronto row first; the New York row only when the Toronto row has none.
* **The rows' agreement** (counted on L and on O's first read, each event
  once):
  * Where both rows carry a surprise, their signs must agree on at least 75% of
    events, when 10 or more carry both.
  * Otherwise H1a and H1b read DATA_UNRELIABLE.
  * Counted: 24 agree, 3 differ (89%).
* **The New York pre-market move.**
  * For a name with a New York listing of the same ISIN (day-163c's map,
    `twins_all.json`: 41 of the 119 names).
  * FMP's one-minute extended-hours bars on the session, 04:00 to 09:30 ET: the
    last bar's close against the listing's prior regular close (FMP's daily
    bars).
  * Minus SPY's same move, signed by the call's side.
  * The last bar must end after the event's newest release; otherwise the move
    is not measured. A move of exactly 0 is left out.

## The hypotheses

* **H1a:** on results events, the calls that agree with the surprise (LONG a
  beat, SHORT a miss) minus those that do not.
* **H1b:** on results events, the surprise's own side, whatever the desk said.
  Each event once, weight 1 in both samples.
* **H2:** among calls with a New York pre-market move, those the move went
  their way minus those it went against.

## The measure

* **Judged:** 09:45 → close against XIU (`w945`).
  * L: the ledger's own value.
  * O: day-163c's cached five-minute bars, by `tradelist_replay.outcomes`.
* **Beside it, never judged:**
  * 09:31 → close against XIU, from one-minute bars;
  * the flagged calls alone;
  * pre-market moves of 1% or more;
  * results events against the other calls.

## The statistics

* **H1a, H2:** the weighted difference of means by WLS, with session-clustered
  CR1 errors. Weights: 1 on L, a third on each O read.
* **H1b:** the weighted mean, clustered by session.
* **Placebo,** 10,000 draws at seed 1634, one-sided in the estimate's
  direction:
  * H1a and H2: the group labels permuted within each session;
  * H1b: each session's sum sign-flipped.
* **Halves:** each sample's sessions are split at its own median. The two
  earlier halves are pooled against the two later halves.

## The bar (fixed now)

1. **TOO_FEW:** fewer than 10 rows in either group (H1b: fewer than 10
   events), or fewer than 10 sessions. Left out of Holm.
2. **UNDERPOWERED, read first:** a planted 0.50% (H1a, H2) or 0.25% (H1b) shows
   at t < 3 (the planted effect over the standard error).
3. **DATA_UNRELIABLE** (H1a and H1b only): the rows' agreement above fails.
4. **PROPOSE:** all of these hold, with a positive estimate:
   * Holm over the three at α = 0.05 (two-sided, from t) rejects it;
   * the placebo p is under 0.05;
   * both halves and both samples share the estimate's sign.
5. **REVERSES:** the same with a negative estimate.
6. **NOT_SHOWN:** anything else.

## What follows

* **Nothing live changes from this run.**
* **H1a PROPOSE:** proposed to the owner, a ⚠ line on a trade-list call that
  disagrees with FMP's surprise.
  * First checked: whether FMP posts the actual by 09:31. It had not posted
    BNS's EPS by the evening of 12-02.
* **H1b PROPOSE:** a results-day list siding with FMP's surprise, registered
  forward first.
* **H2 PROPOSE:** proposed to the owner, a ⚠ line in the 09:31 and 09:48
  emails on a cross-listed call New York's pre-market moved against.
* **REVERSES:** the owner is told.
* **Rejection #82:** each hypothesis that does not read PROPOSE, one number for
  the family (as #80 was).

## Expected, before the look

* **The counts** (`--count`, inputs only):

  | Test | Live | Out of sample (weighted) |
  |---|---|---|
  | H1a | 36 calls (19 agree, 17 not), 17 sessions | 57 events: 41.3 agree, 15.7 not, 16 sessions |
  | H1b | 36 events | 57 events |
  | H2 | 92 calls (50 with, 42 against), 38 sessions | 155 (81.3 with, 73.7 against), 55 sessions |

  * The surprise came from the Toronto row on 92 events and the New York row on
    one.
  * Not measured on H2 (each event once): 52 had no pre-market trade, 23 none
    after the release.
* **What to expect.**
  * At these sizes a planted 0.50% between groups is unlikely to show at
    t ≥ 3: expect UNDERPOWERED on all three.
  * The record says the open prices what a release says: expect no effect after
    09:45.
  * The wire archive begins in July 2026, so there is no earlier quarter to
    replay. A larger sample can only come forward.
