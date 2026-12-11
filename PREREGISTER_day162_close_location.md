# PREREGISTER day-162: the close at the session's high or low, the council's "closed at its low" objection (council lab item 23)

Registered 2026-12-11 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python close_location.py --count`) is committed with
  this file. It reads prior-session daily bars only.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday (12-14), with the counting code unchanged. It gets one
  look.
* **Data:** cached bars only (`.rb-state/report_day_cache`, day-143's
  download, downloaded again on 11-25 under day-155's amendment 1), as items
  17, 19, 20 and 22.

## The question

* **Why.** On 2026-12-11 the Top 2's long was Claude's LONG NA.TO (its own
  0.52), whose close the session before (206.84) sat 3 cents above that
  session's low (206.81). No member endorsed it, three objected, and each
  objection was the close:
  * Claude (0.60): "NA closed 206.84, right on its 206.81 low and below vwap
    208.16. The r0 +1.19 'strength' others cite faded…";
  * DeepSeek (0.60): "NA closed at 206.84 on its low and below vwap 208.16;
    the r0 +1.19 strength faded completely…";
  * Gemini (0.55): "NA closed right at its session low (206.84 vs 206.81
    low), failing to sustain intraday strength…";
  * Claude's own pick reason read the same level the other way: "at entry,
    holding above prev_low 206.81 shows that strength persisting".

  It is not one morning's habit. Across the 13 councils frozen since 11-25
  (`.rb-state/reports.sqlite3`), about 21 of 320 final votes cite a close at
  the session's high or low (a regular-expression count of the arguments'
  text, on 8 councils): 15 read it on the close's own side (a close at the
  high for a long, at the low for a short), 1 the other way, and 5 abstained.

  The thesis: a close at the session's low is weakness that carries on after
  the next open, and a close at the high is strength that does. So a pick on
  the close's own side wins after the entry, and a pick against it (NA.TO's
  long) loses. The brief shows every model `prev_high`, `prev_low` and the
  close (`last`).
* **Does a pick on the close's own side win the next session?** That means
  LONG after a close in the top tenth of the day's range and SHORT after one
  in the bottom tenth, from 09:45 to the close, against XIU.
* **If it follows (the members' reading),** a remove-only pass-over could be
  proposed: drop a Claude pick against its prior close's side (a LONG after a
  close in the bottom tenth, a SHORT after one in the top tenth), the members'
  objection as a rule. **If it reverses,** the objection removes winners; the
  owner is told, and a tie-break could be proposed. Either goes to the owner
  as a proposal, never live from this slot.
* **What is known so far.**
  * **Item 19 (#74, day-157), descriptive.** Among heavy-volume moves against
    the sector (|rel| ≥ 1% on rvol ≥ 1.5), following the move, against the
    sector's median: a close in the top fifth of the day's range after a rise
    (bottom fifth after a fall) made −0.100% (t = −2.62), the rest −0.074%.
    That is a narrow subpopulation, with the close's place tied to the move's
    side; it leaned toward reversal, as the whole population did.
  * **Day-117's field scan:** the close's place in its own session's range is
    not one of the brief's fields, so it was never ranked.
  * **Related setups, all null from the 09:45 entry:** a move of 1 ATR or more
    (#47), a three-day run (#61), a close at the 52-week extreme (#75), an RSI
    extreme (#77). A move against the sector leaned toward reversal (#53,
    #74), as did a name's 20-session intraday habit (#67). The first half
    hour's move said nothing about the rest of the same session (day-130 H5).
    A close at the day's extreme overlaps several of them.

## The definitions

All on dividend-adjusted daily bars.

* **The prior session** is d−1, the market's session before d. The name needs
  a bar on d−1 and 252 daily bars up to and including it (items 20 and 22's
  eligibility: the brief holds about a year).
* **The close's place** in d−1's own range, from the brief's own levels
  (`daily_technicals.context`: `prev_high` and `prev_low` are the last
  completed session's high and low, and the close is `prev_close`):
  `clv = (close − low) / (high − low)`, 0 at the low and 1 at the high.
  * A bar with no range (high = low) has no place, and is no setup.
  * Dividend adjustment scales a whole bar by one factor, so it leaves `clv`
    unchanged.
* **The setup:**
  * **LONG** when clv ≥ 0.90: the close in the top tenth of the day's range,
    a pick on the close's own side;
  * **SHORT** when clv ≤ 0.10: the close in the bottom tenth (NA.TO on 12-10:
    3 cents above its 206.81 low).
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − XIU's 09:45 → close)`, in %.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close is
    the session's last bar (the record's window), as items 17, 19, 20 and 22.
  * An event whose name or XIU has no such bar on d is not scored, and it is
    counted.
  * Each (name, session) is one event, and each event is one pick.

## The data (all cached; no API call for the verdict)

* **Primary.**
  * The 150 names: `data/report_day143_names.json`.
  * FMP 15-minute session prices, 2024-01-02 → 2026-10-29, for the outcome.
  * FMP dividend-adjusted daily bars, from 2015-06-01, for the setup.
  * **Counted at registration** (`python close_location.py --count`; prior-
    session bars only; no price on d was read):
    * 24,180 setups: 13,502 LONG and 10,678 SHORT;
    * on all 711 sessions, across 149 names;
    * out of 105,299 name-days with a range (23% are setups);
    * 5,498 of them in the deep tier (clv ≥ 0.98 or ≤ 0.02: at the high or
      the low).
  * **The setups are 56% LONG,** on today's list (day-138). The bar below
    asks both legs to agree, beside the point-in-time S&P 500, as items 20
    and 22's did.
* **Secondary, signs only.** Daily bars have no 09:45 price, so the outcome
  there is open → close on d.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against XIU's open → close. Counted: 87,334 setups on 2,613 sessions
    (44,672 LONG, 42,662 SHORT), from 2016-06-01, once 252 bars exist.
  * **(b) The point-in-time S&P 500.** This is the survivor check (day-138's
    rule): it counts only members on d, by day-138's membership intervals. The
    outcome is against SPY's open → close. Counted: 309,734 setups on 2,619
    sessions (163,363 LONG, 146,371 SHORT), on 662 names.

## The bar (seed 162)

Items 20 and 22's bar, unchanged.

* **The statistic** is the mean of y over the events, with a
  session-clustered t (`replay_fmp_analyst.clustered`).
* **FOLLOWS (the members' reading; supports a remove-only pass-over)** needs
  all of:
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
* **REVERSES (the members' objection removes winners)** needs:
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
    trip, as on items 18 to 22.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #78.

## Beside the verdict (descriptive, never a verdict)

* **The two legs apart:** LONG after a close in the top tenth; SHORT after one
  in the bottom tenth. The LONG leg is a long rule on today's list
  (day-138), so read it beside the S&P 500 panel's LONG leg.
* **The deep tier** (clv ≥ 0.98, or ≤ 0.02: the close at the high or the low)
  against the rest of the band.
* **The day's range:** events whose d−1 range (high − low) was a normal day
  (ATR14) or more, against narrower days. A close at the low of a wide day is
  the members' picture; one on a quiet day may be noise.
* **On a big move:** the events whose d−1 move was 1 ATR or more the close's
  way, against the rest (#47's setup inside this one).
* **Item 20's setup:** the events also at the 52-week extreme on the same side
  (pos ≥ 0.95 LONG, ≤ 0.05 SHORT), against the rest.
* **Against the sector's median** 09:45 → close (day-137's sectors), and raw.
* **Other windows on d:**
  * open → 09:45, before the entry;
  * 09:45 → noon.
* **By year:** 2024, 2025, 2026.
* **Hit rates** beside every mean.
* **The live record.** Claude's council nominations since 2026-10-14
  (`data/model_picks.csv`, kind `nominated`), split by their prior session's
  close: on the close's own side, against it (NA.TO's case), or neither:
  * the count, the hit rate and the mean `r_pct` of each;
  * the same definitions, on FMP daily bars for the nominated names fetched
    at the run (no model), because the cache ends 10-29;
  * far too few to judge.

## What a result changes

* **Nothing live.**
  * A FOLLOWS goes to the owner as a proposed remove-only pass-over of a
    Claude pick against its prior close's side.
  * A REVERSES goes to the owner as a finding that the members' objection
    removes winners, with a proposed tie-break among Claude's nominations.
  * Either goes live only with the owner's yes, under its own registration
    and a forward shadow. The members' prompts are never re-worded against
    this test.
* A NULL or UNDERPOWERED is rejection #78. Nothing is built from it; the
  levels stay in the brief as context.

## Not blind, said plainly

* **The related results above** (item 19's descriptive split, day-117's field
  scan, #47, #53, #61, #67, #74, #75, #77, day-130 H5) are known. No split by
  the close's place in its range, and no outcome conditioned on it, has been
  computed on these panels for the next session, apart from item 19's split
  inside its own subpopulation.
* **The counts above** were computed at registration: how many setups, by
  side and panel. No return was read.
* **The members' citations** (about 21 of 320 final votes) were counted from
  the frozen councils' text, with no outcome.
* **The live record's totals are known:** "Claude (nominated, forced)" reads
  89/159 (56%), +0.01% gross, on 12-11's scoreboard. 12-11's NA.TO is not
  scored at registration. Every live case is outside every window here.

## Cost

* None for the verdict: cached bars, no model.
* About 150 FMP daily calls for the descriptive live record.
