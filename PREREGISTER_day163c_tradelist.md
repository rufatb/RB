# PREREGISTER day-163c: the trade list out of sample, and four ways to raise its hit rate (owner, 2026-12-16)

Registered on 2026-12-16 at 21:41 ET (92dce47; this time corrected after the one
look, the line first said "about 22:30 ET"), before any answer below exists and
before any return of the July–September population is read under the flag.
`tradelist_replay.py` is committed with this file. Its `--ask` step pins the
answers in `data/tradelist_day163c_calls.json`, which is committed before
`--run` reads a single price. `--run` takes the one look and refuses a second.

## Why

* **The owner, 2026-12-16:** "what other improvements would you do to better our
  picks every morning from a hit or miss perspective and backtest it".
* **What they trade.** They trade the trade list (day-163): the news desk
  research arm's flagged calls (day-160: marked material, own confidence 0.60 or
  more). They enter after the 09:48 email and leave at 15:55.
* **The flag was chosen on the record it describes** (10-02 → 12-07):
  * in sample, 89 of 150 right, +0.64% a call (09:45 → close against XIU);
  * the rest, 77 of 169 right, −0.28%;
  * forward from 12-09, 16 of 23 right.

  Before any change to the list is proposed, the list itself needs a test on
  sessions it was not chosen on.

## Seen before writing this, said plainly

**The live record** (descriptive; deal-closed releases left out):

* **Two more asks of the same question.** Each morning the question is asked
  twice more: at 09:20 by the pre-open arm (the same input), and at 09:32 by the
  HEADLINE arm (titles only). Neither was used to choose the flag. With the flag
  applied, 09:45 → close against XIU:

  | Ask | Flagged | Rest |
  |---|---|---|
  | Pre-open, from 10-27 | 61 of 118 right, +0.18% | −0.17% |
  | HEADLINE | 86 of 157 right, +0.34% | −0.06% |
  | FULL, same span as pre-open | 71 of 120 right, +0.64% | — |

* **The two asks disagree often.** On the 225 events both the FULL and the
  pre-open arms answered:
  * they took the same side on 173 (77%);
  * they agreed on the flag on 179 (80%).

  The same question on the same text changes about one side in four.
* **From the open** (open → close against XIU):
  * FULL flagged, +1.00% (98 of 150 right);
  * pre-open flagged, +0.43% (68 of 118 right).

  So the open → 09:45 stretch went the flagged calls' way in both arms, by
  about +0.25% to +0.36%.
* **US listing.** Computed on 12-16 with the 81-name map of `data/us_twins.json`:
  * flagged calls on New York-listed names, +0.24% (23 of 46 right);
  * the rest, +0.88% (65 of 100 right).

  That map leaves out names beyond the 150-name list, so those were counted as
  TSX-only.
* **Held five sessions:** flagged +0.11% (63 of 129 right).
* **By the text the arm read:**
  * release bodies, to 11-03: flagged +0.77% (28 of 45 right);
  * titles and FMP copies, from 11-04: flagged +0.58% (61 of 105 right).

**Known from day-122, on this very population** (full bodies, 09:45 → close
against XIU):

| Calls | n | Right | Mean |
|---|---:|---:|---:|
| Material | 256 | 129 | +0.04% |
| Confidence ≥ 0.60 | 222 | 123 | +0.06% |

On those, open → 09:45 was about nothing. The flag itself, both conditions
together, was never computed there, and the answers were not kept.

**What I expect:** that the flag holds only weakly, or not at all, out of
sample. The re-asks above show about a third to a half of its in-sample
separation, and day-122's two legs were flat.

## The population (out of sample: sessions 2026-07-02 → 2026-10-01)

* **The events.** For each TSX session (Civic Holiday 08-03 and Labour Day 09-07
  are not sessions), `news_desk.events` with day-122's rule:
  * the release's first lead symbol;
  * a CAD equity;
  * at least 21 prior sessions;
  * a last close of C$2 or more;
  * 20-session traded value of C$3M or more;
  * a bar on the session.

  The liquidity filter reads Yahoo's daily bars over one year: the live six
  months no longer reach July.
* **Left out, as live:** a call whose newest release says the issuer's own
  takeover has closed (`news_desk.deal_closed`).
* **The count, before any answer or price** (`tradelist_replay.py --count`):
  415 events on 63 of 64 sessions, 104 names, none deal-closed.
  * **Excluded:**
    * traded value under C$3M a day, 279;
    * price under C$2, 68;
    * fewer than 21 prior sessions, 43;
    * not quoted in CAD, 13;
    * not an equity, 9;
    * no daily bars from Yahoo now, 6.
  * Day-122 counted 420. The six with no bars are likely names delisted since;
    they are left out and said.
  * FMP holds a copy of 97 of the 441 releases (87 events); the other 344 go
    with the title alone.

## The input: what the live FULL arm reads now

* **FMP's copy when it holds one.** The release's title, and FMP's copy of the
  same release, matched by `news_edition.fmp_issuer_text`'s own rule:
  * the US twin's symbol from `data/us_twins.json`;
  * the same address or the same normalized title;
  * published within five minutes;
  * 300 characters or more, cut at 3,000.
* **Otherwise the title alone.**
* **The one difference from live:** FMP's rows are fetched for the window's
  dates, not its latest 15.
* **newswire.ca is not asked.** It refuses this host, and its bot challenge is
  never bypassed.

## The asks

* **The question.** `news_desk.answer(events, 'full', texts)`: day-122's
  prompt byte for byte.
  * `deepseek-v4-pro`, thinking disabled, JSON, batches of 12;
  * a lost item is asked once more (day-158).
* **Three asks.** Every session is asked three times independently (A1, A2,
  A3), at the provider's default sampling, as live.
* **Pinned before any price is read.** The answers go to
  `data/tradelist_day163c_calls.json` before any outcome is computed.
* **The contamination probe** (day-122's). The closing prices of 12 events are
  asked. The run is VOID if the median miss is under 2%.

## Outcomes

FMP five-minute bars, ET, labelled by the bar's start. The market is XIU.TO.
Each outcome is the stock's return minus XIU's, signed by the call's side:

| Name | From | To |
|---|---|---|
| `w945` (the ledger's yardstick) | close of the 09:40 bar | close of the 15:55 bar |
| `w_open` (open → 09:45) | open of the 09:30 bar | close of the 09:40 bar |
| `w_noon` | close of the 09:40 bar | close of the 11:55 bar |
| `w_pm` (12:00 → the close) | close of the 11:55 bar | close of the 15:55 bar |

* The raw return, without XIU, goes beside each.
* A call missing a bar a measure needs is dropped from that measure and
  counted.
* **The live record** (in sample, 2026-10-02 → 2026-12-16) is measured the
  same way. It covers the FULL arm's scored calls, one per name and session,
  with the pre-open arm (from 10-27) for H1's live check.

## The hypotheses

* **Flagged** means material, own confidence 0.60 or more, and not deal-closed
  (`news_desk.clears_bar`).
* **A1-flagged** means flagged on the first ask. That is the list as it runs
  live: one ask.

### H0: does the flag hold out of sample?

**The statistic.** On A1, per session with at least one flagged and one
unflagged scored call: the flagged calls' mean `w945` minus the rest's. Over
sessions: the mean, with t = mean / (sd / √n).

**The verdict:**

* **HELD** needs all of:
  * t ≥ 2.0;
  * a sign-flip placebo p < 0.05: 10,000 draws at seed 163, each session's
    difference flipped at random, one-sided;
  * both halves of the sessions, by date, positive;
  * the flagged calls' own mean, clustered by session, above the 0.13% round
    trip.
* **NOT_HELD:** the mean is 0 or less, or the flagged calls' own mean is 0 or
  less.
* **WEAK:** anything else.
* **UNDERPOWERED:** a planted 0.50% a session shows below t = 3 (0.50 / se).
  It is read first: a test that cannot see 0.50% says neither HELD nor
  NOT_HELD.

**Beside it** (descriptive): the same statistic on A2 alone, on A3 alone, and on
the majority of three (flagged when two of the three asks flag the same side).

A t of 2, not day-160's 3, because this is one frozen rule tested once on new
sessions, not a rule chosen from several. Day-160's forward test keeps its own
bar and runs on unchanged.

### H1–H4: four ways to raise the list's hit rate

All four are computed on the A1-flagged calls.

| | The change | The statistic | Its improvement | The live check (in sample, sign only) |
|---|---|---|---|---|
| **H1** | Trade a flagged call only when a second ask flags the same side | Confirmed minus unconfirmed `w945` (confirmed: A2 flags the same side) | positive | From 10-27: FULL-flagged calls the pre-open ask flagged on the same side, against those it did not (both answered) |
| **H2** | Enter at the open, from the 09:20 pre-open ask | The flagged calls' `w_open` | positive | The FULL-flagged calls' `w_open` |
| **H3** | Trade only names with no US listing | No-US-listing minus US-listed `w945` | positive | The same on the FULL-flagged calls |
| **H4** | Leave at 12:00 instead of 15:55 | The flagged calls' `w_pm` | negative | The FULL-flagged calls' `w_pm` |

* **The rationale:**
  * H1: the measured disagreement between two asks.
  * H2: a news move still being priced in its first fifteen minutes.
  * H3: a New York listing trades the news from 04:00, a TSX-only name only
    from 09:30.
  * H4: a news move that spends itself by midday.
* **How each is estimated.**
  * H1 and H3: a difference of means by OLS, with session-clustered (CR1)
    errors.
  * H2 and H4: a mean clustered by session.
* **The listing for H3.** The same ISIN on NYSE, NASDAQ or AMEX
  (`us_preopen.build_twins`), read on 12-16 over every name in both records. A
  name FMP cannot answer for is counted and left out.
* **H2's caveat.** The 09:20 ask misses releases from 09:20 to 09:30. The replay
  asks with them, as the 09:32 research arm does.

### The bar for H1–H4

* **Holm–Bonferroni** over the four two-sided p values (normal, from the
  clustered t), family α = 0.05.
* **And all of:**
  * a placebo p < 0.05, one-sided in the estimate's direction. For H1 and H3
    the labels are shuffled within sessions; for H2 and H4 each session's
    values are sign-flipped together. 10,000 draws at seed 163;
  * both halves of the sessions with the estimate's sign;
  * the live check's estimate with the same sign.
* **The verdicts:**
  * **PROPOSE:** all of the above, in the improvement's direction;
  * **REVERSES:** all of the above, in the other direction. The owner is told
    the change would have hurt;
  * **NOT_SHOWN:** otherwise;
  * **UNDERPOWERED:** a planted effect shows below t = 3 (0.50% for H1 and H3,
    0.25% for H2 and H4).
* **UNDERPOWERED is read first**, as in H0.
* **H1 counts only flagged calls A2 answered.** A call A2 lost is left out and
  counted.
* **H1–H4 are judged whatever H0 reads.** A refinement can matter even if the
  flag alone does not hold, and both are told.

## Beside the verdicts (descriptive, never a verdict)

* The share right, the hit rate the owner asked about, for every list, from
  09:45, from the open and to noon. The raw return goes beside each.
* LONG against SHORT.
* FMP text against title only.
* How often the three asks agree on the side and on the flag.

## What it changes

**Nothing live.**

* A PROPOSE goes to the owner as a proposal.
* H0's result is told to the owner, whatever it reads.
* The day-160 forward test, the trade list and its email run on unchanged.

## Cost

* **DeepSeek:** three asks of about 40 requests, roughly $0.30–0.60 (balance
  $9.32 on 12-16).
* **FMP:** about 1,100 calls on the Premium plan.
* **No OpenRouter.** `--run` makes no model call.

## Amendment 1: the open entry, judged forward (registered 2026-12-16 after the one look, before 2026-12-17)

**Why.** The one look (`AUDIT_day163c_tradelist.md`) left H2 UNDERPOWERED as
registered:

* the flagged calls' open → 09:45 stretch was +0.45% a call (t = 3.35) on the
  registered read;
* it was +0.23% and +0.10% on the two re-reads;
* it was +0.44% (t = 2.95) on the live record.

It is the one lead in either period. The 09:20 pre-open read already records
both windows every morning, so it is judged forward at no cost.

**The population.** `data/news_calls.csv`, arm `preopen` (the 09:20 read):

* sessions from 2026-12-17;
* flagged (`news_desk.clears_bar`) and not deal-closed;
* both `w_day` and `w945` scored by the evening scorer.

One call per name and session.

**The statistic.**

* For each call, `w_day − w945`: the open → 09:45 stretch, against XIU and
  signed by the call's side.
* It is approximate. `w_day` ends at the daily close, `w945` at the 15:55
  bar's close, and the two returns are subtracted, not compounded.
* The calls' mean is clustered by session.

**The bar** (`tradelist_replay.py --forward`). The decision comes at the 60th
session with such a call, on the first 60.

* **OPEN_BETTER** needs all of:
  * t ≥ 3;
  * a sign-flip placebo p < 0.01, one-sided (10,000 draws at seed 163);
  * both halves positive;
  * the same calls' own `w_day` mean above the 0.13% round trip.
* **OPEN_WORSE:** the mirror, at t ≤ −3. The owner is told an entry at the
  open would have cost.
* **The control.** A planted 0.40% must show at t ≥ 3; otherwise UNDERPOWERED.
* **Short of the bar** at 60: one final look at the 120th session, on the same
  bar (NOT_SHOWN there).

**What it changes:** nothing until then. Moving the entry to the open needs the
list before 09:30 and is the owner's decision.

## Amendment 2: the 09:31 entry, on history (registered 2026-12-16 at about 22:20 ET, before any 09:31 price is read)

**Why.** The owner, after the one look: "Buy at the open instead of ~09:50 test
this one … update early to enter at 9:31". Today they enter the trade list
after the 09:48 email, at about 09:50. Only the 09:20 pre-open read exists
before the open, so an entry at 09:31 means the 09:20 read's flagged calls.

**Seen before writing this (not blind):**

* Open → 09:45 for the flagged calls:
  * July–Sept: +0.45%, +0.23% and +0.10% on the three reads;
  * live FULL arm: +0.44%;
  * live pre-open read: +0.43% from the open against +0.18% from 09:45.
* **Never computed:** the stretch from 09:31 to 09:50. The first minute after
  the open may hold most of it.

**The populations.**

* **S1, July–Sept, out of sample.** The three pinned reads.
  * Events whose first release came before 09:20 (a 09:20 read would have
    seen them), not deal-closed.
  * Each read's flagged calls, each weighted one third: the expectation of
    one read, which is what a morning gets. The weights are chosen before any
    09:31 price, and they lower A1's estimate rather than raise it.
* **S2, live.** `data/news_calls.csv`, arm `preopen` (the 09:20 read),
  2026-10-27 → 2026-12-16, flagged, not deal-closed. One read a day, as it
  would run.

**Prices.** FMP one-minute bars, labelled by the minute's start, ET. XIU.TO is
the market.

* The price at time T is the close of the last bar before T, from 09:30 on.
  With no trade by then, it is the open of the first bar after T.
* The open is the first bar's open.
* The close is the price at 16:00.

**The statistic.**

* For each call, d = (09:31 → close) − (09:50 → close). Each leg is the
  stock's return minus XIU's, signed by the call's side.
* d is what entering at 09:31 instead of 09:50 changes on the trade.
* The weighted mean is clustered by session.

**The bar** (`tradelist_replay.py --entry`, one look; it refuses a second):

* **EARLIER_BETTER** needs all of:
  * on S1, t ≥ 3;
  * on S1, a sign-flip placebo p < 0.01, one-sided (10,000 draws at seed 163,
    each session flipped whole);
  * both halves of S1's sessions positive;
  * S2's estimate positive.
* **EARLIER_WORSE:** the mirror, at t ≤ −3 with both halves and S2 negative.
  The owner is told the early entry would have cost.
* **UNDERPOWERED:** a planted 0.25% shows below t = 3 on S1. It is read
  first.
* **NOT_SHOWN:** anything else.

**Beside it** (descriptive):

* The hit rate and mean from 09:31, 09:32 (an email read at 09:31:30), the
  open, 09:45 and 09:50.
* The open → 09:31 first minute.
* Each read alone, and all calls.
* LONG against SHORT.
* The live FULL arm's flagged calls (in sample).

**Caveats, said now.**

* Spreads are wider in the first minutes, and FMP keeps no historical quotes,
  so no extra cost is measured.
* The 09:20 read misses releases from 09:20 to 09:30: 6 of 231 live events
  since 10-27.

**What it changes:** nothing live. Amendment 1 runs on.

* EARLIER_BETTER goes to the owner as a proposal: the 09:20 read's flagged
  calls in the 09:31 email.
* Whatever it reads, the owner is told.
