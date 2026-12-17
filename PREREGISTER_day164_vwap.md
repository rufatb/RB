# PREREGISTER day-164: the prior close against its VWAP, the council's "closed above VWAP" reading (council lab item 25)

Registered 2026-12-17 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python vwap_side.py --count`) is committed with this
  file. It reads prior-session bars only.
* **New data, fetched for this test.** The cached fifteen-minute prices
  (day-143's cache) keep four prices a day and no volume, so a VWAP cannot be
  rebuilt from them. `python vwap_side.py --fetch` downloaded FMP's
  fifteen-minute bars with volume for the 150 names, 2023-12-01 → 2026-10-29
  (35 months each), and kept per session only the bar count, the VWAP, the last
  close and the volume (`.rb-state/vwap_day164`). Those files hold session d's
  numbers too; the counting code reads them only as some later session's d−1.
* **The outcome** comes from day-143's cache, unchanged, as items 17 to 24.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday (12-18), with the counting code unchanged. It gets one
  look.

## The question

* **Why.** On 2026-12-17 the Top 2's SHORT ATD.TO was Claude's, and its reason
  ended on the VWAP: "Closed 83.80, below VWAP 84.06. A weak close with no new
  catalyst may see continued distribution." Its LONG CLS.TO was endorsed on
  the mirror: Claude's ballot read "a close of 332.94 near the 333.66 high
  above VWAP 323.56 … favour continuation".
  * Claude's ballot cited the VWAP on 5 of its 10 votes that morning: CNQ.TO
    ("a close near the 62.07 high above VWAP support CNQ"), CNR.TO ("closed at
    the 168.45 low below VWAP 169.39 … drift favours the short") and an
    objection to the council's own SHORT AG.TO ("closed … above VWAP 14.87 …
    so intraday buyers absorbed the deal dilution").
  * Gemini's SHORT BMO.TO: "closed below its VWAP of 208.99".

  It is not one morning's habit. Across the 17 councils frozen since 11-25
  (`.rb-state/reports.sqlite3`), 149 of 828 final votes cite the VWAP, on 15
  of the 17 councils (a regular-expression count of the arguments' text):
  * 100 read it on the close's own side: they endorse a pick on the side the
    prior close sat against its VWAP, or oppose one against it;
  * 9 read it the other way;
  * 26 abstained, and 14 are mixed or unclear.

  50 of the 207 proposers' reasons on those tables cite it too.

  The thesis: a close above the session's VWAP is buying that carries on after
  the next open, and a close below it is selling that does. So a pick on the
  close's side wins after the entry, and a pick against it loses. The brief
  shows every model `vwap` beside `last` and `prev_close`.
* **Does a pick on the prior close's VWAP side win the next session?** That
  means LONG when d−1 closed above its VWAP and SHORT when it closed below,
  from 09:45 to the close, against XIU.
* **If it follows (the members' reading),** a remove-only pass-over could be
  proposed: drop a Claude pick against its prior close's side (a LONG that
  closed below its VWAP, a SHORT that closed above). **If it reverses,** the
  members' reading endorses losers; the owner is told, and a tie-break could
  be proposed. Either goes to the owner as a proposal, never live from this
  slot.
* **What is known so far.**
  * **Day-117's field scan** (59 sessions, 4,601 name-days): "last vs VWAP"
    ranks nothing for 09:45 → close (|IC| ≤ 0.035, |t| ≤ 0.9). It was ranked
    alone; its side was never scored as a pick.
  * **#44, the owner's VWAP rule** (day-117): LONG above TODAY's VWAP at
    09:45, SHORT below, with opening rvol > 1.2. 809 of 1,676 right (48.3%),
    −0.013% a flag, placebo p 0.90. That is session d's own VWAP at the entry;
    this is d−1's VWAP at its close.
  * **The close at the session's high or low** (#78, item 23): null. A close at
    its high usually sits above its VWAP, so item 23's setups are mostly
    inside this one. This population is far wider: about every name-day with a
    complete prior session.
  * **Related setups, all null from the 09:45 entry:** a move of 1 ATR or more
    (#47), a move against the sector (#53, #74), a three-day run (#61), a
    name's intraday habit (#67), the 52-week extreme (#75), an RSI extreme
    (#77), the trend (#79). Intraday momentum in the first half hour was null
    (day-130 H5).
  * **Published VWAP work** is about execution benchmarks and the same
    session's price against its own VWAP, not the prior session's close.

## The definitions

* **The prior session** is d−1, XIU's session before d on the cache's daily
  calendar.
* **The VWAP of d−1** uses the brief's own arithmetic (`metrics.vwap`):
  `sum((H + L + C) / 3 × V) / sum(V)` over the regular session's bars with
  volume. The bars are FMP's fifteen-minute bars, stamped at their start, 09:30
  through 15:45. The brief uses Yahoo's five-minute bars; the check below
  measures how often the two agree.
* **The last close of d−1** is the 15:45 bar's close, the session's last bar.
  The brief's `last` is its 15:55 five-minute bar's close.
* **A complete session.** The brief carries a `vwap` only for a name whose
  prior session has the complete bar grid (day-98's rule; day-133), so a
  setup needs all 26 fifteen-minute bars of d−1, with volume and a last close.
* **The setup:**
  * **LONG** when d−1's last close is above its VWAP (CLS.TO on 12-16: 332.85
    against 323.56);
  * **SHORT** when it is below (ATD.TO on 12-16: 83.80 against 84.06);
  * a close exactly at the VWAP, or an incomplete session, is no setup.
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − XIU's 09:45 → close)`, in %.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close is
    the session's last bar (the record's window), as items 17 to 24.
  * An event whose name or XIU has no such bar on d is not scored, and it is
    counted.
  * Each (name, session) is one event, and each event is one pick.

## The check against the brief (inputs only)

`python vwap_side.py --brief` takes the brief of 12-17 (its rows describe
12-16), and for every name carrying both `vwap` and `last`, computes this
file's VWAP and last close on FMP's fifteen-minute bars of 12-16.

* **On 12-16 (inputs only):** 112 names carried both; 107 of them (96%)
  sit on the same side of the VWAP in both. The other 5 (QSR.TO, CG.TO,
  APTX.TO, EFN.TO, TFII.TO) closed within 0.1% of the brief's VWAP. The two
  sources' VWAPs differ by at most 0.61% (QSR.TO).
* The brief's `last` and its `prev_close` (the official close) sat on
  different sides of the VWAP for 2 of those 112 names.

## The data

* **Primary.**
  * The 150 names: `data/report_day143_names.json`.
  * Sessions d from 2024-01-02 to 2026-10-29; the outcome from day-143's cache.
  * **Counted at registration** (`python vwap_side.py --count`; prior-session
    bars only; no price on d was read):
    * 99,442 setups: 51,971 LONG and 47,471 SHORT (52% LONG);
    * on 709 of the 711 sessions, across all 150 names. The two others follow
      the half-day sessions of 2024-12-24 and 2025-12-24 (a 13:00 close, 14
      bars), which are never complete;
    * out of 105,585 prior sessions fetched in the window, 99,844 with the
      complete grid;
    * 12,010 of them (12%) closed 1% or more from their VWAP.
  * **The fetch:** 150 names, 35 months each, no month failed or reached
    FMP's cap.
  * **The one-bar proxy beside the fifteen-minute VWAP** (inputs only): on
    85,230 of 98,801 primary name-days (86%), the daily close against
    `(H + L + C) / 3` sits on the same side as the 15:45 close against the
    VWAP.

* **Secondary, signs only.** Daily bars carry one bar a session, so their only
  VWAP is the one-bar typical price, `(H + L + C) / 3`. Its side is the close
  against the middle of the day's range (`2C > H + L`): item 23's question at
  the half instead of the tenths. That is the weakest link of this design,
  said plainly; the agreement above says how close the proxy sits to the
  fifteen-minute VWAP. The outcome there is open → close on d.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against XIU's open → close.
  * **(b) The point-in-time S&P 500.** This is the survivor check (day-138's
    rule): it counts only members on d, by day-138's membership intervals. The
    outcome is against SPY's open → close.

* **Counted at registration** (prior-session bars only):
  * (a) 384,045 setups on 2,717 sessions across the 150 names (195,179 LONG,
    188,866 SHORT);
  * (b) 1,348,718 setups on 2,722 sessions across 677 names (698,164 LONG,
    650,554 SHORT).

## The bar (seed 164)

Items 20 to 24's bar, unchanged.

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
* **REVERSES (the members' reading endorses losers)** needs:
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
    trip, as on items 18 to 24.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #83.

## Beside the verdict (descriptive, never a verdict)

* **The two legs apart:** LONG after a close above the VWAP; SHORT after one
  below.
* **Far from the VWAP:** a close 1% or more from it, against nearer.
* **Item 23's setup:** the events whose d−1 close also sat in the top tenth
  (LONG) or bottom tenth (SHORT) of its range, against the rest.
* **On heavy volume:** d−1's relative volume of 1.5 or more (its volume against
  the prior 20 sessions' mean), against the rest.
* **On a big move:** the events whose d−1 move was 1 ATR or more the close's
  way, against the rest (#47's setup inside this one).
* **The official close:** the events whose d−1 daily close sat on the other
  side of the VWAP from the 15:45 bar's close, counted.
* **Against the sector's median** 09:45 → close (day-137's sectors), and raw.
* **Other windows on d:**
  * open → 09:45, before the entry;
  * 09:45 → noon.
* **By year:** 2024, 2025, 2026.
* **Hit rates** beside every mean.
* **The live record.** Claude's council nominations since 2026-10-14
  (`data/model_picks.csv`, kind `nominated`), split by their prior session's
  close against its VWAP: on the close's side, or against it.
  * The count, the hit rate and the mean `r_pct` of each.
  * The same definitions, on FMP's fifteen-minute bars of each nominated
    name's prior session, fetched at the run (no model), because the download
    ends 10-29.
  * Far too few to judge.

## What a result changes

* **Nothing live.**
  * A FOLLOWS goes to the owner as a proposed remove-only pass-over of a
    Claude pick against its prior close's VWAP side.
  * A REVERSES goes to the owner as a finding that the members' VWAP reading
    endorses losers, with a proposed tie-break among Claude's nominations.
  * Either goes live only with the owner's yes, under its own registration
    and a forward shadow. The members' prompts are never re-worded against
    this test.
* A NULL or UNDERPOWERED is rejection #83. Nothing is built from it; the VWAP
  stays in the brief as context.

## Not blind, said plainly

* **The related results above** (day-117's field scan, #44, #47, #53, #61,
  #67, #74, #75, #77, #78, #79, day-130 H5) are known. No split by the prior
  close's side of its VWAP, and no outcome conditioned on it, has been
  computed on these panels for the next session.
* **The counts above** were computed at registration: the setups by side and
  panel, the proxy's agreement and the brief check. No return was read.
* **The members' citations** (149 of 828 final votes) were counted from the
  frozen councils' text, with no outcome.
* **The live record's totals are known:** "Claude (nominated, forced)" reads
  97/175 (55%), +0.04% gross and −0.09% net, on 12-17's scoreboard. 12-17's
  CLS.TO and ATD.TO are not scored at registration. Every live case is
  outside every window here.

## Cost

* FMP only: 5,250 calls for the download and 112 for the brief check at
  registration, and about 150 at the run for the live record.
* No model.
