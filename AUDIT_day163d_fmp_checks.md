# AUDIT day-163d: two FMP checks on the news desk's calls (owner, 2026-12-16)

**Registered** in `PREREGISTER_day163d_fmp_checks.md` (bb84e3e, committed 23:05 ET
on 12-16; the timestamp corrected in 83c1ba8, still before the look).

**Run once** by `python fmp_checks.py --run` after 23:05 ET; output
`data/fmp_checks_day163d.json`. It used FMP calls only (earnings rows,
one-minute extended-hours bars, daily bars), cached under
`.rb-state/fmp_checks_day163d/`, and no model.

## The question

* **The owner asked:** "what else can we leverage FMP feed for to test
  improving the accuracy of top two picks?" To the two checks proposed, they
  answered "yes".
* **Check 1, FMP's earnings expectations.** On a results release, do the news
  desk's calls that agree with FMP's reported EPS surprise do better than those
  that do not (H1a)? Does the surprise's own side earn anything after 09:45
  (H1b)?
* **Check 2, the New York pre-market.** On a name that also trades in New York,
  do the calls the New York pre-market moved their way (net of SPY) do better
  than those it moved against (H2)?

## The verdict: UNDERPOWERED on all three (rejection #82)

09:45 → close against XIU. The live 09:32 read (10-02 → 12-16) is weighted 1,
and each of the July–September replay's three reads a third.

| | H1a: agree − not | H1b: the surprise's side | H2: with − against |
|---|---:|---:|---:|
| Rows | 204 (60.3 vs 31.7 weighted) | 92 events | 554 (131.3 vs 114.7 weighted) |
| Sessions | 33 | 33 | 93 |
| Estimate | −0.68% | −0.25% | −0.13% |
| Standard error | 0.79% | 0.41% | 0.27% |
| t | −0.87 | −0.62 | −0.46 |
| Placebo p (one-sided, its own direction) | 0.047 | 0.28 | 0.55 |
| Halves | −0.20%, −1.31% | −0.11%, −0.41% | +0.23%, −0.42% |
| Live | −1.64% | −0.81% | −0.45% |
| July–Sept | +0.02% | +0.11% | +0.07% |
| Planted effect | 0.50% | 0.25% | 0.50% |
| t it shows at | 0.64 | 0.61 | 1.84 |

* **Holm rejects nothing.**
* **Read first:** no planted effect shows at t ≥ 3, so all three are
  UNDERPOWERED. None leans the hoped-for way.
* **H1a's placebo** reads 0.047 in the negative direction. That is the live
  sample's 36 calls on 17 sessions; out of sample the difference is +0.02%.

## The data

* **The surprise's two sources agree.** FMP's Toronto and New York rows agree
  on its sign on 24 of 27 events that carry both (89%, above the registered
  75%).
* **Where the surprise came from:** the Toronto row on 92 of 93 results events,
  the New York row on one.
* **Results events:**
  * live, 45 calls; 36 with a surprise, over 17 sessions;
  * July–September, 84 events, 57 with a surprise, over 16 sessions;
  * one replay event has no five-minute bars and is not scored.
* **New York pre-market moves:**
  * live, 92 calls over 38 sessions; July–September, 155 events' three reads
    over 55 sessions (one event has no five-minute bars and is not scored);
  * not measured (each event once): 52 with no pre-market trade (thin listings,
    US holidays), 23 whose last trade came before the newest release.

## Beside it (descriptive, never judged)

| | Calls (weighted) | Right | Mean |
|---|---:|---:|---:|
| H1a live: agrees with the surprise | 19 | 32% | −0.63% |
| H1a live: does not | 17 | 59% | +1.01% |
| H1a July–Sept: agrees | 41.3 | 59% | +0.21% |
| H1a July–Sept: does not | 14.7 | 39% | +0.20% |
| H1a flagged only: agrees | 44.3 | 49% | +0.15% |
| H1a flagged only: does not | 23.0 | 52% | +1.12% |
| H1b live: the surprise's side | 36 | 36% | −0.81% |
| H1b July–Sept | 56 | 59% | +0.11% |
| H2 live: the pre-market with the call | 50 | 42% | −0.18% |
| H2 live: against | 42 | 57% | +0.27% |
| H2 July–Sept: with | 81.3 | 48% | +0.02% |
| H2 July–Sept: against | 72.7 | 43% | −0.05% |
| H2: a move of 1% or more with the call | 59.3 | 48% | −0.07% |
| H2: a move of 1% or more against it | 44.7 | 43% | −0.05% |
| Results calls, all | 127 | 49% | +0.11% |
| Every other call | 593 | 52% | +0.12% |

* **From 09:31** (one-minute bars):
  * siding with the surprise: +0.27% an event (57% right, t = 0.68);
  * H1a: agreeing +0.55% against +0.24%;
  * H2: with the pre-market +0.19% against +0.08%.

  None of the three is near a bar.
* **Live, both checks lean against the call.** The calls that agreed with the
  surprise, or that New York's pre-market moved their way, did worse after
  09:45. Out of sample there is no difference either way. That is what the open
  pricing the news looks like: whatever FMP's surprise or New York's pre-market
  says is in the price by 09:45 (day-122, day-151).

## What it would take

* The standard error falls with the square root of the sessions.
* **H1** would need about 22 times the results sessions to show a planted
  0.50%: about 730 sessions with a results call, some ten years at this desk's
  pace.
* **H2** would need about 150 more sessions with a cross-listed call: some nine
  or ten months.
* **No earlier quarter can be replayed:** the wire archive begins in July 2026.

## So

* **Nothing live changes.** No ⚠ line on a call that disagrees with FMP's
  surprise, and none for New York's pre-market.
* **Trading:** do not filter the trade list by FMP's EPS surprise or by the New
  York pre-market. Neither sorted the desk's calls here.
* **Not claimed:** that either check hurts. The live lean against the call is
  36 and 92 calls, and the out-of-sample half shows nothing.
