# PREREGISTER day-157: a heavy-volume move against the sector, Claude's recurring thesis (council lab item 19)

Registered 2026-12-01 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python volume_relative.py --count`) is committed
  with this file. It reads prior-session prices and volumes only.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday, with the counting code moved into it unchanged. It gets
  one look.
* **Data:** cached bars only (`.rb-state/report_day_cache`, day-143's
  download, downloaded again on 11-25 under day-155's amendment 1).

## The question

* **Why.** Claude's only pick on each of the last two mornings rested on one
  reading:
  * 11-30, SHORT ERO.TO: "fell while gold peers rose 4.95% (rel -7.99%),
    rvol 1.81 … Heavy-volume relative weakness can persist after the open."
  * 12-01, SHORT EMP-A.TO: "move_atr -1.96, r0 -2.96 and rel_sector -3.50 on
    rvol 2.19, closing near the low at 49.14; distribution may persist past
    the open". All four council members endorsed it on the same numbers.
  * Its other nominations read the same way. SHORT TRI.TO on 12-01:
    "rel_sector -4.25 … on rvol 1.76". LONG BAM.TO on 11-30: "rvol 1.64 with
    close 76.62 near prev_high".

  The thesis: a move against the sector made on heavy volume carries on
  after the open. The brief shows every model `rel_sector_pct` and `rvol`.
* **Does following such a move earn anything the next session?** That means
  LONG after a rise against the sector and SHORT after a fall, from 09:45 to
  the close, against the sector.
* **If it does,** it could break ties among Claude's nominations. **If it
  reverses,** a remove-only pass-over could be proposed: drop a Claude pick
  that follows a heavy-volume move against the sector. Either goes to the
  owner as a proposal, never live from this slot.
* **What is known so far.**
  * Day-137 H1 (#53): following any move of 1% or more against the sector
    leaned toward reversal. That was −0.044% a name-day, t = −2.75,
    n = 38,438, short of the bar. The ten-year daily panel read −0.016%
    (t = −1.61). It was never split by volume.
  * Day-117's field scan: neither `rvol` nor the sector-relative move, each
    taken alone, had any rank correlation with 09:45 → close (|t| < 0.9).
  * Published work on US stocks, at daily to monthly horizons, mostly leans
    against the thesis:
    * a daily move on high volume tends to be reversed more, not less
      (Campbell, Grossman and Wang, 1993);
    * high-volume moves continue only where trading is informed (Llorente,
      Michaely, Saar and Wang, 2002);
    * unusually high volume is followed by higher returns whichever way the
      price moved (Gervais, Kaniel and Mingelgrin, 2001), which is a long
      lean.

    None of it measures 09:45 → close on the TSX.

## The definitions

All on dividend-adjusted daily bars.

* **The prior session** is d−1, the market's session before d. d−2 is the
  one before that.
  * For the move, the name's bars on d−2 and d−1 must be the market's
    consecutive sessions.
  * For `rvol`, its bars d−21 … d−1 must be.
* **The move:** `move = 100 × (close(d−1) / close(d−2) − 1)`, as day-137.
  * The brief computes the same move with close(d−1) as its base
    (`move_atr × atr_pct`). The two differ by a fraction of the move.
* **Against the sector:** `rel = move − the median move of the name's sector
  on d−1`.
  * The median includes the name itself.
  * It is taken over the 150 names with a move that session, and the sector
    needs at least 3 of them. Sectors are the `sector` labels of
    `data/tsx_sectors.json`, as in `prepare_factor_pool.sector_context`.
  * Healthcare has one member on the list, so that name never has a `rel`, as
    in the brief.
* **Relative volume:** `rvol = volume(d−1) / the mean volume of the 20
  sessions before d−1` (`daily_technicals.from_series`).
* **The setup:** |rel| ≥ 1.0% and rvol ≥ 1.5. That is day-137 H1's
  population, cut to heavy volume.
  * **Side:** LONG when rel > 0, SHORT when rel < 0.
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − its sector's median 09:45 → close)`,
  in %. This is day-137 H1's primary outcome. It measures the stock's own
  part, since the thesis is about the stock against its sector.
  * The sector median is taken over the sector's names with a bar on d, the
    name included, and needs at least 3. Otherwise the event is not scored,
    and it is counted.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close
    is the session's last bar (the record's window).
  * Each (name, session) is one event, and each event is one pick.

## The data (all cached; no API call for the verdict)

* **Primary.**
  * The 150 names: `data/report_day143_names.json`.
  * FMP 15-minute session prices, 2024-01-02 → 2026-10-29, for the outcome.
  * FMP dividend-adjusted daily bars, from 2015-06-01, for the setup.
  * **Counted at registration** (`python volume_relative.py --count`; prior-
    session prices and volumes only; no price on d was read):
    * 7,580 setups: 3,594 SHORT and 3,986 LONG;
    * on 698 of 711 sessions, across 149 names;
    * 3,315 with rvol of 2 or more, and 4,513 with |rel| of 2% or more.
  * **The parent population** (|rel| ≥ 1%, any rvol), counted the same way:
    40,566 setups. By rvol:

    | rvol | Setups |
    |---|---:|
    | below 1.0 | 20,808 |
    | 1.0 to 1.5 | 12,118 |
    | 1.5 to 2.0 | 4,265 |
    | 2.0 or more | 3,315 |
    | none (too little history) | 60 |
* **Secondary, signs only.** Daily bars have no 09:45 price, so the outcome
  there is open → close on d.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against the sector's median open → close. Counted: 29,864 setups on 2,683
    sessions (13,825 SHORT).
  * **(b) The point-in-time S&P 500.** This is the survivor check (day-138's
    rule): it counts only members on d, by day-138's membership intervals.
    * The cache carries no sector labels for it, so here `rel` is the move
      against SPY's move on d−1, and the outcome is against SPY's open →
      close.
    * Counted: 93,056 setups on 2,701 sessions (48,412 SHORT), on 674 names.

## The bar (seed 157)

* **The statistic** is the mean of y over the events, with a
  session-clustered t (`replay_fmp_analyst.clustered`).
* **FOLLOWS (supports a tie-break by the setup)** needs all of:
  * mean > 0 with t ≥ 3;
  * all four blocks positive. The blocks are equal numbers of events in date
    order;
  * a placebo p < 0.01, one-sided. Each event moves to a random session of
    the same name at least 5 sessions away, keeping its side, and the mean is
    recomputed. There are 2,000 draws, and p is the share at or above the
    observed mean;
  * the per-pick edge above the measured cost: mean − 0.13% > 0;
  * both secondary panels' means positive.
* **REVERSES (supports a remove-only pass-over)** needs:
  * mean < 0 with t ≤ −3;
  * all four blocks negative;
  * the placebo p < 0.01 the other way: the share of draws at or below the
    observed mean;
  * both secondary panels' means negative.
* **The control.** A planted 0.20% an event must show at t ≥ 3. It is
  computed as 0.20 / se, never (mean + 0.20) / se. Otherwise the verdict is
  UNDERPOWERED. The smallest effect detectable at 80% power (2.8 × se) is
  printed beside it.
  * 0.20% is the smallest edge that would matter: it clears the 0.13% round
    trip, as on day-153 and day-156.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #74.

## Beside the verdict (descriptive, never a verdict)

* **The two legs apart:** SHORT after a fall against the sector; LONG after a
  rise. The LONG leg is a long rule on today's list (day-138), so read it
  beside the S&P 500 panel.
* **The volume contrast.** The primary against the low-volume complement
  (|rel| ≥ 1%, rvol below 1.0), each scored the same way, and their
  difference by session. This is the comparison the published work makes.
* **The parent by rvol tier:** below 1.0, 1.0 to 1.5, 1.5 to 2.0, and 2.0 or
  more.
* **rvol of 2 or more,** and **|rel| of 2% or more.**
* **The close at the extreme.** On d−1 the close sat in the top fifth of the
  day's range for a rise, or the bottom fifth for a fall ("closing near the
  low"), against the rest.
* **Against XIU, and raw,** on the primary population.
* **Other windows on d:**
  * open → 09:45, before the entry;
  * 09:45 → noon.
* **By year:** 2024, 2025, 2026.
* **Hit rates** beside every mean.
* **The live record.** Claude's council nominations since 2026-10-14
  (`data/model_picks.csv`, kind `nominated`) whose side follows a
  heavy-volume move against the sector on the prior session:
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
    follows a heavy-volume move against the sector.
  * Either goes live only with the owner's yes, under its own registration
    and a forward shadow.
* A NULL or UNDERPOWERED is rejection #74. Nothing is built from it.

## Not blind, said plainly

* **The related results above** (#53 and day-117's field scan) are known. The
  parent population's overall mean (day-137, through 10-02) leans toward
  reversal. No split of it by volume, and no rvol-conditioned outcome, has
  been computed on any panel.
* **The live record's totals are known:** "Claude (nominated, forced)" reads
  71/128 (55%), −0.02% gross, on 12-01's scoreboard.
* **11-30's ERO.TO and 12-01's EMP-A.TO** prompted this. 11-30's outcome has
  been scored; 12-01's was not known at registration. Both sessions are
  outside every window here.

## Cost

* None for the verdict: cached bars, no model.
* About 150 FMP daily calls for the descriptive live record.
