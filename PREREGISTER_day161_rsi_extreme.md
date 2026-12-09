# PREREGISTER day-161: an RSI extreme at the prior close, the council's overbought objection (council lab item 22)

Registered 2026-12-09 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python rsi_extreme.py --count`) is committed with
  this file. It reads prior-session closes only.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday, with the counting code moved into it unchanged. It gets
  one look.
* **Data:** cached bars only (`.rb-state/report_day_cache`, day-143's
  download, downloaded again on 11-25 under day-155's amendment 1), as items
  17, 19 and 20.

## The question

* **Why.** On 2026-12-09 the Top 2 was Claude's LONG CAE.TO (its own 0.53),
  which closed the session before at RSI 74.7. No member endorsed it, and each
  member's reason was the RSI:
  * Claude, abstaining: "CAE has strong move_atr 1.41 and rel_sector +2.71,
    but RSI 74.7 and no catalyst beyond an Investor Day date…";
  * DeepSeek, abstaining: "CAE's RSI 74.7 is overbought and there is no fresh
    catalyst…";
  * Gemini, opposing (0.55): "RSI is overbought at 74.66 and there is no fresh
    catalyst beyond an Investor Day notice to support chasing…";
  * Claude's own pick reason: "RSI 74.7 is stretched".

  It is not one morning's habit. Across the 11 councils frozen since 11-25
  (`.rb-state/reports.sqlite3`), 83 of 1,310 ballot arguments cited an RSI
  extreme ("RSI" beside overbought, oversold, stretched or extended): 56
  objected, 15 endorsed, 12 abstained.

  The thesis: a name closing with RSI(14) of 70 or more falls back after the
  open, and one at 30 or less bounces. So a pick on the extreme's own side
  (LONG at 70 or more, SHORT at 30 or less) loses after the entry. The brief
  shows every model `rsi`.
* **Does a pick on the extreme's own side lose the next session?** That means
  LONG at RSI ≥ 70 and SHORT at RSI ≤ 30, from 09:45 to the close, against
  XIU.
* **If it reverses (the members' reading),** a remove-only pass-over could be
  proposed: drop a Claude pick on an RSI extreme's own side, the members'
  objection as a rule. **If it follows,** the members' objection removes
  winners; the owner is told, and a tie-break could be proposed. Either goes
  to the owner as a proposal, never live from this slot.
* **What is known so far.**
  * Day-117's field scan (unregistered): RSI, as a rank, had no correlation
    with 09:45 → close on 4,601 replay name-days (|IC| ≤ 0.035, |t| ≤ 0.9).
    The extreme itself, as a setup, was never split out.
  * Related setups, all null from the 09:45 entry: a close at the 52-week
    extreme (#75; what it carries is gone by 09:45, open → 09:45 +0.040%,
    t = 3.12), a move of 1 ATR or more (#47), a three-day run (#61). A
    heavy-volume move against the sector leaned toward reversal (#74,
    t = −2.88), as did a name's 20-session intraday habit (#67). An RSI
    extreme overlaps all of them.
  * Published work: stock returns reverse over a week or a month (Jegadeesh,
    1990; Lehmann, 1990). Neither measures the next session's 09:45 → close.

## The definitions

All on dividend-adjusted daily bars.

* **The prior session** is d−1, the market's session before d. The name needs
  a bar on d−1 and 252 daily bars up to and including it (item 20's
  eligibility: the brief holds about a year).
* **The RSI**, with the brief's own arithmetic (`daily_technicals.from_series`
  calls `metrics.rsi`: Wilder's 14-session RSI, pandas `ewm` with alpha 1/14,
  `adjust=False`), over the name's closes up to and including d−1.
  * `rsi_series` runs that arithmetic once over the series. It is causal, so
    its value at d−1 is exactly `metrics.rsi` of the closes up to d−1: checked
    on 165 random points, the largest difference 0.0.
  * The brief seeds the smoothing about a year back. Seeding it 252 closes
    back moves the value by under 4 × 10⁻⁶ points (checked on the same
    points).
  * For a name with a complete five-minute history, the brief's RSI is
    computed on that panel's session closes (the 15:55 bar) over about 40
    sessions (day-111b), so it can differ from the daily value. The test uses
    the daily value for every name, and the members' thresholds.
  * An undefined RSI (a series with no loss yet) is no setup.
* **The setup:**
  * **LONG** when rsi ≥ 70: overbought, a pick on the extreme's own side
    (CAE.TO at 74.7);
  * **SHORT** when rsi ≤ 30: oversold.
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − XIU's 09:45 → close)`, in %.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close is
    the session's last bar (the record's window), as items 17, 19 and 20.
  * An event whose name or XIU has no such bar on d is not scored, and it is
    counted.
  * Each (name, session) is one event, and each event is one pick.

## The data (all cached; no API call for the verdict)

* **Primary.**
  * The 150 names: `data/report_day143_names.json`.
  * FMP 15-minute session prices, 2024-01-02 → 2026-10-29, for the outcome.
  * FMP dividend-adjusted daily bars, from 2015-06-01, for the setup.
  * **Counted at registration** (`python rsi_extreme.py --count`; prior-
    session closes only; no price on d was read):
    * 13,108 setups: 10,714 LONG and 2,394 SHORT;
    * on all 711 sessions, across 149 names;
    * out of 105,319 name-days with an RSI (12% are setups);
    * 1,581 of them in the deep tier (RSI ≥ 80 or ≤ 20).
  * **The setups are 82% LONG,** on today's list (day-138). The bar below
    therefore asks both legs to agree, beside the point-in-time S&P 500, as
    item 20's did.
* **Secondary, signs only.** Daily bars have no 09:45 price, so the outcome
  there is open → close on d.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against XIU's open → close. Counted: 44,491 setups on 2,609 sessions
    (31,871 LONG, 12,620 SHORT), from 2016-06-01, once 252 bars exist.
  * **(b) The point-in-time S&P 500.** This is the survivor check (day-138's
    rule): it counts only members on d, by day-138's membership intervals. The
    outcome is against SPY's open → close. Counted: 140,152 setups on 2,616
    sessions (94,101 LONG, 46,051 SHORT), on 655 names.

## The bar (seed 161)

Item 20's bar, unchanged.

* **The statistic** is the mean of y over the events, with a
  session-clustered t (`replay_fmp_analyst.clustered`).
* **FOLLOWS (the members' objection removes winners)** needs all of:
  * mean > 0 with t ≥ 3;
  * all four blocks positive. The blocks are equal numbers of events in date
    order;
  * a placebo p < 0.01, one-sided. Each event moves to a random session of
    the same name at least 5 sessions away, keeping its side, and the mean is
    recomputed. There are 2,000 draws, and p is the share at or above the
    observed mean. This is the survivor guard on the primary: a name that
    drifted up all window drifts up on its placebo sessions too;
  * the per-pick edge above the measured cost: mean − 0.13% > 0;
  * both legs' means positive (LONG and SHORT apart): a survivor drift lifts
    the LONG leg and sinks the SHORT one, so it cannot make both positive;
  * both secondary panels' means positive.
* **REVERSES (the members' reading; supports a remove-only pass-over)** needs:
  * mean < 0 with t ≤ −3;
  * all four blocks negative;
  * the placebo p < 0.01 the other way: the share of draws at or below the
    observed mean;
  * both legs' means negative;
  * both secondary panels' means negative.
* **The control.** A planted 0.20% an event must show at t ≥ 3. It is
  computed as 0.20 / se, never (mean + 0.20) / se. Otherwise the verdict is
  UNDERPOWERED. The smallest effect detectable at 80% power (2.8 × se) is
  printed beside it.
  * 0.20% is the smallest edge that would matter: it clears the 0.13% round
    trip, as on day-153, day-156, day-157 and day-158.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #77.

## Beside the verdict (descriptive, never a verdict)

* **The two legs apart:** LONG at RSI ≥ 70; SHORT at RSI ≤ 30. The LONG leg is
  a long rule on today's list (day-138), so read it beside the S&P 500 panel's
  LONG leg.
* **The deep tier** (RSI ≥ 80, or ≤ 20) against the rest of the band (70 to
  80, or 20 to 30).
* **Item 20's setup:** the events that are also at the 52-week extreme on the
  same side (pos ≥ 0.95 LONG, ≤ 0.05 SHORT), against the rest. Does an RSI
  extreme read anything item 20's setup did not?
* **On a big move:** the events whose d−1 move was 1 ATR or more the
  extreme's way (CAE.TO on 12-08: +1.41), against the rest.
* **Against the sector's median** 09:45 → close (day-137's sectors), and raw.
* **Other windows on d:**
  * open → 09:45, before the entry;
  * 09:45 → noon.
* **By year:** 2024, 2025, 2026.
* **Hit rates** beside every mean.
* **The live record.** Claude's council nominations since 2026-10-14
  (`data/model_picks.csv`, kind `nominated`) on an RSI extreme's own side on
  the prior session:
  * the count, the hit rate and the mean `r_pct`, against Claude's other
    nominations;
  * the same definitions, on FMP daily bars for the nominated names fetched
    at the run (no model), because the cache ends 10-29;
  * far too few to judge.

## What a result changes

* **Nothing live.**
  * A REVERSES goes to the owner as a proposed remove-only pass-over of a
    Claude pick on an RSI extreme's own side.
  * A FOLLOWS goes to the owner as a finding that the members' RSI objection
    removes winners, with a proposed tie-break among Claude's nominations.
  * Either goes live only with the owner's yes, under its own registration
    and a forward shadow. The members' prompts are never re-worded against
    this test.
* A NULL or UNDERPOWERED is rejection #77. Nothing is built from it; the RSI
  stays in the brief as context.

## Not blind, said plainly

* **The related results above** (day-117's field scan, #47, #61, #67, #74,
  #75) are known. No split by an RSI extreme, and no outcome conditioned on
  it, has been computed on any panel for the next session.
* **The counts above** were computed at registration: how many setups, by
  side and panel. No return was read.
* **The members' citations** (83 of 1,310 ballot arguments) were counted from
  the frozen councils' text, with no outcome.
* **The live record's totals are known:** "Claude (nominated, forced)" reads
  83/152 (55%), −0.04% gross, on 12-09's scoreboard. 12-09's CAE.TO is not
  scored at registration. Every live case is outside every window here.

## Cost

* None for the verdict: cached bars, no model.
* About 150 FMP daily calls for the descriptive live record.
