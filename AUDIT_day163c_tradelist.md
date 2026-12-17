# AUDIT day-163c: the trade list out of sample, and four ways to raise its hit rate (owner, 2026-12-16)

Registered in `PREREGISTER_day163c_tradelist.md` (92dce47, 21:41 ET). The
three asks were pinned in `data/tradelist_day163c_calls.json` (331b36c, 21:47
ET) before any price was read. The one look is `tradelist_replay.py --run`;
its output is `data/tradelist_day163c.json`. The run took about four minutes
and made no model call.

## The answer, in one paragraph

**The flag did not hold on sessions it was not chosen on.** On July–September,
the flagged calls were right 52% of the time on the first read, against 49% for
the rest, and 47% and 49% on two re-reads of the same releases. On
October–December, the record the flag was chosen on, they were right 59%.

**None of the four refinements can be proposed.** As registered, every verdict
is UNDERPOWERED: the replay cannot see an effect of 0.50% a session.

**One lead showed up in both periods.** The first fifteen minutes after the
open went the calls' way. Re-reads of the same releases show that number is
partly luck too. Nothing live changes.

## The population and the asks

* **The population.** 415 overnight releases on liquid TSX names, 2026-07-02 →
  10-01, on 63 sessions (day-122's rule). Six events were lost to names Yahoo no
  longer serves, and none was deal-closed.
* **The text.** FMP held the issuer's copy for 87 events; the other 328 went
  with the title alone. That is how the live research arm has read since 11-04.
* **The asks.** Day-122's question was asked three times, independently,
  through `news_desk.answer` (deepseek-v4-pro). All 415 were answered each time.
  * Two lost items were re-asked on A1, one on A2 and nine on A3, as live.
  * Flagged: 194, 192 and 191.
* **The asks disagree.** The first two took the same side on 326 of 415 (79%)
  and agreed on the flag on 333 (80%). The live record's two asks agreed on 77%
  and 80%.
* **Not remembered.** The contamination probe missed 12 closing prices by a
  median of 42%: the model does not know these sessions' prices.
* **Bars.** 14 calls had no FMP bar for a measure they needed and were dropped
  from it.

## H0: does the flag hold out of sample? UNDERPOWERED

On A1, per session with a flagged and an unflagged call (54 sessions), the
flagged calls' mean `w945` minus the rest's:

* **The estimate:** +0.10%, t = 0.36, placebo p = 0.37. The halves were
  −0.06% and +0.27%.
* **The flagged calls' own mean:** +0.15% (t = 1.14).
* **The control:** a planted 0.50% a session shows only at t = 1.74
  (se 0.29%), so the verdict is UNDERPOWERED.

| 09:45 → close against XIU | Flagged | Rest | Flagged minus rest, a session |
|---|---|---|---:|
| A1 (the registered ask) | 99 of 189 right (52%), +0.15% | 103 of 212 (49%), −0.10% | +0.10% (t = 0.36) |
| A2 | 88 of 186 (47%), +0.02% | 113 of 215 (53%), +0.24% | −0.37% (t = −1.23) |
| A3 | 93 of 188 (49%), +0.13% | 111 of 213 (52%), +0.15% | +0.02% (t = 0.06) |
| Majority of three | 83 of 176 (47%), +0.11% | 117 of 225 (52%), +0.03% | −0.18% (t = −0.60) |
| **Live, Oct–Dec (chosen on it)** | 89 of 150 (59%), +0.64% | 77 of 169 (46%), −0.28% | +0.65% (day-160, t = 2.67) |

* **What the replay cannot do:** rule out an edge smaller than about 0.8% a
  session. What it can say: across three reads its estimate sits near zero, not
  near the +0.65% the flag was chosen on.
* **The live record's own re-asks agree** (descriptive, seen before
  registering):
  * the 09:20 pre-open ask's flagged calls made +0.18% from 09:45;
  * the titles-only HEADLINE ask's made +0.34%;
  * the FULL arm's, which the flag was chosen on, made +0.64%.

  A single read carries a lot of luck: the same question asked again moves about
  one side in four.

## H1–H4: none proposed

Holm rejected only H2. Every verdict is UNDERPOWERED as registered.

| | The change | July–Sept (A1-flagged) | Live check, Oct–Dec | Verdict |
|---|---|---|---|---|
| **H1** | Trade only when a second read agrees | Agreed 66 of 135 right (49%), −0.01%. Disagreed 33 of 54 (61%), +0.55%. Difference −0.56% (t = −1.77) | −0.37% (t = −0.75) | UNDERPOWERED (planted t = 1.58). Both samples lean the wrong way |
| **H2** | Enter at the open, not after 09:45 | Open → 09:45: +0.45% a call, 107 of 186 right (57%), t = 3.35, placebo p = 0.0009, halves +0.50% and +0.38% | +0.44% (t = 2.95), 84 of 147 right | UNDERPOWERED: a planted 0.25% shows only at t = 1.88 |
| **H3** | Trade only names with no US listing | 49 of 95 right (52%), +0.13%, against 50 of 94 (53%), +0.18%. Difference −0.06% (t = −0.20) | +0.39% (t = 1.31) | UNDERPOWERED (planted t = 1.78). Did not hold out of sample |
| **H4** | Leave at 12:00 | The afternoon added +0.01% (t = 0.06) | The afternoon added +0.34% (t = 2.93) | UNDERPOWERED (planted t = 2.57). Leaving at noon would not have helped in either period |

### H2, read closely (descriptive, after the one look)

* **H2 met every registered condition but one.** It cleared Holm, the placebo,
  both halves and the live record's sign. Its verdict is UNDERPOWERED only
  because the planted 0.25% I registered was too small for this population's
  noise. **The bar does not move.**
* **The same stretch on the two re-reads was smaller:**

  | Read | Open → 09:45, flagged calls | Right | t |
  |---|---:|---|---:|
  | A1 | +0.45% | 107 of 186 (57%) | 3.35 |
  | A2 | +0.23% | 109 of 183 (60%) | 1.05 |
  | A3 | +0.10% | 95 of 185 (51%) | 0.72 |

  On all calls it was +0.28%, +0.13% and −0.01%. A1's figure is partly the luck
  of that read.
* **Not a data artifact.** On Yahoo's daily bars, the source day-122 used, the
  same A1 answers read open → close +0.53% for the flagged calls and +0.26% for
  all. FMP's bars read +0.54% and +0.29%. The difference from day-122's +0.09%
  is in the answers (full bodies then, titles and FMP copies now), not the bars.
* **Hit rate from the open.**
  * July–Sept: flagged calls held from the open to the close were right 101 of
    191 (53%), +0.54%, against 52% and +0.15% from 09:45. The mean moves more
    than the hit rate.
  * Oct–Dec: 66% from the open, against 59% from 09:45.
* **To trade it** the list must exist before 09:30. The 09:20 pre-open read
  already runs every morning. Its flagged calls made +0.43% from the open
  against +0.18% from 09:45 (10-27 → 12-16, in sample).

## Beside the verdicts (descriptive)

**July–September, A1-flagged calls:**

* **Raw, without XIU:** 95 of 189 right (50%), +0.10%.
* **To noon:** 92 of 185 right (50%), +0.12%.
* **LONG against SHORT:** 77 of 150 (51%), +0.12%, against 22 of 39 (56%),
  +0.27%.
* **By text:** FMP text 28 of 53 (53%), +0.03%; title only 71 of 136 (52%),
  +0.20%.

**All July–September calls:**

* 09:45 → close: 202 of 401 right (50%), +0.02%;
* open → close: +0.29% (t = 2.2).

**Live, October–December, flagged calls on FMP's bars** (`w945` matches the
ledger's to 0.001%):

| Window | Right | Mean |
|---|---|---:|
| 09:45 → close | 89 of 150 (59%) | +0.64% |
| Raw | 92 of 150 (61%) | +0.63% |
| Open → close | 97 of 147 (66%) | +1.03% |
| To noon | 86 of 148 (58%) | +0.31% |
| The afternoon | 95 of 148 (64%) | +0.34% |

**The listing.** Read on 12-16 over all 119 names: 41 have the same ISIN in New
York. Flagged calls on the rest made 55 of 86 right (64%) live, against 34 of 64
(53%) for New York-listed names. Out of sample the split vanished.

## So

* **Nothing live changes.**
  * The ★ trade list, its email and the day-160 forward test run on unchanged.
  * The forward record is 16 of 23 right since 12-09; harm check at 20
    sessions, decision at 40.
* **The flag is not shown to sort calls on sessions it was not chosen on.** The
  owner is told so plainly. The trade list's in-sample record (59% right, +0.64%
  a call) is not a fair expectation.
* **None of the four refinements is proposed.**
  * Requiring a second read's agreement leaned the wrong way in both periods.
  * Names with no US listing and an exit at noon showed nothing out of sample.
* **The one lead is the entry.**
  * The first fifteen minutes after the open went the calls' way in both
    periods, by a size that differs from read to read (+0.10% to +0.45%).
  * After 09:45, little is left.
  * The pre-open read records both windows every morning, so the lead can be
    judged forward at no cost (amendment 1 of the registration).

## Corrections

* The registration said it was written "at about 22:30 ET". It was committed at
  21:41 ET (92dce47).
* On 12-16 I told the owner that flagged calls on US-listed names made +0.24%
  (23 of 46) against +0.88% (65 of 100). That used the 81-name map of the
  150-name list. With every name's listing read, the live split is +0.41% (34
  of 64) against +0.80% (55 of 86). Out of sample it did not hold.

## Amendment 2: the 09:31 entry, on history: UNDERPOWERED (owner, 2026-12-16, about 22:50 ET)

The owner, after reading the above: "Buy at the open instead of ~09:50 test
this one … will we have enough data and everything prepared beforehand to send
the 9:48 complete email and update early to enter at 9:31".

* **How it was run.** Registered as amendment 2 (eeee77a) before any 09:31
  price was read, then run once by `tradelist_replay.py --entry`. The output is
  `data/tradelist_day163c_entry.json`. It read FMP one-minute bars for 864
  stock-days, with none failed, and made no model call.
* **Data check.** The 09:45 → close leg rebuilt from the one-minute bars
  matched the five-minute bars (median difference 0.00%, 398 calls) and the
  ledger (0.00%, 150 calls).

### The verdict

* **S1, July–Sept.** The three reads were pooled, each weighted one third.
  Events whose first release came after 09:20 were dropped (3 of 415), leaving
  569 flagged rows over 61 sessions.
* **The result.** Entering at 09:31 instead of 09:50 added +0.25% a call,
  t = 2.44.
  * The placebo p is 0.0086.
  * The halves were +0.08% and +0.44%.
  * A planted 0.25% shows only at t = 2.46, so the verdict is UNDERPOWERED,
    read first.
* **S2, the live 09:20 read** (10-27 → 12-16, 122 flagged calls, 33 sessions):
  +0.36% a call (t = 2.11).
* Every other condition held. **The bar does not move:** no change is proposed
  on this result.

### The hit rate by entry time (against XIU, to the close)

| Entry | Jul–Sept, one read | Live 09:20 read, Oct 27 → Dec 16 | Live 09:32 read (in sample) |
|---|---|---|---|
| The open | 52% right, +0.31% | 57%, +0.49% | 67%, +1.00% |
| 09:31 | **54%, +0.27%** | **57%, +0.60%** | 65%, +0.99% |
| 09:32 (an email read at 09:31:30) | 53%, +0.23% | 55%, +0.57% | 63%, +0.98% |
| 09:45 (the ledger) | 49%, +0.08% | 52%, +0.21% | 60%, +0.65% |
| 09:50 (today's practice) | 48%, +0.03% | 57%, +0.24% | 62%, +0.64% |

* **The first minute after the open** moved little: +0.03% in July–Sept and
  −0.11% live. Entering at 09:31 or 09:32 gives up almost nothing to the open
  itself.
* **Each read alone,** 09:31 minus 09:50:
  * +0.36% (t = 3.38);
  * +0.18% (t = 1.30);
  * +0.20% (t = 1.47).
* **All calls,** not only the flagged (the first read): +0.24% (t = 3.29). The
  early stretch goes the way of the desk's reads in general, not of the flag
  alone.
* **LONG against SHORT:** +0.19% (t = 1.55), against +0.42% (t = 1.76).
* **Raw, July–Sept:** 54% right from 09:31 against 47% from 09:50.

### So

* **The pattern.** In both periods the desk's calls kept moving their way
  between the open and 09:50. An entry after the 09:48 email misses most of
  that move, about a quarter to a third of a percent a call.
* **Not proven at the registered bar.** It is the same stretch amendment 1
  judges forward from 12-17, at no cost.
* **Not measured:** the wider spreads of the first minutes. FMP keeps no
  historical quotes.

### What ships, at the owner's request (display only)

* **The 09:31 email.**
  * The news desk's 09:20 read's flagged calls go first, as "★ Trade list for
    an entry now", each with where it opened and stands
    (`council_flash.EARLY_TRADE`).
  * A name on that list is not repeated among the release reads.
  * The email now sends when that list is the only thing in it.
  * Before 09:31 the check waits for the 09:20 read. The session first asks at
    about 09:01, and on a pick-less morning it would otherwise have stopped
    before that read existed.
* **The 09:48 email.** Part 6 adds one line saying how its 09:32 list compares
  (`news_desk.early_line`, frozen as `trade['early']`).
* **Unchanged:** every call, the ledger, the flag, the trade list, the website
  export and every registered test.
* **Can it be ready every morning?**
  * The 09:20 read ran on 33 of the 34 sessions since 10-27; the missing one
    was 11-13, the connector outage.
  * It asked at 09:20–09:21 on most mornings and at 09:24–09:25 on a few.
  * The 09:31 email is already sent from the same session at about 09:31.
  * The 09:48 email does not wait on any of it.

## Descriptive: does a call's own confidence go with being right? (owner, 2026-12-16, about 23:00 ET)

The owner asked whether higher confidence scores performed more accurately.

* **How it was run.** `confidence_check.py`: every record on disk, no model call, not a
  registered test, nothing changes from it. The tables below are its output.
* **The measure.** Each pick's own confidence against its signed return, 09:45
  → close:
  * against XIU for the news desk;
  * raw for the desks, as their scoreboard scores them.

  Beside it: a slope per +0.10 of confidence, with t clustered by session, and
  the rank correlation.

| Record | 0.50–0.55 | 0.60 | 0.65 | 0.70+ | Per +0.10 confidence |
|---|---|---|---|---|---|
| News desk, 09:32 read (the trade list's source), Oct–Dec, in sample | 46% right, −0.28% | 59%, +0.46% | 52%, +1.29% | 62%, +0.47% | +0.46% (t = 2.43); hit +6.8 points (t = 1.32) |
| The same, material calls only | 50%, −0.40% | 59%, +0.49% | 54%, +1.40% | 63%, +0.50% | +0.35% (t = 1.17) |
| News desk, 09:20 read, from 10-27 | 50%, −0.19% | 54%, +0.20% | 43%, −0.07% | 56%, +0.34% | +0.27% (t = 1.72) |
| News desk, titles-only read, Oct–Dec | 49%, −0.10% | 60%, +0.31% | 43%, +0.22% | 57%, +0.53% | +0.38% (t = 2.48) |
| **News desk replay, Jul–Sep, three reads (out of sample)** | 51%, +0.10% | 51%, +0.06% | 53%, +0.48% | **46%, −0.08%** | **−0.05% (t = −0.29)** |

**The desks' own picks and nominations** (09:45 → close, raw), per +0.10 of
confidence:

* Claude: −0.38% (t = −1.70). Its numbers sit at 0.35–0.55; under 0.50 it was
  54% right, at 0.50 56%.
* DeepSeek: +0.04% (t = 0.11).
* Gemini: 0.00%.

**So:**

* Higher confidence did not reliably mean more accurate.
* In October–December the news desk's calls show a step between 0.55 and
  0.60. That step is partly material against routine, and it is the record the
  0.60 flag was chosen on. Above 0.60 the hit rate does not keep rising (0.65
  was the worst bucket on two of the three reads).
* On July–September the confidence sorted nothing, and the 0.70-and-over calls
  did worst.
* For the desks' picks it sorts nothing, as on day-132b (rank correlation
  −0.02 on 479 replay picks) and day-145c.
* No size or order should be put on a call by its confidence.
