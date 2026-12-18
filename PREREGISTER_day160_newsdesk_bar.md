# PREREGISTER day-160: the news desk's flag, judged forward (owner, 2026-12-08)

Registered on 2026-12-08 after the close, before 2026-12-09, the first session
it covers. The display it judges ships in the same commit.

## Why

* **The owner, 2026-12-08.** They take the top two rows of the news desk's table
  each morning. They asked for a flag in the email and in their app naming the
  one or two calls best supported by the past. That morning GRGD.TO (row 3,
  LONG 0.65) made about +7.6% and APTX.TO (row 1, SHORT 0.75) lost about 3.4%.
* **The review** (`AUDIT_day160_newsdesk_review.md`) read the FULL arm's 257
  scored calls, 10-02 → 12-07, on 09:45 → close against XIU (`w945`, the one
  window a call made at 09:32 and emailed at 09:48 can trade).
  * One split separated. The calls the model marked material and gave its own
    confidence of 0.60 or more made +0.59% a call (t = 3.06, 69 of 122 right).
    Every other call made −0.28%. Per session, flagged minus the rest was
    +0.65% (t = 2.67, 39 sessions), and both halves of the record held.
  * Nothing else separated. The release's kind, the gap, the first fifteen
    minutes, liquidity, volatility, the run into the news, the 52-week position
    and the agreement of the HEADLINE and pre-open asks were each at |t| ≤ 1.3.
  * Among the flagged calls, the table's own order picked nothing. The first
    flagged row made +0.22% a call (20 of 37); the others +0.77% (49 of 84).

## Not blind, said plainly

The rule was chosen on the same record it is described with. That record
includes day-155b's tests (#71, the top two rows; #72, material against
routine) and the owner's own audit, which used the open as its entry. Its
in-sample numbers are a description. **Only the forward sessions judge it.**

## The rule (frozen)

* A FULL-arm call (`data/news_calls.csv`, arm `full`, prompt `day122-v1`) is
  **flagged** when all three hold:
  * the model marked it material;
  * its own confidence is 0.60 or more;
  * its release does not say the issuer's own takeover has closed
    (`news_desk.deal_closed`). Such a release is no trade, as the table
    already says.
* **Every flagged call is shown; none is singled out.** The table's order is
  unchanged.
* The code is `news_desk.clears_bar` (`BAR_CONFIDENCE = 0.60`, `BAR = 'day160'`).

## The population, the statistic and the bar

* **Population.** FULL-arm calls on sessions from 2026-12-09, scored by the
  existing evening scorer. A session counts when it has at least one flagged
  and one unflagged scored call.
* **Statistic.**
  * Per qualifying session: the mean `w945` of the flagged calls minus the
    mean of the rest.
  * Over sessions: the mean, with t = mean / (sd / √n).
  * Beside it: the flagged calls' own mean, clustered by session.
* **Harm check, at the 20th qualifying session.** If the flagged calls do worse
  than the rest at t ≤ −2, the owner is told. The flag stays until they say.
* **Decision, at the 40th qualifying session** (`news_desk.flag_verdict`).
  **CONFIRMED** needs all of:
  * t ≥ 3;
  * a sign-flip placebo p < 0.01: 10,000 draws at seed 160, each session's
    difference flipped at random; p is the share of draws at or above the
    observed mean;
  * both halves' means positive (the first 20 sessions and the next 20);
  * the flagged calls' own mean above the 0.13% round trip.
* **The control.** A planted 0.50% a session must show at t ≥ 3, computed as
  0.50 / se and never (mean + 0.50) / se. Otherwise the verdict is
  UNDERPOWERED.
* **Short of the bar** at 40, the test runs on to the 80th qualifying session
  for one final look on the same bar.
* **Anything but CONFIRMED at 80:** the owner is told the flag is not shown to
  sort the calls. It stays only if they want it.

## Beside the verdict (descriptive, never a verdict)

* Among the flagged: the first row against the others.
* The 0.75-and-over calls (7 before 12-08, a mean of −0.9%).
* LONG against SHORT.
* The open-to-close window (`w_day`) beside `w945`.

## What it changes

* **Display only.** Part 6's research table in the email and on the page gains
  a "★ Flag" column. Under it go a line naming the flagged calls and a line with
  the flag's record. That record is frozen with the section: flagged against
  the rest, the first flagged row against the others, and the forward count
  from 12-09.
* **The DDA export** gives each `research_calls` row a `flagged` field, and adds
  a `research_flag` object holding the rule, its frozen record and this file's
  name.
* No pick, size, order, ledger, edition or registered test changes.
  * Day-155b's amendment 1 (H1 and H2 forward, judged at 60 sessions from
    11-25) runs on unchanged.
  * Its record line stays under the table.
* **A section from before** (no `bar`) renders and exports as it did.

## Cost

None. Every field the rule reads is already in the ledger.

## Display amendment (day-165, 2026-12-18, before any session it covers): a results release read without a figure is held off the list

* **The flag and its verdict are unchanged.** `clears_bar` still marks material
  calls with their own confidence at 0.60 or more, `flag_verdict` still reads
  every such call, and its record line is unchanged.
* **What changes is the trade list drawn from it** (the 09:31 list, the 09:48
  list, the Top 2 pair and the website export's research calls). A flagged call
  on a results release (day-163d's rule on its newest title) whose read states
  no result (`news_desk.RESULT_STATED` on its titles and the text it was given;
  the ledger's `figures` is `no`) is held off the list and named below it,
  without a confidence. It stays in the ledger and is scored.
* **Why.** On 12-18 the list's one call, LONG ENGH.TO 0.60, was Enghouse's
  results read from the title alone; the model's reason said it had no figures.
  Before the rule (descriptive, 09:45 → close against XIU through 12-17): held
  15 calls, 6 right, +0.29% a call; kept 140, 84 right, +0.63%. A coin flip,
  which is what a guess is: the rule rests on failing closed on missing data,
  not on that record. `PREREGISTER_day165_unread_results.md`, change 2.
