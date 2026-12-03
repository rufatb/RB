# PREREGISTER day-158: a close at the 52-week extreme, Claude's trend-persistence thesis (council lab item 20)

Registered 2026-12-03 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python range52_extreme.py --count`) is committed
  with this file. It reads prior-session closes only.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday, with the counting code moved into it unchanged. It gets
  one look.
* **Data:** cached bars only (`.rb-state/report_day_cache`, day-143's
  download, downloaded again on 11-25 under day-155's amendment 1), as items
  17 and 19.

## The question

* **Why.** Claude's longs on the last two mornings rested on one reading, and
  its shorts on the mirror of it:
  * 12-02, LONG CNR.TO, the Top 2: "closed 184.55, near prev_high 184.62, at
    a 52-week high (range52_pos 1.0) on a +1.13 ATR move … a prior-day trend
    has not been shown to be fully priced by 09:46". The council endorsed it
    4 of 4.
  * 12-02, its second long, CP.TO: "at a 52-week high (range52_pos 1.0) …
    it rests on momentum carrying past the open".
  * 12-03, LONG BAM.TO, the Top 2: "range52_pos 1.0, rvol 1.71, macd_hist
    +0.37 and close at prev_high 78.69 above vwap 78.04; trend persistence is
    not a gap effect priced at the open". The council endorsed it 4 of 4.
  * The shorts: 12-02 GIL.TO "near its 52-week low (0.04)"; 12-03 IVN.TO
    "persistent selling near the 52w low (0.025)", which the council chose
    as its own short, 4 of 4.

  The thesis: a name closing at or near its 52-week high keeps rising after
  the open, and one at or near its 52-week low keeps falling. The brief shows
  every model `range52_pos`.
* **Does following the 52-week extreme earn anything the next session?** That
  means LONG at or near the high and SHORT at or near the low, from 09:45 to
  the close, against XIU.
* **If it does,** it could break ties among Claude's nominations. **If it
  reverses,** a remove-only pass-over could be proposed: drop a Claude pick
  that follows a 52-week extreme. Either goes to the owner as a proposal, never
  live from this slot.
* **What is known so far.**
  * Day-85/86, H5 (#39): ranking US names by their distance from the 52-week
    high, held 5 and 20 sessions, leaned toward reversal (5 days −0.371%,
    |t| = 2.46) and failed on concentration. Another horizon, another market,
    a decile sort.
  * Day-117's field scan (unregistered): the 52-week position, as a rank,
    had no correlation with 09:45 → close on 4,601 replay name-days
    (|IC| ≤ 0.035, |t| ≤ 0.9). The extreme itself, as a setup, was never
    split out.
  * Following the last session's move was null: a move of 1 ATR or more
    (#47), a three-day run (#61). Following a move against the sector leaned
    toward reversal: any size (#53), on heavy volume (#74).
  * Published work: stocks near their 52-week high outperform over the
    following months (George and Hwang, 2004), and investors anchor on it
    (Li and Yu, 2012). Neither measures the next session's 09:45 → close.

## The definitions

All on dividend-adjusted daily bars.

* **The prior session** is d−1, the market's session before d. The name needs
  a bar on d−1 and 252 daily bars up to and including it.
* **The position**, with the brief's own arithmetic
  (`daily_technicals.context`, `range52_pos`):
  `pos = (close(d−1) − L) / (H − L)`, where H and L are the highest and lowest
  closes of the 252 bars ending at d−1. A flat range has no position.
* **The setup:**
  * **LONG** when pos ≥ 0.95: at or near the 52-week high;
  * **SHORT** when pos ≤ 0.05: at or near the 52-week low.

  The band holds every case above: BAM, CNR and CP at 1.0, IVN at 0.025, GIL
  at 0.04.
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − XIU's 09:45 → close)`, in %.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close is
    the session's last bar (the record's window), as items 17 and 19.
  * An event whose name or XIU has no such bar on d is not scored, and it is
    counted.
  * Each (name, session) is one event, and each event is one pick.
  * The benchmark is the market, as item 17's: the setup is the name's own
    position, not a move against its sector. The sector-relative outcome is
    printed beside it.

## The data (all cached; no API call for the verdict)

* **Primary.**
  * The 150 names: `data/report_day143_names.json`.
  * FMP 15-minute session prices, 2024-01-02 → 2026-10-29, for the outcome.
  * FMP dividend-adjusted daily bars, from 2015-06-01, for the setup.
  * **Counted at registration** (`python range52_extreme.py --count`; prior-
    session closes only; no price on d was read):
    * 25,466 setups: 22,584 LONG and 2,882 SHORT;
    * on all 711 sessions, across 149 names;
    * out of 105,319 name-days with a position (24% are setups);
    * 10,817 of them at the exact extreme (pos = 1.0 or 0.0).
  * **The setups are 89% LONG.** In 2024–2026, on today's list, a quarter of
    all name-days sat in the top twentieth of their 52-week range. That is
    the survivor shape day-138 warns about. The bar below therefore asks both
    legs to agree, beside the point-in-time S&P 500.
* **Secondary, signs only.** Daily bars have no 09:45 price, so the outcome
  there is open → close on d.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against XIU's open → close. Counted: 77,727 setups on 2,613 sessions
    (61,964 LONG, 15,763 SHORT), from 2016-06-01, once 252 bars exist.
  * **(b) The point-in-time S&P 500.** This is the survivor check (day-138's
    rule): it counts only members on d, by day-138's membership intervals. The
    outcome is against SPY's open → close. Counted: 267,283 setups on 2,620
    sessions (210,375 LONG, 56,908 SHORT), on 655 names.

## The bar (seed 158)

* **The statistic** is the mean of y over the events, with a
  session-clustered t (`replay_fmp_analyst.clustered`).
* **FOLLOWS (supports a tie-break by the setup)** needs all of:
  * mean > 0 with t ≥ 3;
  * all four blocks positive. The blocks are equal numbers of events in date
    order;
  * a placebo p < 0.01, one-sided. Each event moves to a random session of
    the same name at least 5 sessions away, keeping its side, and the mean is
    recomputed. There are 2,000 draws, and p is the share at or above the
    observed mean. This is the survivor guard on the primary: a name that
    drifted up all window drifts up on its placebo sessions too;
  * the per-pick edge above the measured cost: mean − 0.13% > 0;
  * **both legs' means positive** (LONG and SHORT apart). New against items
    17 and 19, for the 89% long population: a survivor drift lifts the LONG
    leg and sinks the SHORT one, so it cannot make both positive;
  * both secondary panels' means positive.
* **REVERSES (supports a remove-only pass-over)** needs:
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
    trip, as on day-153, day-156 and day-157.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #75.

## Beside the verdict (descriptive, never a verdict)

* **The two legs apart:** LONG at or near the high; SHORT at or near the low.
  The LONG leg is a long rule on today's list (day-138), so read it beside the
  S&P 500 panel's LONG leg.
* **The exact extreme** (pos = 1.0 or 0.0, the close IS the 52-week closing
  high or low) against the rest of the band, and the band by tier: 0.95 to
  0.98, 0.98 to below 1.0, and 1.0 (the mirror for SHORT).
* **On a big move:** the setups whose d−1 move was 1 ATR or more the trend's
  way (CNR.TO on 12-02), against the rest.
* **On heavy volume:** rvol of 1.5 or more on d−1 (BAM.TO on 12-03), against
  the rest.
* **Against the sector's median** 09:45 → close (day-137's sectors), and raw.
* **Other windows on d:**
  * open → 09:45, before the entry;
  * 09:45 → noon.
* **By year:** 2024, 2025, 2026.
* **Hit rates** beside every mean.
* **The live record.** Claude's council nominations since 2026-10-14
  (`data/model_picks.csv`, kind `nominated`) whose side follows a 52-week
  extreme on the prior session:
  * the count, the hit rate and the mean `r_pct`, against Claude's other
    nominations;
  * the same definitions, on FMP daily bars for the 150 names fetched at the
    run (no model), because the cache ends 10-29;
  * far too few to judge.

## What a result changes

* **Nothing live.**
  * A FOLLOWS goes to the owner as a proposed tie-break among Claude's
    nominations.
  * A REVERSES goes as a proposed remove-only pass-over of a Claude pick that
    follows a 52-week extreme.
  * Either goes live only with the owner's yes, under its own registration
    and a forward shadow.
* A NULL or UNDERPOWERED is rejection #75. Nothing is built from it.

## Not blind, said plainly

* **The related results above** (#39, day-117's field scan, #47, #53, #61,
  #74) are known. No split by the 52-week extreme, and no outcome conditioned
  on it, has been computed on any panel for the next session.
* **The counts above** were computed at registration: how many setups, by
  side and panel. No return was read.
* **The live record's totals are known:** "Claude (nominated, forced)" reads
  77/136 (57%), +0.02% gross, on 12-03's scoreboard.
* **12-02's cases are scored and known:** LONG CNR.TO +0.60%, LONG CP.TO
  +1.22%, SHORT GIL.TO −1.49% (09:45 → close). 12-03's BAM.TO and IVN.TO were
  not known at registration. All of these sessions are outside every window
  here.

## Cost

* None for the verdict: cached bars, no model.
* About 150 FMP daily calls for the descriptive live record.
