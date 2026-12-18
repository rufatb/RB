# The council lab: one registered improvement step a weekday

The owner, 2026-10-24: "Continue creative improvements for council picks
logic every morning."

## The slot

* **When.** Weekdays at 10:10 ET, after the morning's email is out, a
  scheduled task in this session ("RB council lab") runs one step of this
  file.
* **Until when.** The step ends by 11:40 ET, so the noon check (11:58) never
  waits behind it.
* **What a step is:** one of
  * write and commit a registration;
  * run a registered test on history;
  * write up a result.

  An idea that needs more than one slot carries on the next weekday.
* **If the morning's delivery is not done** when the slot fires, the slot does
  nothing until it is.

## The rules (the house rules, restated for the slot)

1. **Register first** (`PREREGISTER_*.md`, committed before any return is
   computed). The bar never moves: t ≥ 3 by session plus a placebo, a planted
   control, the smallest detectable effect stated, net of the 0.13% round
   trip.
2. **History before forward.** Test on what is already held:
   * the day-117 replay pools;
   * the day-122 release archive;
   * FMP 5- and 15-minute bars from 2024;
   * ten years of daily bars.

   A forward shadow is only for an idea that passes, or one history cannot
   test.
3. **Never judge a long-only or event rule on today's list** (day-138). Use the
   point-in-time check.
4. **Nothing live changes from the slot.**
   * A passing idea goes to the owner as a proposal.
   * Only a remove-only rule the owner approves goes live, under its own
     registration, as on day-135d and day-137.
   * Prompts are never re-worded against a replay.
5. **No OpenRouter spend without the owner's yes.** That means Claude, the web
   scout and other models. The credit is nearly gone and the mornings need
   it. DeepSeek, FMP and the cached data are fine to use.
6. **Every result is written to:**
   * STRATEGY.md (numbered as a rejection or an adoption);
   * an `AUDIT_` file;
   * CLAUDE.md's top section;
   * the table below.

   Then main is pushed, the session branch mirrors it, and the owner gets a
   five-line note.

## The backlog

Ordered by what a result could change, then by cost.

| # | Idea | Why it might help | What is already known | Test | Cost | Status |
|---|---|---|---|---|---|---|
| 1 | **A stop within reach, on the record** | Day-140 arm A's question on 172 picks instead of ~60 | The forward test can detect only ~1.5–1.9% a pick | The record's desk picks (Claude, DeepSeek, Gemini; selected and nominated; 09-17 → 10-23, 10-15 left out): own level within 1 ATR of the 09:45 entry vs not | None | Done: FAIL, rejection #57 (`AUDIT_day141_reach_history.md`) |
| 2 | **Ask the news desk about the open** | The prompt asks 09:45 → close; day-139 scores open → close | The day-122 reads from the open: +0.09%, t = 0.71 | One registered re-worded prompt, one look, on the 419-release archive (the bodies are refetched from the wire; the probe found no memory of prices) | DeepSeek, ~130 calls (one per session and wording) | Done: NULL, rejection #58 (`AUDIT_day142_newsdesk_open_prompt.md`) |
| 3 | **Skip a pick the open already paid** | The owner's day-138 rule: "the price shouldn't already have changed" | Continuation after a further gap was null (day-132); never tried as a remove-only gate | The record's desk picks whose open gap ran ≥ 1 ATR their way, vs the rest | None | Closed without a test: the record cannot judge it (1 of 189 positions opened ≥ 1 ATR its way), and history (#42) leans against it |
| 4 | **A report-day size rule** | A name reporting before the open swings wider; skipping it is a size rule, like day-137's | Report-day direction was null (#46); size untested | Ten years of daily bars, volume-confirmed report dates (day-135b): next-session sd on report days vs others | None | Done: FAIL, rejection #59 (`AUDIT_day143_report_day.md`): the window swings 1.55× (S&P 500 2.06×), but leans long (t = 2.81) and its placebo reads 1.18× |
| 5 | **One pick a day** | Half the cost, and no same-side stacking | One position per side failed as a size rule (#51); the top pick alone vs two is untested | As written, the record's counted Top 2 (`top2count`): the first slot vs the second. Re-scoped (day-145) to every model's nominations: first-named vs second-named, per model and side, 10-14 → 11-03 | None | Done: NULL, rejection #60 (`AUDIT_day145_best_first.md`): first minus second +0.20% a pick, t = 0.94; a planted 1.0% shows at t = 4.75. Claude's first-named did worse than its second (−0.45%, t = −1.68), not significantly |
| 6 | **Round 1 against the discussion, on history** | Arm B forward needs 40 sessions where both arms pick | The 14 councils before the test (day-140 backfill) show how often the arms differ | A council replay of Round 1 alone, once the day-117 pools are rebuilt (their cache is gone). The backfill: the arms differed on 5 of 12 sessions | DeepSeek and Gemini calls; the discussion's Claude and Jev seats are OpenRouter | Parked (owner, 11-03: Claude leads, so a result would change only a shadow). Day-140 arm B runs on forward |
| 7 | **Weight the desks by their record** | The review's point 5 | No desk's record is beyond \|t\| = 1.1 | — | — | Not before a desk clears a bar |
| 8 | **Claude's reads over longer holds** | The owner, 11-03: "direction didn't come true". A read priced by the open may still be right over days | Holding overnight was worse on the replay (day-130); weeks after earnings, no edge since 2012 (day-135b) | Claude's recorded nominations (10-14 →), scored from the 09:45 entry to the close 1, 3 and 5 sessions later (FMP daily bars), against the same day's close. One registered look | None (FMP) | Done: UNDERPOWERED, rejection #63 (`AUDIT_day147_holds.md`): the pooled model picks (189 over 26 sessions) at three sessions +0.075%, t = 0.17, 95 right; a planted 1.0% shows only at t = 2.50 (smallest detectable 1.73%). One session −0.02%, t = −0.09 (powered); five +0.74%, t = 1.60, all on the short side. Held three sessions against the same day's close: +0.03%, t = 0.30 |
| 9 | **The release on a US listing, before the TSX open** | The one measured signal: a model reading an overnight release calls the gap (+0.21% a call, t = 2.7, day-122), and the TSX open prices it before entry. Interlisted names trade in the US from 04:00 ET | Day-137b sizing: about 75 interlisted pre-market releases from 2026-07 to 10-21; FMP serves US extended-hours 5-minute bars. Liquid names may reprice within minutes, and pre-market spreads are wider | The wire archive's pre-open releases on interlisted names, bodies refetched; Claude (or DeepSeek) reads each; entry on the US listing's first bar after the read, exit at 09:30 (primary), 09:45 and the close; net of a registered pre-market cost | Claude reads about $5 of OpenRouter, or DeepSeek | **Forward desk live from 11-10** (day-149: `us_preopen.py`, `PREREGISTER_day149_us_preopen.md`, the 08:12 ET Routine): DeepSeek's read of each overnight release on the 81 names with a New York listing, with the New York price at the read; judged at 40 sessions with a call, from the read to the 09:30 open. The history replay is registered 11-12 (`PREREGISTER_day151_us_preopen_history.md`; population pinned in `data/us_preopen_history_day151.json` by `us_preopen_history.py --population`): the forward desk's own filter on a clock cut at each morning's read, 2026-07-02 → 11-09, 530 events over 89 sessions on all 81 names (FMP's press feed by month plus the wire archive; 508 read at 08:15, 22 at 08:55). DeepSeek reads each as live; entry the last one-minute extended-hours bar within 30 minutes of the read, exit the 09:30 open, against SPY; the forward bar at seed 151, net of 0.15% a call. **Run 11-13: NULL, rejection #66** (`AUDIT_day151_us_preopen_history.md`): 209 material, priced calls over 72 sessions, read → 09:30 open against SPY −0.27% a session, t = −1.88, placebo p = 0.97, both halves negative; a planted 0.5% shows at t = 3.51. The forward bar is unchanged |
| 10 | **Claude's nominations with reasoning on** | The live Top 2 is one Claude call with reasoning off (`council.ask_claude_openrouter`, max_tokens 4000) | R1 (a reasoning model) and Sonnet 5.5 were no better on the day-117 replay (day-134b); the inputs carry no signal after the open (day-117) | The day-117 replay rebuilt (59 sessions); Claude's nomination question with reasoning on against off, on the day-117 bar; a forward shadow only if it passes | About $35 of OpenRouter | Waiting for the owner: a top-up and a yes |
| 11 | **A council veto on Claude's picks** | Since day-144 the council votes on Claude's picks and cannot replace them; on 11-06 three of four members opposed the long | The council's own choice adds nothing over its table (day-137 M1, t = 0.05); opposition as a gate is untested | Every council position, those with two or more objections against the rest, 09:45 → close; a remove-only proposal if it passes | None | Sized and registered 11-09 (`PREREGISTER_day148_veto.md`; tallies pinned in `data/veto_day148_positions.json`): 239 positions over 23 sessions (10-05 → 10-21 from day-137's tables, 10-26 → 11-09 from the frozen reports), 106 with two or more objections, both groups every session. Not blind: day-137 reported the one-objection split for 10-05 → 10-21. Done 11-11: UNDERPOWERED, rejection #64 (`AUDIT_day148_veto.md`): rest minus vetoed −0.82% a session, t = −2.28, placebo lower p = 0.016, both halves negative; the vetoed positions made +0.50% a session (+0.37% net); a planted 1.0% shows only at t = 2.80 (smallest detectable 1.37%). A veto would have removed winners |
| 12 | **A name's own intraday habit** | Large and published on US data: a stock's past intraday returns persist intraday, and its past overnight returns reverse intraday (Lou, Polk & Skouras 2019). It is known before the open, so it could break ties among Claude's nominations | Untested here. Day-117's field scan had no such field; the level split (overnight against intraday) was rejected on cost (day-87). Expect a few hundredths of a percent a day at best on large caps | The 150 names' cached 15-minute bars (2024-01 → 2026-10): each name's mean 09:45 → close return against XIU over the prior 20 sessions, top fifth against bottom fifth, next session; the overnight version beside it; the point-in-time S&P 500 check on daily bars | None (cached) | Added 11-09 evening (the owner asked for deeper ideas). **Registered 11-16** (`PREREGISTER_day152_intraday_habit.md`): each name's prior-20-session mean 09:45 → close against XIU, top fifth minus bottom fifth on the next session; PERSISTENCE needs t ≥ 3, four blocks, a within-session shuffle placebo p < 0.01 (seed 152), a per-pick edge above 0.13% and both secondary panels positive; a planted 0.10% must show. Anything else is rejection #67. **Done 11-17: UNDERPOWERED, rejection #67** (`AUDIT_day152_intraday_habit.md`): −0.090% a session over 692 sessions, t = −2.52, all four blocks negative (a lean toward reversal, not persistence); a planted 0.10% shows only at t = 2.79. The overnight version +0.02%; the point-in-time S&P 500 +0.006% |
| 13 | **The commodity nowcast** | The owner's pasted "Information Surprise" engine needs an independent estimate; for a commodity producer one exists: last quarter's revenue scaled by the quarter's average commodity price. On 11-09 Equinox's pre-announced ounces times the quarter's gold average gave US$1,068M against a US$987M consensus; it reported US$1,050M | One example, and the shares were flat after hours: the market had done the arithmetic. A surprise's sign matches the reaction 61% of the time (day-148b). FMP holds revenue estimates and actuals back to 2007 for the older names | Miners and oil and gas producers on the list, 2012 → 2026: the side of (nowcast − consensus) beyond a registered threshold, else abstain; the reaction against the sector fund from the close before FMP's date to the close after it; each leg judged alone (day-138's survivor warning) and a point-in-time check on US producers | None (FMP) | Done 11-09 night, at the owner's go: UNDERPOWERED, rejection #65 (`AUDIT_day149_nowcast.md`). Gold and silver producers with a New York listing only (19 names): 159 sided quarters −0.20% a report, t = −0.34; a planted 1.0% shows at t = 1.67 (smallest detectable 2.56%). The nowcast's side matched the revenue surprise 59% of the time (t = 2.37). FMP's revenue consensus agrees between a company's two listings on only 269 of 606 quarters. Oil and copper not tested: no WTI or copper series on the plan |
| 14 | **An event desk with an abstain rule, in shadow** | The pasted engine as a forward test: for each report due in the evening note, a model states consensus, its own estimate and the reason they differ, or abstains | Before a report nothing tested gives a side (previous surprise, peers, run-up: day-138, day-148b). A replay is contaminated for older reports; DeepSeek showed no memory of 2026-07 → 10 (day-122) | Forward: recorded each evening, scored on the surprise's sign and on the reaction against XIU; never sized, never in the Top 2; decided at a registered count of non-abstained calls | DeepSeek; Claude through OpenRouter only with the owner's yes | **Live in shadow from 11-10** (day-149c: `event_desk.py`, `PREREGISTER_day149_event_desk.md`, the 15:14 ET Routine): every report FMP dates for the next session; the model sees no name and no price; a side needs two supplied facts that agree and none against, enforced in code. Judged at the 60th confirmed call with a side, from the close before the report to the close of the session after it. Planted control 5 of 5 with the gate (3 of 5 without it) |
| 15 | **The noon exit, on the live record** | Every Top 2 section prints day-130's note that closing at 12:00 ET "was no worse than holding to the close and swung 15% less", from the day-117 replay; the owner trades the live picks | Day-130 H3 passed on 379 replay picks; the execution lab has measured every live pick's noon exit since 10-11 (and back to 09-17), and the evening review has printed its running comparison | The lab's live positions (pooled kinds, no engine, no shadows), 09-17 → 11-17, each once: 179 positions over 37 sessions. Noon minus close, clustered: mean ≥ −0.05% with t > −2; swing ratio ≥ 1.15 with a session-bootstrap 5th percentile above 1.0; both halves; a planted 0.20% cost must show at t ≥ 3 | None (the committed lab file) | **Registered 11-18** (`PREREGISTER_day153_noon_exit_live.md`). Anything but CONFIRMED is rejection #68; a wording change to the note goes to the owner as a proposal. **Done 11-19: UNDERPOWERED, rejection #68, WORSE flag up** (`AUDIT_day153_noon_exit_live.md`): noon minus close −0.230% a position, t = −2.45, both halves negative; swing ratio 1.22 (bootstrap 5th percentile 1.085); a planted 0.20% shows only at t = 2.13. The afternoon added +0.23%, mostly on shorts. A wording correction to the note is proposed to the owner |
| 16 | **The quality floor, on Claude's past nominations** | The day-150 floor is live and judged forward (harm at 20 sessions with a dropped pick, decision at 40): months away. The record already holds every Claude nomination since 10-14 with its own confidence and its council tally | Day-145c: first-named no better than second, the confidence gap ranks nothing. Day-148: positions with two or more objections did better; every-member endorsement did worst | Claude's nominations 10-14 → 11-19 with a surviving tally (10-22, 10-23 have none): 92 positions over 23 sessions, 67 kept and 25 dropped by the live rule (`council.clears_floor`). Kept minus dropped by day-140's arm A at seed 154; the dropped must lose money net of 0.13%; a planted 1.0% must show at t ≥ 3 | None (the record, the day-148 pin, the frozen reports) | **Registered 11-20** (`PREREGISTER_day154_floor_history.md`; population pinned in `data/floor_day154_positions.json` by `floor_history.py --pin`, no return read). SORTS, REMOVES_WINNERS (dropped beat kept at t ≥ 2, told to the owner), or rejection #69. **Done 11-23: UNDERPOWERED, rejection #69** (`AUDIT_day154_floor_history.md`): kept minus dropped −0.20% a position, t = −0.39, placebo p = 0.65, both halves negative; the dropped made +0.27% (net +0.14%); a planted 1.0% shows only at t = 1.92 (smallest detectable 1.46%). Each leg alone leans the wrong way, below any bar |
| 17 | **The faded gap, Claude's short thesis** | On 11-24 both of Claude's shorts (HUT.TO, CLS.TO) rested on one setup: a gap of a normal day or more that closed back against itself. The brief shows it to every model (`gap_atr`, the prior open and close) | Following a ≥ 1 ATR close-to-close move was null (#47); a name's 20-session intraday habit leaned toward reversal (#67); day-117 found nothing in the gap or VWAP fields alone. The gap and the intraday leg in opposite directions are untested | The 150 names' cached bars, 2024-01 → 2026-10-29: after a faded up-gap SHORT, after a faded down-gap LONG, 09:45 → close against XIU the next session (1,209 events over 357 sessions, counted from the prior session's prices only); the ten-year daily panel and the point-in-time S&P 500 beside it | None (cached) | **Done 11-25: UNDERPOWERED, rejection #70** (`AUDIT_day155_faded_gap.md`). Following the fade, 09:45 → close against XIU: −0.06% an event over 1,209 events, t = −0.52; the blocks disagree; placebo p = 0.91 (0.09 the other way). The ten-year panel +0.03%, the point-in-time S&P 500 −0.01%. A planted 0.30% shows only at t = 2.61 (smallest detectable 0.32%). Nothing live changes |
| 18 | **The sector-fund hedge, on the live record** | Every one-sided Top 2 prints the hedge line (day-148c) with the lab's running live record ("made 0.23% a pick more … swung 21% less", 181 picks on 11-27) beside day-130 H2's replay failure; the owner trades the live picks, and the live sentence has no t, no placebo and no cost for the hedge's own leg | Day-130 H2 failed on the replay (18% less swing, 0.11% a pick less); the execution lab has measured every live pick's beta hedge (`r_vs_etf`) since 09-17, and the line has printed its gross running record since 11-10 | The hedge line's own population (`execution_lab._model_picks`), 09-17 → 11-26, measured both ways: 181 positions over 44 sessions. d = (r_vs_etf − r) − 0.13% × beta, clustered: mean ≥ −0.05% with t > −2; swing ratio ≥ 1.15 with a session-bootstrap 5th percentile above 1.0 (seed 156); both halves; a planted 0.20% cost must show at t ≥ 3 | None (the committed lab file) | **Ran 11-30: UNDERPOWERED, rejection #73** (`PREREGISTER_day156_hedge_live.md`; `hedge_live.py`, 8988219, committed before it ran; `data/hedge_live_day156.json`; read `AUDIT_day156_hedge_live.md`). Net of its own leg +0.105% a position (t = 0.73), gross +0.23% (t = 1.61); swing ratio 1.27 (bootstrap 5th percentile 1.10), both halves; a planted 0.20% shows at t = 1.38 (smallest detectable 0.41%). A wording correction of the line's live sentence goes to the owner as a proposal |
| 19 | **A heavy-volume move against the sector, Claude's recurring thesis** | Claude's only pick on 11-30 (SHORT ERO.TO) and on 12-01 (SHORT EMP-A.TO) rested on one reading, "heavy-volume relative weakness can persist after the open", and the council endorsed both 4 of 4 on the same numbers. The brief shows every model `rel_sector_pct` and `rvol` | Day-137 H1 (#53): following any move of 1% or more against the sector leaned toward reversal (t = −2.75), never split by volume. Day-117: neither field alone ranks anything. Published work on US stocks mostly leans against the thesis | The 150 names' cached bars, 2024-01 → 2026-10-29: \|rel\| ≥ 1% on rvol ≥ 1.5 the prior session, following rel, 09:45 → close against the sector's median the next session (7,580 setups over 698 sessions, counted from prior-session data only); the ten-year daily panel and the point-in-time S&P 500 (market-relative) beside it | None (cached) | **Done 12-02: NULL, rejection #74** (`AUDIT_day157_volume_relative.md`; `volume_relative.py --run`, scoring 694519f committed before any return; `data/volume_relative_day157.json`). Following the heavy-volume move, 09:45 → close against the sector's median: −0.087% a setup over 7,487 setups and 696 sessions, t = −2.88, blocks +0.00/−0.20/−0.01/−0.15%; the placebo puts it below every draw (reverses p < 0.0005). It leans toward reversal, but short of the REVERSES bar (t ≤ −3 and four negative blocks). Powered: a planted 0.20% shows at t = 6.58 (smallest detectable 0.085%). Beside it: the ten-year panel −0.04% (t = −1.64), the point-in-time S&P 500 −0.04% (t = −2.09). Nothing live changes |
| 20 | **A close at the 52-week extreme, Claude's trend-persistence thesis** | Claude's Top 2 long on 12-02 (CNR.TO) and 12-03 (BAM.TO), and its second long on 12-02 (CP.TO), rested on one reading: a close at the 52-week high (`range52_pos` 1.0) carries on after the open; its shorts GIL.TO (12-02, 0.04) and IVN.TO (12-03, 0.025, the council's own short) on the mirror. The council endorsed BAM and CNR 4 of 4 | Day-85/86 H5 (#39): 52-week-high proximity on US names, 5 and 20 sessions, leaned toward reversal. Day-117's field scan: the 52-week position ranks nothing for 09:45 → close (\|t\| ≤ 0.9); the extreme itself was never split out. Following the last move was null (#47, #61) | The 150 names' cached bars, 2024-01 → 2026-10-29: pos ≥ 0.95 LONG, pos ≤ 0.05 SHORT (the brief's own arithmetic, 252 closes ending at d−1), 09:45 → close against XIU the next session (25,466 setups on all 711 sessions, 89% LONG, counted from prior-session closes only); the ten-year daily panel and the point-in-time S&P 500 beside it. Both legs must agree, beside the S&P 500 (day-138) | None (cached) | **Done 12-04: NULL, rejection #75** (`AUDIT_day158_range52.md`; `range52_extreme.py --run`, c23b154; `data/range52_day158.json`). −0.013% a setup over 25,153, t = −0.58, blocks disagree; LONG +0.002%, SHORT −0.13%; the placebo draws average +0.03% (the list's long drift); a planted 0.20% shows at t = 8.77 (smallest detectable 0.064%). Open → 09:45, before the entry, +0.040% (t = 3.12). Nothing live changes |
| 21 | **A risk-off morning and beta, Claude's VIX thesis** | On 12-07 all four of Claude's nominations rested on one reading of the morning, the VIX's rise before the open (+5.03% in the brief): LONG TRP.TO and FTS.TO as defensives, SHORT CLS.TO and HUT.TO as high beta ("high-beta weakness can extend past 09:46"). The Top 2 was TRP and CLS; the council endorsed CLS 4 of 4 | Day-147c (#62): nothing at 09:45 reads the market's direction after 09:45 (SPY's version t = −0.72). A beta spread is mostly that bet scaled by the beta gap; its rotation part was never measured. FMP serves no VIX bar before 09:30 | The 150 names' cached bars, 2024-01 → 2026-10-29: on a risk-off morning (SPY's pre-market move at 08:45, the brief's minute, ≤ −0.40%) the low-beta fifth LONG and the high-beta fifth SHORT (beta on XIU over the prior 60 sessions), the mirror on a risk-on one (≥ +0.40%), 09:45 → close against XIU: 14,170 setups over 243 sessions (102 risk-off, 141 risk-on), counted from the reads and prior closes only. Both reads' legs must agree. The VIX's 09:35 read, the ten-year daily panel and the point-in-time S&P 500 (SPY's opening gap) beside it | FMP 5-minute bars (about 1,460 calls), no model | **Done 12-08: NULL, rejection #76** (`AUDIT_day159_riskoff_beta.md`; `riskoff_beta.py --run`, 7774a68; `data/riskoff_beta_day159.json`). −0.018% a setup over 13,995, t = −0.30, blocks disagree; risk-off −0.022%, risk-on −0.015% (each t = −0.21); placebo p 0.92; secondary panels disagree (list ten years +0.067%, S&P 500 −0.0001%); a planted 0.20% shows at t = 3.30 (smallest detectable 0.17%). The market's part removed +0.045% (t = 0.89); XIU sided by the read −0.059%. Nothing live changes |
| 22 | **An RSI extreme at the prior close, the council's overbought objection** | On 12-09 no member endorsed Claude's LONG CAE.TO, each citing its RSI of 74.7 ("overbought", "stretched"); across the 11 councils frozen since 11-25, 83 of 1,310 ballot arguments cited an RSI extreme, 56 of them objections. If a pick on the extreme's own side loses after 09:45, the objection could become a remove-only rule | Day-117's field scan: RSI as a rank ranks nothing for 09:45 → close (\|IC\| ≤ 0.035); the extreme was never split out. Related setups were null from the 09:45 entry: the 52-week extreme (#75), a move of 1 ATR or more (#47), a three-day run (#61); a heavy-volume move against the sector leaned toward reversal (#74) | The 150 names' cached bars, 2024-01 → 2026-10-29: LONG at RSI ≥ 70, SHORT at RSI ≤ 30 (the brief's `metrics.rsi` on daily closes up to d−1), 09:45 → close against XIU the next session (13,108 setups on all 711 sessions, 82% LONG, counted from prior-session closes only); the ten-year daily panel and the point-in-time S&P 500 beside it. Item 20's bar at seed 161 | None (cached) | **Registered 12-09** (`PREREGISTER_day161_rsi_extreme.md`; counting code 7851667, scoring c0c4df3, both committed before any return). **Done 12-10: NULL, rejection #77** (`AUDIT_day161_rsi_extreme.md`; `rsi_extreme.py --run`, c0c4df3; `data/rsi_extreme_day161.json`). −0.051% a setup over 12,968, t = −1.49, blocks disagree; LONG −0.027%, SHORT −0.16% (both the members' way, below the bar); the placebo draws average +0.026% (the list's long drift); the secondary panels read nothing (list ten years +0.005%, S&P 500 +0.0001%); a planted 0.20% shows at t = 5.78 (smallest detectable 0.097%). Open → 09:45, before the entry, +0.062% (t = 4.07). Nothing live changes |
| 23 | **The close at the session's high or low, the council's "closed at its low" objection** | On 12-11 no member endorsed Claude's LONG NA.TO, three objected, and each cited its close three cents above the session's low ("closed right at its session low", "the r0 +1.19 strength faded"); across the 13 councils frozen since 11-25, about 21 of 320 final votes cite a close at the session's high or low, 15 of them on the close's own side. If a pick against the close's side loses after 09:45, the objection could become a remove-only rule | Item 19's descriptive split (#74): inside heavy-volume moves against the sector, a close at the day's extreme the move's way made −0.100% (t = −2.62). Day-117's field scan never ranked the close's place (it is not a field). Related setups null from the entry: #47, #61, #75, #77; reversal leans #53, #67, #74; day-130 H5 | The 150 names' cached bars, 2024-01 → 2026-10-29: LONG after a close in the top tenth of d−1's range, SHORT after one in the bottom tenth (`clv` from the brief's own levels), 09:45 → close against XIU the next session (24,180 setups on all 711 sessions, 56% LONG, counted from prior-session bars only); the ten-year daily panel and the point-in-time S&P 500 beside it. Items 20 and 22's bar at seed 162 | None (cached) | **Registered 12-11** (`PREREGISTER_day162_close_location.md`; counting code 6b4b3cc, scoring ae2e7f5, both committed before any return). **Done 12-14: NULL, rejection #78** (`AUDIT_day162_close_location.md`; `close_location.py --run`, ae2e7f5; `data/close_location_day162.json`). −0.013% a setup over 23,814, t = −0.71, blocks +0.05/−0.10/−0.02/+0.02%; LONG +0.011%, SHORT −0.044% (they disagree); placebo follows p 0.947, reverses p 0.053; the secondary panels disagree (list ten years +0.019%, S&P 500 −0.001%); a planted 0.20% shows at t = 10.58 (smallest detectable 0.053%). Open → 09:45, before the entry, +0.001% (t = 0.10). At the high or the low itself +0.022%. Nothing live changes |
| 24 | **A pick on the trend's own side, the council's "trend intact" reading** | On 12-15 the Top 2's only pick, Claude's LONG SHOP.TO, rested on the trend ("trend intact (rsi 65, macd_hist +4.8, sma200 +28%)"), and all four members endorsed it; DeepSeek's and Gemini's shorts on BMO.TO rested on the mirror ("below both 50 and 200 SMAs", "MACD histogram deeply negative"). Across the 15 councils frozen since 11-25, 133 of 736 final votes cite the 50- or 200-day average or the MACD histogram, 76 of them on the trend's own side. If a pick against the trend loses after 09:45, the reading could become a remove-only rule | Day-117's field scan: the distance to each average and the MACD rank nothing for 09:45 → close (\|IC\| ≤ 0.035), each alone; the three agreeing was never split out. Related setups null from the entry: #47, #61, #75, #77, #78; reversal leans #53, #67, #74; day-130 H5 | The 150 names' cached bars, 2024-01 → 2026-10-29: LONG when the close is above both the 50- and 200-day averages and the MACD histogram is positive, SHORT when all three are below (the brief's own arithmetic on the closes up to d−1), 09:45 → close against XIU the next session (46,935 setups on all 711 sessions, 74% LONG, counted from prior-session closes only); the ten-year daily panel and the point-in-time S&P 500 beside it. Items 20, 22 and 23's bar at seed 163 | None (cached) | **Registered 12-15** (`PREREGISTER_day163_trend.md`; counting code 36357b5, scoring 2a59e31, both committed before any return). **Done 12-16: NULL, rejection #79** (`AUDIT_day163_trend.md`; `trend_align.py --run`, 2a59e31; `data/trend_align_day163.json`). −0.009% a setup over 46,336, t = −0.48, blocks +0.02/−0.01/+0.02/−0.06%; LONG +0.003%, SHORT −0.042% (they disagree); placebo follows p 0.9995, reverses p 0.0005 against draws of +0.019% (the list's long drift), the other REVERSES legs fail; the secondary panels disagree (list ten years +0.031%, its LONG leg t = 3.41; S&P 500 −0.002%); a planted 0.20% shows at t = 10.73 (smallest detectable 0.052%). Open → 09:45, before the entry, +0.034% (t = 3.20). Nothing live changes |
| 25 | **The prior close against its VWAP, the council's "closed above VWAP" reading** | On 12-17 the Top 2's SHORT ATD.TO rested on "Closed 83.80, below VWAP 84.06 … may see continued distribution", and its LONG CLS.TO was endorsed on "a close … above VWAP 323.56". Across the 17 councils frozen since 11-25, 149 of 828 final votes cite the VWAP, on 15 of them; 100 read it on the close's own side, 9 the other way. If a pick against the prior close's side loses after 09:45, the reading could become a remove-only rule | Day-117's field scan: "last vs VWAP" ranks nothing for 09:45 → close (\|IC\| ≤ 0.035), ranked alone; #44 tested today's VWAP at 09:45, not the prior close's; item 23 (#78) is mostly inside it. Related setups null from the entry: #47, #61, #75, #77, #79; reversal leans #53, #67, #74 | The 150 names: d−1's VWAP and last close from FMP fifteen-minute bars with volume (`metrics.vwap`'s arithmetic, the complete 26-bar session), downloaded for this test; LONG when the close sat above it, SHORT below; 09:45 → close against XIU the next session, 2024-01 → 2026-10-29 (99,442 setups on 709 of 711 sessions, 52% LONG, counted from prior-session bars only). The ten-year daily panel and the point-in-time S&P 500 read the one-bar proxy (the close against (H + L + C) / 3). Items 20 to 24's bar at seed 164 | FMP only (5,250 calls for the download, 112 for the brief check) | **Registered 12-17** (`PREREGISTER_day164_vwap.md`; counting code 2aa8ec7, scoring 24794d4, both committed before any return). **Done 12-18: NULL, rejection #83** (`AUDIT_day164_vwap.md`; `vwap_side.py --run`, 24794d4; `data/vwap_side_day164.json`). −0.013% a setup over 98,870, t = −1.34, blocks +0.02/−0.05/−0.02/−0.00%; LONG +0.004%, SHORT −0.032% (they disagree); placebo reverses p 0.002 against draws of +0.003%, the other REVERSES legs fail; the secondary panels disagree (list ten years +0.009%, its LONG leg t = 2.57; S&P 500 −0.003%); a planted 0.20% shows at t = 20.22 (smallest detectable 0.028%). Open → 09:45, before the entry, −0.006% (t = −0.77). Far from the VWAP −0.100% (t = −2.30). Nothing live changes |

**2026-12-15: item 24 added and registered** (`PREREGISTER_day163_trend.md`).
* **Why:** the Top 2's only pick on 12-15, Claude's LONG SHOP.TO (0.42),
  rested on the trend: "trend intact (rsi 65, macd_hist +4.8, sma200 +28%)".
  All four members endorsed it, and DeepSeek's and Gemini's shorts on BMO.TO
  rested on the mirror ("below both 50 and 200 SMAs"). Across the 15 councils
  frozen since 11-25, 133 of 736 final votes cite the 50- or 200-day average
  or the MACD histogram, on every council: 76 on the trend's own side, 9 the
  other way, 20 abstentions, 28 mixed or unclear.
* **The test:** LONG when the close is above both averages and the MACD
  histogram is positive, SHORT when all three are below, 09:45 → close
  against XIU the next session. FOLLOWS (the members' reading) → a proposed
  remove-only pass-over of a Claude pick against its prior session's trend;
  REVERSES → the owner is told the reading endorses losers; anything else is
  rejection #79.
* **Counted from prior-session closes only:** 46,935 setups over 711 sessions
  (34,638 LONG, 12,297 SHORT; 37,331 in the full stack); the ten-year panel
  162,499; the point-in-time S&P 500 567,990 on 662 names.
* **The MACD** is run once over each name's series. Against `metrics.macd`
  on the brief's year of closes it differs by at most 9.0 × 10⁻⁷, and its
  sign never differs (10,520 readings).
* **Not blind:** day-117's field scan (each reading alone ranks nothing),
  and #47, #53, #61, #67, #74, #75, #77, #78.
* The counting code (36357b5) and the scoring (2a59e31, 19 tests; each of 24
  deliberate breaks fails one) were committed before any return.
  `trend_align.py --run` takes the one look next weekday (12-16) and refuses
  a second.

**2026-12-14: item 23 ran — NULL, rejection #78.**
* `close_location.py --run` (scoring ae2e7f5, committed 12-11 before any
  return) ran once on the cached bars: 24 s, no model, FMP daily bars only for
  the live count. Every registered count matched.
* A pick on the prior close's own side, 09:45 → close against XIU: −0.013% a
  setup over 23,814 (t = −0.71, 49.6% right). The blocks split two and two,
  the legs disagree (LONG +0.011%, SHORT −0.044%), and the placebo puts the
  setups at the draws' 5th percentile.
* The secondary panels disagree: the list's ten years +0.019% (a long lean on
  today's list), the point-in-time S&P 500 −0.001%.
* A planted 0.20% shows at t = 10.58 (smallest detectable 0.053%): a powered
  null. Unlike items 20 and 22, nothing carries even from the open to 09:45
  (+0.001%, t = 0.10). At the high or the low itself, NA.TO's case, +0.022%.
* Claude's live nominations against the prior close's side: 7, 5 right,
  +0.29% (NA.TO +0.77%). Far too few to judge.
* Nothing live changes; no pass-over is proposed, and the members' prompts
  are not re-worded.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-12-11: item 23 added and registered** (`PREREGISTER_day162_close_location.md`).
* **Why:** the council's objections to Claude's LONG NA.TO on 12-11. It closed
  206.84, three cents above its 206.81 low; Claude (0.60), DeepSeek (0.60) and
  Gemini (0.55) each opposed on the close, and Claude's own pick reason read
  the same level as support. About 21 of 320 final votes since 11-25 cite a
  close at the session's high or low, 15 of them on the close's own side.
* **The test:** LONG after a close in the top tenth of d−1's range, SHORT
  after one in the bottom tenth, 09:45 → close against XIU the next session.
  FOLLOWS (the members' reading) → a proposed remove-only pass-over of a Claude
  pick against its prior close's side; REVERSES → the owner is told the
  objection removes winners; anything else is rejection #78.
* **Counted from prior-session bars only:** 24,180 setups over 711 sessions
  (13,502 LONG, 10,678 SHORT; 5,498 at the high or the low); the ten-year
  panel 87,334; the point-in-time S&P 500 309,734 on 662 names.
* **Not blind:** item 19's descriptive split (a close at the day's extreme the
  move's way, −0.100%, t = −2.62, inside heavy-volume moves against the
  sector), and #47, #53, #61, #67, #74, #75, #77.
* The counting code (6b4b3cc) and the scoring (ae2e7f5, 17 tests; each of 21
  deliberate breaks fails one) were committed before any return.
  `close_location.py --run` takes the one look next weekday (12-14) and
  refuses a second.

**2026-12-10: item 22 ran — NULL, rejection #77.**
* `rsi_extreme.py --run` (scoring c0c4df3, committed 12-09 before any return)
  ran once on the cached bars: 24 s, no model, FMP daily bars only for the
  live count. Every registered count matched.
* A pick on an RSI extreme's own side, 09:45 → close against XIU: −0.051% a
  setup over 12,968 (t = −1.49, 49.5% right). Both legs lean the members' way
  (LONG −0.027%, SHORT −0.16%), the first block does not, and the placebo
  draws average +0.026%, the list's long drift.
* The secondary panels read nothing: the list's ten years +0.005%, the
  point-in-time S&P 500 +0.0001%.
* A planted 0.20% shows at t = 5.78 (smallest detectable 0.097%): a powered
  null. From the open to 09:45, before any entry, the extreme carries
  (+0.062%, t = 4.07), as item 20 found; from the entry on, nothing.
* Nothing live changes; no pass-over is proposed, and the members' prompts
  are not re-worded.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-12-09: item 22 added and registered** (`PREREGISTER_day161_rsi_extreme.md`).
* No free row was left, so the slot added one: the reading behind the council's
  objections to Claude's LONG CAE.TO on 12-09. No member endorsed it, and each
  cited its RSI of 74.7. Across the 11 councils frozen since 11-25, 83 of 1,310
  ballot arguments cited an RSI extreme ("RSI" beside overbought, oversold,
  stretched or extended): 56 objected, 15 endorsed, 12 abstained.
* LONG at RSI ≥ 70, SHORT at RSI ≤ 30: a pick on the extreme's own side. The
  RSI is the brief's `metrics.rsi` on daily closes up to d−1; `rsi_series`
  equals it exactly on 165 random points, and seeding it a year back moves it
  by under 4 × 10⁻⁶. The outcome is 09:45 → close against XIU.
* `rsi_extreme.py --count` read prior-session closes only: 13,108 setups on all
  711 sessions (10,714 LONG, 2,394 SHORT; 1,581 in the deep tier, RSI ≥ 80 or
  ≤ 20); the ten-year panel 44,491; the point-in-time S&P 500 140,152 on 655
  names. No outcome was read.
* Item 20's bar at seed 161, unchanged: both legs and both secondary panels
  must agree. REVERSES (the members' reading) → a proposed remove-only
  pass-over; FOLLOWS → the owner is told the objection removes winners.
  Anything else is rejection #77.
* Not blind: day-117's field scan and #47, #61, #67, #74, #75 are known; an RSI
  extreme overlaps them. Expect a null.
* The counting code (7851667, 5 tests) and the scoring (c0c4df3, 9 more) were
  committed in that order, before any return. Each of 15 deliberate breaks
  fails a test. **Next:** the one look next weekday (12-10).

**2026-12-08: item 21 ran — NULL, rejection #76.**
* `riskoff_beta.py --run` (scoring 7774a68, committed 12-07 before any return)
  ran once on the cached bars: 32 s, no model, FMP daily bars only for the
  12-07 anecdote. Every registered count matched.
* Following the morning's risk read through beta, 09:45 → close against XIU:
  −0.018% a setup over 13,995 (t = −0.30, 50.3% right). Risk-off mornings
  −0.022%, risk-on −0.015%, each t = −0.21; the blocks disagree; placebo p 0.92.
* The secondary panels disagree: the list's ten years +0.067% (t = 2.05, today's
  list), the point-in-time S&P 500 −0.0001%.
* A planted 0.20% shows at t = 3.30 (smallest detectable 0.17%): a powered null.
  With the market's part removed, +0.045% (t = 0.89); XIU itself sided by the
  read, −0.059% (t = −1.23): day-147c's null again.
* Nothing live changes; the VIX stays in the brief as context.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-12-07: item 21 added and registered** (`PREREGISTER_day159_riskoff_beta.md`).
* No free row was left, so the slot added one: the reading behind all four of
  Claude's nominations on 12-07, a risk-off morning (the VIX up 5.03% before the
  open) favouring low-beta names over high-beta ones after it.
* FMP serves no VIX bar before 09:30, so the read is SPY's pre-market move at
  08:45, the brief's minute (12-07: −0.44%). The band, ±0.40%, holds the case.
* `riskoff_beta.py --fetch` cached SPY's and the VIX's 5-minute bars (730
  sessions; 5 VIX sessions lack their 09:30 bar); `--count` read the reads and
  prior closes only: 14,170 setups over 243 sessions (102 risk-off, 141
  risk-on); the ten-year panel 56,496; the S&P 500 201,130.
* Not blind: day-147c's null on the market's direction after 09:45 is known.
* The scoring followed in its own commit (7774a68, 5 more tests), before any
  return was computed. **Next:** the one look next weekday (12-08).

**2026-12-04: item 20 ran — NULL, rejection #75.**
* `range52_extreme.py --run` (scoring c23b154, committed 12-03 before any
  return) ran once on the cached bars: 29 s, no model, FMP daily bars only for
  the live count. Every registered count matched.
* Following the 52-week extreme, 09:45 → close against XIU: −0.013% a setup
  over 25,153 (t = −0.58, 50.2% right). The blocks disagree; the LONG leg
  +0.002%, the SHORT leg −0.13%.
* The placebo put it below every draw, but the draws average +0.03%: the
  list's long drift (89% of setups are LONG), which the guard was registered
  for. The S&P 500 panel −0.01%; the list's ten years +0.04%.
* A planted 0.20% shows at t = 8.77 (smallest detectable 0.064%): a powered
  null. From the open to 09:45, before any entry, the extreme carries
  (+0.040%, t = 3.12); from the entry on, nothing.
* Nothing live changes; the setup stays in the brief as context.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-12-03: item 20 added and registered** (`PREREGISTER_day158_range52.md`).
* No free row was left, so the slot added one: the reading behind Claude's longs on 12-02 and 12-03
  (CNR.TO, CP.TO, BAM.TO, each at `range52_pos` 1.0) and its shorts near the 52-week low (GIL.TO,
  IVN.TO). Does following the 52-week extreme pay the next session?
* pos ≥ 0.95 LONG and pos ≤ 0.05 SHORT, with the brief's own arithmetic: 25,466 setups on all 711
  sessions of the cached bars, 89% LONG, counted from prior-session closes only. No outcome was read.
* Because the population is mostly long on today's list (day-138), the bar adds one leg to items 17 and
  19's: both legs' means must agree with the verdict, beside the point-in-time S&P 500.
* The counting code was committed with the registration (`range52_extreme.py --count`, 4 tests). The
  scoring followed in its own commit (c23b154, 10 more tests), before any return was computed. Each of six
  deliberate breaks fails a test, and the position and the move are checked against
  `daily_technicals.context` on the same bars. `--run` takes the one look next weekday (12-04) and refuses
  a second.

**2026-12-01: item 19 added and registered** (`PREREGISTER_day157_volume_relative.md`).
* No free row was left, so the slot added one: the reading behind Claude's only
  pick on 11-30 and on 12-01, a move against the sector made on heavy volume.
  Does following it pay the next session?
* It is day-137 H1's population cut to rvol ≥ 1.5: 7,580 setups over 698
  sessions on the cached bars, counted from prior-session prices and volumes
  only. No outcome was read.
* The counting code was committed with the registration
  (`volume_relative.py --count`, d177eae). The scoring followed in its own
  commit (694519f, 11 tests), before any return was computed. It runs once,
  next weekday (`--run` refuses a second look).

**2026-11-30: item 18 ran — UNDERPOWERED, rejection #73.**
* `hedge_live.py` (8988219, committed 11-27 before any return) ran once on the
  lab as pinned at 150a72c: 0.7 s, no model, no cost.
* On 181 positions over 44 sessions the beta hedge in the stock's sector fund
  swung 21% less (ratio 1.27, bootstrap 5th percentile 1.10, both halves). Net
  of its own leg it made +0.105% a position (t = 0.73); gross +0.23%
  (t = 1.61).
* A planted 0.20% cost shows only at t = 1.38 (smallest detectable 0.41%), so
  UNDERPOWERED. Beside it, the XIU.TO hedge (no sector fund, 26 positions) did
  not damp the swing (0.93).
* The swing half of the hedge line's live sentence holds; its "made 0.23% a
  pick more" cannot be told from zero. A wording correction goes to the owner
  as a proposal; nothing live changes.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-11-27: item 18 added and registered** (`PREREGISTER_day156_hedge_live.md`).
* No free row was left, so the slot added one: the hedge line's live sentence,
  printed under every one-sided Top 2, never tested.
* The population was counted on the pinned lab file with no return read: 181
  positions over 44 sessions. `hedge_live.py` was committed in its own commit
  (8988219) before any return.

**2026-11-26: no lab step; the slot went to the owner's news desk repair.**
* newswire.ca had refused the collector's list pages since 11-25, so the 11-26
  news desk read nothing. The owner asked that it never happen again (CLAUDE.md,
  day-156). Engineering only: no test, no number, nothing registered.
* **Next:** unchanged. The next slot proposes a new free item and registers it
  before any return.

**2026-11-25: item 17 ran — UNDERPOWERED, rejection #70.**
* The cache was downloaded again first (amendment 1; no failed or capped
  call). `faded_gap.py` was committed (64bbf9d), then run once (38 s, no
  model).
* Following a faded gap from 09:45 made −0.06% an event (t = −0.52); both legs
  are slightly negative, and gaps of 2 ATR or more −0.28%. On daily bars the
  short leg leans the fade's way (ten years +0.17%, t = 1.80; the S&P 500
  +0.05%), below any bar.
* A planted 0.30% shows only at t = 2.61. No tie-break and no pass-over is
  proposed; the setup stays in the brief as context.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-11-24: item 17 added and registered** (`PREREGISTER_day155_faded_gap.md`).
* No free row was left, so the slot added one: the setup behind both of
  Claude's 11-24 shorts, a gap of a normal day or more that closed back
  against itself. Does following the fade pay the next session?
* Cached bars only. The events were counted from the prior session's prices
  (1,209 over 357 sessions); no outcome was read.
* `faded_gap.py` is committed in its own commit before it runs, next weekday.
* **Amendment 1, the same evening, before any return:** the 16:20 reset wiped
  the bar cache, so the run first downloads it again with day-143's own
  `report_day.py --fetch` (same names and windows, FMP calls only).

**2026-11-23: item 16 ran — UNDERPOWERED, rejection #69.**
* `floor_history.py --run` was committed first (485e447), then run once on the
  pinned 92 positions (0.1 s, no cost).
* Kept minus dropped −0.20% a position, t = −0.39; the dropped made +0.27%. A
  planted 1.0% shows only at t = 1.92.
* The confidence leg, the endorsement leg and first-named each lean the wrong
  way, below any bar. Nothing live changes; the floor keeps its forward bar.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-11-20: item 16 added and registered** (`PREREGISTER_day154_floor_history.md`).
* No free row was left, so the slot added one: does the day-150 quality floor,
  which is live, sort Claude's past nominations?
* The population is pinned from the record and the councils' tallies: 92
  positions over 23 sessions, 67 kept and 25 dropped by `council.clears_floor`.
  Counts only, no return read.
* The run code is committed in its own commit before it runs, next weekday.

**2026-11-19: item 15 ran — UNDERPOWERED, rejection #68, with the WORSE flag up.**
* `noon_exit_live.py` was committed first (5cb0c94), then run once on the
  committed lab file (0.9 s, no cost).
* On the live picks noon swings 18% less, as the replay said, but it gave up
  0.23% a position (t = −2.45), most of it on shorts. A planted 0.20% shows
  only at t = 2.13.
* Day-130's note overstates on the live record. A wording correction goes to
  the owner as a proposal; nothing live changes.
* **Next:** no free row is left again. The next slot proposes a new free item
  and registers it before any return.

**2026-11-18: item 15 added and registered** (`PREREGISTER_day153_noon_exit_live.md`).
* No free row was left (6 parked, 7 waiting for a desk, 10 waiting for the
  owner's yes), so the slot added one: does day-130's noon exit, printed
  under every Top 2, hold on the live picks?
* The committed execution lab only, 179 positions over 37 sessions. Counts
  read, no return.
* `noon_exit_live.py` is committed before it runs, next weekday.

**2026-11-17: item 12 ran — UNDERPOWERED, rejection #67.**
* `intraday_habit.py` was committed first (1973c20), then run once on the
  cached bars (23 s, no cost).
* A name's 20-session habit does not persist from 09:45; it leans slightly
  toward reversal (t = −2.52), short of the bar, and the planted 0.10% shows
  only at t = 2.79.
* **Next:** the backlog has no free row left. Item 10 waits for the owner's
  yes and a budget; item 6 is parked; item 7 waits for a desk to clear a bar.
  The next slot proposes a new free item and registers it before any return.

**2026-11-16: item 12 registered** (`PREREGISTER_day152_intraday_habit.md`).
* A name's own 20-session intraday habit, sorted across the 150 names: does
  the top fifth beat the bottom fifth from 09:45 to the close the next
  session? Cached bars only.
* `intraday_habit.py` is committed before it runs, next weekday.

**2026-11-13: item 9's history replay ran — NULL, rejection #66.**
* The slot fired at 10:26 ET, after the morning's emails had gone out late
  (the connectors were down; CLAUDE.md, Day151b). The run code was committed
  first (3f6f887), then run once.
* By the 08:15 read the US pre-market has traded the release; the rest to
  the open runs slightly against the read (−0.27% a session, t = −1.88).
* **Next:** item 12 (a name's own intraday habit), on the cached bars.

**2026-11-11: item 11 ran — UNDERPOWERED, rejection #64.**
* The machine was down 08:18 → 09:20 ET; the slot ran at 10:14 after the
  morning was delivered.
* The positions two or more members objected to did better, not worse
  (−0.82% a session for the rest against them, t = −2.28). Below the bar
  both ways; no rule.
* **Next:** item 9's history replay (the release on a US listing before the
  TSX open), then item 12.

**2026-11-10: the slot was missed, and the owner changed the Top 2 rule.**
* A worker restart held this session from about 09:50 to 13:31 ET, past the
  slot's 11:40 end. Item 11's run (`council_veto.py`, day-148) carries to
  11-11.
* Outside the lab, at the owner's "Yes": a quality floor on Claude's Top 2
  from 11-11 (day-150: Claude 0.50 or higher, or two council members
  endorsing). It is the owner's decision and does not use item 11's result.
  Item 11's population is pinned and ends 11-09, so the floor does not touch
  it. If item 11 passes, its proposal is weighed against the floor already in
  place.

**2026-11-09 night: the owner said "Build all that are missing from above"**
(day-149). Items 9 (its forward desk), 13 and 14 were built outside the slot,
each registered before its first number:
* **Item 13** ran once: UNDERPOWERED, rejection #65.
* **Items 9 and 14** are forward shadows with their own Routines (08:12 and
  15:14 ET) and their own bars. Nothing live changes from either.
* **The slot's order is unchanged:** item 11 (day-148, #64 if it fails) on
  11-10, then item 9's history replay, then item 12.

**2026-11-09 evening: the owner asked to "think deeper" about opportunities.**
A descriptive pass over 11-09, US CPI days, report days and sentiment found
nothing new on direction (CLAUDE.md, Day148b). Item 12 was added from it.
Item 11 still runs first, on 11-10.
* **The owner can trade US shares**, so item 9 is unblocked and goes next,
  before item 12.
* **OpenRouter** was topped up: $14.30 left at 17:31 ET on 11-09, about 17
  mornings. Item 10 still needs its own yes.

**2026-11-03: the owner keeps Claude leading and the guardrails off, and
wants Claude's picks more accurate.** The backlog is re-aimed at Claude's
picks: item 5 (day-145) ran 11-04 (NULL, #60); 8 (free, day-147) ran 11-06
(UNDERPOWERED, #63); 9 and 10 wait for the owner's answers; 6 is parked; 11 was
registered 11-09 and runs next. OpenRouter credit stood at $8.00 on 11-03,
about 10 mornings at $0.82 a session.

**2026-11-02: Claude leads the Top 2, and the guardrails are off (owner,
day-144).** The council's own choice is now a recorded shadow (`top2council`).
* **Item 4** still runs as registered: its filter is part of its
  registration. A PASS goes to the owner as information, since they chose
  against size rules on 10-30.
* **Items 5 and 6** test the council's own choice, which is now a shadow.
* **The live question** is day-144's forward comparison (`claude_leads.py`).

**2026-10-26: the replay caches are gone.** The container reset wiped
`.rb-state`, including the day-117 replay cache and the FMP caches. The
backlog now uses the committed record, or refetches.

## Done

| Date | Step | Result |
|---|---|---|
| 2026-10-24 | Day-140 registered and fixed (`PREREGISTER_day140_fixpack.md`) | Forward from 10-26; no result yet |
| 2026-10-24 | Day-140 backfill: the 23 live picks before the test (descriptive) | Stop in reach: 7 picks +0.47%, the 16 without −0.80% (t = 1.8, with 10-15 among them). The discussion changed the picks on 5 of 12 sessions: its own 0.00%, Round 1's −0.52% |
| 2026-10-26 | Item 1 registered on the record (`PREREGISTER_day141_reach_history.md`), since the replay cache was wiped | Runs next slot |
| 2026-10-27 | Item 1 run (`reach_history.py`, `data/reach_day141.json`) | FAIL, powered (rejection #57): kept 39 picks −0.05%, dropped 119 +0.12%, t = −0.72; a planted 1% shows at t = 4.17. With 10-15 put back: +0.12%, t = 0.32 |
| 2026-10-28 | Item 2 registered (`PREREGISTER_day142_newsdesk_open_prompt.md`): day-122's prompt with its window moved to the open, on the day-122 releases, judged by day-139's bar (seed 142) | Runs next slot |
| 2026-10-29 | Item 2 run (`replay_news_open.py`, `data/replay_day142_open_prompt.json`; 133 DeepSeek calls) | NULL, powered (rejection #58): 418 calls +0.11% open → close against XIU, t = 0.99, placebo p = 0.19; a planted 0.5% shows at t = 4.41. Day-122's prompt re-asked: +0.05%; paired difference +0.06%, t = 0.46 |
| 2026-10-30 | Item 3 sized before any test (gaps and ATR only; no outcome read): of the record's 189 positions (09-17 → 10-29, each name, side and day once), the open ran ≥ 1 ATR the pick's way once, ≥ 0.5 ATR 15 times (8 sessions), ≥ 0.25 ATR 43 times | Closed without a test. A gate at 1 ATR cannot be judged on the record. On history a ≥ 1 ATR gap continues slightly from the open (#42, t = 2.63), the opposite of the premise. Not a numbered rejection |
| 2026-10-30 | Item 4 registered (`PREREGISTER_day143_report_day.md`; names pinned in `data/report_day143_names.json`) | Runs next slot |
| 2026-10-31 | Day-144 registered (`PREREGISTER_day144_claude_leads.md`): the owner's decision, Claude leads the Top 2 and the guardrails come off, with the council's own choice kept as a shadow | Forward comparison from 11-02 (`claude_leads.py`); harm check at 20 sessions, decision at 40. Before (descriptive): Claude's first-named picks 24, 58% right, −0.11%; the printed Top 2 −0.98%; per session +0.43%, t = 1.02 |
| 2026-11-02 | Item 4 run (`report_day.py`, `data/report_day143.json`; FMP calls only) | FAIL (rejection #59): the window swings 1.55× the rest (bootstrap 1.45–1.64; S&P 500 point in time 2.06×), but leans long against XIU (+0.15%, t = 2.81) and the 20-session placebo reads 1.18×. Control detected; it could tell 1.135 from 1.00 |
| 2026-11-03 | Item 5 sized before any test (counts only, no outcome read): the counted Top 2 filled both slots on 6 of 16 sessions, with the slot order surviving for one (11-02), and the printed Top 2 on 11 of 18 | Closed as written (an MDE of about 2.5–3% a pick); not a numbered rejection. Re-scoped and registered as day-145 (`PREREGISTER_day145_best_first.md`): each model's first-named nomination against its second, 84 scored pairs over 14 sessions now, 90 over 15 with 11-03. Every model put its higher confidence first (30 of 30 each). Runs next slot |
| 2026-11-04 | Item 5 run (`best_first.py`, 857ff4d; `data/best_first_day145.json`; no API call) | NULL, powered (rejection #60): 90 pairs over 15 sessions, first-named minus second-named +0.20% a pick, t = 0.94, placebo p = 0.18, halves +0.25% and +0.15%; a planted 1.0% shows at t = 4.75 (smallest detectable 0.81%). By model: Claude −0.45% (t = −1.68), DeepSeek +1.36% (t = 2.40), Gemini −0.32%. Next: item 8 |
| 2026-11-05 | Item 8 registered (`PREREGISTER_day147_holds.md`): the pooled model picks (189 over 26 sessions, 09-17 → 10-29), held from the 09:45 entry to the close 3 sessions later against XIU (H = 1 and 5 reported), day-145's bar at seed 147, a planted 1.0%, net of 0.13%; Claude's 48 nominations descriptive. Counts only, no return read | Runs next slot |
| 2026-11-05 | Outside the backlog, the owner's "fix the main root problem": day-147c registered and run (`PREREGISTER_day147c_market_direction.md`, `market_direction.py`, `data/market_direction_day147c.json`; cache and FMP only) | NULL, powered (rejection #62): following XIU's move from the prior close to 09:45 into the rest of the day, 707 sessions, −0.030%, t = −1.41, placebo p = 0.16; SPY's own t = −0.72; a planted 0.10% shows at t = 4.62. All six side arms (sectors included) Holm p = 1.0 |
| 2026-11-06 | Item 8 run (`holds_history.py`, 414d24a; `data/holds_day147.json`; FMP bars only) | UNDERPOWERED (rejection #63): at three sessions +0.075% a session, net −0.055%, t = 0.17, placebo p = 0.43, halves +0.69% and −0.54%, 95/189 right; a planted 1.0% shows at t = 2.50. One session: −0.02%, t = −0.09 (control t = 4.05). Five: +0.74%, t = 1.60, placebo p = 0.066 (shorts +2.28%, longs −0.66%). Claude's first-named 24: −0.21% at three sessions. Next: item 11, sized first |
| 2026-11-09 | Item 11 sized and registered (`PREREGISTER_day148_veto.md`, population pinned in `data/veto_day148_positions.json`; counts only, no return read): every council position with a surviving tally, positions two or more members objected to against the rest, 09:45 → close against XIU, day-145's bar at seed 148, a planted 1.0% | 239 positions over 23 sessions, 106 vetoed; smallest detectable effect near 1% a position. Runs next slot |
| 2026-11-09 | Outside the slot, at the owner's "Build all that are missing": item 9's forward desk registered (`PREREGISTER_day149_us_preopen.md`, `us_preopen.py`, `data/us_twins.json`: 81 names matched by ISIN) | Live from 11-10 at 08:12 ET. Judged at 40 sessions with a material, priced call: from the New York price at the read to the 09:30 open against SPY, net of each call's own half-spread and 0.05%. Dry run on 11-09's evening releases: LONG EQX.TO and LONG AAUC.TO; it also caught another company's results filed under a look-alike symbol and five law-firm notices, both now excluded |
| 2026-11-09 | Item 13 registered and run once (`PREREGISTER_day149_nowcast.md`, `nowcast_history.py` 239afff, `data/nowcast_day149.json`; FMP only) | UNDERPOWERED (rejection #65): 159 sided quarters over 83 weeks, −0.20% a report against XGD.TO, t = −0.34, placebo p = 0.63, halves −1.23% and +0.81%, 73 right; a planted 1.0% shows at t = 1.67. Information check: the side matched the revenue surprise on 91 of 154 (59%, t = 2.37). Siding by the reported surprise itself: +0.41%, t = 0.72 |
| 2026-11-09 | Item 14 registered (`PREREGISTER_day149_event_desk.md`, `event_desk.py`); planted control run before the first call | Live in shadow from 11-10 at 15:14 ET. Control: 3 clean of 5 with the abstain rule left to the prompt (noise names sided in 2 runs), 5 of 5 once the rule became code. Dry run for 11-11's reports: LONG BDT.TO and CAE.TO, three abstained |
| 2026-11-12 | Item 9's history replay registered (`PREREGISTER_day151_us_preopen_history.md`; population pinned in `data/us_preopen_history_day151.json` by `us_preopen_history.py --population`, b0ac033) | Runs next slot |
| 2026-11-13 | Item 9's history replay run (`us_preopen_history.py --run`, 3f6f887; `data/us_preopen_history_day151_result.json`; ~108 DeepSeek requests, FMP bars) | NULL, powered (rejection #66): 209 material, priced calls over 72 sessions, −0.27% a session from the read to the 09:30 open against SPY, t = −1.88, placebo p = 0.97, halves −0.19% and −0.34%; a planted 0.5% shows at t = 3.51 (smallest detectable 0.40%); probe median miss 36.6%. Next: item 12 |
| 2026-11-16 | Item 12 registered (`PREREGISTER_day152_intraday_habit.md`; no return computed) | Runs next slot on cached bars (`intraday_habit.py`, committed first) |
| 2026-11-17 | Item 12 run (`intraday_habit.py`, 1973c20; `data/intraday_habit_day152.json`; cached bars only) | UNDERPOWERED (rejection #67): top fifth minus bottom fifth by the 20-session habit −0.090% a session over 692 sessions, t = −2.52, blocks −0.04/−0.09/−0.04/−0.19%; a planted 0.10% shows at t = 2.79 (smallest detectable 0.100%). Secondary: the list's ten-year daily panel +0.095% (t = 4.34), the point-in-time S&P 500 +0.006%. Next: no free row left |
| 2026-11-18 | Item 15 added and registered (`PREREGISTER_day153_noon_exit_live.md`; counts only, no return read) | Runs next slot on the committed lab file (`noon_exit_live.py`, committed first) |
| 2026-11-19 | Item 15 run (`noon_exit_live.py`, 5cb0c94; `data/noon_exit_live_day153.json`; the committed lab only) | UNDERPOWERED (rejection #68), WORSE flag up: 179 positions over 37 sessions, noon minus close −0.230%, t = −2.45, halves −0.14% and −0.35%; swing ratio 1.22 (bootstrap 5th percentile 1.085); a planted 0.20% shows at t = 2.13 (smallest detectable 0.26%). Shorts −0.43%, longs −0.01%; the Top 2's own 42 −0.04%. Next: no free row left |
| 2026-11-20 | Item 16 added and registered (`PREREGISTER_day154_floor_history.md`; `data/floor_day154_positions.json` pinned by `floor_history.py --pin`; counts only, no return read) | 92 positions over 23 sessions, 67 kept, 25 dropped. Runs next slot (run code committed first) |
| 2026-11-23 | Item 16 run (`floor_history.py --run`, 485e447; `data/floor_day154.json`; the record and the pin only) | UNDERPOWERED (rejection #69): 92 positions over 23 sessions, kept minus dropped −0.20%, t = −0.39, halves −0.09% and −0.24%; dropped +0.27% (net +0.14%); a planted 1.0% shows at t = 1.92 (smallest detectable 1.46%). Next: no free row left |
| 2026-11-24 | Item 17 added and registered (`PREREGISTER_day155_faded_gap.md`, amendment 1 the same evening; counts only, no return read) | 1,209 events over 357 sessions. Runs next slot on cached bars (`faded_gap.py`, committed first) |
| 2026-11-25 | Item 17 run (`faded_gap.py`, 64bbf9d; `data/faded_gap_day155.json`; the cache downloaded again first, amendment 1) | UNDERPOWERED (rejection #70): −0.060% an event, t = −0.52, blocks disagree, placebo p 0.91; a planted 0.30% shows at t = 2.61 (smallest detectable 0.32%). Next: no free row left |
| 2026-11-26 | No lab step: the slot went to the owner's news desk repair (day-156) | — |
| 2026-11-27 | Item 18 added and registered (`PREREGISTER_day156_hedge_live.md`; `hedge_live.py` committed 8988219 before any return; counts only, no return read) | 181 positions over 44 sessions on the pinned lab file. Runs next weekday |
| 2026-11-30 | Item 18 run (`hedge_live.py --run`, 8988219; `data/hedge_live_day156.json`; the lab pinned at 150a72c) | UNDERPOWERED (rejection #73): net of its own leg +0.105% a position, t = 0.73 (gross +0.23%, t = 1.61); swing ratio 1.27 (bootstrap 5th percentile 1.10), halves 1.19 and 1.31; a planted 0.20% shows at t = 1.38 (smallest detectable 0.41%). XIU.TO as the hedge: ratio 0.93 over 26. Next: no free row left |
| 2026-12-01 | Item 19 added and registered (`PREREGISTER_day157_volume_relative.md`; counting code `volume_relative.py --count`; counts only, no return read) | 7,580 setups over 698 sessions (the parent, any rvol: 40,566); the ten-year panel 29,864; the S&P 500 93,056 on 674 names. Runs next weekday (the scoring committed first, 694519f) |
| 2026-12-02 | Item 19 run (`volume_relative.py --run`, 694519f; `data/volume_relative_day157.json`; cached bars, plus FMP daily bars for the live count) | NULL (rejection #74): −0.087% a setup, t = −2.88, blocks +0.00/−0.20/−0.01/−0.15%, placebo below every draw; a planted 0.20% shows at t = 6.58 (smallest detectable 0.085%). The heavier the volume, the more it reversed (rvol under 1: −0.02%; 2 and over: −0.09%). Next: no free row left |
| 2026-12-03 | Item 20 added and registered (`PREREGISTER_day158_range52.md`; counting code `range52_extreme.py --count`; counts only, no return read), then its scoring committed (c23b154) before any return | 25,466 setups on 711 sessions (22,584 LONG, 2,882 SHORT); the ten-year panel 77,727; the S&P 500 267,283 on 655 names. Runs next weekday |
| 2026-12-04 | Item 20 run (`range52_extreme.py --run`, c23b154; `data/range52_day158.json`; cached bars, plus FMP daily bars for the live count) | NULL (rejection #75): −0.013% a setup, t = −0.58, blocks +0.03/−0.08/+0.02/−0.02%, LONG leg +0.002%, SHORT leg −0.13%; placebo below every draw, the draws +0.03% (the list's long drift); secondary panels disagree (list ten years +0.04%, S&P 500 −0.01%); a planted 0.20% shows at t = 8.77 (smallest detectable 0.064%). Open → 09:45 +0.040% (t = 3.12): what the extreme carries is gone by the entry. Next: no free row left; the next slot proposes a new item |
| 2026-12-07 | Item 21 added and registered (`PREREGISTER_day159_riskoff_beta.md`; counting code `riskoff_beta.py --count`; the reads and prior closes only, no return read) | 14,170 setups over 243 sessions (102 risk-off, 141 risk-on, SPY's 08:45 read at ±0.40%); the VIX's read 9,976 over 171; the ten-year panel 56,496; the S&P 500 201,130 on 672 names. Its scoring committed (7774a68) before any return. Runs next weekday |
| 2026-12-08 | Item 21 run (`riskoff_beta.py --run`, 7774a68; `data/riskoff_beta_day159.json`; cached bars, plus FMP daily bars for the 12-07 anecdote) | NULL (rejection #76): −0.018% a setup, t = −0.30, blocks +0.10/−0.12/−0.18/+0.13%, risk-off −0.022%, risk-on −0.015% (each t = −0.21), placebo p 0.92; secondary panels disagree (list ten years +0.067%, S&P 500 −0.0001%); a planted 0.20% shows at t = 3.30 (smallest detectable 0.17%). The market's part removed +0.045% (t = 0.89); XIU sided by the read −0.059% (t = −1.23). Next: no free row left; the next slot proposes a new item |
| 2026-12-09 | Item 22 added and registered (`PREREGISTER_day161_rsi_extreme.md`; counting code `rsi_extreme.py --count`, 7851667; counts only, no return read), then its scoring committed (c0c4df3) before any return | 13,108 setups on 711 sessions (10,714 LONG, 2,394 SHORT); the ten-year panel 44,491; the S&P 500 140,152 on 655 names. Runs next weekday |
| 2026-12-10 | Item 22 run (`rsi_extreme.py --run`, c0c4df3; `data/rsi_extreme_day161.json`; cached bars, plus FMP daily bars for the live count) | NULL (rejection #77): −0.051% a setup, t = −1.49, blocks +0.06/−0.16/−0.04/−0.06%, LONG −0.027%, SHORT −0.16%; the placebo draws +0.026% (the list's long drift); secondary panels read nothing (list ten years +0.005%, S&P 500 +0.0001%); a planted 0.20% shows at t = 5.78 (smallest detectable 0.097%). Open → 09:45 +0.062% (t = 4.07). Next: no free row left; the next slot proposes a new item |
| 2026-12-11 | Item 23 added and registered (`PREREGISTER_day162_close_location.md`; counting code `close_location.py --count`, 6b4b3cc; counts only, no return read), then its scoring committed (ae2e7f5) before any return | 24,180 setups on 711 sessions (13,502 LONG, 10,678 SHORT); the ten-year panel 87,334; the S&P 500 309,734 on 662 names. Runs next weekday (12-14) |
| 2026-12-14 | Item 23 run (`close_location.py --run`, ae2e7f5; `data/close_location_day162.json`; cached bars, plus FMP daily bars for the live count) | NULL (rejection #78): −0.013% a setup, t = −0.71, blocks +0.05/−0.10/−0.02/+0.02%, LONG +0.011%, SHORT −0.044%; placebo follows p 0.947; secondary panels disagree (list ten years +0.019%, S&P 500 −0.001%); a planted 0.20% shows at t = 10.58 (smallest detectable 0.053%). Open → 09:45 +0.001% (t = 0.10). Next: no free row left; the next slot proposes a new item |
| 2026-12-15 | Item 24 added and registered (`PREREGISTER_day163_trend.md`; counting code `trend_align.py --count`, 36357b5; counts only, no return read), then its scoring committed (2a59e31) before any return | 46,935 setups on 711 sessions (34,638 LONG, 12,297 SHORT); the ten-year panel 162,499; the S&P 500 567,990 on 662 names. Runs next weekday (12-16) |
| 2026-12-16 | Item 24 run (`trend_align.py --run`, 2a59e31; `data/trend_align_day163.json`; cached bars, plus FMP daily bars for the live count; the slot also took the owner's Part 6 trade list, day-163) | NULL (rejection #79): −0.009% a setup, t = −0.48, blocks +0.02/−0.01/+0.02/−0.06%, LONG +0.003%, SHORT −0.042%; placebo reverses p 0.0005 against the list's +0.019% drift, the other legs fail; secondary panels disagree (list ten years +0.031%, S&P 500 −0.002%); a planted 0.20% shows at t = 10.73 (smallest detectable 0.052%). Open → 09:45 +0.034% (t = 3.20). Next: no free row left; the next slot proposes a new item |
| 2026-12-17 | Item 25 added and registered (`PREREGISTER_day164_vwap.md`; counting code `vwap_side.py --count`, committed with it; the fifteen-minute bars downloaded first, `vwap_side.py --fetch`, 900 s, no month failed or capped) | 99,442 setups on 709 sessions (51,971 LONG, 47,471 SHORT; the sessions after the two Dec-24 half days have none); the ten-year panel 384,045; the S&P 500 1,348,718 on 677 names. The brief check on 12-16: 107 of 112 names on the same side of the VWAP (the other 5 closed within 0.1% of it); the one-bar proxy agrees on 86% of primary name-days. The scoring followed in its own commit (24794d4; 24 tests, each of 35 deliberate breaks fails one), before any return. Runs next weekday (12-18) |
| 2026-12-18 | Item 25 run (`vwap_side.py --run`, 24794d4; `data/vwap_side_day164.json`; the downloaded fifteen-minute bars and day-143's cache, plus about 150 FMP calls for the live count; 36 s) | NULL (rejection #83): −0.013% a setup, t = −1.34, blocks +0.02/−0.05/−0.02/−0.00%, LONG +0.004%, SHORT −0.032%; placebo reverses p 0.002, the other legs fail; secondary panels disagree (list ten years +0.009%, S&P 500 −0.003%); a planted 0.20% shows at t = 20.22 (smallest detectable 0.028%). Open → 09:45 −0.006% (t = −0.77). Claude's live nominations on the close's own side 133, 78 right, +0.20%; against 46, 21 right, −0.46% (a count). Next: no free row left; the next slot proposes a new item |
