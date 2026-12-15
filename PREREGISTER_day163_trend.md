# PREREGISTER day-163: a pick on the trend's own side, the council's "trend intact" reading (council lab item 24)

Registered 2026-12-15 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python trend_align.py --count`) is committed with
  this file. It reads prior-session daily closes only.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday (12-16), with the counting code unchanged. It gets one
  look.
* **Data:** cached bars only (`.rb-state/report_day_cache`, day-143's
  download, downloaded again on 11-25 under day-155's amendment 1), as items
  17, 19, 20, 22 and 23.

## The question

* **Why.** On 2026-12-15 the Top 2's only pick was Claude's LONG SHOP.TO (its
  own 0.42), and its reason was the trend: "trend intact (rsi 65, macd_hist
  +4.8, sma200 +28%)". All four members endorsed it; Claude's ballot read
  "strong trend (macd_hist +4.8, sma200 +28%)", and Gemini's nomination of
  the same long "momentum holding firmly above 50/200 SMAs". DeepSeek's and
  Gemini's shorts on BMO.TO rested on the mirror: "trading below both 50 and
  200 SMAs", "MACD histogram deeply negative", "below falling 50 and 200
  SMAs".

  It is not one morning's habit. Across the 15 councils frozen since 11-25
  (`.rb-state/reports.sqlite3`), 133 of 736 final votes cite the 50- or
  200-day average or the MACD histogram, on every council (a
  regular-expression count of the arguments' text):
  * 76 read it on the trend's own side: they endorse a pick with the trend, or
    oppose one against it;
  * 9 read it the other way;
  * 20 abstained, and 28 are mixed or unclear.

  84 of the 269 proposers' reasons on those tables cite them too.

  The thesis: a close above both averages with a rising MACD is strength that
  carries on after the next open, and the mirror is weakness that does. So a
  pick on the trend's own side wins after the entry, and a pick against it
  loses. The brief shows every model `sma50_pct`, `sma200_pct` and
  `macd_hist`.
* **Does a pick on the trend's own side win the next session?** That means
  LONG when all three are above zero and SHORT when all three are below, from
  09:45 to the close, against XIU.
* **If it follows (the members' reading),** a remove-only pass-over could be
  proposed: drop a Claude pick against its prior session's trend (a LONG with
  all three below zero, a SHORT with all three above). **If it reverses,** the
  members' trend reading endorses losers; the owner is told, and a tie-break
  could be proposed. Either goes to the owner as a proposal, never live from
  this slot.
* **What is known so far.**
  * **Day-117's field scan** (59 sessions, 4,601 name-days): the distance to
    the 50- and 200-day averages and the MACD rank nothing for 09:45 → close
    (|IC| ≤ 0.035, |t| ≤ 0.9). Each was ranked alone; the three agreeing was
    never split out.
  * **Related setups, all null from the 09:45 entry:** a move of 1 ATR or more
    (#47), a three-day run (#61), a close at the 52-week extreme (#75), an RSI
    extreme (#77), the close at the session's high or low (#78). A name's
    20-session intraday habit leaned toward reversal (#67), and so did a move
    against the sector (#53, #74). Intraday momentum in the first half hour
    was null (day-130 H5).
  * **Overlap.** A close at the 52-week high almost always sits above both
    averages, so item 20's LONG setups are mostly inside this one; this
    population is far wider (45% of the eligible name-days).
  * **Published trend rules** are measured close to close over days or
    months, never from 09:45 to the close.

## The definitions

All on dividend-adjusted daily bars.

* **The prior session** is d−1, the market's session before d. The name needs
  a bar on d−1 and 252 daily bars up to and including it (items 20, 22 and
  23's eligibility: the brief holds about a year).
* **The trend's three readings** at d−1, with the brief's own arithmetic on
  the closes up to and including d−1 (`daily_technicals.from_series` and
  `context`):
  * `sma50_pct = 100 × (close / mean(the last 50 closes) − 1)`;
  * `sma200_pct = 100 × (close / mean(the last 200 closes) − 1)`;
  * `macd_hist = metrics.macd(closes)['hist']`: the 12-session EMA less the
    26-session EMA, less that line's own 9-session EMA (pandas `ewm`,
    `adjust=False`).
  * The script runs the MACD once over each name's whole series. The brief
    seeds its EMAs about a year back instead. Measured at registration on
    10,520 primary readings, against `metrics.macd` on the 252 closes ending
    at d−1: the largest difference is 9.0 × 10⁻⁷ (4.8 × 10⁻⁵ of the
    histogram), and the sign never differs.
* **The setup:**
  * **LONG** when all three are above zero: the close above both averages and
    the MACD histogram positive (SHOP.TO at its 12-14 close: +28% above its
    200-day, histogram +4.8);
  * **SHORT** when all three are below zero.
  * Anything else, or a reading with a value missing, is no setup.
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − XIU's 09:45 → close)`, in %.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close is
    the session's last bar (the record's window), as items 17 to 23.
  * An event whose name or XIU has no such bar on d is not scored, and it is
    counted.
  * Each (name, session) is one event, and each event is one pick.

## The data (all cached; no API call for the verdict)

* **Primary.**
  * The 150 names: `data/report_day143_names.json`.
  * FMP 15-minute session prices, 2024-01-02 → 2026-10-29, for the outcome.
  * FMP dividend-adjusted daily bars, from 2015-06-01, for the setup.
  * **Counted at registration** (`python trend_align.py --count`; prior-
    session closes only; no price on d was read):
    * 46,935 setups: 34,638 LONG and 12,297 SHORT;
    * on all 711 sessions, across 149 names;
    * out of 105,319 name-days with all three readings (45% are setups);
    * 37,331 of them in the full stack (for a LONG the close above the 50-day
      and the 50-day above the 200-day; for a SHORT the mirror).
  * **The setups are 74% LONG,** on today's list (day-138). The bar below asks
    both legs to agree, beside the point-in-time S&P 500, as items 20, 22 and
    23's did.
* **Secondary, signs only.** Daily bars have no 09:45 price, so the outcome
  there is open → close on d.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against XIU's open → close. Counted: 162,499 setups on 2,613 sessions
    (106,303 LONG, 56,196 SHORT), from 2016-06-01, once 252 bars exist.
  * **(b) The point-in-time S&P 500.** This is the survivor check (day-138's
    rule): it counts only members on d, by day-138's membership intervals. The
    outcome is against SPY's open → close. Counted: 567,990 setups on 2,620
    sessions (363,378 LONG, 204,612 SHORT), on 662 names.

## The bar (seed 163)

Items 20, 22 and 23's bar, unchanged.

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
* **REVERSES (the members' trend reading endorses losers)** needs:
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
    trip, as on items 18 to 23.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #79.

## Beside the verdict (descriptive, never a verdict)

* **The two legs apart:** LONG in an uptrend; SHORT in a downtrend. The LONG
  leg is a long rule on today's list (day-138), so read it beside the S&P 500
  panel's LONG leg.
* **The full stack** (a LONG with the 50-day above the 200-day; a SHORT with
  it below) against the rest of the setups.
* **Far from the 200-day:** |sma200_pct| ≥ 20% (SHOP.TO's +28%) against
  nearer.
* **Item 20's setup:** the events also at the 52-week extreme on the same
  side (pos ≥ 0.95 LONG, ≤ 0.05 SHORT), against the rest.
* **Item 22's setup:** the events also at an RSI extreme on the same side
  (RSI ≥ 70 LONG, ≤ 30 SHORT), against the rest.
* **On a big move:** the events whose d−1 move was 1 ATR or more the trend's
  way, against the rest (#47's setup inside this one).
* **Against the sector's median** 09:45 → close (day-137's sectors), and raw.
* **Other windows on d:**
  * open → 09:45, before the entry;
  * 09:45 → noon.
* **By year:** 2024, 2025, 2026.
* **Hit rates** beside every mean.
* **The live record.** Claude's council nominations since 2026-10-14
  (`data/model_picks.csv`, kind `nominated`), split by their prior session's
  trend: on the trend's own side, against it, or neither:
  * the count, the hit rate and the mean `r_pct` of each;
  * the same definitions, on FMP daily bars for the nominated names fetched
    at the run (no model), because the cache ends 10-29;
  * far too few to judge.

## What a result changes

* **Nothing live.**
  * A FOLLOWS goes to the owner as a proposed remove-only pass-over of a
    Claude pick against its prior session's trend.
  * A REVERSES goes to the owner as a finding that the members' trend reading
    endorses losers, with a proposed tie-break among Claude's nominations.
  * Either goes live only with the owner's yes, under its own registration
    and a forward shadow. The members' prompts are never re-worded against
    this test.
* A NULL or UNDERPOWERED is rejection #79. Nothing is built from it; the
  readings stay in the brief as context.

## Not blind, said plainly

* **The related results above** (day-117's field scan, #47, #53, #61, #67,
  #74, #75, #77, #78, day-130 H5) are known. No split by the three readings
  agreeing, and no outcome conditioned on it, has been computed on these
  panels for the next session.
* **The counts above** were computed at registration: how many setups, by
  side and panel, and the MACD seed check. No return was read.
* **The members' citations** (133 of 736 final votes) were counted from the
  frozen councils' text, with no outcome.
* **The live record's totals are known:** "Claude (nominated, forced)" reads
  94/167 (56%), +0.04% gross and −0.09% net, on 12-15's scoreboard. 12-15's
  SHOP.TO is not scored at registration. Every live case is outside every
  window here.

## Cost

* None for the verdict: cached bars, no model.
* About 150 FMP daily calls for the descriptive live record.
