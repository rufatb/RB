# Working notes for this repo

## Day165 — the issuer's text from PR Newswire; a results release read without any figure is held off the trade list (owner, 2026-12-18)

* **The owner, at about 14:30 on 12-18:** "we lost a lot of users and money today. look
  at catalyst. Catalyst published only LONG ENGH.TO, with 0.60 confidence. There was no
  Top 2 today." With their website assistant's read: ENGH −5.33% from 09:45 to 14:00
  against XIU +0.69%; the release showed revenue −9.6% and net income −12.3%.
* **Why it happened: the model read Enghouse's results from the title alone.**
  * newswire.ca refuses the page here (HTTP 403 since 11-04) and FMP holds no copy
    (Enghouse has no New York listing), so the FULL arm sent the item with `text: ''`.
  * Its reason: "without clear earnings figures, the market may interpret the
    announcement as positive". The flag reads only material and confidence.
  * **Corrected:** I first told the owner the model had the title and the feed's
    summary. It had the title alone; `items()` never sends the summary.
  * Re-asked for diagnosis (not recorded): the title alone, SHORT 0.55 and 0.60; with
    the release's text, SHORT 0.60 and 0.70, citing the declines.
* **The owner said "yes build" to two changes,** registered first
  (`PREREGISTER_day165_unread_results.md`; amendment 5 of day-155b; a display amendment
  of day-160). Live from the 12-21 morning; read `NEWS_DESK_OPERATIONS.md`.
  1. **PR Newswire's copy** (`prn_copy.py`, `ENABLED = True`). When newswire.ca refuses
     a body and FMP has no copy, the 09:20 and 09:32 reads and the edition read
     prnewswire.com's copy of the same release: the same slug, within five minutes, at
     least 300 characters.
     * Requests: the news sitemap's pages only back past the oldest release sought, then
       one GET per matched page; each once, a 60 s budget (45 s for the edition), 2
       refusals stop it. robots.txt allows all of it.
     * Kept in `$RB_STATE_DIR/news_bodies/prn-<sha1>.json`, so later reads ask nothing.
     * Staged files count `bodies_from_prnewswire` and `prnewswire_failed`; the edition
       labels it "Matched PR Newswire copy".
  2. **Held off the trade list** (`news_desk.UNREAD_GATE = True`, `HELD = 'day165'`). A
     flagged call on a results release (`fmp_checks.is_results`, newest title) whose read
     states no result (`RESULT_STATED`: an amount, a percentage, per share, or a word of
     direction, in its titles and the text sent) is held.
     * Off the 09:31 list (`early_list`; `early_held`), the 09:48 list (`trade['held']`,
       frozen), the Top 2 pair and the export's research calls (`trade_list.held`).
     * Each email names it under its list without a confidence ("⚠ Held off the trade
       list: LONG ENGH.TO, a results release the model read from its title alone, with
       no figure …"), so `verify_render` reads the table alone. The full report prints
       it with its confidence in its own table.
     * The flag, its forward verdict and record line, every call and ledger row are
       unchanged.
* **The ledger** gains `read_from` (`title`, `newswire`, `fmp`, `prnewswire`) and
  `figures` (`yes`/`no`), blank on older rows; a blank row is never held.
* **The record before** (descriptive, 09:45 → close against XIU through 12-17): held 15
  calls, 6 right (40%), +0.29% a call, all at 0.60–0.65; kept 140, 84 right (60%),
  +0.63%. A coin flip: the rule rests on failing closed on missing data, not on it.
* **Day-139's decision** reads its first 40 pre-open sessions; 36 are recorded, so its
  last four will read PR Newswire's copies where one exists. Its verdict is unchanged.
* **Fixed on the way:** `news_edition.issuer_text` never imported `safe_detail`, so a
  body newswire.ca did serve raised NameError and was set aside as unavailable.
* **Dry run on 12-18's releases** (14:56 ET, scratch state and ledger, not recorded):
  PR Newswire gave 3 of 9 events their text (Enghouse, Hemlo, Lightspeed) in 5.6 s; FMP
  gave Agnico's; CIBC, IGM, National Bank, Rockpoint and TD have no copy there. The model
  then read SHORT ENGH.TO 0.65 ("Revenue and net income declined year-over-year") and
  LONG HMMC.TO 0.60, both material.
* `tests/test_day165.py`: 21 tests. `tests/conftest.py` pins both switches off unless a
  test is marked `day165`; no test asks prnewswire.com. The full suite passed: 3,778.
* **Not claimed:** that either change makes a call right. On day-122's replay the full
  text did no better than the title (FULL − HEADLINE +0.06%, t = 0.45).
* **12-18's noon check** went at 12:00 ET (Gmail `1a28a1910f5f0152`, HTML OK, recorded):
  SHORT WCP.TO +0.06% since 09:45.

## Day164b — lab item 25: NULL, rejection #83; 12-18's morning; why Part 6 had one call (2026-12-18)

* **Lab item 25: NULL, rejection #83** (`AUDIT_day164_vwap.md`;
  `vwap_side.py --run`, scoring 24794d4; `data/vwap_side_day164.json`; 36 s,
  no model).
  * A pick on the prior close's VWAP side (LONG after a close above d−1's
    VWAP, SHORT below), 09:45 → close against XIU: −0.013% a setup over
    98,870, t = −1.34, 49.7% right. The blocks split one and three; the legs
    disagree (LONG +0.004%, SHORT −0.032%).
  * The placebo puts the setups below 99.8% of draws that average +0.003%;
    the other REVERSES legs fail.
  * The secondary panels (the one-bar proxy) disagree: the list's ten years
    +0.009% (its LONG leg t = 2.57, the survivor shape), the S&P 500 −0.003%.
  * Powered: a planted 0.20% shows at t = 20.22 (smallest detectable 0.028%).
  * Beside it:
    * open → 09:45, before the entry, −0.006% (t = −0.77): nothing carries
      even before the entry, as item 23;
    * where the reading is strongest it leans the other way, below any bar:
      far from the VWAP −0.100% (t = −2.30), heavy volume −0.048%;
    * Claude's live nominations on the close's own side: 133, 78 right,
      +0.20%; against it 46, 21 right, −0.46% (−0.22% without SHORT HUT.TO on
      11-25). Far too few to judge.
  * Nothing live changes; the members' prompts are not re-worded.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **12-18's morning was on time.** The machine restarted at about 08:12 ET
  with the disk intact; the four keys matched the 11-26 fingerprints. The
  08:12 pre-open desk recorded 4 calls, 1 material: LONG SOBO.TO 0.65
  (e7fcdf1).

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a28971e48d9a2ca` | SHORT WCP.TO, no long; 1 release read |
  | Open check | 09:31 | `1a28990ea268dc3c` | ★ LONG ENGH.TO, LONG RGSI.TO 0.65; SHORT AEM.TO, SHORT HMMC.TO, LONG LSPD.TO 0.60; KEEP WCP.TO |
  | Report | 09:48 | `1a289a03ebb64b18` | 1/2 legs ABSTAINED, NEWS DESK PARTIAL |

  * **The Top 2:** SHORT WCP.TO (Claude 0.38; 2 of 4 endorse, Gemini
    objecting, so it stands on the floor's endorsement leg; no "wrong if").
    * No long: Claude's LONG FFH.TO (0.40; 0 of 4, 3 object on the Muddy
      Waters allegations) fell below the floor.
    * The council's own choice: LONG BB.TO and SHORT WCN.TO, 4 of 4 each.
  * Claude's desk (sealed 08:55:01) and ballot (08:56:49) came through
    OpenRouter; the council sat with all four and no errors.
  * The received HTML VERIFIED (edition `53839928ee2a…`, PARTIAL, 2 verified
    reads across 21 candidate issuers: LONG SOBO.TO 0.70 featured, SHORT
    AEM.TO 0.55); `report_matches_export` true; the audit exited 6 for the
    status alone; one primary email in Sent.
  * **Day-163e's first live morning:** one flagged call (LONG ENGH.TO 0.60),
    so no pair. The email said "Fewer than 3 flagged calls today (1), so no
    Top 2 pair, as on Catalyst"; the export carried
    `trade_list.top2_by_confidence` with `calls` empty and `flagged` 1; the
    audit printed `top2` [].
  * Records 3c8b1ce (the job's own push, after one retry behind a DDA push),
    d6afbb3 (report run) and a8b38da (open check). Page v66.
* **The owner, just after 09:31:** "where the fuck is the email for early news
  desk picks like yesterday?" The 09:31 open check had gone at 09:31:45, a
  minute before. The reply gave its ★ list as well.
* **The owner, at 10:00: "how come theres only one news desk pick today?"**
  Told (descriptive):
  * a quiet morning: 9 releases on liquid names, 5 of them routine (two
    distribution estimates, TD's note redemption, CIBC's ranking,
    Lightspeed's hire);
  * the 09:32 read kept all five sides of the 09:20 read's ★ list but rated
    four of them 0.52–0.55, under the 0.60 bar: RGSI 0.65 → 0.55, AEM 0.60 →
    0.55, HMMC 0.60 → 0.53, LSPD 0.60 → 0.52 and routine. Both reads had the
    same text: the title and the feed's summary for 8 of the 9 (one FMP copy);
  * since October, 101 of the 129 calls flagged at 09:20 were flagged again at
    09:32 (78%); today 1 of 5;
  * the 09:32 list's median is 3 flagged calls; it had one or none on 9 of 52
    sessions, today included.
  * Nothing changes: neither read is shown to be more accurate.

## Day164 — lab item 25 registered: the prior close against its VWAP, the council's "closed above VWAP" reading (2026-12-17)

* **Lab item 25 registered** (`PREREGISTER_day164_vwap.md`).
  * **Why.** The Top 2's SHORT ATD.TO on 12-17 was Claude's, on "Closed 83.80,
    below VWAP 84.06 … may see continued distribution". Its LONG CLS.TO was
    endorsed on "a close … above VWAP 323.56".
    * Across the 17 councils frozen since 11-25, 149 of 828 final votes cite
      the VWAP, on 15 of them: 100 on the close's own side, 9 the other way.
    * 50 of the 207 proposers' reasons cite it too.
  * **The test.** LONG when d−1's last close sat above its VWAP, SHORT when
    below; 09:45 → close against XIU the next session.
    * The VWAP is `metrics.vwap`'s arithmetic on FMP fifteen-minute bars, and
      needs the complete 26-bar session, as the brief's `vwap` does.
    * 99,442 setups on 709 of 711 sessions (52% LONG), counted from
      prior-session bars only. The sessions after the Dec-24 half days have
      none.
    * The ten-year panel (384,045) and the point-in-time S&P 500 (1,348,718)
      read the one-bar proxy: the close against (H + L + C) / 3. It agrees with
      the fifteen-minute side on 86% of the primary's name-days.
  * **New data.** Day-143's cache keeps no volume, so FMP's fifteen-minute
    bars were downloaded for this test (`vwap_side.py --fetch`;
    `.rb-state/vwap_day164`, reduced per session). 5,250 calls in 900 s; no
    month failed or reached the cap.
  * **The brief check** (inputs only): on 12-16, 107 of the brief's 112 names
    with a `vwap` sit on the same side in both sources. The other 5 closed
    within 0.1% of it.
  * **The bar** is items 20 to 24's at seed 164: both legs and both secondary
    panels must agree.
    * FOLLOWS → a proposed remove-only pass-over of a Claude pick against its
      prior close's side.
    * REVERSES → the owner is told the reading endorses losers.
    * Anything else is rejection #83.
  * **Not blind:** day-117's field scan ("last vs VWAP" ranks nothing), #44
    (today's VWAP at 09:45) and #78 (item 23 sits mostly inside this one).
    Expect a null.
  * The counting code (2aa8ec7, with the registration) and the scoring
    (24794d4, 24 tests; each of 35 deliberate breaks fails one) were
    committed before any return. The run's wiring was tested on a synthetic
    panel only. `vwap_side.py --run` takes the one look next weekday (12-18)
    and refuses a second.
* **Next lab step:** item 25's one look on 12-18.
* **12-17's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a284f2cbc981440`, HTML OK,
    recorded): LONG CLS.TO +1.13%, SHORT ATD.TO −1.02% since 09:45.
  * The event desk had nothing to send: no listed name reports on 12-18.
  * **The evening job ran whole:** record 4bc96b6. 30 picks scored; every
    scorer filled blanks only, checked cell by cell against HEAD. The wire's
    75 releases were read whole by the clock; no LESSON row.
  * The evening note went at 16:23 ET (Gmail `1a285e3a9dcdc219`, HTML OK,
    recorded): Canada's retail sales on 12-18; BB.TO reports tonight or
    before the open.
  * **The Top 2 went 1 of 2:** LONG CLS.TO +0.93%, SHORT ATD.TO −0.60%. Its
    record reads 34/74 (46%), −0.26% a pick: still a coin flip. The council's
    own choice: CLS.TO and SHORT AG.TO −1.58%.
  * **The trade list went 1 of 4** (09:45 → close against XIU): LONG MDA.TO
    +1.40%, SHORT CSH-UN.TO −2.28%, LONG GIB-A.TO −0.14%, LONG OGC.TO
    −1.35%; −0.59% a call. Catalyst's pair (MDA, CSH-UN) −0.44% a call.
  * The flag's forward record: 17 of 27 right (+0.56% a call); the rest 16 of
    37 (−0.16%), t = 1.17 over 7 sessions.

## Day163e — the trade list marks Catalyst's Top 2 by confidence (owner); 12-17's morning, the first live 09:31 list (2026-12-17)

* **The owner, mid-morning on 12-17** (with the website's guide, `Catalyst_Top_2_guide.pdf`):
  "make sure our system and email align with those top 2 clearly and will show
  downstream in banriq".
  * **The website (Catalyst)** marks in gold the two highest own confidences on the trade
    list whenever three or more calls are flagged, equal confidences in alphabetical
    ticker order. Its backtest: 22 sessions (10-27 → 12-15), 10:00 → close against XIU
    after 0.10%: the pair 70.5% right, +0.92% a session, against all flagged +0.83%. Its
    guide says: "The replay found no reliable advantage over all flags."
  * **The email's list was already in that order** (`news_desk.order_key`: material,
    confidence, then ticker), so its first two rows were the pair, unmarked.
* **What ships from the 12-18 morning** (`news_desk.TOP2_SHOW = True`, `TOP2 = 'day163e'`;
  display and export only; `NEWS_DESK_OPERATIONS.md`).
  * `trade['top2']` is frozen with the list (`news_desk.top_two`): the pair, how many were
    flagged, and `tie` (every call at the second one's confidence) when a tie chose it.
    Fewer than three flagged: no pair.
  * **The 09:48 email's Part 6, the full report and the page:** one line above the table
    names the pair and the tie, and the two rows read "TOP 2 · LONG …" with the label in
    gold (`email_render.GOLD`). With one or two flagged calls the line says there is no
    pair. The line names no confidence beside a side and ticker, so `verify_render` still
    reads the table alone.
  * **The DDA export** adds `trade_list.top2_by_confidence` (calls, rule, flagged, tie);
    the research calls are unchanged. `audit` prints `top2` and reads
    `report_matches_export` false when the export lacks the email's pair.
  * **Unchanged:** the 09:31 email (its list is the 09:20 read, which Catalyst does not
    use), every call, the ledger, the flag, the order. A section from before renders and
    exports as it did.
  * **Dry run on 12-17's real report:** the pair LONG MDA.TO and SHORT CSH-UN.TO (0.60
    shared by CSH-UN.TO, GIB-A.TO and OGC.TO); text, HTML and Gmail-linked HTML verified;
    two gold labels on the page.
  * `tests/test_news_desk_top2.py`: 13 tests, all failing with the change reverted.
    `tests/conftest.py` pins the switch off unless a test is marked `day163e`.
* **Not claimed:** that the pair beats the list. On our July–September replay the top two
  by confidence did no better than all flagged calls (day-163c; on the A1 read −0.38%,
  t = −2.60), and confidence did not rank calls out of sample.
* **The owner also asked** whether the 09:48 report now comes at 09:31 (no: the 09:31
  email carries the 09:20 read's ★ list; the report needs the 09:45 bar), and whether
  the 09:31 names appear in Part 6 (yes: the 09:32 read flagged all three again).
* **12-17's morning was on time.** The machine restarted at 08:12 and again at 08:50 ET
  with the disk intact; the four keys matched the 11-26 fingerprints. The pre-open desk
  recorded 7 calls, 5 material (73a0579).

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a2844b72348fb6d` | LONG CLS.TO, SHORT ATD.TO; 7 release reads |
  | Open check | 09:31 | `1a2846a8a9bbdc0c` | ★ LONG MDA.TO 0.70, GIB-A.TO 0.65, OGC.TO 0.60; KEEP both picks |
  | Report | 09:49 | `1a2847b029367321` | NEWS DESK PARTIAL |

  * **The Top 2:** LONG CLS.TO (Claude 0.53; 4 of 4 endorse) and SHORT ATD.TO (Claude
    0.51; all four abstained, so it stands on the floor's confidence leg). The council's
    own choice: LONG CLS.TO and SHORT AG.TO (3 of 4).
  * Claude's desk (sealed 08:55:11; no selection) and ballot came through OpenRouter.
  * **The first live 09:31 ★ list** (the 09:20 read): LONG MDA.TO, LONG GIB-A.TO, LONG
    OGC.TO. The 09:32 read flagged all three again and added SHORT CSH-UN.TO (Chartwell
    closes its $862.5M unit offering, 09:19).
  * The received HTML VERIFIED (edition `3205c33eb82a…`, PARTIAL, 2 verified reads across
    27 candidate issuers, featuring LONG MDA.TO and LONG GIB-A.TO); `report_matches_export`
    true; the audit exited 6 for the status alone; one primary email in Sent.
  * Records f181b14 (the job's own push), 23646ba (report run) and 68ac03e (open check).
    Page v65.

## Day163d — two FMP checks on the news desk's calls: UNDERPOWERED, rejection #82 (owner, 2026-12-16 night)

* **The owner:** "what else can we leverage FMP feed for to test improving the
  accuracy of top two picks?" To the two checks proposed, they answered "yes".
  Read `AUDIT_day163d_fmp_checks.md`.
* **Registered first** (`PREREGISTER_day163d_fmp_checks.md`, bb84e3e, 23:05 ET),
  then run once by `fmp_checks.py --run`; output `data/fmp_checks_day163d.json`.
  * The populations are day-163c's: the live 09:32 read (10-02 → 12-16, 319
    calls) and the July–September replay's three reads, a third each.
  * Outcome: 09:45 → close against XIU.
  * FMP only: earnings rows, one-minute extended-hours bars, daily bars.
* **H1a:** on results releases, the calls that agree with FMP's EPS surprise
  minus those that do not. −0.68%, t = −0.87; live −1.64% on 36 calls,
  July–Sept +0.02%.
* **H1b:** the surprise's own side. −0.25% an event (t = −0.62) over 92 events.
* **H2:** on names that also trade in New York, the calls the New York
  pre-market (net of SPY) moved their way minus those it moved against. −0.13%,
  t = −0.46; live −0.45%, July–Sept +0.07%.
* **UNDERPOWERED, all three.** The planted effects show only at t = 0.64,
  0.61 and 1.84.
  * H1 would need some ten years of results days.
  * H2 would need about 150 more sessions with a cross-listed call.
* **The data held:** FMP's Toronto and New York rows agree on the surprise's
  sign on 24 of 27 events.
* **The results-title rule** leaves out date notices, AGM results and dividend
  notices. FMP's report must be dated inside the release's own window.
* **So:** nothing live changes. Neither check sorts the desk's calls after
  09:45; the open prices both (day-122, day-151). Told the owner not to filter
  the trade list by either.
* `tests/test_fmp_checks.py`: 32 tests.

## Day163c — the trade list out of sample: not confirmed; four refinements, none proposed (owner, rejection #80, 2026-12-16 night)

* **The owner, after the one-table fix:** "what other improvements would you do
  to better our picks every morning from a hit or miss perspective and
  backtest it". Read `AUDIT_day163c_tradelist.md`.
* **Registered first** (`PREREGISTER_day163c_tradelist.md`, 92dce47).
  * **The population:** day-122's July–September releases (415 events, 63
    sessions), never used to choose the flag.
  * **The asks:** re-asked three times by `tradelist_replay.py` with the live
    research arm's question and input (titles; FMP's copy where it holds one,
    87 events).
  * **Pinned before any price** (331b36c). The contamination probe missed by a
    median of 42%: not void.
* **H0, the ★ flag out of sample: UNDERPOWERED, best estimate near zero.**
  * Flagged 99 of 189 right (52%, +0.15% a call), the rest 103 of 212 (49%);
    flagged minus the rest +0.10% a session, t = 0.36.
  * On two re-reads the flagged were right 47% and 49%, no better than the
    rest.
  * In sample (Oct–Dec) the flag reads 59%; its 09:20 and titles-only re-asks
    read +0.18% and +0.34% against the FULL arm's +0.64%.
  * **Do not quote 59% / +0.64% as what to expect.**
* **H1–H4, Holm; all UNDERPOWERED, none proposed:**

  | | The change | Result |
  |---|---|---|
  | H1 | A second read must agree | Leaned the wrong way, out of sample and live |
  | H2 | Enter at the open | Open → 09:45 +0.45% a call (t = 3.35; live +0.44%), but +0.23% and +0.10% on the re-reads, and a planted 0.25% shows only at t = 1.88 |
  | H3 | Names with no US listing | Nothing out of sample |
  | H4 | Leave at noon | Nothing out of sample; live, the afternoon added +0.34% |

* **The one lead, judged forward** (amendment 1; `tradelist_replay.py
  --forward`).
  * The 09:20 pre-open read's flagged calls from 12-17: `w_day − w945`.
  * Decision at the 60th session: t ≥ 3, a placebo p < 0.01, both halves; a
    planted 0.40% must show.
  * Moving the entry to the open needs the list before 09:30, and is the
    owner's decision.
* **Seen on the way:** two asks of the same question on the same text change
  the side about one time in five (79% the same side out of sample, 77% live).
  A single read carries much luck.
* **Corrected:** 12-16's US-listing split (+0.24% against +0.88%) used the
  150-name map only. With every name's listing read it is +0.41% against
  +0.80% live, and nothing out of sample.
* **Nothing live changes.** The trade list, its email and the day-160 forward
  test (16 of 23 since 12-09) run on unchanged.
* **Then the owner: "Buy at the open instead of ~09:50 test this one … update
  early to enter at 9:31".**
  * **The test.** Amendment 2 (eeee77a), run once by `tradelist_replay.py
    --entry` on FMP one-minute bars; `data/tradelist_day163c_entry.json`.
  * **UNDERPOWERED, rejection #81.** Entering the 09:20 read's flagged calls at
    09:31 instead of 09:50 added:
    * July–Sept: +0.25% a call (t = 2.44, placebo p 0.0086, both halves);
    * live since 10-27: +0.36% (t = 2.11).

    A planted 0.25% shows only at t = 2.46.
  * **The hit rate** from 09:31 against 09:50: 54% against 48% (July–Sept),
    57% against 57% live. The first minute after the open is about nothing
    (+0.03%, −0.11%).
* **Shipped at the owner's request** (display only; `council_flash.EARLY_TRADE`,
  `news_desk.EARLY_TRADE`, `EARLY = 'day163c'`).
  * **The 09:31 email** leads with "★ Trade list for an entry now": the news
    desk's 09:20 read's flagged calls (`news_desk.early_list`), each with where
    it opened and stands.
    * A name on it is not repeated among the release reads.
    * It sends even when that list is all there is.
    * A read that did not run, or flagged nothing, is said.
    * **Before 09:31 it waits for the 09:20 read.** The session first asks at
      about 09:01. On a morning with no pick and no release read, it used to
      stop there, so the list would never have gone out.
  * **The 09:48 email's Part 6** adds one line (`early_line`, frozen as
    `trade['early']`): which of the 09:31 names the 09:32 read flags again,
    turns, drops or adds.
    * It names tickers without confidences, so `verify_render` still reads the
      table alone.
    * It passed on 12-16's real state, as text, HTML and Gmail-linked HTML.
  * **Unchanged:** the 08:50 Routine's text (the session already sends the
    09:31 email verbatim), the trade list, the website export (it still comes
    at 09:46), the ledger and every test.
  * `tests/test_early_trade_list.py`: 9 tests, all failing with the change
    reverted. `tests/conftest.py` pins both switches off unless a test is
    marked `day163c`.
  * **The 09:20 read** ran on 33 of 34 sessions since 10-27 (not 11-13). It
    asks at 09:20–09:21, and misses releases from 09:20 to 09:30 (6 of 231
    live events).
* **Asked whether higher confidence performed more accurately** (descriptive,
  `confidence_check.py`; table in `AUDIT_day163c_tradelist.md`): not reliably.
  * **Live news desk, Oct–Dec.** A step between 0.55 and 0.60: 46% right below
    against 59% at 0.60, and +0.46% a call per +0.10 (t = 2.43) on the read the
    flag was chosen on.
    * Above 0.60 the hit rate does not keep rising.
    * Material calls alone show +0.35% (t = 1.17).
  * **Jul–Sep replay, out of sample:** −0.05% per +0.10, and the 0.70+ calls
    were the worst (46% right).
  * **The desks' picks:** nothing (Claude −0.38% per +0.10, t = −1.70; DeepSeek
    +0.04%; Gemini 0.00%).
  * **Told the owner:** do not size or rank calls by confidence.
* **The website's own test** (the owner's Codex, pasted late on 12-16; the site's
  repo, 2,401 tests, CI and Azure green).
  * **The test:** the first two flagged calls against all flagged calls over 24
    sessions: +1.11% (16/24 positive) against +0.84% (18/24). "Statistically
    inconclusive"; the site keeps its logic and tests forward.
  * **Checked here** (descriptive; sessions with 3+ flagged, 09:45 → close
    against XIU):
    * live Oct–Dec: +0.94% (19/28) against +0.78% (20/28), difference +0.16%
      (t = 0.85);
    * July–Sept: no better on any read: −0.38% (t = −2.60), +0.01%, −0.02%.
  * **Told the owner:** the email's "Top 2" is Claude's council pick, not the
    news desk. The ★ trade list is unranked; its first two rows are the
    highest confidence, which sorts nothing.
  * **FMP ideas proposed next:**
    * the earnings consensus on results releases;
    * the New York pre-market tape as a check on cross-listed calls.

    Both were registered and run the same night (day-163d): UNDERPOWERED.
* **The owner, the same evening:** "we dont have to skip anything i can trade
  canadian and us and global stocks by ticker". Nothing is skipped: H3 asked
  only whether dropping New York-listed names would help, and it would not. A
  New York listing's own pre-market was tested on day-151: null (#66).

## Day163b — Part 6 opens with the trade list, the flagged calls alone (owner); lab item 24: NULL, rejection #79; 12-16's morning (2026-12-16)

* **The owner, after the 09:48 email:** "I trade based on the ones that are
  flagged and those are the only ones that should be in the intelligent
  capital website … the top two pics morning news desk pics are on the top of
  it. It's very confusing as to which ones I should trade." On 12-16 the
  flagged calls were LONG EFR.TO, LONG ATD.TO, SHORT GRGD.TO and LONG RY.TO;
  the edition's verified reads, LONG AG.TO and LONG IMO.TO, led Part 6.
* **What ships from the 12-17 morning** (`news_desk.TRADE_LIST = True`,
  `TRADE = 'day163'`; display and export only; read `NEWS_DESK_OPERATIONS.md`).
  * Every edition, READY included, carries the research arm's whole section
    and `trade`: its flagged calls (day-160's bar) in the email's order,
    frozen with the report (`news_desk.with_trade`, `trade_list`).
  * **The email's Part 6** (`trade_lines`, concise):
    * the "★ Trade list" table (no row numbers: the order picks nothing);
    * the flag's record line;
    * one line counting what is not on the list (the edition's verified
      reads, the calls below the flag, routine releases);
    * the edition's receipt.

    A name the edition read the other way gets a ⚠ line, and so does a
    release the model left unanswered.
  * **The full report and the page:** the list, then "Also read today, not on
    the trade list": the edition's lines and the calls below the flag.
  * **The DDA export** (`dda_desk.public_news`):
    * `research_calls` holds the flagged calls alone, in the list's order;
    * `calls` is empty;
    * the edition's reads travel as `verified_reads`;
    * `trade_list` is new.

    The website's own code cannot be reached from here; it is shaped like the
    11-27 export, which had `calls` empty.
  * **The checks.**
    * `news_edition.verify_render` reads the list in order (side, ticker,
      confidence) between Part 6's title and the receipt, with no verified read
      there.
    * `verify-delivery` checks the received HTML against the published section,
      which carries the list.
    * `audit` compares the export's research calls with the list and prints
      `trade_list`.
  * **Unchanged:** the subject's NEWS DESK PARTIAL or UNAVAILABLE label (the
    edition's), every call, the ledger, the flag and its forward test. A
    section from before renders and exports as it did.
  * **Dry run on 12-16's real state.** `prepare_delivery.artifacts` verified
    the email's text and HTML: 21.4 KB of HTML, against 48,995 bytes for the
    whole send that morning. The HTML with every ticker linked as Gmail does
    verified too, and the page renders.
  * `tests/test_news_desk_day163.py`: 13 tests, all failing with the change
    reverted (the last pins a section from before). `tests/conftest.py` pins
    the switch off unless a test is marked `day163`.
  * **Not claimed:** that the flagged calls are right more often. In-sample
    they made 88 of 146 (+0.68% a call) against 75 of 164 (−0.28%), chosen on
    that record. Forward from 12-09 they made 15 of 19 (+1.12%), t = 2.01 over
    5 sessions. The harm check comes at 20 sessions, the decision at 40.
* **The email's Part 6 is one table (owner, the evening of 12-16:** "why is it not just
  one table that consolidates all? fix it").
  * From 12-17 it is the "★ Trade list" table, then two short lines:
    * the record, `news_desk.trade_record_line`, e.g. "Flagged calls so far … 88 of 146
      right, +0.68% a call (the desk's other calls −0.28%). Since Dec 9: 15 of 19
      right. Not proven yet.";
    * what is not on the list, with the receipt.
  * The long record paragraphs and the edition's coverage lines are on the full report
    only. Titles and reasons are cut at a word (`_clip`).
  * `verify_render` and the pre-send path passed on 12-16's real data (21.0 KB of HTML).
  * **Asked whether the email uses FMP:** yes. "FMP final coverage · 81 of 81" is the
    09:31 check of FMP's press-release feed for the 81 names that also trade in New York.
    FMP also supplies the issuer text when newswire.ca refuses it, and prices, earnings
    dates and analyst changes elsewhere.
* **The website's Catalyst tab, the evening of 12-16** (the owner and Nazim).
  * **What it shows** (the owner pasted it). It reads `data/reviews/dda/<date>.report.json` →
    `report.intraday.news_desk`:
    * `calls` → "Morning News Desk picks";
    * the material `research_calls` → "News Desk research calls".

    It prices each call itself from 09:45 ("Prices checked 05:03 PM ET"). It
    also prints the RB commit it read ("Saved commit e3e8eec").
  * **Its code is not reachable from here.** It is a private repository under
    the GitHub account `banriq-ai`, not attached to this session. That covers
    the refresh button ("Authenticated GitHub refresh is unavailable. Showing
    the latest scheduled research.") and "Commit time unavailable". Fixing
    them needs that repository attached, or Codex with the prompts given that
    day.
  * **Measured from here:** `raw.githubusercontent.com/.../main/...` answers
    with `cache-control: max-age=300`.
  * **Today's export amended at the owner's request** (7def0f1, 17:10 ET).
    It now carries the trade-list shape, labelled `trade_list.amended`: the
    four flagged calls, `calls` empty, the edition's reads as
    `verified_reads`. So today's `news_edition.py audit` would read
    `report_matches_export` false: the morning's publication carries no
    `trade`. That is expected.
  * **By tonight's scorer, the flagged calls went 1 of 4 on 12-16:** EFR
    −2.71%, ATD −1.85%, GRGD +0.81%, RY −0.00%; −0.94% a call. The flag's
    forward record is 16 of 23 (+0.76%) against 14 of 30 (−0.29%), t = 1.56
    over 6 sessions.
* **Lab item 24: NULL, rejection #79** (`AUDIT_day163_trend.md`;
  `trend_align.py --run`, scoring 2a59e31; `data/trend_align_day163.json`;
  31 s, no model).
  * A pick on the trend's own side, 09:45 → close against XIU: −0.009% a
    setup over 46,336, t = −0.48, 50.0% right. The blocks split two and two;
    the legs disagree (LONG +0.003%, SHORT −0.042%).
  * The placebo puts the setups below 99.95% of draws that average +0.019%,
    the list's long drift. The other REVERSES legs fail.
  * The secondary panels disagree: the list's ten years +0.031% (its LONG leg
    t = 3.41, the survivor shape), the S&P 500 −0.002%.
  * Powered: a planted 0.20% shows at t = 10.73 (smallest detectable 0.052%).
  * Beside it: open → 09:45, before the entry, +0.034% (t = 3.20). The trend
    carries before the entry, as items 20 and 22 did, and is spent by 09:45.
    Claude's live nominations on the trend's side: 80, 43 right, −0.08%.
  * Nothing live changes; the members' prompts are not re-worded.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **12-16's morning was on time.** The machine restarted at 08:50 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a27f24d10d20027` | no pick; 5 release reads |
  | Open check | 09:31 | `1a27f43f72a62c36` | no pick; AG.TO −11.3% against its read |
  | Report | 09:48 | `1a27f53cc3bbb632` | NEWS DESK PARTIAL |

  * **No pick.** Claude's LONG CNQ.TO (0.42, 0 of 4) fell below the floor,
    and its shorts TRI.TO and GMIN.TO followed four-day falls. The council's
    own choice: LONG SHOP.TO and LONG EFX.TO.
  * Claude's desk (sealed 08:55:04, no selection) and ballot (08:56:24) came
    through OpenRouter.
  * The received HTML VERIFIED (edition `053f4499bf95…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records a784ea3 (the job's own push) and af544a4 (report run); the
    pre-open desk 89766aa (6 calls, 5 material). Page v64. The watchdog, the
    warm-up and the bridge stood down.
  * **Part 6 read PARTIAL: 7 verified reads across 22 candidate issuers.**
    Featured: LONG AG.TO (First Majestic to acquire Endeavour Silver) and LONG
    IMO.TO (Imperial's 2027 guidance). The research arm read 9 releases:
    ★ LONG EFR.TO 0.70, ★ LONG ATD.TO, ★ SHORT GRGD.TO, ★ LONG RY.TO 0.60;
    SHORT ENB.TO 0.55 below the flag; four routine.
* **12-15's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a27aa5d958a713a`, HTML OK,
    recorded): LONG SHOP.TO +0.45% since 09:45.
  * The event desk had nothing to send.
  * **The evening job ran whole:** record d3ec1c5. 29 of 30 picks scored
    (Jev's SHORT CSU.TO has no bars); every scorer filled blanks only. The
    wire's 91 releases were read whole by the clock; no LESSON row.
  * The evening note went at 16:24 ET (Gmail `1a27b97bde16bd27`, HTML OK,
    recorded).
  * **The Top 2 went 0 of 1:** LONG SHOP.TO −0.55%. The floor's shadow,
    Claude's SHORT MG.TO, made +3.54%.
  * The flag's forward record: 15 of 19 right (+1.12% a call); the rest 12 of
    25 (−0.30%), t = 2.01.

## Day163 — lab item 24 registered: a pick on the trend's own side; 12-14's later emails and evening; 12-15's morning (2026-12-15)

* **Lab item 24 registered** (`PREREGISTER_day163_trend.md`).
  * **Why.** The Top 2's only pick on 12-15 was Claude's LONG SHOP.TO (0.42),
    on the trend: "trend intact (rsi 65, macd_hist +4.8, sma200 +28%)". All
    four members endorsed it. DeepSeek's and Gemini's shorts on BMO.TO rested
    on the mirror ("below both 50 and 200 SMAs").
    * Across the 15 councils frozen since 11-25, 133 of 736 final votes cite
      the 50- or 200-day average or the MACD histogram, on every council.
    * 76 of them read it on the trend's own side, 9 the other way.
  * **The test.** LONG when the close is above both averages and the MACD
    histogram is positive, SHORT when all three are below (the brief's own
    arithmetic on the closes up to d−1), 09:45 → close against XIU the next
    session.
    * Cached bars, 2024-01 → 2026-10-29: 46,935 setups on all 711 sessions,
      74% LONG, counted from prior-session closes only.
    * The ten-year panel (162,499) and the point-in-time S&P 500 (567,990)
      are beside it.
    * The MACD, run once over each series, differs from the brief's
      `metrics.macd` on a year of closes by at most 9.0 × 10⁻⁷, never in
      sign.
  * **The bar** is items 20, 22 and 23's at seed 163: both legs and both
    secondary panels must agree.
    * FOLLOWS (the members' reading) → a proposed remove-only pass-over of a
      Claude pick against its prior session's trend.
    * REVERSES → the owner is told the reading endorses losers.
    * Anything else is rejection #79.
  * **Not blind:** day-117's field scan (each reading alone ranks nothing),
    and #47, #53, #61, #67, #74, #75, #77, #78. Expect a null.
  * The counting code (36357b5) and the scoring (2a59e31, 19 tests; each of
    24 deliberate breaks fails one) were committed before any return.
    `trend_align.py --run` takes the one look next weekday (12-16) and
    refuses a second.
* **Next lab step:** item 24's one look on 12-16.
* **12-15's morning was on time.** The machine restarted at 08:12 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a279fedbcb35596` | LONG SHOP.TO, no short |
  | Open check | 09:31 | `1a27a1daf6af05f5` | KEEP SHOP.TO |
  | Report | 09:48 | `1a27a2d992e77937` | 1/4 legs ABSTAINED, NEWS DESK UNAVAILABLE |

  * **The Top 2:** LONG SHOP.TO (Claude 0.42; 4 of 4 endorse, so it stands on
    the floor's endorsement leg).
    * No short: Claude's SHORT MG.TO (0.40; 0 of 4, 3 object) fell below the
      floor.
    * SHOP opened +1.10% on its prior close and stood +2.06% at 09:31, its
      "wrong if" (231.1) 0.9 normal days away.
    * The council's own choice: LONG SHOP.TO (4 of 4) and LONG TA.TO (3 of
      4).
  * Claude's desk (sealed 08:55:09; no selection) and ballot (08:56:43) came
    through OpenRouter. The web scout answered: 12-14's HTTP 400 did not
    recur.
  * The received HTML VERIFIED (edition `54d36f60a834…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records b098035 (the job's own push), 11c7f6d (report run) and fbbfaeb
    (open check); the pre-open desk 02aa04f (4 calls, 1 material: LONG CM.TO
    0.60). Page v63. The watchdog, the warm-up and the bridge stood down.
  * **Part 6 read UNAVAILABLE: 0 asked across 19 candidate issuers.**
    * 12 had no issuer text: CNW releases with no FMP copy, the known limit.
    * 7 were under the floors (5 traded value, 1 price, 1 not quoted in
      CAD).
    * The research arm still read 12 releases and printed beside it:
      ★ LONG CNL.TO 0.70, ★ SHORT BHC.TO 0.60, ★ LONG SVM.TO 0.60; LONG
      AAV.TO and LONG CSH-UN.TO 0.55.
* **12-14's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a2757fa077e9957`, HTML OK,
    recorded): LONG SHOP.TO −1.58% since 09:45.
  * The event desk had nothing to send: no listed name reports on 12-15.
  * **The evening job ran whole:** record 3604dd2. 33 picks scored; every
    scorer filled blanks only, checked cell by cell against HEAD. The wire's
    62 releases were read whole by the clock; no LESSON row.
  * The evening note went at 16:23 ET (Gmail `1a27670a42e10259`, HTML OK,
    recorded): BB.TO reports 12-17.
  * **The Top 2 went 0 of 1:** LONG SHOP.TO −1.36%, with XIU −1.04% after
    09:45. Its record reads 33/71 (46%), −0.27% a pick: still a coin flip.
    * The floor's shadow, Claude's SHORT HUT.TO, made +8.16%.
    * The council's own choice lost both: SHOP −1.36%, AC −4.58%.
  * The flag's forward record: 12 of 16 right (+1.14% a call); the rest 7 of
    16 (−0.58%), t = 1.75.

## Day162b — lab item 23: NULL, rejection #78; 12-14's morning; 12-11's and 12-13's evenings (2026-12-14)

* **Lab item 23: NULL, rejection #78** (`AUDIT_day162_close_location.md`;
  `close_location.py --run`, scoring ae2e7f5; `data/close_location_day162.json`;
  24 s, no model).
  * A pick on the prior close's own side (LONG after a close in the top tenth
    of d−1's range, SHORT after one in the bottom tenth), 09:45 → close against
    XIU: −0.013% a setup over 23,814, t = −0.71, 49.6% right. The blocks split
    two and two; the legs disagree (LONG +0.011%, SHORT −0.044%).
  * The secondary panels disagree too: the list's ten years +0.019% (a long
    lean on today's list), the point-in-time S&P 500 −0.001%.
  * Powered: a planted 0.20% shows at t = 10.58 (smallest detectable 0.053%).
  * Beside it: open → 09:45, before the entry, +0.001% (t = 0.10). Unlike
    items 20 and 22, nothing carries even before the entry. At the high or the
    low itself (NA.TO's case) +0.022%. Claude's live nominations against the
    prior close's side: 7, 5 right, +0.29%; far too few.
  * Nothing live changes; no pass-over, and the members' prompts are not
    re-worded.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **12-14's morning was on time.** The machine restarted at 08:50 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:58 | `1a274d9342d26e6e` | LONG SHOP.TO, no short |
  | Open check | 09:31 | `1a274f7467152042` | KEEP SHOP.TO |
  | Report | 09:48 | `1a2750720b081e5a` | 2/7 legs ABSTAINED, NEWS DESK PARTIAL |

  * **The Top 2:** LONG SHOP.TO (Claude 0.42; 4 of 4 endorse, so it stands on
    the floor's endorsement leg). No short: Claude's SHORT HUT.TO (0.37; 0 of
    4, 3 object) fell below the floor. The council's own choice: LONG SHOP.TO
    and LONG AC.TO, 4 of 4 each.
  * Claude's desk (sealed 08:56:10; no selection) and ballot came through
    OpenRouter.
  * The received HTML VERIFIED (edition `0bdeb54ee0ec…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records e03621b (the job's own push, after one retry behind a DDA push),
    6a4027a (report run) and 7d34b1e (open check); the pre-open desk a4426b2
    (4 calls, 1 material: LONG OGC.TO 0.70). Page v62. The watchdog, the
    warm-up and the bridge stood down.
  * **Part 6 read PARTIAL: 2 verified reads across 12 candidate issuers.**
    Featured: LONG OGC.TO (a rare-earth recovery agreement at Haile) and LONG
    ENB.TO (noteholder approval of Westcoast's debt exchange). Flagged:
    ★ LONG CNL.TO, ★ LONG LUN.TO and ★ LONG POW.TO, each 0.60.
  * The research arm read 8 releases and called ENB.TO's same release SHORT
    0.60, material. The research table leaves out a name the edition verified,
    so the email shows only the edition's LONG.
* **The web scout failed on every position on 12-14** (HTTP 400: "This API
  key's spend limit does not cover another paid tool call in this request").
  * OpenRouter read $60 bought, $46.41 used, $13.59 left; the key's own limit
    $100, with $53.59 left. So it is not the credit plainly running out, and
    the cause is not established.
  * Claude's desk, ballot and nominations answered. It cost the council its
    web news only; nothing was changed.
  * At about $0.86 a morning the credit lasts to about 01-05.
* **12-11's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a2660c759135988`, HTML OK,
    recorded): LONG NA.TO +0.52%, SHORT CVE.TO +0.37% since 09:45.
  * The event desk had nothing to send: no listed name reports on 12-14.
  * **The evening job ran whole:** record 77554cf. 31 picks scored; every
    scorer filled blanks only, checked cell by cell against HEAD. The wire's
    44 releases. No evening note: Friday.
  * **The Top 2 went 2 of 2:** LONG NA.TO +0.77% (the long the council had
    opposed, 3 objecting) and SHORT CVE.TO +1.42%. Its record reads 33/70
    (47%), −0.26% a pick: still a coin flip.
  * Part 3's gap signal had 7 calls (six shorts after the oil-led gap down,
    LONG AC.TO), all 7 right from 09:45.
  * The flag's forward record: 8 of 11 right (+1.14% a call); the rest 6 of
    13 (−0.77%).
* **12-13's evening job (Sunday)** ran whole (record 3058150): the wire's 28
  releases, nothing new to score. The evening note went at 16:21 ET (Gmail
  `1a271483c94d8ece`, HTML OK, recorded).

## Day162 — lab item 23 registered: the close at the session's high or low; 12-11's morning (2026-12-11)

* **Lab item 23 registered** (`PREREGISTER_day162_close_location.md`).
  * **Why.** On 12-11 no member endorsed the Top 2's LONG NA.TO. Claude,
    DeepSeek and Gemini each opposed on its close the session before, three
    cents above its 206.81 low ("closed right at its session low"). About 21
    of 320 final votes since 11-25 cite a close at the session's high or low,
    15 of them on the close's own side.
  * **The test.** LONG after a close in the top tenth of d−1's range, SHORT
    after one in the bottom tenth (`clv` from the brief's `prev_high`,
    `prev_low` and close), 09:45 → close against XIU the next session.
    * Cached bars, 2024-01 → 2026-10-29: 24,180 setups on all 711 sessions,
      56% LONG, counted from prior-session bars only. The ten-year panel
      (87,334) and the point-in-time S&P 500 (309,734) are beside it.
  * **The bar** is items 20 and 22's at seed 162: both legs and both
    secondary panels must agree.
    * FOLLOWS (the members' reading) → a proposed remove-only pass-over of a
      Claude pick against its prior close's side.
    * REVERSES → the owner is told the objection removes winners.
    * Anything else is rejection #78.
  * **Not blind:** item 19's descriptive split (a close at the day's extreme
    the move's way, −0.100%, t = −2.62) and #47, #53, #61, #67, #74, #75,
    #77 are known. Expect a null.
  * The counting code (6b4b3cc) and the scoring (ae2e7f5, 17 tests; each of
    21 deliberate breaks fails one) were committed before any return.
    `close_location.py --run` takes the one look next weekday (12-14) and
    refuses a second.
* **Next lab step:** item 23's one look on 12-14.
* **12-11's morning was on time.** The machine restarted at 08:50 ET with the
  disk intact; the four keys matched the 11-26 fingerprints (the file keeps a
  12-character prefix of each hash: compare by prefix).

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a2656520856f74c` | LONG NA.TO, SHORT CVE.TO |
  | Open check | 09:32 | `1a26584a74abc989` | KEEP NA.TO, CAUTION CVE.TO |
  | Report | 09:48 | `1a265940795c483d` | 2/5 legs ABSTAINED, NEWS DESK PARTIAL |

  * **The Top 2:** LONG NA.TO (Claude 0.52; 0 of 4 endorse, 3 object,
    Claude's own ballot among them, so it stands on the floor's confidence
    leg; no "wrong if") and SHORT CVE.TO (Claude 0.50; 3 of 4; WTI −5.27%
    before the open). CVE had moved 2.4 normal days its way by 09:31. The
    council's own choice: LONG DOL.TO and SHORT EMP-A.TO, 4 of 4 each.
  * Claude's desk (sealed 08:55:12) and ballot came through OpenRouter.
  * The received HTML VERIFIED (edition `25f8f07e5bed…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records 39c72d4 (report run) and bec3d15 (open check); the pre-open desk
    f630732 (4 calls, 2 material: LONG IMG.TO 0.80, LONG OGC.TO 0.65); the DDA
    opening file it left uncommitted, bfb0a99. Page v61. The watchdog, the
    warm-up and the bridge stood down.
  * **Part 6 read PARTIAL: 4 verified reads across 12 candidate issuers.**
    Featured: LONG OGC.TO (OceanaGold closes Ausgold) and SHORT CNR.TO (CN's
    notice of dispute with the USW). Flagged: ★ SHORT APTX.TO 0.70 and
    ★ LONG TVK.TO 0.60. The flag's forward record after 12-10: 7 of 8 right
    (+1.93% a call), two sessions.
* **12-10's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a260e64bf319d2b`, HTML OK,
    recorded): LONG ALA.TO +0.72%, SHORT OTEX.TO +0.48% since 09:45.
  * The event desk had nothing to send: no listed name reports on 12-11.
  * **The evening job ran whole:** record f4f940b. 29 picks scored; every
    scorer filled blanks only, checked cell by cell against HEAD. The wire's
    59 releases were read whole by the clock; no LESSON row. EQB.TO's 12-09
    picks still have no 09:40 bar and wait.
  * The evening note went at 16:23 ET (Gmail `1a261d74a196c112`, HTML OK,
    recorded): the CFTC positions and three Fed speakers on 12-11, Canada's
    CPI on 12-14; no list name reports in the three sessions.
  * **The Top 2 went 2 of 2:** LONG ALA.TO +1.55%, SHORT OTEX.TO +3.99%,
    with XIU −1.79% after 09:45. Its record reads 31/68 (46%), −0.29% a pick:
    still a coin flip. The council's own choice (LONG LUG.TO −0.57%, LONG
    BBD-B.TO −1.35%) lost both.
  * The flagged news-desk calls went 3 of 4: SHORT BHC.TO +3.84%, LONG BCE.TO
    +3.00%, LONG HR-UN.TO +0.39%, LONG CNL.TO −0.40% (against XIU).

## Day161b — lab item 22: NULL, rejection #77; 12-10's morning (2026-12-10)

* **Lab item 22: NULL, rejection #77** (`AUDIT_day161_rsi_extreme.md`;
  `rsi_extreme.py --run`, scoring c0c4df3; `data/rsi_extreme_day161.json`;
  24 s, no model).
  * A pick on an RSI extreme's own side (LONG at RSI ≥ 70, SHORT at ≤ 30),
    09:45 → close against XIU: −0.051% a setup over 12,968, t = −1.49, 49.5%
    right. The blocks disagree.
  * Both legs lean the members' way (LONG −0.027%, SHORT −0.16%); the
    placebo draws average +0.026%, the list's long drift. The ten-year panel
    +0.005% and the S&P 500 +0.0001%: nothing.
  * Powered: a planted 0.20% shows at t = 5.78 (smallest detectable 0.097%).
  * Beside it: open → 09:45, before the entry, +0.062% (t = 4.07), item 20's
    shape; 73% of the setups are also at the 52-week extreme. Claude's live
    nominations on an extreme's side: 32, 16 right, −0.45% (far too few).
  * Nothing live changes; no pass-over, and the members' prompts are not
    re-worded.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **12-10's morning was on time.** The machine restarted at 08:50 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a2603f69432dae7` | LONG ALA.TO, SHORT OTEX.TO |
  | Open check | 09:31 | `1a2605dd615faa80` | KEEP both |
  | Report | 09:48 | `1a2606da5bf71621` | 1/4 legs ABSTAINED, NEWS DESK PARTIAL |

  * **The Top 2:** LONG ALA.TO (Claude 0.52; 2 of 4 endorse, DeepSeek and Jev
    abstaining) and SHORT OTEX.TO (Claude 0.50; 3 of 4). The council's own
    choice: LONG LUG.TO and LONG BBD-B.TO, 4 of 4 each.
  * Claude's desk (sealed 08:55:38) and ballot came through OpenRouter.
  * The received HTML VERIFIED (edition `831fab54f62c…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records 33ef650 (report run) and bc0bc90 (open check); the pre-open desk
    3908641 (7 calls, 5 material). Page v60. The watchdog, the warm-up and
    the bridge stood down.
  * **Part 6 read PARTIAL: 3 verified reads across 24 candidate issuers.**
    Featured: LONG ELD.TO and LONG FVI.TO. Flagged: ★ SHORT BHC.TO 0.65,
    ★ LONG BCE.TO, ★ LONG CNL.TO and ★ LONG HR-UN.TO 0.60. The flag's
    forward record after 12-09: 4 of 4 right (+2.15% a call), one session.
* **12-09's evening job** ran whole (record 78067de): 28 of 30 picks scored;
  EQB.TO (Claude's nominated SHORT and its floor shadow) had no 09:40 bar and
  waits for a retry. Every scorer filled blanks only. The evening note went
  at 16:23 ET (Gmail `1a25cb0b5bf73fdc`); the noon check at 12:00 ET
  (`1a25bbf9f88291d3`); the event desk at 15:15 ET (`1a25c72164128a1f`, no
  side on DOL or EMP-A).

## Day161 — lab item 22 registered: an RSI extreme, the council's overbought objection; 12-09's morning, the flag's first (2026-12-09)

* **Lab item 22 registered** (`PREREGISTER_day161_rsi_extreme.md`).
  * **Why.** On 12-09 no member endorsed the Top 2's LONG CAE.TO, and each
    cited its RSI of 74.7 ("overbought", "stretched"). Across the 11 councils
    frozen since 11-25, 83 of 1,310 ballot arguments cited an RSI extreme: 56
    objected, 15 endorsed, 12 abstained.
  * **The test.** LONG at RSI ≥ 70 and SHORT at RSI ≤ 30, a pick on the
    extreme's own side, 09:45 → close against XIU the next session.
    * The RSI is the brief's `metrics.rsi` on daily closes up to d−1.
      `rsi_series` equals it exactly, and a year's seed moves it by under
      4 × 10⁻⁶.
    * Cached bars, 2024-01 → 2026-10-29: 13,108 setups on all 711 sessions,
      82% LONG, counted from prior-session closes only. The ten-year panel
      (44,491) and the point-in-time S&P 500 (140,152) are beside it.
  * **The bar** is item 20's at seed 161: both legs and both secondary panels
    must agree.
    * REVERSES (the members' reading) → a proposed remove-only pass-over.
    * FOLLOWS → the owner is told the objection removes winners.
    * Anything else is rejection #77.
  * **Not blind:** day-117's field scan and #47, #61, #67, #74, #75 are
    known. An RSI extreme overlaps them all; expect a null.
  * The counting code (7851667) and the scoring (c0c4df3, 14 tests; each of
    15 deliberate breaks fails one) were committed before any return.
    `rsi_extreme.py --run` takes the one look next weekday (12-10) and
    refuses a second.
* **12-09's morning was on time.** The four keys matched the 11-26
  fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a25b186e8ea2cf9` | LONG CAE.TO, no short |
  | Open check | 09:31 | `1a25b378b04e3761` | KEEP CAE.TO |
  | Report | 09:48 | `1a25b476a1e09496` | 2/4 legs ABSTAINED, NEWS DESK PARTIAL |

  * **The Top 2:** LONG CAE.TO (Claude 0.53; 0 of 4 endorse, Gemini
    objecting), standing on the floor's confidence leg.
    * No short. Claude's first short, CP.TO, followed a three-day fall and was
      passed over. Its next, EQB.TO (0.48, 0 of 4), fell below the floor.
    * The council's own choice: SHORT CP.TO and LONG BB.TO, 4 of 4 each.
  * Claude's desk (sealed 08:54:53) and ballot came through OpenRouter.
  * The received HTML VERIFIED (edition `a1876cde311b…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records 24b7a15 (report run) and a10bb5b (open check); the pre-open desk
    d4a9a69. Page v59. The watchdog, the warm-up and the bridge stood down.
* **Part 6 read PARTIAL: 5 verified reads across 22 candidate issuers.**
  * Featured: LONG FNV.TO (Franco-Nevada's $2.75B silver stream with Rio
    Tinto) and LONG TFII.TO (its first investment-grade ratings).
  * **The day-160 flag's first live morning.** The research table marked
    ★ LONG LUG.TO 0.65, ★ LONG ATRL.TO 0.60 and ★ LONG EFN.TO 0.60. LONG CM.TO
    and LONG NA.TO (0.55) were not flagged; BNS, IGM and OTEX were routine.
  * The flag's record line read 73 of 127 flagged right (+0.61% a call)
    against 63 of 139 for the rest (−0.28%).

## Day160 — the news desk reviewed end to end; a flag on its calls that clear one bar (owner, 2026-12-08)

* **The owner, after 12-08:** review the news desk's logic and data flow, find
  what makes the most accurate calls (GRGD.TO great, APTX.TO a big miss), and add
  a flag in the email and their app (banriq) naming the one or two calls the past
  supports best. They take the top two rows of the research table. They pasted
  their app's (RubbAI's) write-up and their own audit (from the open: the news desk
  +0.58% a pick, confidence 0.60+ separating). Read `AUDIT_day160_newsdesk_review.md`.
* **The window decides the number.** The FULL arm's 257 scored calls (10-02 →
  12-07):
  * from the open, raw, +0.49% a call (the audit's basis);
  * from 09:45 against XIU, the entry the email allows, +0.13% (t = 1.02,
    50.6% right).
* **One split separates on 09:45 → close against XIU:**
  * material with its own confidence ≥ 0.60: +0.59% a call (t = 3.06, 69 of 121
    right without the one closed takeover);
  * every other call −0.28%; per session +0.65% (t = 2.67); both halves held.
* **Nothing else separated** (|t| ≤ 1.3), new data points from FMP bars included
  (382 requests): the release's kind, the gap, 09:30–09:45 volume, range and
  move, liquidity, volatility, the run into the news, the 52-week position, the
  HEADLINE and pre-open asks agreeing.
* **Among the flagged calls the table's order picked nothing.** The first flagged
  row made +0.18% a call and the second +0.82%. Every flagged call is marked; none
  is singled out.
* **What ships (display only):**
  * email and page: a "★ Flag" column on Part 6's research table, a line naming
    the flagged calls, and the flag's record, frozen (`news_desk.clears_bar`,
    `bar_section`, `bar_lines`). A closed takeover is never marked;
  * DDA export: `research_calls[].flagged` and `research_flag` (the rule, its
    frozen record, the registration). The app has to display them;
  * unchanged: the order, the ledger, the edition and every test. A section from
    before renders and exports as it did.
* **Registered** (`PREREGISTER_day160_newsdesk_bar.md`), judged forward from 12-09
  by `news_desk.flag_verdict`: harm check at 20 sessions, decision at 40 (t ≥ 3, a
  sign-flip placebo p < 0.01 at seed 160, both halves, flagged above 0.13%, a
  planted 0.50%). Not blind: chosen on the record it describes.
* **On 12-08** six calls were flagged (APTX, ALA, GRGD, CP, MDA, MFI); the top two
  rows were APTX and ALA. The app's write-up called APTX's short a win in its
  prose while its own table showed it lost; the table is right.
* `tests/test_news_desk_day160.py`: 7 tests; 6 fail with the change reverted (the
  seventh pins that a section from before is unchanged). The full suite passed: 3,598 tests.
* **The owner, the evening of 12-08:** backtest the flagged calls, show the email
  with the flag, and the P&L of 100 random flagged picks.
  * **A preview, not a report** (Gmail `1a257a72fe7255ec`, "RB Flag Preview —
    2026-12-08 — …"; the subject never reads "RB Daily Report — "). 12-08's frozen
    report with the bar as of that morning, under a labelled banner. Without the bar
    it re-renders byte for byte as the 09:48 payload. Nothing recorded; the 12-08
    DDA export is unchanged.
  * **In-sample** (`newsdesk_flag_backtest.py`, `data/newsdesk_flag_backtest_day160b.json`;
    09:45 → close raw, $10,000 a pick, less 0.13%), 10-02 → 12-08:

    | Calls | Right | Raw a call | Net, $10k each |
    |---|---|---:|---:|
    | flagged | 78 of 127 | +0.64% | +$6,492 |
    | the top two rows (first two material) | 43 of 77 | +0.35% | +$1,695 |
    | not flagged | 69 of 139 | −0.07% | −$2,802 |

  * **100 random flagged picks** (10,000 sets drawn whole session by session, seed
    160): median +$5,061, 90% between +$1,104 and +$9,000, 1.8% of sets lose. The
    top two rows: median +$2,153, 16% lose.
  * **Told the owner:** the flag was chosen on this record; on the July–September
    replay its two legs were flat (confidence ≥ 0.60 +0.06%, material +0.04%) and
    the replay's answers are gone, so the flag itself cannot be checked there; the
    forward test decides.
  * **Asked next: buy only the flagged LONGs that open below the prior close?**
    No (descriptive, 09:45 → close raw, 108 flagged longs over 39 sessions):
    opened below 31 of 52 right, +0.55% a pick; at or above 36 of 56, +0.72%;
    difference −0.17% (t = −0.38; on the 17 sessions with both +0.09%,
    t = 0.19). No "recovery" from the open either (+0.76% against +1.31%). The
    filter halves the trades and adds no accuracy.

## Day159b — lab item 21: NULL, rejection #76; 12-08's morning; Part 6 lost CP.TO's answer (2026-12-08)

* **Lab item 21: NULL, rejection #76** (`AUDIT_day159_riskoff_beta.md`;
  `riskoff_beta.py --run`, scoring 7774a68; `data/riskoff_beta_day159.json`;
  32 s, no model).
  * On a risk-off morning (SPY's pre-market move at 08:45 ≤ −0.40%) the
    low-beta fifth LONG and the high-beta fifth SHORT, the mirror on a risk-on
    one, 09:45 → close against XIU: −0.018% a setup over 13,995 setups,
    t = −0.30, 50.3% right.
  * Risk-off −0.022%, risk-on −0.015% (each t = −0.21); the blocks disagree;
    placebo p 0.92.
  * Powered: a planted 0.20% shows at t = 3.30 (smallest detectable 0.17%).
  * The secondary panels disagree: the list's ten years +0.067% (t = 2.05,
    today's list), the point-in-time S&P 500 −0.0001%.
  * Beside it: the market's part removed +0.045% (t = 0.89); XIU itself, sided
    by the read, −0.059% (t = −1.23), day-147c's null again; open → 09:45,
    before the entry, +0.004%.
  * Nothing live changes; the VIX stays in the brief as context.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **12-08's morning was on time.** The machine restarted at 08:50 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a255f1e8bcc666d` | LONG SU.TO, SHORT APTX.TO |
  | Open check | 09:31 | `1a256112ba75fe57` | KEEP both |
  | Report | 09:48 | `1a25620c3e03e9fe` | NEWS DESK PARTIAL |

  * **The Top 2:** LONG SU.TO (Claude 0.53; 2 of 4 endorse, DeepSeek and
    Gemini abstaining) and SHORT APTX.TO (Claude 0.55; 3 of 4). The council's
    own choice: SHORT MX.TO (4 of 4) and SHORT APTX.TO (3 of 4).
  * APTX opened 4.6% lower, the short's way, on Apotex's ~$653M bought deal,
    announced Monday at 16:15.
  * Claude's desk (sealed 08:54:56) and ballot came through OpenRouter.
  * The received HTML VERIFIED (edition `a6444d5dc45e…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records 2d358f1 (report run) and 4871e6a (open check); the pre-open desk
    d2f0d30 (5 calls, 3 material: CP, MDA, STN). Page v58. The watchdog, the
    warm-up and the bridge stood down.
* **Part 6 read PARTIAL: 1 verified read across 18 candidate issuers.**
  * 9 had no issuer text (CNW releases with no FMP copy: ALA, APTX, CAE, CM,
    GRGD, MDA, MFI, RGSI, TD); 5 were under the floors; 2 had no liquidity
    read (Yahoo refused the chart: GLXY.TO, PAIN.TO).
  * 2 were asked. LONG STN.TO 0.60 verified (Stantec's 2027–2029 plan). CP.TO
    (CPKC's 25 tentative U.S. labour agreements; FMP's text, 815 characters)
    went unanswered after its retry.
  * Re-asked five times since for diagnosis (not recorded), alone twice and
    in the morning's two-release batch three times: every answer validated
    (LONG 0.55–0.70, quoting 'reached 25 new tentative collective bargaining
    agreements …').
  * The edition kept neither the reply nor the check that refused it, so the
    morning's cause cannot be seen.
  * **Fixed: the edition now keeps why** (`news_edition.rejections`, the
    sealed edition's `lost`, `stage_summary`; display only, not a registered
    test; `NEWS_DESK_OPERATIONS.md`). For each asked release still without a
    valid answer it records every attempt, the first check that refused it,
    and the model's side, confidence and quote; the stage's log line names
    them. Validation, the labels, the email and the DDA export are unchanged
    (`lost` is never exported).
  * `tests/test_news_edition_lost.py`: 5 tests, all failing with the change
    reverted. The full suite passed: 3,591 tests.
  * The research arm read 10 releases and lost none: SHORT APTX.TO 0.75, LONG
    ALA.TO 0.70, LONG GRGD.TO 0.65, LONG CP.TO, MDA.TO and MFI.TO 0.60, LONG
    RGSI.TO 0.55.

## Day159 — 12-07's morning; Part 6 PARTIAL, OpenText's answer lost to the quote rule, fixed; lab item 21 registered (2026-12-07)

* **12-07's morning was on time.** The machine restarted at 08:13 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a250cbe87a32d8e` | LONG TRP.TO, SHORT CLS.TO |
  | Open check | 09:31 | `1a250ead1f5ddee7` | KEEP both |
  | Report | 09:48 | `1a250fabcc6e7de3` | NEWS DESK PARTIAL |

  * **The Top 2:** LONG TRP.TO (Claude 0.52; 0 of 4 endorse, 3 object,
    Claude's own ballot among them, so it stands on the floor's confidence
    leg) and SHORT CLS.TO (Claude 0.53, 4 of 4). The council's own choice:
    LONG APTX.TO and SHORT CLS.TO, 4 of 4 each. CLS opened 6.2% lower, the
    short's way, before the entry.
  * Claude's desk (sealed 08:55:11) and ballot came through OpenRouter.
  * The received HTML VERIFIED (edition `a464cf28223d…`); the audit exited 6
    for the status alone; one primary email in Sent.
  * Records 2632581 (report run) and db6ff14 (open check); the pre-open desk
    33ba00f. The watchdog, the warm-up and the bridge stood down.
* **Sunday's evening job** (12-06, record f60c67e: the wire's releases of 12-04
  → 12-06) sent the evening note at 16:22 ET (Gmail `1a24d3c3680d4650`).
* **12-07's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a251730f14b3fa7`, HTML OK,
    recorded): LONG TRP.TO +0.37%, SHORT CLS.TO +1.73% since 09:45.
  * The event desk had nothing to send: no listed name reports on 12-08.
  * **The evening job ran whole:** record aca81de. 30 picks scored; every
    scorer filled blanks only, checked cell by cell against HEAD. The wire's
    66 releases were read whole by the clock; no LESSON row.
  * The evening note went at 16:24 ET (Gmail `1a25264dc10ea8d0`, HTML OK,
    recorded): the 10-year auction on 12-08, the BoC and the Fed on 12-09,
    US CPI on 12-10; DOL and EMP-A report 12-10.
  * **The Top 2 went 1 of 2:** LONG TRP.TO −0.78%, SHORT CLS.TO +0.13%. Its
    record reads 27/63 (43%), −0.35% a pick: still a coin flip. The council's
    own choice (LONG APTX.TO +0.72%, SHORT CLS.TO +0.13%) won both.
* **Part 6 read PARTIAL, the first morning under day-158's two fixes.**
  * 19 candidate issuers: 6 under the floors; 7 with no issuer text (CNW
    releases with no FMP copy: AP-UN, APTX, ENB, EQB, MFC, MRU, SHOP); 6
    asked.
  * 5 verified reads: SHORT ABX.TO 0.65 (the Reko Diq attack) and LONG OVV.TO
    0.65 (CSV Midstream) featured; LONG ELD.TO 0.60, LONG TRI.TO 0.58; FSV.TO
    routine.
  * The research arm read 10 releases and lost none.
* **The sixth, OpenText's US$800 million divestiture (OTEX.TO), went
  unanswered after its retry.** The receipt names no event; rebuilt offline
  (no model call, no newswire.ca request), it is the one asked with no call.
  * Asked twice more for diagnosis (not recorded): LONG 0.65, material, both
    times, and both quotes refused. One marked the words it left out ('SMB/C
    ... business to Securonix'); the other skipped the comma-set ', a Vista
    Equity Partners Management LLC portfolio company,' unmarked.
  * The research arm's title read had it first (LONG 0.70); Gemini's desk
    picked it (SHADOW, 505 shares).
* **The fix** (`news_edition._elided_span`, called by `verbatim_span`; display
  only, not a registered test; `NEWS_DESK_OPERATIONS.md`).
  * A quote that leaves words out is read in two shapes only:
    * an ellipsis it marks ('...', '…', '[...]'): pieces of three words or
      more, in order, at most two gaps of at most 120 characters;
    * one aside set off by commas or dashes, skipped unmarked, within one
      sentence.
  * An ellipsis at either end only trims the quote.
  * The edition prints the text's own span, the words left out included. A
    paraphrase, an added word, or a word dropped anywhere else (a 'not') still
    fails.
  * Both diagnostic answers validate now.
  * `tests/test_news_desk_day159.py`: 7 tests; 6 fail with the fix reverted
    (the seventh pins what still fails). The full suite passed: 3,577 tests.
* **Not done:** no late addendum for OTEX; the owner did not ask.
  `news_edition.py addendum` can still run before 16:00.
* **Lab item 21 registered** (`PREREGISTER_day159_riskoff_beta.md`): a
  risk-off morning and beta, the reading behind all four of Claude's 12-07
  nominations (the VIX up 5.03% before the open: TRP and FTS long as
  defensives, CLS and HUT short as high beta).
  * FMP serves no VIX bar before 09:30, so the read is SPY's pre-market move
    at 08:45 (12-07: −0.44%): ≤ −0.40% risk-off, ≥ +0.40% risk-on.
  * On such a morning, the low-beta fifth LONG and the high-beta fifth SHORT
    (beta on XIU over the prior 60 sessions), the mirror on a risk-on one,
    09:45 → close against XIU. Both reads' legs must agree.
  * Counted from the reads and prior closes only: 14,170 setups over 243
    sessions (102 risk-off, 141 risk-on). Bars cached in
    `.rb-state/riskoff_cache` (`riskoff_beta.py --fetch`).
  * Not blind: day-147c's null on the market's direction after 09:45.
  * Registered 9f94f0f; the scoring in its own commit, 7774a68 (9 tests),
    before any return. `--run` takes the one look next weekday (12-08) and
    refuses a second.

## Day158b — lab item 20: NULL, rejection #75; Part 6 UNAVAILABLE again: a rerun and two fixes; 12-04's morning (2026-12-04)

* **Lab item 20: NULL, rejection #75** (`AUDIT_day158_range52.md`;
  `range52_extreme.py --run`, scoring c23b154; `data/range52_day158.json`;
  29 s, no model).
  * Following a close at the 52-week extreme (pos ≥ 0.95 LONG, ≤ 0.05
    SHORT), 09:45 → close against XIU: −0.013% a setup over 25,153 setups,
    t = −0.58, 50.2% right. The blocks disagree; LONG +0.002%, SHORT −0.13%.
  * Powered: a planted 0.20% shows at t = 8.77 (smallest detectable 0.064%).
  * The placebo draws average +0.03%, the list's long drift (89% of setups
    are LONG); the survivor guard caught it. The S&P 500 panel −0.01%, the
    list's ten years +0.04% (a long rule on today's list).
  * Beside it: from the open to 09:45, before any entry, the extreme carries
    (+0.040%, t = 3.12). At the exact extreme −0.07% (t = −2.00).
  * Nothing live changes; the setup stays in the brief as context.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **12-04's morning was on time.**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:56 | `1a24157c268fce8d` | LONG CM.TO, SHORT DOO.TO |
  | Open check | 09:31 | `1a24177add3f7362` | KEEP CM.TO, DROP DOO.TO (past its "wrong if" at the open) |
  | Report | 09:48 | `1a2418746419e732` | NEWS DESK UNAVAILABLE |
  | News desk rerun | 09:56 | `1a2418e6c0f87950` | at the owner's request; outside the ledger |

  * **The Top 2:** LONG CM.TO (Claude 0.40, 3 of 4 endorse) and SHORT DOO.TO
    (Claude 0.40, 4 of 4), both standing on the floor's endorsement leg.
  * Records b2006f5 (report run) and 25c9a1f (open check); the pre-open desk
    1c86f78.
* **12-04's later emails and the evening.**
  * The noon check went at 12:00 ET (Gmail `1a241ffdf3482dd1`, HTML OK,
    recorded): LONG CM.TO −0.79%, SHORT DOO.TO −0.25% since 09:45, DOO past
    its "wrong if".
  * The event desk had nothing to send: no listed name reports on 12-07.
  * **The evening job ran whole:** record c2b00e6. 30 picks scored, every
    scorer filling blanks only; the wire's 64 releases, read whole by the
    clock; no LESSON row. No evening note: Friday.
  * **The Top 2 went 1 of 2:** LONG CM.TO −1.13%, SHORT DOO.TO +0.02%. Its
    record reads 26/61 (43%), −0.36% a pick: still a coin flip.
* **The owner, after the 09:48 report:** "What the fuck it happened again
  PART 6 — THE NEWS DESK UNAVAILABLE … Quick rerun give me the news desk".
* **Why Part 6 was empty** (edition `f6e3256c2640…`, 10 candidate issuers):
  * 5 were under the liquidity or price floors;
  * 4 had no issuer text: newswire.ca refuses the body here and FMP holds no
    copy (IGM, National Bank and TD among them);
  * the one with text, Baytex (a Newsfile release via FMP's press feed), got
    no valid answer twice. Re-asked at 10:00, the model quoted 'sell its
    non-core Viking assets for cash consideration of $253 million', leaving
    out the release's '(the "Assets")', and the verbatim check refused it.
  * Separately, the 09:32 research arm answered National Bank's id twice
    ("id answered twice": 2), so its results went unrecorded.
* **The rerun** (09:54–09:58, day-122's FULL-arm question, the best text
  reachable: the feed openings, FMP's results against consensus for National
  Bank, labelled; Baytex on FMP's text). All four material:
  * LONG NA.TO 0.70: EPS 3.35 against 3.26; the dividend up 11 cents to
    $1.43. It was +3.9% on its prior close by 09:45;
  * LONG BTE.TO 0.70: the Viking sale, $253M;
  * LONG IGM.TO 0.60: November AUM $342.4B (+10%), $2.6B net inflows;
  * LONG TD.TO 0.60: the NCIB amendment. A weak call: at 09:32 the same text
    read routine (SHORT 0.55).
  * HTML checked OK. Not in the ledger.
* **The two fixes** (eacb4fc; the full suite passed, 3,570 tests).
  * `news_edition.verbatim_span`: an exact excerpt stands; otherwise the quote
    is matched with curly quotes, dashes and spacing folded, then with the
    text's parenthetical asides skipped. The edition prints the text's own
    span, asides included. A paraphrase ("sale of its" for "sell its") still
    fails.
  * `news_desk.answer`: an event a reply lost (not answered, answered twice,
    an invalid side or confidence) is asked once more; the first valid answer
    stands; a failed request is not asked again. The first ask's problems
    print as "asked again: …", and the research section reads PARTIAL only
    for what is left (`news_desk.unresolved`).
  * Registered as amendment 4 of `PREREGISTER_day155b_newsdesk_confidence.md`
    (notes in day-122 and day-139), from the 12-07 session.
  * `tests/test_news_desk_day158.py`: 9 tests; 8 fail with the fixes
    reverted.
* **What can still read UNAVAILABLE:** a morning whose liquid releases are all
  CNW releases from issuers with no US listing. That needs a CNW full-text
  source, still the owner's call.

## Day158 — lab item 20 registered: a close at the 52-week extreme; 12-03's morning (2026-12-03)

* **Lab item 20 registered** (`PREREGISTER_day158_range52.md`).
  * **Why.** Claude's longs on 12-02 (CNR.TO, CP.TO) and 12-03 (BAM.TO), each
    at `range52_pos` 1.0, rested on one reading: a close at the 52-week high
    carries on after the open. Its shorts GIL.TO (0.04) and IVN.TO (0.025)
    read the mirror.
  * **The test.** pos ≥ 0.95 LONG and pos ≤ 0.05 SHORT, with the brief's own
    arithmetic (`daily_technicals.context`: 252 closes ending at d−1). The
    outcome is 09:45 → close against XIU the next session.
    * Cached bars, 2024-01 → 2026-10-29: 25,466 setups on all 711 sessions,
      counted from prior-session closes only. **89% are LONG.**
    * The ten-year daily panel (77,727) and the point-in-time S&P 500
      (267,283 on 655 names) are beside it.
  * **The bar** is item 19's at seed 158, with a planted 0.20%, plus both
    legs' means of the verdict's sign: a survivor drift (day-138) lifts the
    LONG leg and sinks the SHORT one, so it cannot make both agree.
    * FOLLOWS → a proposed tie-break among Claude's nominations.
    * REVERSES → a proposed remove-only pass-over.
    * Anything else is rejection #75.
  * **Not blind:** day-85/86 H5 (#39, US, 5 and 20 sessions, leaned toward
    reversal) and day-117's field scan (the position ranks nothing) are known.
    No split by the 52-week extreme was ever computed.
  * `range52_extreme.py --count` was committed with it (4 tests). The scoring
    followed in its own commit (c23b154, 10 more tests), before any return was
    computed. `--run` takes the one look next weekday (12-04) and refuses a
    second.
* **12-03's morning was on time.** The machine restarted at 08:13 ET with the
  disk intact; the four keys matched the 11-26 fingerprints.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:58 | `1a23c32ed488b56d` | LONG BAM.TO, SHORT CNQ.TO |
  | Open check | 09:31 | `1a23c516aa82783e` | KEEP both |
  | Report | 09:48 | `1a23c613c800dc25` | NEWS DESK PARTIAL |

  * **The Top 2:** LONG BAM.TO (Claude 0.50, 4 of 4 endorse) and SHORT CNQ.TO
    (Claude 0.50, 0 of 4 endorse, 3 object; it stands on the floor's
    confidence leg). Claude's first long, TRP.TO, followed a six-session run.
  * **The edition** (`d37a5f535b0c…`): PARTIAL, 4 verified reads across 24
    candidates, featuring LONG SU.TO and SHORT DOO.TO.
    * The received HTML VERIFIED; the audit exited 6 for the status alone;
      one primary email in Sent.
    * The 12-02 tag fill worked: CIBC's and TD's Q4 results reached the
      08:12 pre-open desk and the research arm.
  * Claude's desk (sealed 08:55:29) and ballot came through OpenRouter.
  * Record 3f5dbfd; the open check's rows ffdc7ea.
* **12-03's later emails** (each HTML-checked OK and recorded):

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Noon check | 12:00 | `1a23cd9a5293ab33` | LONG BAM.TO +2.13%, SHORT CNQ.TO +0.01% since 09:45 |
  | Event desk | 15:16 | `1a23d8d93dcb1a70` | NA.TO reports 12-04: no side (record 034a378) |
  | Evening note | 16:23 | `1a23dca9abb0fc3a` | for 12-04: both countries' jobs reports, NA.TO |

  * **The evening job ran whole:** record cebf42f. 30 picks scored, every
    scorer filling blanks only; the wire's 92 releases, read whole by the
    clock; no LESSON row.
  * **The Top 2 went 2 of 2:** LONG BAM.TO +3.10%, SHORT CNQ.TO +0.81%. The
    council's own choice (SHORT IVN.TO −2.35%, LONG SU.TO −0.04%) lost both.
    The Top 2's record reads 25/59 (42%), −0.35% a pick: still a coin flip.

## Day157b — the news desk read UNAVAILABLE again: a rerun, a resend, a verified addendum, and the cause fixed; lab item 19, rejection #74; 12-02's morning (2026-12-02)

* **The owner, after the 09:50 report:** "The news desk gave both UNAVAILABLE
  again What the fuck? … give me the news desk picks now rerun anything you
  need to rerun", then "Resend the email and make sure this unavailable error
  never happens again".
* **Three causes, all found on 12-02's own data.**
  1. **Untagged releases.** Scotiabank's and BMO's Q4 results and TELUS's sale
     were archived from the RSS feeds with no ticker: their openings name no
     TSX symbol. The sitemap's tags reached only releases the sitemap alone
     held, although amendment 2's rule is "its opening when read, else the
     first of the issuer's tags".
     * No desk asked about BNS or T.TO. The 09:31 BMO call (LONG 0.60) was
       made without BMO's results.
  2. **The edition's FMP match was address-only.** FMP's copies of Cision
     releases sit on prnewswire.com, never at newswire.ca's address. Every one
     of the 11 candidates fell through to newswire.ca, which answered 403.
  3. **prnewswire.com was not an allowed publisher,** so FMP's own rows for
     BMO's results and TELUS's sale were never candidates.
* **What the owner got, in order (all 12-02):**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | News desk rerun | 10:00 | `1a2374556de4f4f8` | day-122's question, outside the ledger |
  | Corrected resend of the report | 10:05 | `1a2374a17fbc32f8` | Part 6 = the rerun; subject avoids "RB Daily Report — <date>" |
  | Late News Desk update (addendum) | 10:14 | `1a23751dac2ae47c` | in the report's thread; the edition's own path |

  * **The rerun** (09:58, DeepSeek, day-122 prompt). It took symbols from the
    sitemap tags and gave the model FMP's text, plus FMP's results against
    consensus, labelled, for the banks. Material calls:
    * LONG BMO.TO 0.75;
    * SHORT BNS.TO 0.75 (revenue C$10.17B against C$10.31B; EPS not posted;
      it opened −3.2%);
    * LONG ENB.TO 0.70, LONG T.TO 0.65;
    * LONG CSH-UN.TO 0.60, LONG GFR.TO 0.60, LONG H.TO 0.55.
  * **The addendum** (`news_edition.py final-capture`, `addendum`,
    `dda_desk.py --export news-addendum --publish` (c1fb19c),
    `claim-addendum`, a reply in the thread). Edition `50f716a0acb8…`, LATE,
    5 verified reads across 18 candidates:
    * LONG BMO.TO 0.75 and LONG T.TO 0.70 (both featured, quoting the
      issuer);
    * LONG ENB.TO 0.60;
    * routine: GIB-A.TO 0.60, MFC.TO 0.50.
  * The morning edition (`25349143dd53…`, UNAVAILABLE) and the ledger's 09:31
    calls stand as recorded.
* **The fix** (42f2851; amendment 3 of
  `PREREGISTER_day155b_newsdesk_confidence.md`, before 12-03).
  * `newswire.fill_tickers`: a feed's release whose opening named no symbol
    takes the issuer's sitemap tags, in place (`tickers_from` 'tag',
    `tickers_filled_at`). A row with a symbol is never changed.
  * `news_edition.fmp_issuer_text`: FMP's copy at the same address, or with
    the same normalized title, within five minutes and 300 characters or
    more. PR Newswire is an allowed publisher.
  * `news_desk.fmp_copy`: the FULL and pre-open arms read that copy when
    newswire.ca refuses the body; the staged files count `bodies_from_fmp`.
  * **Measured on 12-02's real data** (scratch archive): 26 rows filled, and 8
    of 24 candidate releases gained the issuer's text (BMO 2, Enbridge 3, CGI,
    Manulife, TELUS).
  * `tests/test_news_desk_day157.py`: 11 tests, all failing with the fix
    reverted. The full suite passed: 3,546 tests.
* **It can still read UNAVAILABLE:** on a morning when every liquid release is
  a CNW release from a company with no US listing, so no FMP copy. Over the 16
  sessions since FMP's press archive began, 14 had at least one release with
  an FMP copy (before the tag fill).
  * The full cure is a CNW full-text source: a licensed Cision feed, or the
    Azure worker's read (`cnw_body_probe.py`). That is the owner's call.
* **Lab item 19: NULL, rejection #74** (`AUDIT_day157_volume_relative.md`;
  `volume_relative.py --run`, scoring 694519f; `data/volume_relative_day157.json`).
  * Following a heavy-volume move against the sector, 09:45 → close against
    the sector's median: −0.087% a setup over 7,487 setups, t = −2.88. The
    blocks were +0.00/−0.20/−0.01/−0.15%, and the placebo put it below every
    draw.
  * It leans toward reversal but misses REVERSES (t ≤ −3 and four negative
    blocks).
  * Powered: a planted 0.20% shows at t = 6.58.
  * The heavier the volume, the more it reversed. Nothing live changes.
* **OpenRouter ran out of credit on 12-02:** $1.11 left of $40.
  * Claude's desk answered at 08:55, then the ballot and the web scout got
    HTTP 402. The ballot was the session's fallback, sealed 09:01.
  * **Topped up by 08:15 ET on 12-03:** $50 bought, $38.89 used, $11.11
    left, about 13 mornings at ~$0.86 (so by about 12-21).
* **12-02's morning:**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 09:02 | `1a23710608a43f5c` | LONG CNR.TO, SHORT OTEX.TO |
  | Open check | 09:31 | `1a2372af8aff34ea` | KEEP both |
  | Report | 09:50 | `1a2373c1d27aa68c` | NEWS DESK UNAVAILABLE |

  * The Top 2: LONG CNR.TO (Claude 0.53, 4 of 4 endorse) and SHORT OTEX.TO
    (Claude 0.53, 1 of 4).
  * The report went at 09:50, not 09:48: pasting its HTML took two minutes.
* **12-02's evening job** ran whole: record fc905cf (29 picks scored, the
  wire's 58 releases, 31 tickers filled). The evening note went at 16:25 ET
  (Gmail `1a238a666a875335`, HTML OK).
  * **It listed BNS.TO as "Tonight or before the open".** Scotiabank had
    reported before that morning's open. FMP had posted its revenue
    (C$10.172B) but not its EPS, and `events_note.reporters` read only
    `epsActual`.
  * **Fixed** (`events_note.posted`): a report dated today counts as out once
    FMP posts its EPS or its revenue. A test fails with the fix reverted; the
    full suite passed: 3,547 tests.
  * A report out before the open that FMP has posted nothing for still reads
    as tonight's; the note already says to check the company's own notice.

## Day157 — lab item 19 registered: a heavy-volume move against the sector; 12-01's morning (2026-12-01)

* **Lab item 19 registered** (`PREREGISTER_day157_volume_relative.md`).
  * **Why.** Claude's only pick on 11-30 (SHORT ERO.TO) and on 12-01 (SHORT
    EMP-A.TO) rested on one reading: "heavy-volume relative weakness can
    persist after the open".
  * **The test.** Day-137 H1's population (|rel| ≥ 1%) cut to rvol ≥ 1.5,
    following rel, 09:45 → close against the sector's median the next
    session.
    * Cached bars, 2024-01 → 2026-10-29: 7,580 setups over 698 sessions,
      counted from prior-session data only.
    * The ten-year daily panel and the point-in-time S&P 500 (market-relative:
      no sector labels there) are beside it.
  * **The bar** is item 17's at seed 157, with a planted 0.20%.
    * FOLLOWS → a proposed tie-break among Claude's nominations.
    * REVERSES → a proposed remove-only pass-over.
    * Anything else is rejection #74.
  * **Not blind:** the parent's overall lean (reversal, #53) is known. No volume
    split was ever computed.
  * `volume_relative.py --count` was committed with it (d177eae). The
    scoring followed in its own commit (694519f, 11 tests), before any return
    was computed. `--run` takes the one look next weekday and refuses a
    second.
* **12-01's morning was on time.**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:58 | `1a231e6301aeca06` | SHORT EMP-A.TO, no long |
  | Open check | 09:31 | `1a23204ad806d3f3` | KEEP |
  | Report | 09:48 | `1a23214355006253` | NEWS DESK PARTIAL |

  * **The Top 2:** SHORT EMP-A.TO (Claude 0.35, 4 of 4 endorse), standing on
    the floor's endorsement leg. Claude's longs, HUT.TO and ATZ.TO, followed
    runs.
  * **The edition** (`739820623d7a…`): PARTIAL, 3 verified reads across 17
    candidates, featuring LONG STN.TO (Stantec acquires Triton).
    * The received HTML VERIFIED; the audit exited 6 for the status alone.
    * One primary email in Sent.
    * The research arm: LONG EFR.TO 0.70, LONG HMMC.TO 0.70, LONG CURA.TO
      0.65, LONG LUN.TO 0.60.
  * The 08:56 rescue never announced itself. The 09:38 watchdog and the 09:50
    bridge found the report sent and did nothing.

## Day156h — lab item 18: the hedge on the live record, UNDERPOWERED, rejection #73; 11-30's morning (2026-11-30)

* **The result.** `hedge_live.py --run` (8988219, committed before it ran);
  read `AUDIT_day156_hedge_live.md`, summary `data/hedge_live_day156.json`.
  The lab as pinned at 150a72c: 0.7 s, no cost.
  * 181 positions over 44 sessions, as registered.
  * Net of the hedge's own leg (0.13% × |beta|): +0.105% a position, t = 0.73.
    Gross +0.23%, t = 1.61.
  * The swing ratio 1.27 (bootstrap 5th percentile 1.10): the hedged position
    swung 21% less. Both halves hold (1.19 and 1.31).
  * A planted 0.20% cost shows only at t = 1.38 (smallest detectable 0.41%), so
    UNDERPOWERED as registered.
  * Beside it:
    * the Top 2's own 19 picks swung only 9% less;
    * the line's own occasion, a one-sided Top 2, holds 3 positions;
    * where the hedge was XIU.TO (no sector fund applies, 26 positions) the
      swing did not fall (ratio 0.93).
* **So:** nothing live changes.
  * The swing half of the line's live sentence holds.
  * "Made 0.23% a pick more" is a gross mean the record cannot tell from zero.
  * A wording correction goes to the owner as a proposal; the line stays until
    they say yes.
* **A false start, with no look.** The first command called `/usr/bin/time`,
  which is not installed here. Bash failed before Python started, and no
  output existed; the run then happened once.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **11-30's morning was on time.** The machine restarted at 10:13 ET, with the
  disk intact, when the lab's trigger fired.

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:57 | `1a22cbf5e1eeae64` | SHORT ERO.TO, no long |
  | Open check | 09:31 | `1a22cde4b396a501` | KEEP |
  | Report | 09:48 | `1a22ceef3053fb27` | NEWS DESK PARTIAL |

  * **The Top 2:** SHORT ERO.TO (Claude 0.53, 4 of 4 endorse). Claude's longs,
    BAM.TO and CNQ.TO, followed runs.
  * **The edition** (`355c7e3d46b1…`): PARTIAL, 2 verified reads across 6
    candidates, featuring LONG NXE.TO (a Newsfile release).
    * The received HTML VERIFIED; the audit exited 6 for the status alone.
    * One primary email in Sent.
    * The research arm: LONG CF.TO 0.65, SHORT ENB.TO 0.55.
  * **The page carries "RECORD HAS A HOLE … 2026-11-27".**
    * The 11-27 run did happen. Only 12 of its 21 baseline names passed
      validation, most lacking the prior session's close.
    * That is below the 80% floor, so it wrote no ledger row and no universe
      print. From the record's side that reads as a missed run, as day-100
      intends.
    * Today one name (CNR.TO) failed the same check; 20 were recorded.
* **The noon check** went at 12:00 ET (Gmail `1a22d668d60375d3`): SHORT ERO.TO
  −1.63% since 09:45, XMA.TO +0.82%.
* **The rescue's setup-test email: a second attempt, not passed**
  (`ROUTINE_RESCUE.md`).
  * Fired once at 12:02 ET with the email-only test as appended text; the
    stored prompt and keys were untouched.
  * Its session (`cse_01DF2UjcjwGLtbxZE7ZMfFZR`) ended in 58 s and cost $1.32.
    It sent no test email, and no takeover announcement: the stand-down held.
  * Why the appended test did not run cannot be seen from here.
  * The backup is still not verified end to end. Do not fire it again with
    appended text without knowing why this one did not run.

## Day156g — Part 4 names a position it can never score (2026-11-27 evening)

* **The defect** (open in day-156e). Part 4 printed "Still holding: LONG TC.TO
  (since 2026-11-09)" for 14 sessions.
  * TC.TO's entry session had five-minute bars, the first at 10:10. No trade came
    in the 09:40 bar, the registered entry (`PREREGISTER_day119_extra.md`), so
    `score_one` returned None every evening.
  * `pead.score` also swallowed every other exception (`except Exception`).
* **The fix** (`pead.py`; the entry rule is unchanged).
  * `score_one` raises `Unscoreable` when the entry session has a later bar but
    no 09:40 one. While that bar is not due yet, it still returns None.
  * Once the session is over, `score` marks such a position in a new last
    column, `unscoreable` (blank otherwise), and never asks it again.
  * Any other failure is counted by type and asked again next run. `--score`
    prints `{"scored", "unscoreable", "failed"}`.
  * Part 4 no longer lists it as held. The full report and the page print
    "Not scoreable: LONG TC.TO (entry session 2026-11-09; its first trade that
    day came at 10:10) …". The email leaves it out: it shows what is held, and
    an unscoreable position stays open forever. A section from before renders
    as it did.
  * The record line adds "1 more could not be scored (no trade in the entry bar)".
* **Not changed:** the entry rule. Entering a thin name at its first bar after
  09:40 would be a new rule, and that is the owner's decision.
* `tests/test_pead_unscoreable.py`: 7 tests; 6 fail with the fix reverted. The
  seventh checks that a section from before is unchanged. The full suite
  passed: 3,524 tests.
* **The ledger.** The scorer, run once after this commit, marked TC.TO alone:
  `NO_0940_BAR (first bar 10:10)`. It was pushed as a record commit.

## Day156f — a quiet wire is not a partial read (2026-11-27, 15:30 ET)

* **The defect** (open in day-156e). The sitemap was taken as current only when
  its newest release was within 45 minutes of the read (`MAX_PUBLICATION_LAG`).
  * On 9 of the 10 Sundays to 11-22, no release came in the 45 minutes before 16:20.
  * The read, though whole, then fell back to the list, which newswire.ca refuses,
    and exited 6.
* **The fix** (`newswire._current`; the day-156b order is unchanged).
  * `complete`: every page answered and every entry made a row.
  * `whole`: complete and current. `current_by` names how:
    * `clock`: as before;
    * `feed_agrees`: the main RSS feed, read whole in the same run, ends on the
      same minute;
    * `feed_current`: the feed is current by the clock and reaches back to the
      sitemap's newest minute.
  * A feed that ends on another minute, or no feed, proves nothing, and the run
    falls back to the list as before.
* **Nothing claims a stretch no channel showed.**
  * A feed-vouched read logs only to the end of its newest release's minute,
    with `by` in `newswire_reads.jsonl`. The rest is left for the next read:
    Monday's sitemap reaches back about 72 hours.
  * An empty stretch is never logged. `coverage` counts one as unreadable, and
    the edition's `complete_wire` then fails on every later morning.
* **The edition's labels are unchanged.**
  * On a quiet 09:31, `final-capture` no longer fails for the sitemap. The log
    still shows the stretch after the last release as unread, so the edition
    reads PARTIAL as before.
  * A working morning is shown current by the clock, as before.
* **The exit-6 message** now says when the sitemap was complete but its newest
  release was not shown current.
* **Checked live at 15:25 ET on 11-27** (scratch archive and state):
  * 18 requests, `clock`, no list asked;
  * the same responses replayed two hours past the newest release: `feed_agrees`;
  * the main feed's 20 releases were all in the sitemap's first page.
* `tests/test_newswire_rss.py`: 6 new tests, all failing with the fix reverted. The full
  suite passed: 3,509 tests.

## Day156e — Part 6 carries the desk's own calls again; the first live end-to-end morning (owner, 2026-11-27)

* **The owner, after the 09:48 email: "What the fuck again! Fix now give me the
  news desk picks"**, quoting Part 6: UNAVAILABLE, 0 verified reads across 9
  candidate issuers.
* **Why Part 6 was empty.**
  * The edition (day-156c) prints only calls verified against the issuer's full
    text. newswire.ca refuses that text here: 6 of the 9 candidates were set aside.
  * The registered research arm had made its 5 calls by 09:32 (day-122's question
    on the title and the feed's summary), into the ledger. Since 11-26 the email
    never showed it.
* **The picks were emailed at 09:56 ET** (Gmail `1a21d820a2809603`, "RB News Desk
  — 2026-11-27 — …"):
  * LONG OGC.TO 0.60, material;
  * LONG JWEL.TO 0.60, material, but no trade: the release says Kirin's takeover
    of Jamieson closed (09:27). It sat at 45.72 and is being delisted;
  * routine: CAE.TO, CM.TO, IFC.TO.
* **The fix** (display only; `news_desk.with_research`, `research_lines`,
  `RESEARCH = 'day156e'`). `news_edition.py` is unchanged.
  * An edition that is not READY carries `research`: the research arm's own section
    (`research_section`, Part 6 before day-156c), less any name the edition
    verified. An edition that did not seal (`RB_NEWS_EDITION_REQUIRED`) carries it
    too; a READY one carries none.
  * It prints after the edition's receipt line, outside what `verify_render` reads
    (title → receipt). On 11-27's real state the email text and HTML both verify.
  * Material calls in day-155b's order, numbered; routine releases on one line; the
    record line.
  * A release saying the issuer's own takeover has closed (`deal_closed`: closing or
    completion … acquisition, arrangement or merger "by") is listed last, with
    "⚠ … is no trade".
  * A failure to read the desk is named ("could not be read today (X)") and never
    costs the edition. A publication from before renders as it did.
  * The edition, its labels, its subject and its verification are unchanged.
  * **The DDA export carries them as `research_calls`** (the owner's commit
    9eab7f4, 10:12 ET on 11-27). `dda_desk.public_news` puts the research arm's
    calls beside the edition. The export's `calls` stays the edition's verified
    calls, its status stays the edition's, and `news_edition.audit` still
    compares `calls` with them.
  * The same commit reworded the research block's opening line ("Research calls ·
    release titles and available excerpts …") and the edition's coverage line
    ("CNW release listings … through 09:30 ET"). It added a test of the export.
  * **11-27's export.** My hand edit at the owner's request (e11a418: the five
    calls in `calls`, status PARTIAL) was replaced by that commit. It restored the
    edition receipt (UNAVAILABLE, `calls` empty) and put the five calls in
    `research_calls`. Do not re-apply e11a418's shape.
* The full suite passed after the fix: 3,501 tests.
* **Lab item 18 registered** (`PREREGISTER_day156_hedge_live.md`): the
  sector-fund hedge on the live record.
  * It tests the hedge line's live sentence ("made 0.23% a pick more … swung 21%
    less", 181 picks).
  * The population: the line's own (`execution_lab._model_picks`, 09-17 → 11-26,
    44 sessions).
  * The statistic: d = (r_vs_etf − r) − 0.13% × beta, clustered. The bar is
    day-153's, at seed 156.
  * Not blind: the line's gross running record has been printed since 11-10.
  * Anything but CONFIRMED is rejection #73. `hedge_live.py` was committed in its
    own commit at 15:33 ET on 11-27, before any return, and runs once with
    `--run` next weekday (11-30). Its population was counted on the pinned file
    with no return read: 181 positions over 44 sessions, as registered.
  * It ran on 11-30: UNDERPOWERED, rejection #73 (day-156h).
* **The page** printed Part 6's "**UNAVAILABLE**" raw. `report_page._inline`
  renders bold and links as `email_render._inline` does.
* `tests/test_news_research_fallback.py`: 8 tests; 7 fail with the fix reverted.
  The eighth checks that a publication from before is unchanged.
* **The 11-27 morning, the first live end-to-end run of day-156d's send rules:**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:58 | `1a21d4d1b818a3b3` | SHORT FM.TO, no long |
  | Open check | 09:31 | `1a21d6b43f38022b` | KEEP |
  | Report | 09:48 | `1a21d7a7ee6ebf71` | NEWS DESK UNAVAILABLE |
  | News desk | 09:56 | `1a21d820a2809603` | the desk's own calls |

  * **The owner's step-4 checks.**
    * Edition `2fb25a1b1cc75d0d…`, sealed 09:31:49, UNAVAILABLE, nothing featured.
    * CNW read with no gap; FMP checked 81 of 81 expected.
    * `report_matches_export` true; the received HTML VERIFIED.
    * The audit exited 6 for the status alone; one primary email in Sent.
  * **The send.** `delivery_plan` REPORT, then `gmail_delivery.py --calling`
    CALLING at 09:46:42, one send, RECORDED_SENT.
  * The synced prompt wrote the same four keys as 11-26's files.
  * Gmail returned the RAW report inline (36 KB), not saved to a file. It was
    saved from this session's transcript for `received_html.py`.
  * The machine restarted at 08:13 ET with the disk intact.
  * **The Top 2.** SHORT FM.TO (Claude 0.52, 4 of 4 endorse; no "wrong if"). No
    long: ATD.TO and SU.TO followed runs. FM.TO opened 3.9% against the short.
* **Still open.**
  * The quiet-wire false partial read: fixed in day-156f.
  * Part 4's LONG TC.TO "still holding": fixed in day-156g.

## Day156d — a claimed report is retried only on evidence that Gmail was never called; the rescue synced; a CNW probe for the Azure worker (owner, 2026-11-26 night)

* **The owner, after day-156c:**
  1. "Keep the issuer-text requirement. Test a small sample of recent CNW
     releases from the Azure worker, including CU.TO … If Azure also gets
     challenged, use an authorized full-text feed. Keep the PARTIAL and
     UNAVAILABLE labels until that source is verified."
  2. "Sync the 08:56 rescue prompt. Give it the same Gmail reconciliation and
     HTML verification rules."
  3. "Keep RECONCILE for ambiguous sends. An empty Sent search alone is
     insufficient to retry. Allow a retry once the original sender has
     stopped and there's positive evidence Gmail was never called. Otherwise
     flag the delivery for review."
* **The evidence: `gmail_delivery.py --calling`.**
  * A claim is made when the payload is prepared, so its state is `sending`
    long before any Gmail call.
  * The sender now writes `.rb-state/gmail_calls/<session>.json` (created
    once, O_EXCL, fsynced) immediately before the call, and sends only on
    CALLING. GMAIL_ALREADY_CALLED (exit 4) and NOT_CLAIMED (exit 3) send
    nothing. The marker is also the lock: a second sender cannot pass it.
  * `gmail_delivery.gmail_called`: the marker, a recorded send or a recorded
    failed call (`unknown`) all count as called. Only their absence is
    evidence.
  * `delivery_plan`'s RECONCILE prints `gmail_called`. It offers the dispatch
    files only when that is false and the files exist; otherwise its note says
    to flag the delivery for review.
  * The prompts (STEP 5 and STEP 7, the bridge, the rescue): search Sent
    first. Retry only when `gmail_called` is false and the claim's sender has
    stopped; the 09:50 bridge runs only after the 08:50 turn has ended.
  * `tests/test_gmail_call_evidence.py`.
* **The received-HTML step is spelled out** in STEP 7, the bridge and the
  rescue: `get_message` RAW, then `received_html.py`, then `news_edition.py
  verify-delivery`. A failed verification is reported with the original id,
  never resent.
* **The rescue** (`ROUTINE_RESCUE.md`, step E) has the same send rules and
  HTML verification. It cannot see this session's claims, so its Gmail search
  before every send stays.
* **Live at 21:42–21:43 ET on 11-26:** the 08:50 morning, the 09:50 bridge and
  the 08:56 rescue were synced to this text, after 8472589 reached main.
  * The keys were carried over. The schedules, the session, the pinned models
    and the rescue's Gmail connector are unchanged.
  * The 09:38 watchdog's text did not change.
* **The Azure worker is not reachable from this session:** no access to the
  `banriq-ai` repositories and no attached computer.
  * `cnw_body_probe.py` is the test to run there. It asks CU.TO's 11-25
    release first, then the newest CNW releases with a TSX symbol.
  * One GET each, with the collector's User-Agent, no retries and no
    redirects followed, and it stops after two refusals.
  * It reports the status, whether the release body was found, its length
    against the edition's 300 characters, and its first words.
  * It was not run against newswire.ca from here, since this host is
    refused; it has offline tests only (`tests/test_cnw_body_probe.py`).
* **Unchanged:** the issuer-text requirement, PARTIAL and UNAVAILABLE.

## Day156c — Part 6 is a sealed News Desk edition; the three morning Routines synced; two delivery fixes (owner, 2026-11-26 evening)

* **What landed on main** (409a665 → ee28635, the owner's account, 17:12–17:30 ET;
  read `NEWS_DESK_OPERATIONS.md`). It is not this session's design.
  * Part 6 in the email and on the website is one sealed edition
    (`news_edition.py`, `news-desk-edition-v1`).
    * Up to two material calls, each quoting the issuer's text, with what would
      weaken it and the time it was reviewed.
    * READY, PARTIAL or UNAVAILABLE; the subject adds "NEWS DESK PARTIAL" or
      "NEWS DESK UNAVAILABLE".
  * `morning_full.sh`:
    * `preflight` before 09:10;
    * at 09:31, `final-capture` (≤ 75 s: the RSS, the sitemap and FMP's press
      feed for the same-ISIN names), then `stage` (≤ 280 s) and
      `seal-unavailable`;
    * then the registered research arm, `news_desk.py --stage` (≤ 180 s), into
      `data/news_calls.csv` as before.
  * The edition asks its own prompt (day-122's, plus an evidence quote and an
    invalidation). The research arm keeps day-122's byte for byte, and the
    registered tests read its ledger. The email no longer shows the research
    arm.
  * `delivery_plan` returns RECONCILE when a report carrying an edition was
    already claimed. The prompts say: check Sent, and never retry an ambiguous
    send without the owner.
* **The Routines.** The owner: "Sync the existing 08:50 morning Routine and the
  09:38 watchdog and 09:50 bridge prompts from ROUTINE_PROMPT.md and
  ROUTINE_FALLBACKS.md."
  * All three were updated at 22:50–22:51 UTC to the repo text, with the keys
    carried over. The schedules, the session and the morning's model are
    unchanged.
  * That also retired the morning's old HTML_MISSING resend and the watchdog's
    and bridge's `data/biotech_calls.csv`.
  * The 08:56 rescue (`ROUTINE_RESCUE.md`) was not asked for and is unchanged.
  * The key files' fingerprints of 11-26 are in
    `.rb-state/key_fingerprints_2026-11-26.txt` (gitignored, never in the repo).
    If 11-27's STEP 2 writes different ones, a key was mistyped in the sync.
* **No systemd here.** PID 1 is `process_api`, and `deploy/install.sh --check
  --news-desk` refuses, so the three `rb-news-*` timers are not installed.
  * Every morning process runs in this one session's container on
    `/home/user/RB/.rb-state`: the 08:50 job, the 09:38 and 09:50 fallbacks and
    the verifier.
  * The 08:56 rescue runs on its own machine and shares none of it.
  * The overnight capture is not needed for coverage: the 09:31 sitemap read
    covers about 72 hours. The 09:48 audit is run by hand.
* **Preflight at 17:44 ET on 11-26:** Yahoo, FMP and DeepSeek READY; the
  delivery transport `VERIFY_GMAIL_CONNECTOR`; the wire's coverage whole.
* **Reading what the owner received.**
  * Gmail `get_message` RAW of a full report is too large to return inline, so
    the tool saves it to a file.
  * `python received_html.py <that file> <out.html>` writes its text/html part
    exactly as received.
  * FULL_CONTENT filters inline CSS. Never retype HTML.
  * On 11-26 the received report's visible text matched the dispatched one,
    less its `<title>`. Gmail had rewritten 34 links, tickers included
    (`CNQ.TO` became a google.com/url link).
* **Two fixes (this session).**
  * `verify_render` read no call in a correctly delivered email. Gmail's ticker
    link left "CU.TO **" once the tags were stripped; the space is allowed now.
  * The email printed the edition's `**bold**` and `[title](url)` raw.
    `email_render._inline` renders both and escapes everything else; no other
    email line uses either mark.
  * `tests/test_news_edition_gmail.py` covers both; each test fails with its
    fix reverted.
* **From this host the edition will be PARTIAL or UNAVAILABLE on most
  mornings.** newswire.ca still refuses release pages here (HTTP 403, a bot
  challenge; one ordinary request at about 17:44 ET on 11-26).
  * A candidate whose release is on newswire.ca, with no FMP row at the same
    URL, is set aside as 'issuer body unavailable'.
  * Over the 15 sessions to 11-26, 206 of 231 candidate issuers (89%) carried a
    newswire.ca release.
  * The RSS openings are too short to stand in: a median of 250 characters and
    at most 290, against the edition's 300.
  * The owner decides. Nothing was changed.
* **After a morning send, for an edition** (the owner's step 4):
  * read the report with `get_message` RAW, run `received_html.py`, then
    `news_edition.py verify-delivery --received-html <out> --message-id <id>`,
    then `news_edition.py audit`;
  * report the edition id, its coverage status, the featured tickers, the
    export's match (`report_matches_export`) and the number of primary emails
    in Sent;
  * a claim with nothing in Sent is an ambiguous delivery: Sent is checked
    first.

## Day156b — the wire is read from its news sitemap; no request newswire.ca refuses; the watcher does not run idle (owner, 2026-11-26)

The owner: "fix up the feeds so we don't get rejected anymore and make sure we
have daily news desk picks in our email at 9:48am".
* **The watcher cannot run overnight.** This session's machine is suspended
  while the session is idle.
  * The 11-26 watcher's 10:43 pass never came; the turn had ended at 10:35,
    and the machine restarted at 11:00 with the disk intact.
  * `--collect` no longer starts it. `--watch` remains for a manual read
    while a session is active.
* **The news sitemap is the source.** newswire.ca's robots.txt disallows
  nothing but one template file, and it names `sitemap-news.xml` for
  crawlers. The sitemap answers: every release of about the last 72 hours
  (410 on 11-26), with its minute, title and the issuer's tagged tickers.
  * Checked against the archive's stretch from the list (11-23 11:00 → 11-25
    09:26): all 276 releases at the same minute, plus one correction notice.
  * Where the opening named a TSX symbol, the first tag was the same symbol
    (34 of 34). The tags also name one on 38 releases whose opening named
    none: the regulator's halts (given none here), fund distributions and
    some corporate notices.
* **The order** (`newswire.collect`):
  * the RSS feeds first: their openings give the symbols (`tickers_from`
    'opening');
  * then the sitemap: a release only it holds takes the issuer's tags
    ('tag');
  * then the list, only when the sitemap does not reach back to the last
    archived day.

  A normal run is 19 requests in about 11 s, and none is refused: no list
  page and no release page is asked. `collect_list` is the old walk.
* **The exits.**
  * **0:** the wire was read whole back to the last archived day.
  * **6:** it was read only in part (the sitemap not read whole); the morning
    logs a stage fault, and Part 6 names the unread stretch.
  * **4:** nothing answered. 3 and 5 keep their meanings.
* **Amendment 2 of `PREREGISTER_day155b_newsdesk_confidence.md`** (2a3c908,
  with a note in `PREREGISTER_day122_releases.md`), before 11-27, the first
  session it covers.
  * The population's symbol: from the opening when a feed held the release,
    else from the issuer's tags.
  * Each call records `tickers_from` (a new last column of
    `data/news_calls.csv`; blank before 11-27 means 'opening').
  * The verdicts read every call, and print the 'opening' calls beside the
    whole. The bars are unchanged.
* **11-26, the complete window.** The sitemap filled the archive's hole (the
  last release from the list was 11-25 09:26). The window then held one more
  liquid name than the 09:57 rerun found: SHORT CU.TO 0.60, material
  (Canadian Utilities' response to Puerto Rico's Supreme Court on LUMA, 11-25
  19:39). It was asked at 11:16, emailed (Gmail `1a218a5363e60f77`) and added
  to the DDA file (befb664), labelled. Not in the ledger.
* **No accuracy claim.** This restores the desk's input; it does not make a
  call right.

## Day156 — the wire's list refused, the 11-26 news desk blind; the RSS feeds and a watcher (owner, 2026-11-26)

* **What happened.**
  * newswire.ca has refused the collector's list pages since about 09:31 ET on
    11-25 (HTTP 403; the release pages since 11-04). The archive's newest row
    was 11-25 09:26.
  * The 11-26 news desk found no event. Part 6 said "No liquid TSX name had
    an overnight release today", and the DDA export said `READY` with no calls.
* **The owner:** "Where … are the news desk picks today", then "Send it again
  so that my system downstream picks it up. Also make sure this never happens
  again."
* **The rerun (09:57 ET, not in the ledger).** The same DeepSeek question
  (`day122-v1`) on newswire.ca's RSS feed, Business Wire's Canada feed and
  FMP's press feed. It gave:
  * LONG MX.TO 0.65, material: Methanex's credit facility, 11-25 17:01, a
    GlobeNewswire release found through FMP;
  * DOO.TO and EMP-A.TO, routine.

  It was emailed at 10:07 (Gmail `1a21865503abc019`). At the owner's request
  it was also added to `data/reviews/dda/2026-11-26.report.json` (4d9c964),
  labelled in `prompt_version` and `asked_at`. Nothing published was
  replaced; that file is otherwise first-write-wins.
* **The fix.**
  * **The feeds.** `newswire.collect` reads the RSS feeds when the list's
    first page fails (`collect_rss`, 8792764):
    * the main feed and 12 category feeds, 20 items each;
    * archived as `source: 'newswire.ca rss'` with a list card's fields;
    * the same releases: all 73 RSS items older than the archive's newest row
      were already archived from the list.
  * **The watcher** (superseded by day-156b: never started now, as an idle
    session's machine is suspended). `newswire.py --watch` was started
    detached by `--collect` on a refusal, one at a time.
    * It reads the main feed every 10 minutes and the categories hourly,
      until 18:05 on the next session; each start moves the deadline later.
    * On 35 past nights it would have missed 1 of 3,860 window releases. The
      four scheduled reads alone (16:20, 08:12, 08:52, 09:31) miss 57%.
    * Its passes are in `.rb-state/newswire_watch.log`. A reset kills it; the
      next `--collect` (08:12, 08:52, 16:20) starts it again.
  * **Coverage.** Every read that shows the wire whole is logged
    (`.rb-state/newswire_reads.jsonl`), and `newswire.coverage` names a
    window's unread stretches.
  * **The exits** (superseded by day-156b, where 6 means read only in part).
    `--collect` exited **6** when the list was refused and the feeds were
    read. The live evening prompt names only 0, 3 and 4.
  * **BLIND, not quiet.** The news desk records `wire`: the window's releases
    by source, and their coverage. A window with no release at all is BLIND:
    * Part 6 says "⚠ The news desk could not read the wire today …";
    * `--stage` exits 7, and the morning logs a stage fault;
    * the DDA export carries `BLIND`.

    An unread stretch of 10 minutes or more prints a ⚠ line naming it.
* **Live from 10:24 ET on 11-26.** 106 releases were backfilled from the
  feeds (17 with a TSX symbol), and the watcher runs to 11-27 18:05.
* **The population is unchanged:** newswire.ca's releases, by first lead
  symbol. Business Wire, GlobeNewswire and FMP's press feed are not read.
* **What can still fail.** newswire.ca could refuse the RSS feeds too; Part 6
  then says BLIND, loudly. FMP is no fallback for the whole list: it serves no
  Toronto press releases (4 news rows across five names over months).
* **No accuracy claim.** The news desk's record is unproven: material calls
  +0.45% a call against −0.29% for routine ones (t = 2.88).
* **The 11-26 council lab slot went to this repair.** The next slot proposes
  and registers a new free item.

## DDA runtime repair — 2026-11-12

The 11-12 DDA screen assessed all 150 names but took 181.906 seconds against
the entire workflow's 180-second limit. FMP was handed zero seconds and the
Claude challenge never ran. `DDA_CHALLENGE_BUDGET_EXHAUSTED` meant elapsed
runtime, not an account spending limit. Keep that immutable incomplete record;
do not rerun it or backfill an opening selection after seeing the session.

`dda_desk` now defaults to 480 seconds, capped at 09:29 ET. Before the screen,
it reserves 18 seconds for FMP, 180 for the separate-context challenge, and
10 for finalization. The screen gets at most 240 seconds. Both model calls
run in isolated workers with real wall-clock termination and no retry. A
short window stops before billing a screen that would leave no review time.
The detached hook uses this canonical default; do not restore `--budget 180`.
Pass budgets, elapsed times and the correct failed model are recorded. This
changes timing only: no prompts, eligibility, selection, email or schedule rules.
Offline controls replay a 182-second 150-name screen plus verification and a
170-second review, kill real hung local workers, and preserve immutable reruns.

## Morning rescue setup authorization — 2026-11-11

The owner explicitly approved all three setup steps: the 08:56 ET weekday backup,
stand-down guards in the morning/watchdog/bridge/noon/evening Routines, and the
exact committed `.claude/settings.json` allow-list. The owner also approved one
backup verification email. Do not ask for those approvals again.
Use the existing backup `trig_0149j21hvLZnN8zKTBV7NzaQ`; do not create a duplicate.
Live setup was saved and reopened on 2026-11-11: the rescue is active on
weekdays at 08:56 ET with Gmail, `rufatb/RB`, and Opus 5.5. All five stored
stand-down guards were checked, and the complete ten-step morning prompt is
preserved. The email-only verification was requested once but stopped before
execution at the account's five-hour limit (reset 13:10 ET); no test email was
sent. Production instructions were restored and verified. No retry is queued.
See `ROUTINE_RESCUE.md`; verify a successful backup run and Gmail message ID
before claiming end-to-end readiness. Do not create another backup or repeat
the permissions discussion. Account and organization policies still apply.

## Operating note — install with `python -m pip` (2026-10-25)

A container reset on 10-25 brought a new image.
* **The mismatch.** `python` is 3.11 (`/usr/local/bin/python`), but `pip` is
  Python 3.13's (`/usr/bin/pip`).
  * The Routines' `pip install -q -r requirements.txt` exits 0 and installs
    nothing the scripts can import (`ModuleNotFoundError: No module named
    'pandas'`).
  * Always run `python -m pip install -q -r requirements.txt`.
* **Waiting for the owner.** The live morning (STEP 1) and evening (step 0)
  Routines still say `pip install`; changing them is the owner's decision.
  `ROUTINE_PROMPT.md` already says `python -m pip`.
* **A reset also wipes `.rb-state`.**
  * STEP 2 rewrites the credentials every morning.
  * `reports.sqlite3`, the frozen publications, starts empty. The committed
    record (`data/model_picks.csv`, `data/reviews/`, `ledger.csv`) is
    unaffected.

## Day155c — lab item 17: the faded gap, UNDERPOWERED, rejection #70; 11-25's morning (2026-11-25)

* **The result.** `faded_gap.py` (64bbf9d, committed before it ran); read
  `AUDIT_day155_faded_gap.md`, summary `data/faded_gap_day155.json`. The cache
  was downloaded again first (amendment 1), with no failed or capped calls. The
  run took 38 s; no model, no cost.
  * Following a faded gap (SHORT after a faded up-gap, LONG after a faded
    down-gap), 09:45 → close against XIU: −0.06% an event over 1,209 events,
    t = −0.52.
    * The blocks disagree; the placebo p is 0.91.
    * The ten-year panel reads +0.03%, the S&P 500 −0.01%.
  * A planted 0.30% shows only at t = 2.61 (smallest detectable 0.32%), so
    UNDERPOWERED as registered.
  * Beside it:
    * both legs are slightly negative from 09:45, and gaps of 2 ATR or more
      −0.28%;
    * on daily bars the short leg leans the fade's way (ten years +0.17%,
      t = 1.80);
    * Claude's 3 live nominations on the setup were all right (SHOP.TO 11-04,
      CLS.TO and HUT.TO 11-24): an anecdote.
* **So:** no tie-break and no pass-over; nothing live changes. The setup
  stays in the brief as context.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **The machine was reset again overnight** (up at 08:16 ET; `.rb-state`
  wiped).
  * The 08:12 pre-open desk read FAILED for want of keys; the morning's 08:52
    second read recorded 3 calls.
  * The 08:50 morning wrote the keys, and the job ran whole: exit 0, published
    09:46:21.
* **11-25's morning was on time, and the report went 3 minutes earlier**
  (the one-turn pre-send practice of day-155b):

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:58 | `1a213001ef5b38cb` | |
  | Open check | 09:31 | `1a2131e8884cb571` | KEEP both |
  | Report | 09:48 | `1a2132e31ff79b9f` | 25.0 KB of HTML |

  * The Top 2 was LONG FTS.TO (Claude 0.52, 0 of 4 endorse, Gemini objecting)
    and SHORT HUT.TO (Claude 0.52, 0 of 4; all four abstained).
  * Both stood on the floor's confidence leg alone. The council's own choice
    was SHORT CLS.TO and LONG ATD.TO, 4 of 4 each.
* **Two reads of one release disagreed.**
  * The 09:00 email's release reads (the pre-open desk: title and summary, to
    the 09:30 open) said LONG CM.TO and LONG QSR.TO.
  * The news desk (full text, 09:45 → close) said SHORT on both.
  * It is the same model with two questions and two windows. Neither is shown
    to be more accurate; say so when the owner asks.

## Day155b — the owner after 11-24: the news desk's score tested (rejections #71, #72); a clearer email that goes out sooner (2026-11-24 night)

The owner, after 11-24 (LONG DOL.TO lost 0.63%; the news desk's GIB-A.TO and
SCR.TO lost): why did today go worse, which calls are "tested to be the most
correct … maybe the top two news desk picks", the news desk's second side
column is confusing "in a high stress environment", and can the 09:51 email
come "a couple of minutes" earlier, from 11-25.

* **The test.** `PREREGISTER_day155b_newsdesk_confidence.md` (533672f), run once
  by `newsdesk_confidence.py` (a7b3d5b, committed before it ran). Read
  `AUDIT_day155b_newsdesk_confidence.md`; summary
  `data/newsdesk_confidence_day155b.json`. The FULL arm, 10-02 → 11-24: 208
  scored calls over 35 sessions.
  * **H1 (#71), the email's top two rows** (material first, then confidence)
    against the rest of the morning: +0.56% a session, t = 1.93, placebo
    p = 0.033, both halves positive. NULL, powered (a planted 1.0% shows at
    t = 3.43). The top two made 35 of 59 right, +0.60% a call; the rest 68 of
    144, −0.01%.
  * **H2 (#72), material against routine:** +0.75%, t = 2.88 (the bar is 3),
    placebo p = 0.005, both halves positive. NULL. Material made +0.45% a call,
    routine −0.29%.
  * **The replay says no:** on the 419 releases of July → October 1,
    confidence ≥ 0.6 made +0.06% and material calls +0.04%.
  * **Amendment 1 (forward):** H1 and H2 again on sessions from 11-25 only,
    the same bar, at the 60th new session.
  * The news desk's daily result does not move with XIU after 09:45
    (correlation −0.03), although 64% of its calls are long.
* **The email's Part 6** (`news_desk.LAYOUT`, frozen per section; a section from
  before renders as it did; display only):
  * no "From the title alone" side column and no Material column. The full
    report and the page keep both;
  * material calls numbered in the email's own order (`news_desk.order_key`,
    the order the test used);
  * routine releases on one line, ticker and title, no side ("the model
    expects no move");
  * one record line, frozen at publication (`rank_record`, `rank_line`): the
    top two rows, the rest, and routine, with "Not proven".
* **A Top 2 pick the news desk reads the other way is flagged**
  (`top_picks.with_news_conflicts`, frozen in `brief` beside the hedge;
  `news_conflict_line`). This happened on 11-24: LONG DOL.TO against the news
  desk's SHORT 0.55, which was right. Only a call the model marked material
  counts. It is a ⚠ caution under the picks, and it moves nothing.
* **The email is lighter to send.** Each table row's rule and alignment, and
  the header's style, now sit once on the `<tr>`, and paragraphs take the
  section's font (`email_render._table`, `BODY_FONT`).
  * 11-24's report goes from 40.4 KB to 24.7 KB of HTML, and the whole send
    from about 52 KB to 36 KB. The 09:00, 09:31 and other emails shrink the
    same way.
  * Chromium renders it pixel for pixel as before, at 700 px and at 390 px.
  * Gmail's read-back filters inline CSS one property at a time (the 11-24
    noon email kept border, font and colour, and dropped backgrounds). A
    draft with row styles was stored unchanged, then deleted.
  * **Seen in Gmail on 11-25.** The sent 09:31 email's read-back
    (`get_message` FULL_CONTENT) kept every row's rule and the header's style,
    and dropped only the backgrounds, as always. If the owner reports tables
    with no row lines or a plain header, revert `_table`.
* **The morning send, practice from 11-25.** After `morning_wait` prints DONE,
  do all of this in ONE turn: run `delivery_plan.py`; print `subject.txt`,
  `report.txt` and `report.html`; run the Gmail rescue and report searches in
  parallel. The send is the next turn.
  * The 09:46 floor stays: the 09:45 bar and the 09:46 quotes. The job ends
    about 09:46:45.
  * Typical sends were 09:49. 11-24's 09:51 was the extra two minutes of a
    context compaction mid-send. Expect about 09:48. **11-25: sent 09:48:44.**
* **Why 11-24 went as it did** (descriptive, told to the owner):
  * **LONG DOL.TO −0.63%.** It fell after 09:45 while its sector peers held
    (median +0.09%). Claude's reasons were the prior session's chart and "the
    COO release is priced". The news desk read that release as a SHORT and
    was right. One day.
  * **SHORT HUT.TO +0.23%.** Its open had already gone 3.4% its way before
    09:45; it then swung between +5.1% and −1.8%. Its normal day is 14.4%,
    the kind of name adoption #5 passes over.
    * That rule is wired into the council's own picks only, never Claude's
      (`council.claude_top_two` takes no `skip_wild`).
    * It has been off since day-144.
    * Applying it to Claude's picks would be a new rule with its own
      registration.
  * **The council's own SHORT CLS.TO made +3.49%.** It was Claude's other
    short, rated 0.52 against HUT's 0.53.
  * **The news desk was 3 of 6, −0.31% a call against its +0.15% average.**
    * GIB-A.TO, the top score, rose 1.5% against the market by 09:45 and gave
      back 0.4%.
    * SCR.TO gapped up 1.2% and gave back 1.0%.
    * TOY.TO (routine) lost 1.5%.
    * The record does not show that calls whose open agreed do worse: the
      review's split leans the other way (t = 1.71).
  * **XIU fell after 09:45 on 8 of the last 10 sessions.** The Top 2's longs
    were right 1 of 6 in them, its shorts 2 of 5. Nothing at 09:45 reads the
    market's direction (day-147c). The news desk was +0.27% a call over those
    sessions, against +0.10% before, but 11-20, 11-23 and 11-24 were poor in
    a row.
* **Not claimed:** that any pick, top two or otherwise, is more accurate. Say
  so plainly when asked.

## Day155 — lab item 17 registered: the faded gap, Claude's short thesis (2026-11-24)

* **Why.** Both of Claude's 11-24 shorts rested on one setup: HUT.TO's
  +19.4% gap and CLS.TO's +13.8% gap each closed back below the open. The
  brief shows it to every model as `gap_atr` with the prior open and close.
* **Registered:** `PREREGISTER_day155_faded_gap.md`, before any return.
  * A faded up-gap is a gap of 1 ATR or more that closed below its open, so
    SHORT; a faded down-gap is the mirror, so LONG. Measured the next session,
    09:45 → close against XIU.
  * The ATR and the gap use the brief's arithmetic (`daily_technicals.context`).
  * 1,209 events over 357 sessions, 2024-01 → 2026-10-29, on cached bars,
    counted from the prior session's prices only.
  * FOLLOWS gives a proposed tie-break; REVERSES a proposed remove-only
    pass-over. Each needs t ≥ 3, four blocks, a same-name placebo
    p < 0.01 (seed 155), and the ten-year panel and the point-in-time S&P 500
    agreeing in sign. A planted 0.30% must show at t ≥ 3.
  * Anything else is rejection #70. Nothing live changes.
* `faded_gap.py` is committed in its own commit before it runs, next weekday.
* **Amendment 1, before any return:** the 16:20 reset (below) wiped
  `.rb-state/report_day_cache`. The run first re-downloads it with day-143's
  own `report_day.py --fetch` (same names, endpoints and windows; FMP calls
  only, so it needs the FMP key the morning writes) and prints its counts
  beside the registered ones.
* **The machine was reset at 16:20:30 ET on 11-24,** as the evening job
  fired. `.rb-state` was wiped: the keys, the frozen publications, the
  caches.
  * The committed record was unaffected, and the scorers ran.
  * The review read the morning's report from the page's `record/report.json`
    (`daily_review.py --report`).
  * No evening note was sent (`NO_LIST_STAGED`, and no FMP key).
  * The morning's STEP 2 writes the keys again.
* **11-24's morning was on time:**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:59 | `1a20ddacdaca4396` | |
  | Open check | 09:31 | `1a20df8638cfafea` | KEEP both |
  | Report | 09:51 | `1a20e0a2e3fe36a8` | |

  The Top 2 was LONG DOL.TO (Claude 0.52, 4 of 4 endorse) and SHORT HUT.TO
  (Claude 0.53, 3 of 4).

## Day154b — lab item 16: the quality floor on Claude's past nominations, UNDERPOWERED, rejection #69 (2026-11-23)

* **The result.** `floor_history.py --run` (485e447, committed before it
  ran); read `AUDIT_day154_floor_history.md`, summary
  `data/floor_day154.json`. The record and the pin only, 0.1 s, no cost.
  * 92 positions over 23 sessions, all scored. Kept (67) minus dropped (25)
    −0.20% a position, t = −0.39, placebo p = 0.65, both halves negative.
  * The dropped made +0.27% (net +0.14%), so the net condition fails too.
  * A planted 1.0% shows only at t = 1.92 (smallest detectable 1.46%), so
    UNDERPOWERED as registered. Not REMOVES_WINNERS (t = 0.39, not ≥ 2).
  * Beside it, each leg alone leans the wrong way, below any bar: confidence
    ≥ 0.50 −0.38% (t = −0.92); two endorsements −0.59% (t = −1.33);
    first-named −0.37% (t = −0.92). Day-145c and day-148 read the same.
* **So:** nothing live changes. The floor is the owner's rule with its own
  forward bar; the owner is told that on history its legs lean the wrong way.
* **Next lab step:** no free row is left again; the next slot proposes and
  registers a new free item.
* **11-23's morning was on time:**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:59 | `1a208b48edfed836` | no pick |
  | Open check | 09:31 | `1a208d1fa67dcd7d` | release reads only |
  | Report | 09:49 | `1a208e24c78a3e6d` | |

  No pick stood: Claude's LONG AEM.TO (0.40, 1 of 4 endorse) fell below the
  floor, and its shorts CCO.TO and CNQ.TO followed long runs of falls.
* **A wording fault in the 09:31 email** (`council_flash.read_words`): a
  release read on a name with no normal range (EFR.TO, +12.7%) was described
  as "moved its way, less than a normal day". Fixed the same morning: such a
  read now says "moved its way; no normal range to size it against". Display
  only; no verdict, record or rule changes.

## Day154 — lab item 16 registered: the quality floor on Claude's past nominations (2026-11-20)

* **Why.** The day-150 floor is live and judged forward, months away. The
  record already holds Claude's nominations since 10-14 with its confidence,
  and the councils' tallies survive, so the live rule can be applied to them.
* **Registered:** `PREREGISTER_day154_floor_history.md`, before any return.
  * The population is pinned in `data/floor_day154_positions.json` by
    `floor_history.py --pin`, which applies `council.clears_floor` itself.
  * 92 positions over 23 sessions (10-14 → 11-19; 10-22 and 10-23 have no
    surviving tally): 67 kept, 25 dropped. Both of the live drops (CNQ.TO
    11-17, LUN.TO 11-19) are among the dropped.
  * SORTS needs day-140's arm A to PASS at seed 154, the dropped to lose
    money net of 0.13%, and a planted 1.0% to show at t ≥ 3.
  * REMOVES_WINNERS (dropped beat kept at t ≥ 2) is told to the owner.
  * Anything else is rejection #69. Nothing live changes; the floor's own
    forward bar stands.
* The run code is committed in its own commit before it runs, next weekday.
* **11-20's morning was on time:**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:59 | `1a1f9419a89943ce` | |
  | Open check | 09:31 | `1a1f95ea6b15a267` | KEEP both |
  | Report | 09:49 | `1a1f96ee546e1af1` | |

  The Top 2 was LONG L.TO (Claude 0.53, 4 of 4 endorse) and SHORT IMO.TO
  (Claude 0.53, 3 of 4).

## Day153b — lab item 15: the noon exit on the live picks, UNDERPOWERED, rejection #68 (2026-11-19)

* **The result.** `noon_exit_live.py` (5cb0c94, committed before it ran);
  read `AUDIT_day153_noon_exit_live.md`, summary
  `data/noon_exit_live_day153.json`. The committed lab only, 0.9 s, no cost.
  * 179 live positions over 37 sessions. Noon minus close −0.230% a position,
    t = −2.45; both halves negative.
  * The swing holds: ratio 1.22 (bootstrap 5th percentile 1.085), so noon
    swings 18% less.
  * A planted 0.20% shows only at t = 2.13, so UNDERPOWERED as registered,
    with the WORSE flag up (mean below −0.05% at t ≤ −2).
  * Beside it: the afternoon added +0.23% (t = 2.45); the cost sits in the
    shorts (−0.43%); the Top 2's own 42 positions −0.04%.
* **So:** nothing live changes. Day-130's note ("no worse … the afternoon
  added nothing") overstates on the live picks. A wording correction is
  proposed to the owner; the note stays until they say yes.
* **11-19's morning was on time:**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:59 | `1a1f41af6e188202` | |
  | Open check | 09:31 | `1a1f438749d1a255` | KEEP |
  | Report | 09:49 | `1a1f449022893242` | |

  The Top 2 was LONG TRP.TO alone (Claude 0.38, 3 of 4 endorse); Claude's
  SHORT LUN.TO fell below the quality floor.
* **Credit, read 11-18 20:52 ET** (owner asked):
  * OpenRouter $9.93 left ($40 bought, $30.07 used; $2.57 over this week's
    three mornings): about 11 mornings, so top up by about 12-01;
  * DeepSeek $5.84, with no earlier reading to measure its burn against;
  * Gemini's balance cannot be read from here; its key answers.

## Day153 — lab item 15 registered: the noon exit on the live record (2026-11-18)

* **Why.** Every Top 2 section prints day-130's note that leaving at 12:00
  ET "was no worse than holding to the close and swung 15% less". That came
  from the replay (H3); the live picks were never checked.
* **Registered:** `PREREGISTER_day153_noon_exit_live.md`, before any return.
  * The population is the committed execution lab's live positions (pooled
    kinds, no engine, no shadows), 09-17 → 11-17, each once: 179 positions
    over 37 sessions.
  * CONFIRMED needs:
    * noon minus close ≥ −0.05% with t > −2;
    * the swing ratio ≥ 1.15, with a session-bootstrap 5th percentile above
      1.0 (seed 153);
    * both halves;
    * a planted 0.20% cost showing at t ≥ 3.
  * Anything else is rejection #68. A wording change to the note goes to the
    owner as a proposal; nothing live changes.
  * Not blind: the evening review has printed the lab's running comparison
    since 10-11.
* `noon_exit_live.py` is committed in its own commit before it runs, next
  weekday.
* **11-18's morning was on time.**

  | Email | Sent (ET) | Gmail id | Note |
  |---|---|---|---|
  | Decision | 08:59 | `1a1eef461e5b9084` | |
  | Open check | 09:31 | `1a1ef123957f0f9b` | KEEP both |
  | Report | 09:49 | `1a1ef2272b9a4833` | |

  The Top 2 was LONG IFC.TO (Claude 0.53, 0 of 4 endorse) and SHORT QBR-B.TO
  (Claude 0.52, 4 of 4).

## Day152b — lab item 12: a name's own intraday habit, UNDERPOWERED, rejection #67 (2026-11-17)

* **The result.** `intraday_habit.py` (1973c20, committed before it ran);
  read `AUDIT_day152_intraday_habit.md`, summary
  `data/intraday_habit_day152.json`. Cached bars only, 23 s, no cost.
  * Top fifth minus bottom fifth by each name's 20-session habit, 09:45 →
    close against XIU: −0.090% a session over 692 sessions, t = −2.52, all
    four blocks negative.
  * A planted 0.10% shows only at t = 2.79, so UNDERPOWERED as registered.
  * The within-session placebo reads reversal (p < 0.0005), but it holds each
    day's outcomes fixed and is narrower than the session series (sd 0.017%
    against se 0.036%). The t binds.
  * Beside it: the fifths fall in order; 2026 −0.20% (t = −2.55); the
    overnight cross-effect +0.02%; the ten-year daily panel on today's list
    +0.095% (t = 4.34), fading to negative in 2025–26; the point-in-time
    S&P 500 +0.006%.
* **So:** no tie-break by habit; nothing live changes. The reversal lean
  matches day-137 H1 (#53) and is not a finding.
* **Next lab step:** the backlog has no free row left. Item 10 needs the
  owner's yes and a budget; item 6 is parked; item 7 waits for a desk to
  clear a bar. The next slot proposes and registers a new free item.
* **11-17's morning was on time:** decision 08:59 (`1a1e9cdcbc652815`),
  open check 09:31 (`1a1e9eb9e8b39337`), report 09:49
  (`1a1e9fbde9649d4c`). No pick stood: Claude's long CNQ.TO fell below the
  quality floor and both of its shorts followed three-day runs.

## Day152 — lab item 12 registered: a name's own intraday habit (2026-11-16)

* `PREREGISTER_day152_intraday_habit.md`, before any return.
  * Each name's mean 09:45 → close against XIU over the prior 20 sessions;
    the top fifth minus the bottom fifth on the next session.
  * Cached bars only (day-143's cache), seed 152.
  * Anything but PERSISTENCE is rejection #67. Nothing live changes.
* `intraday_habit.py` is committed in its own commit before it runs, next
  weekday.
* **11-16's morning was on time:**

  | Email | Sent (ET) | Gmail id |
  |---|---|---|
  | Decision | 09:01 | `1a1e4a98e6cf4730` |
  | Open check | 09:31 | `1a1e4c55ec5f7043` |
  | Report | 09:49 | `1a1e4d5afe9e4e97` |

  The decision was LONG T.TO and SHORT QBR-B.TO. Both were CAUTION at the
  open, having already moved their way before it.
* **The 11-13 evening job did not run.** The machine was off from Friday
  afternoon to Sunday 16:20. Sunday's job scored Friday's picks and wrote
  Friday's review (a2efddd).

## Day151b — lab item 9 on history: NULL, rejection #66; 11-13's emails went out late (2026-11-13)

* **The result.** `us_preopen_history.py --run` (3f6f887, committed before it
  ran); read `AUDIT_day151_us_preopen_history.md`. Summary and calls:
  `data/us_preopen_history_day151_result.json`.
  * 209 material, priced calls over 72 sessions, read → 09:30 open against
    SPY: −0.27% a session, t = −1.88, placebo p = 0.97, both halves negative.
  * A planted 0.5% shows at t = 3.51; the smallest detectable effect is
    0.40%. The probe's median miss is 36.6%: not void.
  * Beside it: read → close +0.20%; the New York gap +0.01%; LONG −0.33%
    (168 calls). 44% of answered calls had no pre-market bar within 30
    minutes of the read.
  * By 08:15 the US pre-market has traded the release. Nothing live changes;
    the forward desk keeps its own bar, and stopping it is the owner's call.
  * **Next lab item: 12** (a name's own intraday habit).
* **11-13's morning: the machine and then the connectors failed.**
  * Restarts at about 08:53 and 09:31 ET. The 08:12 Routine arrived at 08:53
    and the 08:50 at 09:51.
  * Recovery picks were composed at 09:36 (LONG CTC-A.TO, SHORT CS.TO). The
    09:46 report published with no model picks.
  * Every connector (Gmail, FMP, Gemini, Claude Docs) answered 502
    `CLIENT_HTTP_NOT_IMPLEMENTED` in this session, in the 08:56 rescue's and
    in two fresh sessions created to send.
    * The rescue ended "not armed", as written.
    * The owner reconnecting Gmail did not help: the fault was not theirs.
  * Gmail came back about 10:26. The picks went at 10:27 (Gmail
    `1a1d585365ff3e51`), the report at 10:51 (`1a1d59b38117ead2`, HTML OK,
    recorded).
  * **The rescue cannot help when connectors fail across the platform.** Its
    takeover path is still untested.

## Day151 — lab item 9 on history registered; the first live mornings of the rescue and the late-pick fix (2026-11-12)

* **Registered, runs next weekday.** `PREREGISTER_day151_us_preopen_history.md`
  is the forward pre-open desk's question, asked of 2026-07-02 → 11-09.
  * **The population** is pinned in `data/us_preopen_history_day151.json`
    (titles, times and summaries; no price), written by
    `us_preopen_history.py --population`.
    * It is the live filter (`us_preopen.releases`) on a clock cut at each
      read (`AsOf`: FMP's press feed fetched by month, the newest 15 at the
      read), plus the wire archive.
    * 530 events over 89 sessions, on all 81 names: 508 read at 08:15 and
      22 at 08:55.
    * FMP's `publishedDate` is Eastern time: it equals the wire's minute on
      231 of 245 shared titles.
  * **The bar** is `us_preopen.verdict`'s, at seed 151, with a cost of 0.15% a
    call (`DEFAULT_HALF` plus `EXIT_COST`; history has no quotes).
    * Entry: the last one-minute extended-hours bar within 30 minutes of the
      read.
    * The contamination probe is day-122's.
    * Anything but PASS is rejection #66. Nothing live changes, and the
      forward bar stays as registered.
  * **The run code** is added in its own commit before it runs.
* **11-12 morning, on time.**
  * The decision went at 08:59, the open check at 09:32 (KEEP both) and the
    report at 09:49.
  * The rescue (fresh session) fired at 08:56:38 and ended at 09:01:20 with
    nothing sent: the stand-down worked on a live morning. Its takeover path
    is still untested.
* **Late picks composed before the open** (11-11, asked at 09:25) were
  recorded at a 09:25 bar the session does not have, so they could never be
  scored.
  * `model_picks.score_one` enters them at the 09:30 bar
    (`OPEN_BAR`), and `late_picks.late_rows` records 09:30 (55bc879).
  * 11-11's nine late picks scored 5 right.

## Day148 result — a council veto on Claude's picks: UNDERPOWERED (rejection #64, council lab, 2026-11-11)

* **The test.** `PREREGISTER_day148_veto.md`, run once by `council_veto.py`
  (484b4f6, committed before the look). Read `AUDIT_day148_veto.md`; summary
  `data/veto_day148.json`. FMP bars only.
* **The population:** the 239 pinned positions over 23 sessions; 106 with two
  or more objections. All were scored.
* **UNDERPOWERED.**
  * Rest minus vetoed: −0.82% a session, t = −2.28, placebo lower p = 0.016,
    both halves negative.
  * The vetoed positions made +0.50% a session (+0.37% net).
  * A planted 1.0% shows only at t = 2.80; the smallest detectable effect is
    1.37%.
* **So:** on this record a veto would have removed winners. No rule either
  way. Every-member endorsement again did worst (−0.56%, day-137's finding).
  The day-150 floor keeps a pick two members endorse; this does not support
  that either, and the floor is judged forward as the owner's decision.
* **Next lab item:** 9's history replay, then 12.

## Operating note — 11-11: the machine was down at 08:50; a rescue run is live from 11-12

* **What happened.**
  * This session's machine was down from about 08:18 to 09:20 ET. The
    container's uptime started at 09:20:39, while the disk survived.
  * The 08:12 and 08:50 Routines waited in the queue. `morning_full.sh` started
    at 09:23 and skipped every staging step for want of time. The four desks
    read `STAGED_CANDIDATE_FILE_INVALID` (yesterday's pool), and the council had
    `NO_POSITIONS` (`CLAUDE_BRIEF_NOT_TODAY`).
  * There was no 09:00 decision and no 09:31 check. The 09:46 report published
    with no model picks.
  * Late picks went at 09:31 (Gmail `1a1cb057953125a0`), the report at 09:48
    (`1a1cb14cfb721234`).
* **Nothing in the code failed.** Every provider answered at 09:24–09:28 in the
  late-picks run.
* **The wording that misled the owner, fixed:**
  * the report said "Every model declined" over four UNAVAILABLE desks. It now
    says "The models were not run today" (`primary_board.desks_unavailable`),
    and the subject reads "⛔ NO MODEL PICKS — the models were not run today";
  * the council's empty table read "no position won most of the council after
    two rounds" (also in the DDA export). It now reads "had nothing to vote
    on";
  * `morning_full.sh` logged "council: sat" on `NO_POSITIONS`;
  * the late picks said "the 09:46 report did not publish". They now say "no
    pre-open picks today".
* **The machine itself is the single point of failure.** The watchdog and the
  bridge run in the same session, so they were down too. A daemon in the
  container would not help: the container itself was off.
* **The fix, live from 11-12 (owner's "yes to all 3"):** `ROUTINE_RESCUE.md`.
  * `trig_0149j21hvLZnN8zKTBV7NzaQ`: a fresh session at 08:56 ET on its own
    machine, with Gmail attached and `claude-opus-5-5` pinned. It takes over
    only when no morning email exists and the owner's session is not
    connected, or has sent nothing by 09:05.
  * It announces itself with an "RB Morning Rescue — DATE — …" email. The
    morning, watchdog, bridge, noon and evening Routines here stand down when
    they find it. Their guards are live and in the repo copies.
  * `.claude/settings.json` (the owner's, PR #20) allows the tools it needs
    without a prompt. `rescue_wait.py` is its wait-by-command.
  * **Tested once, the stand-down path only.** Its first fire (11:34 ET)
    failed at once with USAGE_LIMIT_REACHED. A second fire at 15:17 ET
    started on a fresh machine (repository attached, Opus, auto mode) and
    ended in 47 s. Today's emails existed, so it sent nothing and pushed
    nothing, as written. Its final line cannot be read from here.
    * Each fire costs about $1.09 of account usage: 150k tokens of context,
      mostly this file.
    * The takeover path (announce, run, send) has never run.
    * The account read `allowed_warning` on its seven-day limit: a rescue
      cannot run when the account is out of quota.
* **The same afternoon the session was down again, ~10:20 → 15:15 ET.** The
  noon check was TOO_LATE; the event desk ran at 15:15 (Gmail
  `1a1cc41a3cb5bd15`).

## Day150 — one decision at 09:00, one check at 09:31; a quality floor on Claude's Top 2 (owner, 2026-11-10)

The owner, after 11-10's 09:00 flash (LONG AC.TO, Claude 0.40, council 0 of 4;
SHORT SU.TO, Claude 0.38, 3 of 4) and the 08:23 pre-open desk email: "i dont
think these are good picks, and the 8:12 am was much more elaborate and better
quality picks … can we combine them so that i get one good quality decision by
9am? and another at 9:31 … in case it already spiked or tanked". Asked whether
a weak pick should be dropped, the owner: "Yes". Registered first
(`PREREGISTER_day150_morning_decision.md`, 1c4a523). First live morning: 11-11.

**1. The quality floor** (`council.FLOOR = True`, rule `day150-floor`; False
restores day-144/146).
* **The rule.** A pick of Claude's stands only when Claude rates it 0.50 or
  higher (`FLOOR_CONFIDENCE`), or two or more members endorse it on the final
  tally (`FLOOR_ENDORSE`, Claude's own ballot included).
* **Otherwise that side reads "no pick".** Claude's second nomination is not
  tried (day-145c: a first is no better than a second).
* **Order.** The run rule chooses, then the floor (`claude_top_two`). A
  run-rule replacement that falls below the floor leaves the side empty, and
  `run_line` says so (`replaced_dropped`).
* **Without a council** only the confidence leg applies. The council's own
  Top 2 and the counted fallback are unchanged.
* **A dropped pick** is kept in `passed_floor`, shown ("Below the quality
  floor, so not a pick") and recorded as `top2floor/pick`: a shadow, out of
  the pooled row, the lab and the scoreboard. The review scores it as "Below
  the quality floor (shadow)".
* **Splits from 11-11.** The `top2` rows carry `+day150-floor`: split
  day-144's comparison and day-140 arm A by `prompt_version`.
* **Renderers** test `'+day146-runs' in rule_version`, never `endswith`: the
  floor's label follows it.
* **The subject when both fall:** "⛔ NO PICK — Claude's picks were below the
  quality floor".
* **Judged forward** over sessions with a dropped pick: harm check at 20
  (t ≥ 2, it removes winners → tell the owner); decision at 40 (t ≤ −3, a
  placebo at seed 150, both halves negative).
* **On 11-10** it would have dropped LONG AC.TO and kept SHORT SU.TO.

**2. The press feed in the headlines** (`press_feed.py`).
* **The gap.** The desks, the nominations and the council read Yahoo and the
  newswire.ca archive. FMP's press feed, the pre-open desk's source, never
  reached them.
* **The archive.** `data/newswire/press/YYYY-MM-DD.jsonl`, written by
  `us_preopen.build` on every read (`_archive_press`). Its rows have already
  passed `_names_issuer` and `notice`; only the feed's rows with an https
  address are kept.
* **A subdirectory on purpose.**
  * Every `git add data/newswire/` carries it, and `provenance.RUN_RECORDS`
    covers it.
  * The wire's readers glob `*.jsonl` and never open it, so the wire card,
    the news desk and PEAD keep their registered populations.
* **Into the headlines.** `refresh_public_inputs` merges the press first, then
  the wire, so the wire's releases stay ahead. A title a name already carries
  is not added twice.
* **The class is recomputed.** `factor_news.classify_headline` labels a
  headline ISSUER_RELEASE when the press archive holds that URL with that
  exact title. `first_disclosed` is the feed's time.
* **The prompts are unchanged, byte for byte.** No control was re-run: neither
  the prompt nor the fields changed.
* **Coverage:** the 81 names with a New York listing. FMP's feed answers
  nothing for a Toronto symbol.
* **Dry run on 11-10's state:** the brief would have carried Aris, GFL,
  Equinox (two), Allied Gold and FirstService as ISSUER_RELEASE.

**3. The pre-open desk** (amendment 2 of `PREREGISTER_day149_us_preopen.md`).
* **No email of its own** (`us_preopen.EMAIL = False`). `--build` prints
  RECORDED. The 08:12 Routine's prompt was replaced on 11-10, live and in
  `ROUTINE_PREOPEN.md`: read, record, push, one line.
* **A second read at about 08:52.** `morning_full.sh` starts
  `us_preopen.py --build` in the background before the factor pool and joins
  it before the news refresh. 10.6 s on 11-10's feed.
  * The first answer on a name stands.
  * A new name keeps its own read time and its own price.
  * After a container reset the 08:12 read fails for want of keys, and this
    read is the first.
* **The pushes.** The job's own push (`morning.sh`) adds
  `data/us_preopen_calls.csv`, on its own line: a path git does not know fails
  its whole `git add`. The press archive rides in the session's
  `git add data/newswire/` (STEP 9, the 08:12 Routine, the evening push); the
  unattended job never stages a directory (`tests/test_morning.py`).

**4. The 09:00 email** (`council_flash.COMBINED = True`; False restores both
emails as they were).
* **Subject:** "RB Morning Decision — DATE — SHORT SU.TO (…) · no long · 4
  overnight release reads". Never "RB Daily Report — ".
* **On top** (`decision_lines`): what stands, then why a side is empty, then
  the releases with a call, named as a separate read.
* **One table** (`TABLE_HEAD`): PICK rows, "No pick: below the floor" rows and
  "Release read" rows. For a read, the council's vote shows when that position
  was on its table.
* **The New York prices are read again** when the email is composed
  (`new_york_prices`: pre-market only, 25 s cap, 2.9 s on 11-10). A missing
  one falls back to the price at the read, labelled. The ledger is untouched.
* **Under the table:** the lines the flash carried, with the members' votes on
  a dropped pick too.
* **Fallbacks.**
  * The council's own Top 2 stands: its table, then the releases.
  * No council by 09:20 (`READS_ALONE_AT`), or one that did not sit: the
    releases alone, saying so.
  * No release: the decision alone.
* **The same commands** (`council_flash.py --wait`, `--record`). The live
  morning Routine's text still says "council flash"; that is wording only.

**5. The 09:31 email.**
* **One word per pick** (`open_decision`), in this order:
  * no live quote → CAUTION;
  * past its own "wrong if" → DROP;
  * one normal day or more from the prior close, either way (`MOVED_ATR`) →
    CAUTION;
  * otherwise KEEP.

  With no normal range, the "wrong if" alone decides.
* **Each row:** the verdict and why, the price, the open and now against the
  prior close in normal days, the move against its sector fund, the
  "wrong if" and its distance.
* **Release reads get words, never a verdict** (`read_words`): where the
  Toronto listing opened against the read. Their own window ended at the open.
* **A day with no pick** still sends the releases' opens. A day with neither
  sends nothing.
* **Recorded** once a day in `data/reviews/open_checks.csv`
  (`record_open_checks`); the evening push carries `data/reviews/`. Read by
  verdict at 40 sessions, as a description.
* **Nothing is voided:** the 09:46 report keeps every 09:00 pick.

**Tests.** `tests/conftest.py` pins the three switches as they were and
isolates the press archive, the pre-open ledger and the open-check ledger.
Tests marked `day150` run on the production values
(`tests/test_morning_decision.py`).

**Not claimed:** that any pick is more accurate. The floor makes the Top 2
smaller, and the email shows news the system already had. Say so plainly when
asked.

**11-10's operating note.** Worker restarts held this session twice.
* **09:50 → 13:31 ET.** The report had gone at 09:49. The noon check was
  TOO_LATE (it refuses after 13:30) and the council-lab slot was missed:
  day-148's run carries to 11-11.
* **14:45 → 19:15 ET.** The event desk's first live run was TOO_LATE (its
  entry is the close; it refuses from 15:55). The evening job ran at 19:15,
  whole.

**A second workstream landed on main the same afternoon** (the owner's
account, 15:03–15:58 ET; branch `intelligent-capital/dda-decision-v2`, built
on this day's commits). Read `DDA_DECISION.md` and
`PREREGISTER_DDA_DECISION_V2.md`. It is not this session's work.
* **What it is.** A separate research layer ("DDA") that publishes JSON for
  the owner's platform under `data/reviews/dda/`. It changes no pick, no
  email and no schedule.
* **Where it hooks in.** `dda_hooks.start` is called from `morning_full.sh`
  (after Claude's brief is written), `council.py --stage`,
  `council_flash.py --open-check` and `daily_job.py`. Each call starts a
  detached process and returns at once. `RB_DDA_ENABLED=0` switches it off.
* **It commits and pushes by itself** (`dda_desk.publish`): only its own JSON,
  `git commit --only`, no force, an 8-second budget, and nothing when a
  non-DDA commit is ahead of `origin/main`. Its 09:46 export can meet
  `morning.sh`'s own `git add` in the same second; a lost `git add` there is
  picked up by STEP 9, and a DDA file left behind rides in the evening's
  `git add data/reviews/`.
* **It spends OpenRouter credit:** one Claude call a morning with high
  reasoning and up to 14,000 output tokens, beside a DeepSeek call with
  thinking on. The credit read $13.44 at 19:20 ET on 11-10 ($40.00 bought,
  $26.56 used); the mornings were about $0.85 before it. Watch the first
  morning's cost and tell the owner.
* **Checked on the merged main:** the full suite passes (3,352), and
  `provenance.py` reads CLEAN.

## Day149 — three builds at the owner's "Build all that are missing": a pre-open desk, the nowcast (rejection #65), an event desk (owner, 2026-11-09 night)

The owner, after my view of the pasted engine: "Build all that are missing
from above, and make sure starting tomorrow we are in good position and
schedule them when it makes sense to get into the trade at market open or
later up to you". Each piece was registered before its first number. Nothing
live changes: no pick, size, Top 2, morning report or older record.

**1. The pre-open desk** (`us_preopen.py`, lab item 9's forward arm;
`PREREGISTER_day149_us_preopen.md`).
* **What it does.** At 08:12 ET it reads every release published since the
  last close on a listed name that also trades in New York, asks DeepSeek
  day-122's question byte for byte, and records the side with the New York
  price at the read.
* **The names.** `data/us_twins.json`: 81 of the 150, matched by ISIN and US
  exchange (`--build-twins`). The letters prove nothing: IAG in New York is
  IAMGOLD, IAG in Toronto is iA Financial.
* **The releases.** FMP's press feed for the US symbol, kept only when the
  title starts with the company's name (`_names_issuer`, `ALIASES`), plus the
  wire archive. A law firm's notice is dropped (`NOTICE`). The model reads
  the title and summary: the release pages answer HTTP 403.
* **The price at the read.** A quote's mid when stamped in the last 10
  minutes and no wider than 1%; else a trade of the last 30 minutes; else
  none. Never from before 04:00 today or from before the release.
* **The measure.** Side × (New York 09:30 open ÷ price at the read − 1, less
  SPY's). Decision at 40 sessions with a material, priced call
  (`--verdict`): t ≥ 3, placebo p < 0.01 (seed 149), both halves, above each
  call's own half-spread plus 0.05%.
* **The email.** "RB Pre-Open Desk — DATE — …", only when the model marks a
  release material. It says the entry is before the bell, and that from the
  open on the record shows nothing left. **From 11-11 the desk sends none:**
  its calls are in the 09:00 email (Day150).
* **The Routine.** `trig_011Fphbey8QMAHSv4jbMmnDC`, 08:12 ET weekdays
  (`ROUTINE_PREOPEN.md`). It collects the wire first and pushes its own
  ledger, `data/us_preopen_calls.csv`.
  * 08:12 because 78% of overnight releases on these names are out by 08:15
    (235 releases; 72% by 07:45), and it must end before the 08:50 morning.
  * After a container reset the keys are missing until 08:50, so that
    morning's desk reads FAILED.
* **The dry run** (11-09's evening releases, a mocked 07:45 clock): LONG
  EQX.TO and LONG AAUC.TO. As first written it also "read" iA Financial's
  results as IAMGOLD's and two law-firm notices as company news; both are
  fixed and pinned by tests.
* **Do not expect a pass.** By the morning read the US after-hours and
  pre-market sessions have traded the release.
* **The first live morning, 11-10** (read at 08:20 ET; Gmail
  `1a1c5a0602d7bc65`): LONG AAUC.TO, LONG ARIS.TO, SHORT GFL.TO, LONG EQX.TO.
  * The pre-market feeds answer before the bell: trades stamped 08:18–08:20
    and a quote mid on KGC. AAUC had no fresh price and is not scored.
  * **Amendment 1, made at 08:25 before any outcome.** A law firm's notice
    whose title opens with the company's name ("Kinross Gold Corporation Sued
    for Securities Law Violations - Contact the DJS Law Group …") was recorded
    as SHORT K.TO. `NOTICE` is widened to that wording. The row stays in the
    ledger; a row whose title is a notice is never shown or counted.
  * If the price lookup fails on both feeds, a one-minute extended-hours bar
    stands in (`snapshot`, third source; registered before the first call).

**2. The commodity nowcast** (`nowcast.py`, lab item 13): UNDERPOWERED,
rejection #65. Read `AUDIT_day149_nowcast.md`.
* **The estimate:** last quarter's revenue × (this quarter's average gold or
  silver price ÷ last quarter's). A gap beyond 25% against consensus is a
  change in ounces and takes no side.
* **The test** (`nowcast_history.py`, 239afff, one look): 159 sided quarters
  on 19 producers, −0.20% a report against XGD.TO, t = −0.34. A planted 1.0%
  shows only at t = 1.67.
* **Beside it:** its side matched the revenue surprise 59% of the time
  (t = 2.37). Siding by the reported surprise itself made +0.41% (t = 0.72).
* **Never test a consensus signal on FMP's revenue estimates unchecked.**
  The Toronto and New York rows of one company agree on the surprise on 269
  of 606 quarters. On the rows as they stand the nowcast "calls" the surprise
  68% of the time (t = 7.3): that is the feed's errors.
* Oil and copper are untested: the plan serves no WTI or copper series
  (HTTP 402; Brent and gold, silver, USDCAD are served).

**3. The event desk** (`event_desk.py`, lab item 14;
`PREREGISTER_day149_event_desk.md`).
* **What it does.** At 15:14 ET, for each listed name FMP dates a report for
  on the next session, DeepSeek calls BEAT, MISS or ABSTAIN and LONG, SHORT
  or ABSTAIN. One call per report, ever.
* **What the model sees:** no company name and no price. Consensus, the last
  eight EPS surprises, industry peers that reported in the last 35 days,
  rating changes, and the nowcast as a labelled fact.
* **The abstain rule is code** (`points`, `gate`). A side stands only when
  two facts point its way and none against. Anything else is recorded as
  ABSTAIN, whatever the model says.
  * The first control left the rule to the prompt and FAILED, 3 clean of 5:
    the model sided on names with nothing to read and counted a 4-of-8
    history as six misses. With the gate: 5 of 5 (`--control`).
  * So the model's part is small: the result call, declining an open side,
    and the reason.
* **The measure.** Side × (the Toronto listing from today's close to the
  close of the session after the report date, less XIU.TO). The window holds
  the reaction whether the report is before the open or after the close.
  * A call counts only when FMP later posts a result dated inside the window
    (`confirmed`; FMP's dates run early about a third of the time).
  * Decision at the 60th confirmed call with a side; one final look at the
    120th.
* **The email.** "RB Event Desk — DATE — for <day>: …", on any day a listed
  name reports next session, sided or not.
* **The Routine.** `trig_01Y1tjWG62258hXYAzzBFaDB`, 15:14 ET weekdays
  (`ROUTINE_EVENTDESK.md`); it pushes `data/event_calls.csv`.
* **The dry run** for 11-11's reports: LONG BDT.TO and LONG CAE.TO (history
  and peers up); FNV.TO, GIB-A.TO and POW.TO abstained. Not a record.
* **Do not expect a pass.** Its mechanical relatives earned nothing
  (day-138 E2 null, E3 underpowered).

**The evening job** gained step 1d: it scores both ledgers
(`us_preopen.py --score`, `event_desk.py --score`), pushes them and prints
their record lines. `ROUTINE_EVENING.md` and the live trigger carry the same
text. `provenance.RUN_RECORDS` lists both ledgers.

**What the pasted engine's three gaps look like now:**
* a source for the independent estimate: the nowcast exists and could not be
  shown to matter;
* weights: there are none; the gate is a count of agreeing facts;
* a win probability above a half: still none. Two forward records are
  running to find out.

**Not claimed:** that either desk has an edge, or that any pick is more
accurate. Say so plainly when asked.

## Day148c — the owner's yeses: a hedge line under a one-sided Top 2, and an evening note (owner, 2026-11-09 evening)

Asked four things after day-148b, the owner answered all four.

**1. "Yes should display in email": the hedge line** (`top_picks.HEDGE = True`;
False restores every table and hero).
* **When.** Every pick of the Top 2 stands on one side: one pick (as on 11-09,
  when the run rule emptied the short slot), or two on the same side. A long
  and a short carry no line.
* **What it says** (`top_picks.hedge_line`; the hero's short form is
  `hedge_short`):
  * for one pick, "Only a LONG stands today, so LONG SHOP.TO is also a bet
    that the market does not turn down";
  * the hedge: short (or buy) its sector fund (`exposure.position_exposure`),
    or XIU.TO, for about the same dollars;
  * the lab's running record (`execution_lab.hedge_record`: the model picks
    measured both ways; 124 on 11-09, +0.18% a pick, 15% less swing; the lab
    sizes the hedge by beta);
  * that the hedge failed its registered test (day-130 H2: the replay swung
    18% less and made 0.11% a pick less);
  * "Never sized, never recorded."
* **Frozen, like every line.** `top_picks.with_hedge` computes `hedge` once
  where the section is computed (`brief`, the flash, the open check, the
  picks-only and late emails) and never raises. Renderers print from the
  frozen `hedge` only, so a publication from before it renders as it did
  (checked byte for byte on 11-09's report).
* **Where it shows:** right under the picks in every Top 2 table, in the
  heroes of the flash, the open check and the report email, and among the
  page's cautions. Not the noon check.
* **Display only.** No pick, size, subject, record or rule changes;
  `model_picks.rows_from_report` writes the same rows. Registered as
  amendment 2 of `PREREGISTER_day130_learning.md`: H2's FAIL stands.
* **Tests.** `tests/conftest.py` runs the suite with the line off; tests
  marked `day148` run on the production value (`tests/test_hedge_line.py`).
* **Correction.** I told the owner the hedge "swings about 10% less". That
  compared two populations (1.94 on 124 picks against 2.14 on 162). On the
  same 124 picks it is 15%.

**2. "Yes": the evening note** (`events_note.py`, step 1c of the evening job).
* **When.** Every evening before a trading day (`sessions`: nothing on a
  Friday or before a holiday). One a day (`evening_note/sent.json`).
* **What.** For the next three sessions:
  * US and Canadian releases of High or Medium impact, in ET, with consensus
    (index levels dropped, Fed speakers on one line);
  * the list's names FMP dates a report for, each with its typical move (the
    median move against XIU on the report day over its last 17 reports; the
    day is the busier of FMP's date and the next session) and its last four;
  * on the evening before a US inflation print, day-148b's table;
  * every evening, what past reports say: sizes, never a direction.
* **How.** FMP only, about 60 calls, 7 s. A failure is a code. With no list
  staged it sends the calendar alone and says so; with nothing read it is
  FAILED and nothing is sent. After a reset the FMP key is gone until the
  next morning, so that evening's note is not sent.
* **It names no pick** and writes no ledger; nothing of it is pushed.
* **The Routine.** The evening job's stored prompt gained step 1c on 11-09
  (the owner's yes); `ROUTINE_EVENING.md` is its repo copy, new that day.
  Nothing else in the prompt changed.
* **The subject** is "RB Evening Note — DATE — for …" and never contains
  "RB Daily Report — ".

* **The sector map was refreshed on 2026-11-22; the next refresh is due by
  2027-01-23.** `data/tsx_sectors.json` expires 62 days after its `captured`
  date (day-113). After that every name falls back to XIU.TO in the hedge and
  exposure lines, and the pool loses its sector-relative fields.
  * It was re-read from its two sources: Yahoo for the 117 names of 09-22 and
    one FMP screener call for the 381 added on 10-14.
  * 484 labels were unchanged. BNKR, ELO, FFM and SAM changed industry. 10
    names are missing from FMP's screener now and are carried as captured.
  * None of those 14 is on the 150-name list, and all 150 were re-read
    unchanged. The details are in the file's `refreshes` entry.

**3. "I can trade US shares also yes."** Lab item 9 (the release on a US
listing before the TSX open) is no longer waiting. It goes next after item 11.

**4. "I just added more $."** OpenRouter read $40.00 bought, $25.70 used,
$14.30 left at 17:31 ET on 11-09: about 17 mornings at $0.82. Item 10 (about
$35) still needs its own yes.

**The owner then pasted another assistant's "Information Surprise Alpha"
engine** (catalysts and expectation surprises first; an abstain option; EV =
P(W)·G − P(L)·L − C) and asked what I think.
* **Told the owner:** the philosophy matches this record (the one measured
  signal is new information before the price has it), but the engine names no
  source for its "independent estimate", its weights are invented, and before
  a report nothing tested gives P(W) above a half.
* **One live example, 11-09.** Equinox pre-announced 248,484 oz sold on 10-14;
  gold averaged US$4,297 in the quarter, so revenue ≈ US$1,068M. FMP's
  consensus was US$987M and it reported US$1,050M (EPS 0.19 against 0.173).
  The US shares were flat after hours (12.05 against a 12.09 close). An
  independent estimate existed and beat consensus; the price already had it.
* **Proposed that evening, and built the same night at the owner's go**
  (see Day149): lab item 13 (the commodity nowcast, on history), item 14 (an
  event desk with an abstain rule, a forward shadow) and item 9's forward
  desk.

## Day148b — the owner's "think deeper": what 11-09 teaches, and a search for one- to three-day opportunities (owner, 2026-11-09 evening)

The owner, after a good day (the Top 2's LONG SHOP.TO made +2.52%): "see what
we can learn", and look for TSX longs and shorts, intraday or held up to three
sessions from 11-10, with macro, technicals, sentiment and forums. They pasted
a swing app's shortlist: SHORT BYD.TO, SHORT NPI.TO, LONG EQX.TO.
* **Descriptive only.** No registration, no verdict, no pick of mine, nothing
  live changed. One-off scripts (scratchpad), FMP and StockTwits only, cache
  `.rb-state/swing_1110_cache`; no OpenRouter.
* **11-09 was the market.**
  * 108 of the 150 names rose after 09:45; XIU made +0.77%.
  * The models' unique positions: longs 5 of 6, shorts 2 of 5. Against sector
    peers they were behind: −0.26% and −0.18%.
  * The run rule had emptied the short slot, so the Top 2 was one long.
* **Side × market, every reviewed day** (29 days, 243 unique model positions;
  XIU's 09:45 → close, flat within ±0.15%):

  | XIU after 09:45 | Days | Longs right | Shorts right |
  |---|---:|---|---|
  | rose | 15 | 45/60 (+0.63%) | 23/62 (−0.68%) |
  | flat | 7 | 15/30 | 12/30 |
  | fell | 7 | 10/32 (−0.92%) | 18/29 (+1.21%) |

  Against sector peers the same positions beat 121 of 233, +0.20% a day,
  t = 1.62. This is day-147c's reading again, on the reviews.
* **US CPI days** (128 since 2016; FMP's calendar, actual against estimate;
  daily bars):
  * the surprise is in the gap: hotter (48 days) XIU −0.15%, cooler (57)
    +0.19%, and XGD +0.77% on a cooler print;
  * after the open, following the gap made −0.04%, t = −0.64, 45% right;
  * XIU's open → close sd is 0.70% against 0.68% on other days.
* **Report days** (the 150; 2,628 reports since 2022-06; the reaction day is
  the higher-volume of D0 and D1, chosen with hindsight, so sizes only):
  * the median |reaction| is 2.8% against XIU;
  * the EPS surprise's sign matched the reaction's 61% of the time;
  * the two sessions after: +0.09%, 50% right.
* **A trap, caught.** On those rows "open → close following the gap" read
  +0.35%. On day-130's rows (927 report days, five-minute bars, the day chosen
  causally) it is −0.01%, t = −0.11. FMP's daily open matched the first
  five-minute bar on 293 of 300 name-days, so the hindsight day choice made
  it, not the open. Never read gap-following off a day chosen by its volume.
* **The gap signal's 31 of 41** is its sector's move: against sector peers it
  is 20 of 37, +0.03%. Its registered bar decides at 40 sessions (~11-24).
* **Sentiment is not a variable here.**
  * StockTwits, 35 names: 7 have no TSX stream, 23 had no message in 72
    hours, 5 had one to three. The US streams of CLS, Barrick and SHOP had
    7–25 a day, every tag bullish after an up day.
  * Reddit and Stockhouse refuse automated readers (HTTP 403); not bypassed.
  * `data/social/` is empty: day-94's collector never ran (no host timer).
* **The three names** (dates from the companies' notices unless said):
  * BYD reports 11-11 before the open. Its last three report days were
    −11.5%, −11.2% and −13.1%; the previous side has not predicted the next
    (day-138, E2).
  * NPI reports 11-12 after the close.
  * EQX: results on the evening of 11-09 (call 11-10, 10:00 ET). It rose four
    sessions running, +20.6% in five, so the run rule would pass the long
    over.
  * Also: CGI 11-11 before the open; CAE 11-11 after the close. FMP's other
    dates are unconfirmed (a third run early, day-135b).
* **Told the owner:** nothing measured gives better than a coin flip on
  direction; what the data gives is the size and the timing of the moves.
* **Asked the owner** (all four answered the same evening; see Day148c):
  * print the hedge (XIU or the sector fund) when the Top 2 has one side;
  * an evening note of the next three sessions' events and typical moves;
  * US pre-market (item 9);
  * OpenRouter: $4.30 left at 17:20 ET on 11-09, about five mornings.
* **Lab item 12 added** (`COUNCIL_LAB.md`): a name's own intraday habit (Lou,
  Polk & Skouras 2019), on the cached 15-minute bars. After day-148.

## Day148 — lab item 11 registered: a council veto on Claude's picks (council lab, 2026-11-09)

* **The question.** Do the positions two or more council members object to do
  worse, 09:45 → close against XIU, than the rest of the same morning's table?
  If so, a remove-only veto on Claude's picks could be proposed. On 11-06
  three of four members objected to Claude's ENB.TO long.
* **Registered** in `PREREGISTER_day148_veto.md` before any two-objection split
  was computed. The tallies are pinned in `data/veto_day148_positions.json`
  (no returns), because `.rb-state/reports.sqlite3` dies with a reset.
* **The population:** 239 positions over 23 sessions (10-05 → 10-21 from
  day-137's tables, 10-26 → 11-09 from the frozen reports), 106 vetoed; both
  groups every session.
* **Not blind:** day-137 reported the one-objection split for 10-05 → 10-21
  (51 positions, +0.17% raw). Said in the registration.
* **The bar:** day-145's machinery at seed 148, a planted 1.0%, and the vetoed
  positions must lose money net of 0.13%. The smallest detectable effect is
  near 1% a position. Anything but VETO_SORTS is rejection #64.
* **Next:** `council_veto.py` runs it in the next slot (FMP bars only).

## Day147c — the market's direction after 09:45 cannot be read at 09:45 (rejection #62, owner, 2026-11-05 evening)

The owner, after 11-05's broad selloff: "Fix the main root problem." Read as:
the picks win or lose with the market's and the sector's move after the entry.
* **On the record** (every model pick reviewed 09-29 → 11-05, each name, side
  and day once, 218 picks):
  * the stock's own move against its sector: 107/208 right, +0.19% a pick;
  * its sector's move: 87/216 the pick's way, −0.22%;
  * the market's move: 107/218, −0.03%;
  * for the Top 2 the sector is 60% of a pick's variance.
* **The test.** `PREREGISTER_day147c_market_direction.md` (ca823c4), run once
  by `market_direction.py` (fd7b142). Read `AUDIT_day147c_market_direction.md`;
  summary `data/market_direction_day147c.json`. Cache plus FMP's SPY bars
  (`.rb-state/market_direction_cache/`); no model call.
* **NULL, powered.**
  * Following XIU's move from the prior close to 09:45 into the rest of the
    day, over 707 sessions: −0.030%, t = −1.41, placebo p = 0.16, 51.4% right.
    The blocks disagree.
  * SPY's own version t = −0.72. A planted 0.10% shows at t = 4.62.
  * Holm p = 1.0 for all six arms: the first fifteen minutes, the gap, SPY,
    the prior session, breadth, and each sector's own morning.
* **So:**
  * nothing at 09:45 says which way the market or a sector goes next;
  * the pair (one long, one short; Claude's rule) is the only protection the
    record supports;
  * nothing live changes;
  * day-147's item 8 takes #63.
* **Not claimed:** that anything is fixed. Say so plainly when asked.

## Day147b — the wire was half-blind from 10-26 and blind from 11-04; it reads the list cards now (2026-11-05 evening)

* **Two faults, found while looking for the owner's "main root problem".**
  * **From ~10-26** the release pages open their body with a ~300-character
    style block. `newswire._text` kept it as text, so the 700-character lead
    often ended before the issuer's symbol. 92 releases naming one were
    archived without it, about 40% (12 of 25 on 10-26; ENB, VET, MFI, GIB.A on
    11-04). The pages also stopped declaring a charset ("AtkinsRÃ©alis").
  * **From 11-04 09:31** newswire.ca refuses every release page to the
    collector (HTTP 403, a bot challenge). Nothing was archived after it.
    11-05's news desk had none of the 36 overnight names it should have had
    (SLF, BCE, OTEX, LUN, TOU …). Each refusal also cost 6 s of retries, so the
    morning's 60-second slot ran out.
* **The fix** (`newswire.py`):
  * `_text` drops <style> and <script> with their contents; `_get` reads UTF-8
    when no charset is declared.
  * Each list card's opening sentence (`summary`, the lead's first sentence)
    is parsed; its symbols come first (`opening_symbols`).
  * A page that cannot be read is archived from its card (`list_row`):
    `source: 'newswire.ca list'`, the card's minute, title and summary, and
    `page_error`. The card's minute was the page's own on 2,324 of 2,336
    releases checked; the other 12 were re-listed later, never earlier.
  * A card that cannot make a row is counted and retried, as before.
  * A release page is asked once; after 3 refusals (`BREAK_AFTER`) the run
    stops asking. Exit 5 means archived, some from the list. The 254 releases
    since 11-04 09:31 took 6.9 s. Nothing is bypassed: the list pages load
    normally.
* **The record.**
  * 254 rows archived from their cards, 64 of them naming a TSX symbol.
  * 92 empty symbol lists from 10-26 → 11-04 filled from their cards and
    marked `tickers_repaired`; nothing else changed.
  * Rows before 10-24 are left as collected: day-122's and day-142's replays
    read them. 37 of them carry a card symbol the lead missed.
  * The wire card ("Desk picks on an overnight wire release") goes from 4/9 to
    6/12, three picks the archive had missed. Still a coin flip.
* **What a list row lacks: the body.** The news desk's FULL arm asks for it, is
  refused and sends the title alone, counted, as registered. The HEADLINE arm
  is unchanged. The summary misses a symbol the full lead names on about 1
  release in 30.
* **Not claimed:** any accuracy gain. Day-118/122: the open prices a release.

## Day147 — held for days, the models' reads come true no more often; the record cannot see 1% (rejection #63, council lab item 8, 2026-11-06)

* **The question** (the owner, 11-03: "direction didn't come true"). Held from
  the 09:45 entry to the close three sessions later, against XIU, are the
  models' picks right more often than chance? H = 1 and H = 5 are reported
  beside it.
* **The test.** `PREREGISTER_day147_holds.md` (85d9a54), run once by
  `holds_history.py` (414d24a, committed before it ran). Read
  `AUDIT_day147_holds.md`; summary `data/holds_day147.json`. FMP bars only,
  cached in `.rb-state/holds_day147_cache/`; no model call.
* **The population:** the pooled model picks (`model_picks.pooled_card`'s
  rule), 09-17 → 10-29, 189 picks over 26 sessions. All were scored.
* **UNDERPOWERED at three sessions.**
  * +0.075% a session (net −0.055%), t = 0.17, placebo p = 0.43, halves
    +0.69% and −0.54%, 95 of 189 right.
  * A planted 1.0% shows only at t = 2.50; the smallest detectable effect is
    1.73% a pick.
* **Beside it:**
  * one session: −0.02%, t = −0.09, a powered null;
  * five sessions: +0.74%, t = 1.60, all on the short side (shorts +2.28%,
    longs −0.66%). Below every bar; it would take about 150 sessions to judge;
  * three sessions held against the same day's close: +0.03%, t = 0.30;
  * Claude's first-named picks (24): −0.21% at three sessions, 12 right.
* **So:** nothing changes, and no `hold3` shadow is proposed. Holding does not
  make a read come true.
* **Next lab item: 11, a council veto on Claude's picks** (positions with two
  or more objections against the rest). The votes survive only in the frozen
  reports from 10-26, so it is sized first. Items 9 and 10 wait for the owner;
  6 is parked; 7 waits for a desk to clear a bar (`COUNCIL_LAB.md`).
* **Not claimed:** that any pick, held for any length of time, is right more
  often. Say so plainly when asked.

## Day146 — the owner's three-day-run rule: on from 11-05, NULL on history (rejection #61, owner, 2026-11-04)

The owner, after 11-04's CLS.TO long lost 5.21%: when a stock has gone one way
for three days, "if you give it a short the day after it declined for three
days there is that risk of rebounding … same in the other direction where it's
been pumping for three days and you still say long", because of profit-taking.
* **The test.** `PREREGISTER_day146_runs.md` (4498c81), run by
  `runs_history.py` (ee98ee8, committed before any return). Read
  `AUDIT_day146_runs.md`; summary `data/runs_day146.json`. Cached bars only.
* **NULL, powered.**
  * Following a three-day run (LONG after three rises, SHORT after three falls),
    09:45 → close against XIU: −0.021% a name-day, t = −0.96, placebo
    p = 0.12, over 24,915 name-days. The blocks disagree in sign.
  * Ten years on the TSX: −0.011%. Point-in-time S&P 500: −0.012%.
  * A planted 0.10% shows at t = 4.57.
  * Live picks that followed runs went 28/53 (+0.01%), the rest 88/175.
* **The rule is ON anyway, as registered, because the owner asked for it**
  (`council.SKIP_RUNS = True`, rule `day146-runs`; False restores day-144).
  * `council.stage` records `runs` (`runs.py`): each name's signed run from
    FMP's daily closes, which must end on the prior session (else
    NOT_THE_PRIOR_SESSION).
    * The names covered are the table's plus every nomination.
    * One call each, 20 s cap; a failure is named in `errors['runs']` and
      printed under the picks (`run_note`): a name it could not read stands
      unchecked, never silently.
    * The runs are never sent to the members.
  * **Claude's picks.** A nomination that follows a run is passed over, and
    Claude's next nomination on that side stands (`claude_choice`). If both
    follow runs, that side is empty. A name whose run was not read stands.
  * **The council's own Top 2,** when it is the live one (Claude's picks
    missing), and the counted fallback: remove-only (`runs_remove_only`).
    * The shadow beside Claude's picks keeps the council's own rule.
    * The memory council records no runs, so it is unchanged.
  * **Shown** as "Passed over as following a three-day run (…; not shown to
    raise accuracy on history): …" (`council.run_line`).
  * **Recorded** as `top2run/pick`, a shadow: never sized, never pooled, out
    of the lab. The review scores it as "Passed over (three-day run)".
  * **Judged forward** at 40 sessions with a passed-over pick: the passed-over
    picks against what stood in their place.
* **Splits from 11-05.** The `top2` rows carry
  `day144-claude-leads+day146-runs`. Day-144's comparison and day-140 arm A
  read the same rows, so split them by `prompt_version`.
* **The dry run on 11-02 → 11-04** (sealed councils, live FMP, 0.5–1.8 s):
  * only 11-03 changes. FTS.TO (+0.77%) gives way to BAM.TO (+0.27%), and
    SHOP.TO (−1.18%) to WCP.TO (−1.14%);
  * 11-04's CLS.TO long (one rise after a month's fall) is untouched.
* **Tests.** `tests/conftest.py` runs the suite with the rule off. Tests marked
  `day146` run on the production values (`tests/test_runs_rule.py`,
  `tests/test_runs_history.py`).
* **Not claimed:** any accuracy gain. Say so plainly when asked.

## Day145c — best first: a model's first-named nomination does no better than its second (rejection #60, council lab item 5, 2026-11-04)

* **The test.** `PREREGISTER_day145_best_first.md`, run in one look by
  `best_first.py` (857ff4d, committed before any return). Read
  `AUDIT_day145_best_first.md`; summary `data/best_first_day145.json`; no API
  call.
* **The population.** 90 pairs over 15 sessions (10-14 → 11-03): Claude,
  DeepSeek and Gemini, long and short.
  * The order came from the frozen reports (42) and the reviews (48). They
    agreed on 40 of 40.
  * Every model put its higher confidence first (90 of 90).
* **NULL, powered.**
  * First minus second is +0.20% a pick, t = 0.94, placebo p = 0.18.
  * A planted 1.0% shows at t = 4.75; the smallest detectable effect is
    0.81%.
* **Descriptive:**
  * Claude's first-named picks 17/30 (−0.14%), its second-named 19/30
    (+0.31%): first minus second −0.45% a session, t = −1.68;
  * DeepSeek's first-named +0.95% (t = 2.40 paired), one of six splits and
    below the bar;
  * the confidence gap ranks nothing.
* **So:** "best first" is not a ranking the record can see. Day-144's rule is
  the owner's decision and stays. One pick a day is a size choice with
  nothing to say which pick to keep.
* **Next lab item:** 8, Claude's reads over longer holds (free).

## Day145b — Claude keeps leading, the guardrails stay off; the lab now works on Claude's accuracy (owner, 2026-11-03 evening)

The owner, after 11-03's SHOP short lost: "Keep Claude but I want to increase
accuracy of picks. Council and guardrails didn't do us any favours in the
past."
* **Nothing live changes.** `CLAUDE_LEADS = True`, and `SKIP_MOVERS`,
  `SKIP_WILD` and `VOID_TOP2` stay False (day-144).
  * On 11-03 the guardrails would not have touched either pick:
    * SHOP's normal day was 5.1% against the 5.7% cut;
    * no pick followed a ≥ 1 ATR move;
    * FTS never crossed its wrong-if.
  * On 11-02 they would have removed both.
* **Said plainly to the owner.** None of the 64 registered tests raised the
  hit rate. What the models read is priced by the open (day-117/118/122/125).
  11-03 was 8 of 14 unique positions right: 7 of 8 longs and 1 of 6 shorts,
  with XIU +0.17% after 09:45. The one losing bet, SHORT SHOP.TO, was printed
  seven times.
* **The lab's backlog is re-aimed at Claude's picks** (`COUNCIL_LAB.md` items
  8–10; item 6 is parked):
  * item 5 (day-145, best first) runs first;
  * item 8: Claude's reads over longer holds (free);
  * item 9: the release traded on a US listing before the TSX open. This is
    the one measured signal (day-122's gap, t = 2.7), and it needs the owner
    to trade US pre-market;
  * item 10: Claude's nominations with reasoning switched on. Today it is one
    call with no reasoning (`council.ask_claude_openrouter`, max_tokens
    4000). That needs OpenRouter credit and the owner's yes.
* **OpenRouter credit, read 11-03 22:23 ET** (`/api/v1/credits`, no spend):
  * $30 bought, $22.00 used, so $8.00 left;
  * this week $1.64 over two mornings, about $0.82 a session;
  * the web scout is about $0.085 of that; Claude's calls (desk, nominations,
    ballot, memory-council ballot) are most of the rest;
  * at this rate it runs out in about 10 sessions (~11-17). Without it Claude
    cannot lead, and the council's own Top 2 stands, labelled.
* **Waiting for the owner:**
  * whether they can trade US listings before 09:30;
  * whether to stop the council's ballots, the web scout and the memory
    council, keeping Claude's nominations (they run in the same staging
    step);
  * a top-up, and a budget for item 10.

## Day145 — lab item 5: the counted Top 2 cannot judge one pick a day; "best first" registered on the nominations (council lab, 2026-11-03)

* **Item 5 as written is closed without a test** (counts only, no outcome
  read).
  * The counted Top 2 (`top2count`) filled both slots on 6 of its 16
    sessions.
  * Its slot order survives only in the frozen reports, so it is known for
    one session (11-02, since the 10-25 reset).
  * The printed Top 2 filled both slots on 11 of 18 sessions.
  * That could only see about 2.5–3% a pick. Not a numbered rejection.
* **Re-scoped and registered:** `PREREGISTER_day145_best_first.md`.
  * The question: does each model's first-named nomination beat its
    second-named, per model and side, 10-14 → 11-03?
  * That is 84 scored pairs over 14 sessions now, and 90 over 15 once 11-03
    is scored.
  * The order comes from the frozen report, else the review (day-144's
    sources; they agreed on 34 of 34 sides).
  * Every model put its higher own confidence first (30 of 30 each), so the
    test is also one of each model's own confidence within a side.
* **The bar.**
  * Session-clustered paired t ≥ 3, a sign-flip placebo p < 0.01 (seed 145),
    and both halves positive.
  * A planted 1.0% must show at t ≥ 3.
  * Anything but FIRST_BETTER is rejection #60.
* **Not blind for Claude.** Day-144's replay read its first-named arm. The
  verdict pools all three models, and Claude's arm is descriptive.
* **Why it matters:** day-144's Top 2 takes each side's first-named pick, on
  the assumption that it is Claude's best.
* **Next:** `best_first.py` runs it in the next slot, on the record alone.

## Day143b — the report window swings wider, but it is not a size rule (rejection #59, council lab item 4, 2026-11-02)

* **The test.** `PREREGISTER_day143_report_day.md`, run in one look by
  `report_day.py` (8602c5d, committed before any return). Read
  `AUDIT_day143_report_day.md`; summary `data/report_day143.json`; cache
  `.rb-state/report_day_cache/`.
* **FAIL as registered.**
  * The 150 names' report windows (D0 and D1) swing 1.55× the rest from 09:45
    to the close: 2.24% against 1.45%, among the 80,960 name-days the two live
    rules keep.
  * On the point-in-time S&P 500 the ratio is 2.06×.
  * Not met: the window leans long against XIU (+0.15%, t = 2.81, the
    survivor effect of day-138), and a placebo window 20 sessions earlier
    still reads 1.18×.
  * The planted control was detected.
* **Descriptive:** D1 1.71× against D0 1.40×. 15% of window name-days move
  more than 3% after 09:45, against 4.6%. Every year from 2016 reads
  1.35–2.12× on daily bars.
* **So:** no rule is proposed, and nothing live changes. The bar does not
  move. The owner chose against size rules on 10-30 anyway.
* **Next lab item:** 5, one pick a day (on the record, no API spend).

## Day144 — Claude's picks lead the Top 2; the guardrails come off (owner, 2026-10-30; live 11-02)

The owner: "Claude picks are doing much better than council. I want council to
be led by Claude picks." Then "Claude's best long + short", and "Let's get rid
of these guardrails rules as they may be interfering with our pick
accuracies." Registered before 11-02 (`PREREGISTER_day144_claude_leads.md`).
* **The Top 2** (`council.CLAUDE_LEADS = True`, rule `day144-claude-leads`).
  * It is the first long and the first short in Claude's council nominations
    (`nomination_picks.claude`, best first), with Claude's own confidence,
    reason and "wrong if".
  * The council sits as before. Its vote on each pick prints beside it
    ("Council vote") and cannot replace it.
  * Its own choice prints under the picks, "recorded beside and not a pick".
  * The section is `council.claude_top_two`; `council.top_two` wraps the old
    rule, renamed `council_top_two`.
* **The fallbacks.**
  * Without Claude's nominations (an OpenRouter error or none): the council's
    own Top 2, with `claude_note`.
  * The council did not sit but Claude nominated: Claude's picks "without its
    vote" (`decide`).
* **Off:** `SKIP_MOVERS`, `SKIP_WILD` and `entry_checks.VOID_TOP2` (the 09:46
  void). `brief` passes no prices to the Top 2.
  * The caution line still prints.
  * The open check still says VOID or STILL VALID, and that 09:46 no longer
    drops a pick.
* **The record.**
  * `top2/pick` is Claude's picks.
  * `top2council/pick` is the council's own, a shadow: never sized, never
    pooled, out of the lab's pool. The review scores it as "Council's own
    choice (shadow)".
  * `model_picks.council_rows` gives the council's own picks per session. The
    memory council's box and comparison read it, and the memory council
    itself keeps the council's rule (`claude_leads=False`).
  * Day-140 arm A keeps reading `top2` (now Claude's picks); split it by
    `prompt_version`.
* **Where it shows.**
  * The scoreboard adds "Top 2 led by Claude" and "The council's own choice,
    not a pick" under the Top 2 row once scored (`primary_board.LED_BOARD`).
  * The report subject says "CLAUDE'S TOP 2 ONLY" when no desk is sized.
* **The forward comparison** (`claude_leads.py`, printed in the evening
  review).
  * Per session: Claude-led net minus the council's own net, with 0 for a
    council that chose nothing.
  * Harm check at 20 sessions; decision at 40: t ≥ 3 with a sign-flip placebo
    p < 0.01 and both halves positive, or t ≤ −2 → tell the owner.
  * `--before` replays the rule on the record (descriptive):
    * Claude's first-named picks 24, 58% right, −0.11% gross;
    * the printed Top 2 −0.98%;
    * per session +0.43%, t = 1.02, and +0.13% without 10-15.
* **Tests.** `tests/conftest.py` pins the earlier rules for the suite. Tests
  marked `day144` run on the production values (`tests/test_claude_leads.py`).
* **It depends on OpenRouter.** On a 402 the council's own Top 2 stands,
  labelled. Keep the credit up.
* **Not claimed:** any accuracy gain. Say so plainly when asked.

## Day143 — lab item 3 closed without a test; item 4, a report-day size rule, registered (council lab, 2026-10-30)

* **Item 3 cannot be judged on the record.** It was sized on gaps and ATR
  only, with no outcome read.
  * The open ran ≥ 1 ATR the pick's way on 1 of the record's 189 positions
    (09-17 → 10-29); at ≥ 0.5 ATR, 15 over 8 sessions.
  * History (#42) shows a ≥ 1 ATR gap continuing slightly from the open, the
    opposite of the premise. Closed; not a numbered rejection.
* **Item 4 is registered:** `PREREGISTER_day143_report_day.md`, with the 150
  names pinned in `data/report_day143_names.json`.
  * The question: does a name's report window (D0 and D1 around FMP's date)
    swing ≥ 1.15× wider from 09:45 to the close (FMP 15-minute bars,
    2024-01 → 2026-10-29) than its other days?
  * It counts only name-days the two live rules would not already pass over.
  * It must also show no lean (|t| < 2), a placebo below 1.15 (dates moved 20
    sessions earlier), and the same ratio on the point-in-time S&P 500
    (daily, 2016 →).
* **Next:** `report_day.py` runs it in the next slot, on FMP calls only. A
  PASS goes to the owner as a proposed remove-only switch; a FAIL is
  rejection #59.

## Operating note — OpenRouter: out of credit on 10-29, answering again on 10-30

* **10-30:** Claude's desk, its council ballot and the web scout all came
  through OpenRouter; the council sat with four members at 08:59. Whether the
  credit was topped up is not known here, so keep watching for HTTP 402.
* **What broke on 10-29.** OpenRouter answered HTTP 402 to Claude's council
  ballot and to every web-scout call. Claude's desk had sealed at 09:15, just
  before.
* **What a 402 costs.** Claude sits out the council (on 10-29 it met as
  DeepSeek, Gemini and Jev), and the positions carry no web news. The email,
  the desks and the record are unaffected.
* **The session's fallback ballot is too late on a late morning.** The council
  sat at 09:24 ("no ballot sealed by 09:24 ET"), although the brief says
  09:27. The ballot sealed at 09:26 was not counted. On a 402, answer the
  ballot as soon as `--wait-ballot` prints READY.
* **The trigger fired late** on 10-28 (08:57) and 10-29 (09:09); on 10-30 it
  fired at 08:52 and the flash went out at 08:59.

## Day142 — the news desk asked about the open: NULL (rejection #58, council lab item 2, 2026-10-28/29)

* **The question.** Day-139 asks day-122's prompt (a side "from 09:45 ET to
  the close") and scores open → close against XIU. Does a prompt asking about
  the scored window earn anything from the open?
* **The test.** `PREREGISTER_day142_newsdesk_open_prompt.md` (baf7e8f).
  * The prompt is day-122's with three exact substitutions that move the
    window to the open. It was fixed before any call and got one look.
  * The population: the day-122 releases rebuilt by `news_desk.events`, 420
    events over 63 sessions (07-02 → 10-01), with every body refetched.
  * The bar: day-139's `news_desk._preopen_bar` at seed 142, with a planted
    0.5%.
* **Result: NULL, powered.** Read `AUDIT_day142_newsdesk_open_prompt.md`;
  script `replay_news_open.py`, summary `data/replay_day142_open_prompt.json`.
  * 418 calls: +0.11% a call, 49% right, t = 0.99, placebo p = 0.19; the
    halves +0.06% and +0.16%; net −0.02%.
  * A planted 0.5% shows at t = 4.41. The smallest detectable effect is 0.44%.
  * Day-122's prompt re-asked on the same items reads +0.05%. The paired
    difference is +0.06% (t = 0.46), and 24% of the sides changed.
  * The gap still reads +0.21% (t = 2.48): the open prices the release.
  * The contamination probe missed prices by a median of 48%: not void.
* **So:**
  * day-139 runs on unchanged, byte for byte;
  * no second pre-open arm is proposed;
  * the prompt is not re-worded against this replay.
* **Next lab item:** 3, skipping a pick the open already paid (on the record,
  no API spend).

## Day141 — a stop within reach sorts nothing on the record (rejection #57, council lab, 2026-10-26/27)

* **Why the record.** The 10-26 container reset wiped `.rb-state`, including
  the replay caches, so lab item 1 was registered on the record instead
  (`PREREGISTER_day141_reach_history.md`, cd011b6) and run on 10-27.
* **The test.**
  * The population: the 172 scored desk picks (Claude, DeepSeek, Gemini;
    selected and nominated) of 09-17 → 10-23, with 10-15 left out.
  * KEPT: a pick whose own wrong-if is within one normal day of its 09:45
    entry (`fixpack.gate`). Against the rest.
  * The bar: day-140's arm-A test (`fixpack.arm_a`, seed 141).
* **Result: FAIL, powered.** Read `AUDIT_day141_reach_history.md`; script
  `reach_history.py`, summary `data/reach_day141.json`.
  * 158 picks over 20 sessions. Kept 39 −0.05% (18 right); dropped 119
    +0.12% (62 right).
  * The difference is −0.17%, t = −0.72, placebo p = 0.67, and the halves
    disagree.
  * A planted 1.0% shows at t = 4.17; the smallest detectable effect is 0.92%
    a pick.
* **The backfill's gap was one day.** With 10-15 put back the difference is
  +0.12%, t = 0.32: its 14 picks were all dropped and averaged −2.61%.
* **Nothing else sorts either:** unique positions (t = −0.10), any level
  against none (t = −0.63), each model and each kind.
* **So:**
  * no rule is proposed;
  * day-140 arm A runs on unchanged, forward; do not expect it to pass;
  * the open check's "OUT OF REACH" label stays as a description.
* **Next lab item:** 2, the news desk asked about the open (DeepSeek calls,
  no OpenRouter).

## Day140 — the fix pack, fixed and registered; a council lab every weekday (owner, 2026-10-24)

The owner merged the review's draft (PR #19) and its implementation branch,
then said "Fix it" and "continue creative improvements for council picks
logic every morning". Registered as the rewritten
`PREREGISTER_day140_fixpack.md`, before the first shadow session on 10-26.
* **Arm A (judged): a stop within reach.** Each live Top 2 pick (`top2/pick`)
  is KEPT when its own wrong-if is within `council_flash.REACH_ATR` (1)
  normal day of the 09:45 entry, and DROPPED otherwise (no level, or one out
  of reach). It is judged on kept against dropped picks, never against a
  shadow that scores 0 on the days it stands aside.
* **Arm B (judged, both ways): Round 1 against the discussion.**
  * Round 1 is the frozen tally over the two blind ballots, DeepSeek's and
    Gemini's. Claude and Jev vote after reading Round 1.
  * It is compared with the council's own picks before the pass-over rules.
* **The bar,** for each arm at its 40th qualifying session:
  * t ≥ 3 with a placebo, the halves agreeing, and, for A, 10 or more picks
    in each group;
  * an arm short of the bar runs on to 80 sessions for one final look.
  * Arm A can see only a large effect (about 1.5–1.9% a pick), so the
    history test of the same gate is `COUNCIL_LAB.md` item 1.
* **Recorded, never judged:**
  * two same-side picks in one sector fund;
  * a dated catalyst (earnings within 0–5 sessions; an issuer release in the
    wire window);
  * whether a pick had any level at all. Only 2 of 17 council picks had none.
* **How it runs.**
  * The evening review calls `fixpack.record_session` (decisions only) into
    `data/reviews/fixpack.csv`, which the evening push carries. Outcomes come
    from `data/model_picks.csv`.
  * `python fixpack.py --verdict` gives the decision. Nothing runs in the
    morning.
  * The council's `round1.json` copy can never fail the council.
* **Fixed from the pushed branch:**
  * the sector map's dict entries would have crashed the first gated
    position;
  * its ledgers were in no push list, so every morning's provenance check
    would have read NOT CLEAN;
  * a fixed-timeout morning step;
  * a tie-break that favoured the last-move habit;
  * the live arm read from the raw council, not the record;
  * scoring on a second basis (open → close).
* **Before the test (the backfill of 09-29 → 10-23, period `before`;
  descriptive, never part of it):**
  * of 23 live picks, the 7 with a stop in reach averaged +0.47% (4 right)
    and the 16 without −0.80% (5 right), t = 1.8;
  * 10-15, the day that inspired the reach rule, is in the dropped group.
    Without it the gap is about +0.8%;
  * the discussion changed the picks on 5 of 12 sessions. Its own picks
    averaged 0.00%; the Round-1 picks it replaced averaged −0.52% (5 each);
  * the sector cap never bound.
* **The council lab (`COUNCIL_LAB.md`).** A scheduled task, "RB council
  lab" (`trig_013GZE39BaLVfndpyCcPMGNu`, `CRON_TZ=America/New_York 10 10 * * 1-5`),
  fires into this session at 10:10 ET on weekdays and ends by 11:40.
  * Each weekday it takes one step from the backlog: register, test on
    history, write up.
  * Nothing live changes from the slot. A pass goes to the owner as a
    proposal.
  * No OpenRouter spend without the owner's yes.

## Day139 — the news desk asked before the open, a forward test (owner, 2026-10-24)

The owner said yes to testing day-138b's one idea: ask the news desk before
the open and enter at the open. Registered first
(`PREREGISTER_day139_newsdesk_open.md`, 42efb37).
* **What runs:** `news_desk.py --preopen` at 09:20 (`morning_full.sh`, after
  the memory council, ending by 09:29).
  * It asks Part 6's FULL-arm question with day-122's prompt byte for byte, on
    the releases published by the moment of asking (`events(until=)`).
  * Each call is recorded in `data/news_calls.csv` as arm `preopen`, with
    `asked_at` (a new last column; older rows carry it blank) and prompt
    version `day122-v1+day139-preopen`.
* **The guards:**
  * it refuses at or after 09:30;
  * a call answered at or after 09:30 is dropped (`ANSWERED_AFTER_THE_OPEN`);
  * its failure is not a staging fault, and it has its own named skip branch.
* **The measure** is `w_day`: open → close against XIU, filled by the evening
  `news_desk.py --score`, which scores every arm.
  * The statistic is the mean over calls, with its session-clustered
    (cluster-robust) t (PR #19). With equal calls per session it is the
    session-mean t the replay used.
  * `news_desk.preopen_verdict` (`news_desk.py --verdict`) computes the
    registered decision: the first 40 sessions with a scored call, the sign-flip
    placebo at seed 139, both halves, the cost. The review note at the end of
    the registration pins all of it.
* **Where it shows:**
  * `news_desk.preopen_line` in the full report's and the page's Part 6 (not
    the email);
  * `daily_review.preopen_section` every evening.
* **The bar:**
  * decision at 40 sessions with a call (about 2026-12-18);
  * PASS: t ≥ 3, sign-flip placebo p < 0.01, both halves positive, mean above
    0.13%;
  * a mean ≤ 0 → FAIL; positive but short → run on to 80 sessions.

  The replay's open → close was +0.09%, t = 0.71: do not expect a pass.
* **The dry run** is in `data/dryrun_day139_preopen.json`: 10-23's releases
  with a mocked 09:20 clock and a scratch ledger, run after 42efb37. It
  recorded SHORT SLF.TO 0.60 in 12.1 s, and the scorer filled its `w_day`
  (+1.49%). It is not a record.
* **The question and the measure differ.** The day-122 prompt asks for
  09:45 → close and says the open will price the release; the test scores
  open → close. That is the registered design, kept byte for byte; a prompt
  about the open would be its own registration.
* **The live Routine's text** does not mention the step; `morning_full.sh`
  runs it. `ROUTINE_PROMPT.md` (the repo copy) does.
* **Review instructions** for the owner's Muse bot are in `REVIEW_MUSE.md`.
* **Muse's review (issue #18): four findings.** PR #19 (merged by the owner)
  fixed the first three; this session added the fourth and the pinning.
  * The running line paired a per-call mean with a session-mean t; it could
    read −0.66% with t = +5.67. Now the t tests the printed per-call mean.
  * `news_desk._write` rewrote `data/news_calls.csv` in place under the 09:29
    kill. Now it writes a `.tmp`, fsyncs and replaces. A hard kill leaves the
    old ledger and a stray `.tmp`, which the next write replaces; provenance
    names it until then.
  * Day-138's "673 names with bars" was 738 with bars and 46 without; 673 had
    events. Erratum appended.
  * The dry run left no artifact; now it does.
* **`PREREGISTER_day140_fixpack.md`** was a DRAFT in PR #19; it is registered,
  rewritten, as day-140 above.

## Day138b — the owner's picks spreadsheet: the news desk leads only from the open (owner, 2026-10-24)

The owner sent every pick from 09-24 to 10-23 (307 rows, by source) and read
the news desk as doing better. Descriptive only; read
`AUDIT_day138b_picks_sheet.md`.
* **The sheet's returns.** They are raw and mixed-window.
  * The news desk is scored from the 09:30 open, but it calls at 09:35–09:43.
  * The LATE picks (09-24, 09-28) are scored from an open they came after:
    16 of 18 right.
* **The news desk, from our own `news_calls.csv`:**
  * open → close raw: 57% right, +0.67% (the sheet's number);
  * against XIU: +0.45%;
  * 09:45 → close against XIU (tradable on its call): 47%, +0.10%.

  The gap is the market (+0.2%, it is long-biased) and 09:30–09:45 (+0.35%).
  On the day-122 replay (419 releases) its open → close was +0.09%,
  t = 0.71: noise.
* **No source or combination reaches t = 2** over 19 sessions. Jev forced from
  the open is +0.69%, t = 1.7; the council's Top 2 is 43%.
* **The one testable change.** Ask the news desk before the open and enter at
  the open. `w_day` is already recorded for every call, but nothing is
  proposed without a registration and the owner's decision.

## Day138 — before the news, held a few days: the one pass was the survivor list (rejection #56, owner, 2026-10-22)

The owner, after the Top 2's losing run, asked for new council designs:
* "not retrospective bias";
* a hold of a few days;
* nothing the price has already moved on.

Registered first (`PREREGISTER_day138_events.md`, 4fb0885; amendment 1,
f5f8a9d). Read `AUDIT_day138_events.md`; script `replay_events.py`, summary
`data/replay_day138_events.json`.
* **The designs.** No input is the stock's own past move.
  * E1–E3 enter at the close before a scheduled report and exit at the close
    of D1 + 2 (three to four sessions), on the 150 names, 2012–2026.
  * E1: long every report (the earnings-announcement premium).
  * E2: the side of the name's previous surprise.
  * E3: the side of the peers' surprises already public.
  * E4: DeepSeek's read of an overnight release (day-122's cached answers),
    where the open had not moved its way; held from the open to the close two
    sessions later.
* **Results.**
  * E1: +0.37% a report over the same names' other windows, t = 3.78, all
    four blocks positive: PASS as registered.
  * E2 NULL (t = 1.27); E3 UNDERPOWERED (t = 1.68); E4 UNDERPOWERED
    (n = 133, smallest detectable effect 1.5%).
* **E1 is a survivor artifact** (amendment 1, registered after its verdict and
  before the check).
  * The same rule on the S&P 500 as it stood on each date (27,701 reports,
    delisted names included where FMP serves them) gives +0.01%, t = 0.20.
    A planted 0.50% shows at t = 8.1: NULL.
  * Names still in the index today: +0.15% (t = 2.4). Names since removed:
    −0.65% (t = −4.8). Testing on survivors manufactures the premium.
  * On the TSX list it is largest in 2024–2026 (+0.5% to +1.1% a report).
  * E1's checks after its verdict all held: against non-reporters, on a market
    model, trimmed, and by date quality. Survival explains each one, because
    it sits on the report days.
* **So:** nothing ships, and no forward event council is proposed.
* **Rule: never judge a long-only or event rule on today's list.**
  * `tsx_universe.json` is ranked on the last 20 sessions' trading; history
    on it is survivor history.
  * The check is a point-in-time universe:
    `replay_events.sp500_membership` rebuilds the S&P 500 from FMP's change
    history.
  * Earlier nulls on the list stand; a PASS on it needs this check.

## Day137b — the newest DeepSeek on the replay: no better (rejection #55, owner, 2026-10-21)

The owner asked whether "the new DeepSeek model and FMP in a better way"
could make the picks more accurate. Registered first
(`PREREGISTER_day137b_deepseek41.md`, acbf659) under day-134b's protocol.
* **What was asked.** The DeepSeek account still serves only `deepseek-flash` and
  `deepseek-v4-pro` (v4-pro is the production desk), so the newest release,
  `deepseek/deepseek-v4.1-flash-1017`, was asked through OpenRouter.
* **Result: FAIL.** Not contaminated (all probe answers null); control 4 of 5.
  * 59 sessions, 185 picks: 46.5% right, +0.017% a pick, t = +0.81,
    placebo p = 0.81.
  * Paired against day-117's DeepSeek: +0.145% a session, t = 1.15.
* **Cost:** $0.34. `replay_or_models.py` now takes `--summary`, `--budget`
  and `--registration`, so a new model never overwrites day-134b's results.
* **The one lead left is before the open, not after it.** A model reading an
  overnight release calls the gap it causes (day-122: +0.21% a call,
  t = 2.7), and the TSX open prices it. Only a US-listed twin can be traded
  before 09:30.
  * FMP serves US extended-hours 5-minute bars (`historical-chart/5min` with
    `extended=true`, 04:00–20:00 ET; checked on CLS, 10-21).
  * The wire archive starts 2026-07, so a test now would hold about 75
    interlisted pre-market releases: underpowered for 0.2%.
  * It is the owner's call whether they can and would trade US pre-market.
* **OpenRouter credit is the constraint to watch.** $5.41 of $20 was left
  after this test, and the mornings spend about $0.84 a day: Claude's desk,
  ballot and nominations, the web scout and the memory council. When it runs
  out, those calls fail and the council sits without Claude. Tell the owner
  before it does.

## Day137 — why the council's picks lose; the high-volatility rule (rejections #53, #54; adoption #5; owner, 2026-10-21)

The owner, after the 10-21 Top 2 (SHORT CLS.TO) lost 0.70%: "the council is
not selecting the best picks — identify what it is and try implementing the
enhancements to council picks." Registered first (`PREREGISTER_day137_council.md`,
f7b7040); read `AUDIT_day137_council.md`.
* **Scripts:** `council_audit.py` (live, descriptive) and `council_history.py`
  (the registered test).
* **Summaries:** `data/council_audit_day137.json` and
  `data/council_history_day137.json`.

**10-21's CLS short, concretely.**
* The thesis was 10-20's weakness: CLS fell 3.4% in its first fifteen minutes
  and finished 3.0% behind a sector that rose 2.6%. All four members endorsed
  it.
* CLS opened 4% above its prior close, fell to 425.28 by the 09:45 entry, then
  drifted up with tech to 428.27.
* The sector fund's part was −0.42% and the stock's own part −0.28%.
* No proposer gave a "wrong if", so there was no stop. Its normal day is 7.3%,
  against the morning's 90th percentile of 5.1%.

**What the council selects** (the 12 frozen tables in `reports.sqlite3`, 108
positions):
* **Its choice adds nothing over its own table:** picks −0.30% (8 of 20
  right), the table −0.31%.
* **Agreement gathers on the most visible continuation story:**
  * 85% of picks follow the last move, 85% follow the move against the
    sector, and 70% are big movers;
  * unanimous positions did worst (−1.09%, 6 of 17), but by session that is
    t = −0.55: nothing.
* **The sector decides most results:** the sector fund's part averaged −0.54%
  per pick, the stock's own part −0.15%.

**The registered test** (150 names; FMP 15-minute bars, 2024-01 → 2026-10-02,
09:45 → 16:00; ten years of daily open → close beside it):
* **H1 (#53), following the move against the sector:** −0.044% a name-day,
  t = −2.75, 46.8% right, n = 38,438.
  * It leans toward reversal and grows with the size of the move, but the
    first block is positive and t is above −3. NULL as registered; no rule.
  * Ten years: t = −1.61.
* **H2 (#54), following the sector against XIU:** t = −0.44. Null.
* **H3 (adoption #5), the morning's 15 widest-swinging names:** they swing
  2.46× the rest (sd 3.79% against 1.54%), and a quarter of them move more
  than 3% after 09:45.
  * Leans: following −0.023% (t = −0.47), long +0.073% (t = 1.15). PASS as a
    size rule.

**What changed: `council.SKIP_WILD = True` from the 10-22 morning.** It is
remove-only, as day-135d.
* **The cut.** `council.stage` records `wild` = {pctile 90, atr_pct, names},
  the 90th percentile of ATR % over every name the desks read (the brief's
  rows). It is never sent to the members. If the cut cannot be made,
  `errors['wild']` says so and nothing is passed over.
* **The Top 2.** `top_two` keeps the council's picks minus those on a name at
  or above the cut (`passed_wild`, with `atr_pct` and `wild_cut`).
  * Nothing is added, and a wild name is never the runner-up.
  * A position that is both a big mover and wild is passed over as a big
    mover.
  * rule_version gains `+day137-wild` only for a council that recorded the
    cut.
* **The counted fallback** (`decide` → `counted_wild`) uses the council's
  recorded cut, else one computed from the brief's rows.
* **How it reads:**
  * "Passed over as one of the morning's widest-swinging names (the
    high-volatility rule, day-137): SHORT CLS.TO (a normal day of 7.3%; the
    morning's cut 5.1%)";
  * the flash and report subjects: "a high-volatility name passed over";
  * `passed_head` covers mover, wild and void combinations.
* **The record.** `top2wild/pick` is a shadow: out of the pooled row, the
  scoreboard and the lab. The review scores it as "Passed over (high
  volatility)", and the memory council carries the same cut.
* **On the live record it would have passed over:**
  * SSRM.TO on 10-14 (+1.20%);
  * CLS.TO on 10-15 (−3.61%; the mover rule was not on yet);
  * CLS.TO on 10-21 (−0.70%).

  An anecdote, not evidence.

**Forward, M1 (`daily_review.table_section`).**
* **Every evening the review prints:**
  * the council's picks, before any rule, against every position on that
    morning's table, scored from `data/model_picks.csv`;
  * the running per-session difference, clustered;
  * unanimous positions against the rest.
* **Where it is kept.** Each day's review JSON keeps `council_table`.
  `--backfill-council-tables .rb-state/reports.sqlite3` filled 10-05 → 10-21.
* **At 40 sessions:**
  * t ≤ −2 → tell the owner the council chooses worse than its own table;
  * t ≥ 3 → its choice adds something.
* **Today:** 12 sessions, picks minus table +0.01% (t = 0.05).

**Not claimed:** that any pick is righter. The Top 2 is 9 right of 23 (39%).

## Day136 — Part 2 (biotech) retired; the factor layer and the provenance check work again (owner, 2026-10-19)

The owner: "Let's get rid of the biotech part entirely and focus on fixing the
rest."

**Biotech is retired, not deleted** (Day-90: keep retired research).
* **The switch.** `biotech.RETIRED = True`.
  * `brief` freezes Part 2 as `status: RETIRED`, with no calendar.
  * The email, the full report, the page and the picks-only and late emails
    print nothing for it.
  * The subject reads "Intraday", not "Intraday + Biotech".
  * A publication from before renders as it did (`biotech.retired`).
* **Nothing biotech is staged.**
  * `morning_full.sh` neither builds the universe nor stages the calls; it
    logs "biotech: retired".
  * The factor pool adds no US rows (`status['biotech_retired']`).
  * `preflight` and `readiness` skip its checks.
* **The evening Routine** (`trig_016cq9JeHMTFPEbcCGPC9QZQ`) was updated the
  same night.
  * Gone: the universe build, `--reverify`, the finder and
    `biotech_leans --score`. It scores, reviews, collects the wire and pushes.
  * Its stored prompt no longer carries the DeepSeek key; no remaining step
    needs it.
* **Kept:**
  * every biotech module and its tests;
  * `data/biotech_events.json`;
  * `data/biotech_calls.csv`: 263 calls; 1 of 1 resolved events right
    (+3.9%), and one event resolves nothing.
* **Wording left alone.** The live morning, watchdog and bridge prompts still
  name biotech in passing: STEP 3's description, STEP 9's `git add` and
  STEP 10's Part 2 line.
  * That is wording only; the session reports Part 2 retired.
  * It waits for the next authorised Routine edit, as the debate's did.
  * `ROUTINE_PROMPT.md` and `ROUTINE_FALLBACKS.md` are already updated.

**The factor layer read UNAVAILABLE from 10-14 to 10-19; biotech's rows were
the trigger.**
* **The cause.** Day-134 taught the WRITER (`factor_inputs`) to count the 150
  over TSX rows only. The READER (`deepseek_factors._load_snapshot`) still
  counted every row in the pool: 420, with the 270 US biotech rows.
  * It refused the sealed snapshot: "snapshot coverage differs from saved
    records".
  * Same shape as day-112d and day-133: computed, sealed, then dropped by the
    reader. The day-134 test crossed the writer only.
* **Fixed both ways.**
  * The US rows are gone with biotech.
  * The reader now counts with the writer's own `research_shortlist.tsx_rows`.
  * `test_the_loader_counts_the_150_as_the_writer_does` crosses
    prepare → seal → load. Before the fix it failed with the live message.
* **The proof.** 10-19's real sealed snapshot, re-read with the fixed reader,
  is PARTIAL with 31 of 50 shortlisted names assessed, not UNAVAILABLE.
  * No accuracy is claimed: the factor layer is still the unadopted shadow it
    was.

**Every morning read "provenance NOT CLEAN" (exit 6). Neither cause was work
left off main.**
* **The run's own record files.** At 09:45 the run has written them (the news
  desk's, PEAD's, the wire archive) and pushes them after publishing.
  * `provenance.RUN_RECORDS` lists them, from the `git add` lists in
    `morning.sh` and STEP 9. They print as "record file(s) the run wrote and
    has not pushed yet".
  * Any other uncommitted path still fails, by name.
* **Six reviewed branches.** None is to be merged:
  * day-100's Kimi review;
  * three Codex branches whose extra tests main later removed on purpose;
  * the day-95 dashboard branch;
  * the Kimi EODHD lab notes.

  `provenance.REVIEWED` pins each to the commit it was read at, with the
  reason. A new commit on any of them is audited again. The check now runs in
  1.9 s, not 6.8 s.

**Looked at and left alone.**
* **40 TSX names a morning fail the five-minute history check**
  (`CACHE_PRIOR_SESSION:INCOMPLETE_OR_WRONG_INTERVAL`).
  * They are thin names (FFH, CSU, KXS, CTC-A …). Yahoo leaves out a
    five-minute bar with no trade, so the prior session falls 1–17 bars short
    of its 78-bar grid.
  * Refusing a holed grid is the registered rule (day-98).
  * The names still reach every model through the daily-bar pass
    (day-111b/133; 150 of 150 considered on 10-19). They lack only the
    intraday fields (VWAP, the opening range).
  * Filling a missing bar would be a new data rule; it is not made here.
* **The engine's abstentions** (an uncorroborated book) and **the XIU
  benchmark's UNAVAILABLE** are the guards working.

## Day135d — two same-side chases in a row: big movers do not turn back either; the skip switch is ON and remove-only (rejection #52, adoption #4, owner, 2026-10-16)

The Top 2 followed the day before's big move twice running, on one side each
time:
* 10-15: SHORT CLS and CCO after falls of about 1.5 ATR;
* 10-16: LONG L and WCN after rises of about 2.5 ATR.

The owner lost their two weeks' gains on 10-15 and asked why, and what raises
accuracy. Their reading is that big movers turn back. Registered first
(`PREREGISTER_day135d_breadth.md`, 75e2ecc); read `AUDIT_day135d_breadth.md`.
Scripts: `breadth_reversal.py` and `chase_audit.py`.

**The registered test: NULL, powered (#52).**
* **The population.** After a broad day (breadth in the top decile of the
  prior 250 sessions: 266 sessions, 2017–2026), the movers' next session is:
  * +0.023% raw, t = 0.26, placebo p = 0.80;
  * +0.011% against XIU.
* **Power.** A planted −0.30% shows at t = −3.41.
* **Splits.** Up and down days both read null, and so does the market itself
  (+0.017%, t = 0.29).
* **So:** no fade rule, and (day-132) no chase rule.

**Where the habit enters** (live, 10-05 → 10-16, descriptive).
`chase_audit.py`:
* **By stage,** against a random name and side:
  * desk selections follow a ≥ 1 ATR move 50% of the time (5.9×);
  * nominations 61% (3.9×);
  * the council's Top 2 80%, 12 of 15 (8.5×), with no fades.
* **The council narrows it.** On 10-16: table 4 of 11, consensus 2 of 3, picks
  2 of 2.
* **Same-side pairs** happened only on 10-15 and 10-16, right after the
  broadest sessions (25–35% of the list moved big). The most striking movers
  move together.
* **10-16 itself:** the longs were under water at noon (L +0.07%, WCN −0.72%)
  and finished +0.88% and +0.67% on the record. Shorting 10-15's names again
  would have won (HUT −10%). It is a coin flip with a wide swing.

**What changed:** `council.SKIP_MOVERS = True` from the 10-19 morning, and the
rule is REMOVE-ONLY.
* **Why.** The owner asked twice for picks that do not carry the last day's
  move into the next. Day-135c's R2 is the tested rule that does it.
* **Remove-only** (owner, 10-16: "learn from today's and yesterday's
  trades").
  * The Top 2 is the council's picks minus the big movers. Nothing is added.
  * As first built, the rule refilled an emptied slot from the next agreed
    position. On 10-16 that made SHORT CVE.TO a pick, and it lost 1.39%.
  * A rule meant to cut risk must not add a trade. The next agreed non-mover
    is now only the labelled runner-up ("agreed, ranked below the picks"), as
    below a pick void at 09:46.
* **The record label.** rule_version gains `+day135c-movers` only for a council
  that recorded `moves`; one sealed before 10-15 keeps its old label.
* **What it does on the two days** (dry runs on the sealed councils):
  * 10-15: nothing to act on. CLS and CCO are passed over; HUT and EFR are
    movers too, so neither can stand as runner-up;
  * 10-16: no council pick. L and WCN are passed over; SHORT CVE.TO is the
    runner-up, never a pick (it lost 1.39%).

  It narrows the swing; it never makes a pick right.
* **How it reads.**
  * The flash: "big movers passed over — nothing to act on", or "— no council
    pick · runner-up, …".
  * The hero and the table: "The council's picks were the last session's big
    movers, passed over — …". `council.passed_head` writes it, singular or
    plural, and names a pick void at 09:46.
  * The 09:31 open check and the noon check: "no council pick · runner-up …";
    the open check adds a line saying the runner-up is not a pick.
  * The report subject: "⛔ NO COUNCIL PICK — big movers passed over".
* **Setting it to False** restores the frozen day-124 rule.
* **The counted fallback is covered now.** On a morning the council does not
  sit, `council.decide` applies the same remove-only rule to the counted
  picks (`counted_movers`).
  * The moves are the council's recorded ones, else the brief's
    (`brief_moves`).
  * Every counted pick carries its move, so the caution line reaches it.
  * Without moves it prints "The big-mover rule (day-135c) could not be
    applied: …".
  * The `top2count` shadow is unchanged.

**The two days, by rule** (gross, 09:45 → close; two days are an anecdote):

| Rule | Trades | Sum |
|---|---:|---:|
| the Top 2 as printed | 4 | −6.24% |
| the same picks, out at noon (the lab) | 4 | −5.13% |
| one pick per side (R1) | 2 | −2.73% |
| skip big movers, refilled (as first built) | 1 | −1.39% |
| **skip big movers, remove-only (now)** | **0** | **0** |

* **Each day "teaches" the opposite.** On 10-15, fading the fall would have
  won. On 10-16, following the rise won by the close. The ten-year tests say
  neither has an edge (day-132, day-135c, day-135d).
* **The one constant:** both days held two big movers on one side. That is
  what the rule removes.
* **The memory council,** shown the past outcomes, still chased on both days.

**Accuracy, said plainly to the owner:** 52 registered tests, none raising the
hit rate. The Top 2 is 7/19 (37%), −0.63% a pick after costs. The levers left
are loss size:
* skip big movers (on, remove-only);
* don't stack same-side picks (they correlate 0.25 on 1% market days, about
  29% more swing);
* the noon exit;
* size.

## Day135c — the last session's big movers: a caution always, a skip switch for the owner (rejection #51 for R1, owner, 2026-10-15)

The owner asked what stops "today's type of insane wipeouts", and for a
predictor that does not carry the last day's pattern into the next "unless
it's a recovery". Day-132 had already measured direction (chasing and fading
are both null), so two SIZE rules were registered first
(`PREREGISTER_day135c_risk.md`, 00eeb8d). Read `AUDIT_day135c_risk.md`;
script `risk_rules.py`, summary `data/risk_day135c.json`.

**The registered results** (150 names, 2016–2026, daily open → close):
* **R1, one position per side: FAIL (#51).** Two same-side picks swing 1.13×
  a long/short pair, below the 1.15 bar. The day-135 direction warning stays,
  as display only.
* **R2, skip a name that moved ≥ 1 ATR in the last session: PASS.**
  * The next session swings 1.24× wider (sd 2.67% against 2.15%,
    n = 49,295).
  * It leans neither way: −0.005%, t = −0.24; a planted 0.10% shows at
    t = 4.48.

**Descriptive, after the verdicts:**
* It is the same name after its own move (median within-name ratio 1.21), and
  it holds in every year.
* A recovery is no better. After a fall of ≥ 1 ATR the next session is
  +0.009% (t = 0.25); after ≥ 2 ATR, −0.15%.
* The live Top 2: 10 of 13 picks since 10-05 sat on big movers, and all 10
  FOLLOWED the move.

**What ships:**
* **The caution, always on and display only** (`top_picks.mover_line`):
  * the line reads "⚠ The last session's big movers: SHORT CLS.TO follows a
    fall of 1.5 normal days …", or "bets on a bounce" / "bets on a reversal";
  * it sits under the picks in every Top 2 table, in the email and flash
    heroes (`email_render.mover_html`) and above the page's table;
  * only picks trigger it, never the runner-up.
* **The switch, `council.SKIP_MOVERS`.** It was built OFF; the owner's request
  switched it ON on 10-16 (day-135d). On:
  * `council.top_two` keeps the frozen rule's picks minus the big movers and
    adds nothing (remove-only since day-135d; as first built it refilled an
    emptied slot from the next agreed positions). The moves are
    `council.json`'s `moves`, copied from the brief's rows in `stage`. A day
    with no picks stays a day with no picks;
  * a big mover is never the runner-up;
  * the passed-over positions print as "Passed over as the last session's big
    movers …";
  * they are recorded as `top2mover/pick`: a shadow, out of the pooled row,
    the lab and the scoreboard, and its own section in the review;
  * rule_version gains `+day135c-movers`, and E1 still applies;
  * `council_memory` carries the same moves and switch.
* **A council sealed before day-135c** has no `moves`, so nothing is passed
  over.
* **The dry run on 10-15's sealed council.** Off, the picks are unchanged and
  both cautions print. On, nothing is left to act on: CLS and CCO are passed
  over, and HUT and EFR, movers too, cannot stand as runner-up.

**Not claimed:** no pick is righter. The switch removes the names that swing
widest the next day; on a day like 10-15 (52 of 150 big movers) it can empty
the Top 2.

## Day135b — holding for weeks after earnings or rating changes: no edge since 2012 (rejection #50, owner, 2026-10-15)

The owner asked whether a hold of a couple of weeks after company events
(earnings surprises, reports, rating changes) could carry the edge the
09:45 → close window does not. Registered first
(`PREREGISTER_day135_weeks.md`, 3e0e8bc); read `AUDIT_day135_weeks.md`;
script `replay_weeks.py` (raw FMP data cached in `.rb-state/weeks_cache`,
summary `data/replay_day135_weeks.json`).

**The test.**
* The 150 TSX names, 2001–2026, market-adjusted.
* Entry at the first close after the event is public; H = 10 primary, 5 and
  20 secondary.
* Four signals: W1 the EPS surprise against consensus, W2 the reaction, W3
  both agreeing, W4 an analyst rating change.

**Registered results at H = 10:**
* W1: +0.33%, t = 3.54, placebo p = 0.000. DRIFT as registered.
* W2: +0.06%, t = 0.42. NULL.
* W3: +0.39%, t = 2.51. NULL.
* W4: −0.01%, t = −0.05. UNDERPOWERED (smallest detectable effect 0.83%;
  ratings exist for 87 names from 2012).

**W1's pass is a data artifact.**
* Its gain sits in the two sessions after entry.
* FMP's report date is EARLY for 36% of reports since 2012 (47.5% before),
  judged by where each report's volume spike falls (`volume_peak`). So the
  replay often entered with the surprise in hand before the market reacted.
* On reports whose date the volume confirms, W1 since 2012 is +0.019%
  (t = 0.13).
* Before 2012 it was +0.58% (t = 3.29): Canada's old drift (Chudek et al.,
  1994–2009), since arbitraged away (Martineau 2022), with survivorship
  leaning the same way.

**So:**
* **Holding for weeks does not rescue the edge.** A TSX-150 surprise is priced
  within about two sessions, and since 2012 nothing follows.
* **Never backtest an earnings strategy on FMP's historical report dates.**
  A third are early, and they manufacture look-ahead. A real test needs the
  issuer's own timestamps (the newswire archive, from 2026-07 only).
* **No forward desk was built.** The registered one was tied to a DRIFT that
  turned out to be an artifact; building it is the owner's call.
* **The macro split shows nothing:** XIU above or below its 50-session average
  gives +0.31% against +0.38%.

## Day135 — after 10-15's two losing shorts: the emails stop looking safer than they are (owner, 2026-10-15)

**What happened.** The council's Top 2 was SHORT CLS.TO and SHORT CCO.TO, 4 of 4 each.
* Both lost when the market turned up after the open. From the 09:45 entry to 11:10 they were −1.1% and −3.3% for the short. Over the same span XIU rose 0.9% and URNM 3.0%.
* Every other short the system named lost too (HUT, the SHOP gap short, Jev's EFR).
* The owner: "You failed me entirely today."

**What changed.** Three display failures were mine, and the owner said yes to all three fixes. None changes a pick, a size, a record or a registered rule. None makes a pick more likely to be right.

**1. A stop out of reach is no stop.** The 09:31 open check said STILL VALID twice, and it could say nothing else.
* The "wrong if" levels came from the prior session's chart. They sat 12.0% and 7.9% above the 09:31 price: 1.8 and 2.0 normal days (ATR) away.
* `council_flash.reach` gives the distance in % and in ATR. `atr_map` reads the ATR from today's brief; with no brief, the distance prints with no reach call.
* More than `REACH_ATR` (1 normal day) is OUT OF REACH, not a usable stop, and the subject reads "… STILL VALID, stop out of reach".
* The open's own move prints in normal days, with "Already moved at the open, before any entry: …". A move already made is a reason in neither direction (day-132).
* E1's verdict is unchanged.

**2. Two picks on one side are one bet.** The exposure line named two sectors and hid the shared exposure.
* `top_picks.direction_line`: when both Top 2 picks share a side, "⚠ Both picks are SHORT, so they share one exposure: the market's direction …". When they also share a sector fund it adds "one bet written twice".
* **Where it shows:**
  * right under the picks in every Top 2 table (flash, report, picks-only, late);
  * in the heroes of the flash, open check, report email and noon email;
  * above the page's table.
* A runner-up or single-model pointer is never a pick and never triggers it.
* Every '⚠ ' line in an email now renders as a bordered caution (`email_render.caution_html`), the existing shared-exposure lines included.

**3. Uranium is not oil.** `exposure.INDUSTRY_ETF['Uranium']` was XEG.TO.
* **The evidence.** Over the prior year the ten uranium names correlated −0.08 to +0.04 with XEG.TO, against 0.56–0.90 with URNM (URA 0.53–0.88). There is no date shift: XEG.TO and USO correlate 0.66 on the same day.
* **The fund.** It is URNM now. HURA.TO had traded 5,272 shares by 11:42 on 10-15, too thin to quote at 09:31. URNM is in USD, so a day's CAD/USD move sits inside its figure.
* **Who reads it:** the exposure line, the open and noon checks, the execution lab's hedge and the memory council's exposure lines.
* **The lab** fills blanks only, so earlier uranium rows keep their XEG.TO hedge. Each row names its fund (`etf`).

**Loose maps, left alone.** The same audit ran over all 150 names. These are unchanged; that is the owner's call.
* The telecoms (BCE, T, RCI-B, CCA, QBR-B) fall to XIU.TO and track it at −0.12 to 0.16.
* TRI, WCN and GFL track ZIN.TO at −0.02 to 0.14.
* MX tracks XMA.TO at 0.01.
* Canadian energy tracked XIU.TO at about 0 that year: an index fund is not a stand-in for a sector.

**Not claimed:** that any of this makes a pick right. Before 10-15 the Top 2 was 7/17 (41%), and every source's range contains 50%.

## Day134b — other OpenRouter models on the replay: no better (rejection #49, owner, 2026-10-14)

The owner's research named "Sonnet 3.5" and "DeepSeek R1". Registered first
(`PREREGISTER_day134_models.md`, ca9648f); read `AUDIT_day134_models.md`;
script `replay_or_models.py`.
* **What was asked.** Claude 3.5 Sonnet is retired on OpenRouter, so its 2026
  line, Sonnet 5.5, was asked, along with DeepSeek R1-0528. Each got the
  production desk question through `O.rank` with an OpenRouter client
  (`ORClient`), on the 59 day-117 sessions, judged on the day-117 bar.
* **Neither is contaminated:** both gave no 2026 closing prices.
* **R1-0528.** The control passed 5/5. Then FAIL: 207 picks, 48.8%, −0.02%,
  t = −0.14, placebo p = 0.61, MDE80 0.27%. Paired against DeepSeek, +0.07%
  (t = 0.66).
* **Sonnet 5.5.** The control failed (1/5), and it abstained on all 59
  sessions.
* **Nothing changes.** A model passing this bar would start as a forward shadow
  desk. Spent $4.26; about $10 of OpenRouter credit remains, so tell the owner
  before more studies.

## Day134 — the desks pick from the 150 most-traded TSX equities (owner, 2026-10-14)

The owner said "go ahead with the 150". Registered first as the day-134
amendment to `PREREGISTER_day101_tsx_expansion.md` (d06694e). The day-101 rule
is unchanged:
* common shares and REIT units;
* median close × volume over the prior 20 sessions of at least C$10M;
* the top 150, one class per issuer.

**Why day-101 never ran.** Its builder (`prepare_tsx_universe.py`) wanted
TMX's directory to say "common", and it never does. In tonight's diagnostic
450 of the 500 discovery issuers failed that test (RY, TD, ENB …), 33 failed
the join, and 2 REITs survived. Nothing staged it, so every morning used the
117-name legacy roster.

**What changed (sources and wiring, not the rule).**
* **Common shares by convergent evidence:**
  * TMX's issuer file (an operating company, not a fund, ETF, CDR or SPAC);
  * its current exact directory instrument, at the root or the root plus one
    class letter;
  * FMP's TSX screener listing that ticker as not an ETF, not a fund, and
    actively trading.

  The rule is `TMX_OPERATING_ISSUER+FMP_EQUITY` (`fmp_equities`,
  `resolve_tmx_instruments(fmp=)`). Partnership and income-trust units (BIP.UN,
  BEP.UN) stay out; REITs keep their rule.
* **The join:** the directory files class-share issuers under their first class
  (BBD.A, TECK.A, ACO.X). Names fold accents and trailing corporate forms
  (`_name_key`).
* **Industry and sector** come from FMP's screener when TMX has none.
* **Liquidity receipts** come from FMP daily bars (`fetch_daily_fmp`;
  `tsx_universe._fmp_liquidity`). The receipt URL has no query, because the key
  travels there; the parameters are kept beside it. Calls are paced to 10 a
  second.
* **Staging:** `morning_full.sh` runs the builder before the pool
  (`slice 180`). A failure, or a list no larger than the roster, keeps the
  legacy roster, labelled.
* **The factor layer's shortlist** counts TSX rows only
  (`research_shortlist.tsx_rows`). The 260 US biotech rows had made a valid pool
  read as oversized, which would have emptied it.
* **The sector map** gained 381 FMP entries, covering all 150 names. Its
  `captured` date still sets expiry.

**Dry run tonight** (isolated diagnostic, engineering only):
* the list: READY, 150 names in 51 s; 494 instruments passed identity and 166
  passed the floor;
* against the roster: 102 kept and 48 new (CLS, ATRL, DSG, GFL, CCL-B, DOO,
  WFG, KXS, NXE, OVV …). The 15 that leave:
  * under C$10M a day, or ranked below 150 (BIR, DIR-UN, FCR-UN, GRT-UN, MRE,
    SRU-UN, TSU, ELF, BYD, CCA, DFY);
  * partnership units (BIP-UN, BEP-UN);
  * not discovered (ARX, TC);
* the pool: 134 s of its 240 s expanded budget; all 150 got daily indicators
  and 115 got full five-minute data;
* the models: all 150 reached the desks. The factor shortlist held 50. Jev
  answered on 150 names in 1.3 s, without headlines; a morning's headlines may
  send it down to its CSV step.

**Not claimed:** no accuracy gain. More names are more choices, not more
signal (day-117). The 120-session evaluation in the registration is unchanged.

## Day133 — the models saw 75–91 of 116 TSX names; a time stamp dropped the rest (owner, 2026-10-14)

The owner asked how many stocks the models and the council pick from, and to
widen it, even a little.

**The funnel on 10-14:**
* 117 TSX names on the roster (`factor_pool_policy.TICKERS`);
* 116 with every field a desk needs (RSI, MACD, relative volume, last), on
  every morning since 09-29;
* 83 reached the models (`claude_brief.json` `considered`): 75–91 a day;
* 15 positions on the council's table (capped at 16), from the desks' picks
  and nominations.

**Why only 83: day-111b's daily-bar pass stamped its rows with the job's
clock.**
* A name the five-minute panel missed got its indicators from daily bars,
  dated `now` (08:52), with a "previous_completed_session" label.
* `factor_inputs` requires exactly the prior session's close for that label,
  so it refused every such row (`STALE_OR_WRONG_PREVIOUS_SESSION_TECHNICALS`)
  and emptied its technicals. The rows also lacked `technical_provenance`,
  which the same check requires; the stamp error hid that.
* 25–41 names a day were lost, mostly the same ones: CSU, FFH, SLF, TC, ONEX,
  the class shares (BBD-B, CTC-A, EMP-A) and the trusts (BIP-UN, CAR-UN …).
* Day-111b's "usable 38 → 116" was counted in the pool file, the one place
  BEFORE the check. Same shape as day-112d: computed, written, dropped by the
  reader.

**The fix: the population changes, nothing else does.**
* `daily_technicals.from_series` returns `daily_last_session` (bookkeeping,
  stripped by `model_fields`); `from_yahoo` returns `input_sha256`, the hash
  of the exact daily bars.
* The daily pass stamps a daily-only row with that session's exchange close
  (`daily_technicals.session_close`) and writes its provenance
  (`COMPUTATION = 'daily_technicals.from_series.day111b'`).
* A last bar that is not the prior session still fails closed as stale. A row
  without its session or digest is named in `daily_errors` and never stamped
  with the clock.
* Tests cross the real seam: pool file → `build_from_state` →
  `usable_candidates` (`tests/test_pool_widening.py`).

**Dry run on 10-14's pool** (scratch copy, the 34 names' daily bars refetched
as of 08:52):
* the models would have seen 116 names, not 83; ARX.TO still fails (a new
  listing, too little history);
* the brief payload grows from 81k to 100k characters;
* Jev answered on all 116 names in 1.3 s at its first input step (rows), with
  no trim;
* FMP context covers every name the models see (~30 s for 83, so ~42 s for
  116), so `morning_full.sh` gives it `slice 90 420` instead of 60.

**Not changed, and why.**
* **The 264 US biotech rows** in the same pool file fail the same check (the
  snapshot's build time, no provenance), so no desk has ever been asked about
  one. Making them pass would add ~260 US names to the TSX desks. The owner
  said "leave the biotech as is"; it is their call.
* **The roster.** 117 names; day-101's registered expansion
  (`tsx_universe.py`, target 150, C$10M median daily value) is never staged
  (no `tsx_universe.json`), so every morning logs LEGACY_RESEARCH_FALLBACK.
  Widening the roster is the next lever.
* **No accuracy claim.** More names are more choices, not more signal
  (day-117); the 40-session review reads the record as it is.

## Day132c — the owner's improvements after day-132b, in phases (owner, 2026-10-14)

The owner said: do all of them, leave the biotech table as it is, and work in
phases.

**Phase 1: the scoreboard shows what trading the picks costs.**
* **The cost.** `primary_board.COST_PER_PICK_PCT = 0.13` is MEASURED (day-132b).
  * It is the median 09:46 entry spread on 54 sized legs, 9.2 bps, plus 0.02%
    commission a side.
  * The range runs from 0.07% (a limit at the mid, exiting in the closing
    auction) to 0.19% (crossing both ways).
  * A same-day short pays no borrow.
* **The net column.** Every row carries `net_mean_pct` (gross − 0.13), frozen
  with the publication. The email, the full report and the page print a "Net
  of costs" column. A publication from before it renders exactly as it did.
* **The pooled row.** "All model picks together (each name, side and day
  once)" (`model_picks.pooled_card`, `POOLED_BOARD`):
  * kinds: selected, forced, nominated, pick and final;
  * left out: late picks, the engine and the shadows (top2count, top2memory,
    top2runner);
  * the first scored row per (session, ticker, side).

  On 10-14 it read 32/75 (43%), −0.16% gross, −0.29% net.
* **Only the display changes.** The gross yardstick, the records and the
  scorer are unchanged.

**Phase 2: Part 5, the debate, is retired** (amendment to
`PREREGISTER_day119_debate.md`).
* **Why.** It failed its own 59-session replay (21/43), was the weakest live
  row (2/8, −0.65%), and was mistaken for the four-model council.
* **What stops.**
  * `morning_full.sh` no longer stages it; it logs "debate: retired".
  * `brief.py` freezes `debate: None`.
  * `primary_board.LEADERBOARD` drops `debate_final`.
  * `ROUTINE_PROMPT.md` no longer asks for Part 5. The live morning Routine's
    text still names it in STEPs 3 and 10; that is wording only (the session
    reports it absent), left until the next authorized Routine edit rather
    than re-pasting the whole prompt with its live keys.
* **What is kept.** `debate.py`, its tests and every recorded `debate/final`
  row. An older publication still renders its Part 5.
* **The news desk stays "Part 6",** so past emails and notes keep their
  names.

**Phase 3: a model asked after the open is no better (rejection #48).**
Registered first (`PREREGISTER_day132c_after_open.md`, d9d4c05); read
`AUDIT_day132c_after_open.md`; script `replay_after_open.py`.
* **Setup.** 59 replay sessions, DeepSeek v4-pro, the nomination question.
  Arm A is asked before the open. Arm B is asked at 10:00 with each name's
  `open30`: gap, move, move against XIU, relative volume, VWAP distance and
  range position.
* **Control.** It passed with the plant only in `open30` (4/5, then 5/5).
* **Result.** Arm B, 10:00 → close: +0.05% against XIU, t = 0.44; placebo
  p = 0.26. A planted 0.5% shows at t = 4.17: a powered FAIL.
* **Descriptive.** Arm A −0.04%; B − A +0.07% (t = 0.45). Arm B followed the
  first thirty minutes 88% of the time, no better than the mechanical rule
  (+0.15%, t = 1.31).
* **So:** the outside read's "react to the open" fails its powered test, and
  no 10:00 desk is proposed. The live "DeepSeek late" 5/8 was two days.
* **Unchanged:** the biotech table, at the owner's request.

**After the phases: the review's sector row is never a lesson.** "Its sector
moved its way" is measured over 09:45 → close, the trade itself, so it is part
of the result.
* It read t = 4.0 over 10 days on 10-14, and at 20 days the evening job would
  have reported it as a LESSON.
* It now prints "same window as the result, never a lesson"
  (`daily_review.SAME_WINDOW`).
* Only questions answered by the 09:45 entry can become one. The counts are
  unchanged, and nothing else moves.

**The fallback emails carry the scoreboard too.** The picks-only and late
emails printed picks with no record, against day-122c's rule, so the net column
would have been missing on any morning the fallback ran.
* Both now end Part 1 with `email_render.live_scoreboard()`: the same cards,
  wire and pooled rows and table, read from `data/model_picks.csv` (0.4 s, no
  network).
* A failure prints "Unavailable today (<error>)" and never stops the email.

## Day132b — an outside read of the scoreboard, tested (owner, 2026-10-14)

The owner pasted an outside read of the board. Registered first
(`PREREGISTER_day132b_feedback.md`, 82ac6f2); read
`AUDIT_day132b_feedback.md`; script `feedback_review.py`.

* **Right: costs.** Gross is zero, so net is a slow bleed.
  * Pooled unique picks −0.15%, t = −0.88.
  * Median 09:46 entry spread 9.2 bps; a round trip costs 0.07–0.19%.
  * A same-day short pays no borrow.
* **Right: sample size.** The MDE is 0.33% per pick at 60 sessions; a 0.1%
  edge needs about 760 sessions.
* **Not supported: "the debate destroys signal".** The 25% row is Part 5's
  debate, not the council. On its sessions the council's Top 2 (+0.02%) is at
  or above every desk.
* **Not supported: "take the highest-conviction pick".** On 479 replay picks
  the top-confidence pick did 0.20% worse than the rest. T1 was
  UNDERPOWERED, with the estimate on the wrong side; rank correlation −0.02.
* **Not supported: "react to the open".** "DeepSeek late" is 8 picks on 2
  sessions; the wire row is −0.14%; every registered test of the open is
  null.
* **Biotech** can only be judged forward (a replay is contaminated): 1 of 31
  events has resolved.

Nothing changed; the owner decides what is proposed.

## Day132 — the picks chase yesterday's movers; it is not look-ahead, and it neither helps nor hurts (owner, 2026-10-14)

The owner saw the 10-14 Top 2 and asked whether it is "look-backward bias":
SHORT SSRM.TO after −1.62 ATR on 10-13, and LONG CNQ.TO after +1.95 ATR to
its 52-week high. Registered first in `PREREGISTER_day132_chasing.md`
(d63a3f5); read `AUDIT_day132_chasing.md`.

* **No look-ahead.** The inputs describe the prior session (`data_dates`).
  The council sat 08:57–08:59, and the record scores from the 09:45 bar.
* **A measured selection habit.** A pick CHASES when it continues a ≥ 1 ATR
  prior move (day-120b's definition).
  * 45% of the models' picks chase, against a 5.7% base: 7.9× chance.
  * The council's Top 2 is 9.5×; every pick on 10-13 and 10-14 chased.
  * The engine is 1.7×.
* **Rejection #47, a POWERED NULL** (`replay_chasing.py`, FMP 15-minute
  bars).
  * 10,332 moves of ≥ 1 ATR in the pool, 2024-01 → 2026-10.
  * 09:45 → close continuation against XIU: −0.013%, t = −0.44; placebo
    p = 0.47.
  * A planted 0.10% shows at t = 3.39.
  * Nothing overnight, at ≥ 2 ATR, on report days, on the name's own moves,
    or after a further gap at the open.
* **So:** a chasing pick is a coin flip like any other, and "it already
  moved" is a reason in neither direction.
  * As registered, nothing changes: no flag, no filter, no prompt edit.
  * Do not build momentum or fade rules on yesterday's move without new data.

## Day131 — a desk that picks nothing shows its model's nominations (owner, 2026-10-13)

The owner saw Claude's and DeepSeek's desks print "No pick today" again and
asked whether it hurts the picks and the council. Registered as amendment 2
in `PREREGISTER_day129_nominations.md` (eb20757) before any code.

**Measured first.**
* **How often they pick.** Claude's desk (stateless since 10-06) has selected
  nothing on all 5 live mornings; DeepSeek nothing on 10-09 or 10-13. Both
  return valid, empty lists and give no reason. Claude made 0 research calls.
* **The council is not starved.** 10-13, the first live morning with
  nominations: 11 positions, and both picks (LONG ATZ.TO, SHORT CCA.TO) were
  Claude's nominations. Both models voted on every position.
* **Their own confidence.** Claude rated its forced nominations 0.35–0.42 —
  below a coin flip — and DeepSeek 0.50–0.55. The council (DeepSeek
  included) opposed all four of DeepSeek's.
* **Nothing measurable is lost.** Their selections so far are coin flips
  (5/9, 10/26), and day-117 found the inputs carry no edge.
* Do NOT re-word the desk prompts to force picks (day-127/128). The
  nominations are the forced answer, and the owner chose them on day-129.

**What ships.**
* **On a no-pick day the desk shows its nominations.** A desk with no SELECTED
  leg prints its model's nominations under "No pick today" in the email and on
  the page:
  * side, ticker, its own confidence and "wrong if";
  * what the council did with each (`council.nominee_rows`).

  They are labelled forced, not a selection, not sized.
* **`council.json` keeps `nomination_picks`.** Each nomination keeps its
  confidence, reason, "wrong if" and basis. The `nominations` ticker lists are
  unchanged.
* **Every nomination is recorded as `<model>/nominated`.** That is all three
  models, every day, from 10-14.
  * It is scored by the same scorer.
  * It is shown as "<Model> (nominated, forced)" once scored rows exist
    (`primary_board.NOMINATED_BOARD`).
  * The review scores it as "Nominated (forced)", kept out of the lessons;
    the lab's pool leaves it out.
  * It is never sized, never pooled, and never in the counted Top 2.
* **The council's own splits only.** The council section printed the counted
  rule's split list ("The models took opposite sides of: ATZ.TO — left out")
  on the morning the council PICKED LONG ATZ.TO. It now names only the
  council's own splits (both sides agreed, neither taken).

No decision is attached; the 40-session review reads the nominations beside
the selections. Nothing here is claimed to make a pick more accurate.

## Day130 — learning from the record: an execution lab, a noon exit, eight tests (owner, 2026-10-11)

The owner asked for the week's picks to be backtested and learnt from, and for
new ways to improve the picks and the council without breaking anything.
Registered first in `PREREGISTER_day130_learning.md`; read
`AUDIT_day130_learning.md`.

**Last week:** Top 2 went 3/7 at −0.17% per pick. The losers were sector bets:
SHORT CVE.TO (oil) twice and LONG CCO.TO (uranium).

**Eight registered tests; one passed.**
* **H3, the noon exit, passed.** On 379 replay picks, closing at 12:00 ET was
  no worse than holding to 15:55 (+0.08%) and swung 15% less. It is shown
  (`execution_lab.NOON_NOTE`, one line under the council's picks) and never
  applied to the record.
* **Failed:**
  * H1, a weekly-reversal sleeve: gross +0.03% per week, net −0.37%;
  * H2, the sector-ETF hedge: the swing falls, but the mean is worse on the
    replay;
  * H5, intraday momentum: +0.0002% over 6,511 name-days;
  * H6, intraday drift: it is up, not down;
  * H7, a learnt pick filter: AUC 0.44;
  * H8, 1/ATR sizing: −11.7% swing against a 15% bar;
  * the ATR stops and holding overnight: worse.
* **H4, live intraday news,** cannot be tested: 37 releases on pool names in
  three months.

Public pre-open information does not predict 09:45 → close in this pool (as
day-117 found). Do not rebuild the failed ideas without new data.

**The execution lab (`execution_lab.py`).**
* **What it does.** Each evening, `daily_review.py` (already in the 16:20 job,
  so no Routine change) measures every scored pick under ten rules: the open
  entry, the noon exit, the "wrong if" and ATR stops, the sector-ETF hedge
  (β over 40 prior sessions), and holds of 1, 3 and 5 sessions.
* **Where it writes.** `data/reviews/execution_lab.csv`, which the evening
  push already carries. The comparison is appended to the review.
* **What it never does.** It fills blanks only, never rewrites a cell, and
  never touches a pick, a size or `data/model_picks.csv`.
* **The table** counts a name once per (session, side), with the Top 2 apart.
* **Thin ETFs.** A thin ETF may not trade in the 09:40 bar; the hedge takes its
  last trade at or before it.

**The noon check (`noon_check.py`), switched on by the owner on 10-11.**
* **What it reports.** At 12:00–13:30 ET it emails each council pick (and the
  labelled runner-up) from the frozen report: the move since the 09:45 entry,
  whether its "wrong if" was crossed, and the sector ETF's move.
* **Limits.** One email a day (`noon/sent.json`); a name whose bars fail reads
  NOT CHECKED.
* **The Routine** is `trig_01Xcy8mXhQqQzbBV5P5MeFZq` (11:58 ET, weekdays, the
  owner's session). Its prompt is `ROUTINE_NOON.md`; keep the two in sync.

**The HTML check (`send_check.py`), after every email.** On 10-07 the report
went out as text alone and the owner got raw "|" tables.
* **Why it happened.** The session pastes the HTML into the Gmail call by hand,
  and that morning it left it out.
* **The HTML is smaller.** It is 49 KB on 98 lines, so it can be read in pages
  and pasted whole. The send path strips `<style>`, classes and backgrounds,
  so every style is inline; a test pins that.
* **After each send.**
  * The session reads the message back (`get_message` MINIMAL).
  * The snippet must start with the HTML's first words ("Morning research
    note…"). A text-only send starts "# RB …". Size alone could not tell a
    4 KB noon email from its text-only twin.
  * The size must reach 80% of the two files.
  * HTML_MISSING → ONE resend, in the same thread, with the HTML.
* **Where.** It is in the morning, watchdog, bridge and noon prompts, and the
  09:47 warm-up loads `get_message`.

**The council with memory (`council_memory.py`, a shadow, from 10-13).**
Registered in `PREREGISTER_day130_memory.md` (ebf2fed) before it ran.
* **What it is.** A second council on the live council's exact table: the
  same rows, seats, members, rounds, frozen prompt and frozen rule. Claude
  sits through OpenRouter only.
* **The one difference.** The payload, and Jev's state, carry `memory`:
  * the council's Top 2 on the last 5 recorded sessions, with the sector
    ETF's part of each move (from the lab);
  * a summary line;
  * what each of today's positions moves with.
* **Where it runs.** Staged right after the live council, ending by 09:30
  (~34 s on 10-09's state). It writes only `council_memory.json`.
* **What is recorded.** The brief freezes `intraday.top_two_memory`, with the
  same 09:46 check, recorded as `top2memory/pick` (`day130-memory`).
* **Where it is not.** Never in the email or on the scoreboard, and the lab
  skips it. The evening review prints today's two councils and the paired
  record.
* **Decision points.** Harm check at 20 sessions (t ≤ −2 stops it); decision
  at 40 (t ≥ 3 plus a placebo, then the owner).
* **Planted control.** With memory 5 of 5 clean. The live council's own
  payload went 1 of 5 (`data/control_day130_memory.json`). Jev's one-choice
  ballot never endorses a second position, so the planted short needs all
  three others, and one "oversold"/"yesterday's data" abstention sinks it.
  Memory's exposure lines made the members take the short as the long's
  hedge.
* **What is not changed.** The live rule is frozen; changing it is the
  owner's call.

The research scripts are `replay_reversal.py`, `replay_intraday.py` and
`replay_metalabel.py`; their summaries are `data/replay_day130_*.json`.

**Report-day drift: FAIL, powered (rejection #46, `PREREGISTER_day130_drift.md`).**
Does an earnings reaction day's first half hour (against XIU.TO) predict
10:00 → close?
* **Population.** 927 events on 117 names, 2024-01 → 2026-10, from FMP
  reports and 5-minute bars. The reaction day is chosen causally from D0/D1's
  opening gap.
* **Result.** +0.04%, t = 0.50; the quarters disagree in sign; placebo
  p = 0.53.
* **Power.** A planted +0.5% shows at t = 6.67 (MDE 0.21%).
* **So:** even a report is priced by 10:00 here. Do not rebuild it without new
  data. `replay_drift.py`, `data/replay_day130_drift.json`.

## Day129 — every model nominates for the council; a labelled runner-up; repeats flagged (owner, 2026-10-09)

On 10-09 the council's table held four positions: Gemini's two selections
and Jev's two forced picks. Claude and DeepSeek selected nothing, as their
prompt allows ("fewer is correct when the evidence is thin"). The council
turned down three, and one remained. TD.TO was the Top 2 on both days (SHORT
on 10-08, LONG on 10-09).

The owner expected every model to bring its best ideas and the council to
argue over them. They chose three things: all four nominate; a labelled
runner-up when a slot is empty; repeats flagged. Registered in
`PREREGISTER_day129_nominations.md` (ebbd80b) before anything ran.

**Nominations (`nominations.py`, table version `day129-nominations`).**
* **Who and when.** Inside `council.py --stage`, before the table is built.
  DeepSeek, Gemini and Claude (OpenRouter) are each asked ONCE, in parallel.
  Each names exactly two longs and two shorts, best first, from the desks' own
  brief (`claude_brief.json`).
* **Prompt.** The desk prompt's field documentation, byte for byte
  (everything before "Rules you must follow:"), then `NOMINATION_RULES`: no
  abstaining, because the committee decides. A desk prompt without that marker
  refuses (`NOMINATION_PROMPT_SPLIT_MISSING`) rather than sending the desks'
  rules.
* **Validation.** The desks' `_clean`, `check_levels` and `check_basis`. A
  name one model puts on both sides is dropped from both.
* **Jev.** Its nominations are the top two of its existing forced
  distribution, per side (`forced_long_top` / `forced_short_top`).
  `load_prepared` names and revalidates them; a snapshot without them falls
  back to the one forced pick.
* **The table.**
  * Selections first, then nominations, then Jev.
  * A proposer keeps its first label: `selected`, `nominated` or `forced`.
  * A selection leads before a nomination, and Jev is last.
  * At most 16 positions (`MAX_POSITIONS`), selections kept first. The web
    scout's cap is 16 too.
* **A failure** costs that model's nominations only, and is named in the
  council's `errors` ("nominations gemini": …).
* **Unchanged.**
  * The desks, their prompts and the desk scoreboard.
  * The council prompt (`day124-council-v2`), its rounds and the frozen rule.
  * The 09:46 entry check, and at most two picks, never padded.
* **The record splits here:** `RULE_VERSION` is
  `day124-council+day129-nominations`.
* **The email says where a pick came from:** "Proposed: SIDE TICKER by Gemini
  (selected), Claude (nominated), Jev (forced)" (`council.proposed_line`).
  Older sections carry no `proposed` and print nothing.

**Controls (registered bar: 4 clean runs of 5).** The planted universe went
through each nomination path:
* DeepSeek 5/5, Gemini 5/5, Claude 5/5, at 5–12 s a call;
* Jev: both planted names headed its forced top two, 3/3.

All four ship with nominations. Re-run with `python nominations.py --control
all`, and Jev's with `python jev_opportunities.py --control`
(`nominations_detected`).

The same day, Jev's DESK gate (not its nominations) found the planted short
only 1 time in 7. In the three runs whose numbers were kept, CTLDN.TO came
back at 0.46–0.53 against its own NONE at 0.44–0.51. The planted long cleared
every time. Its request is unchanged, and
day-111 measured the short at the same margin (0.54 vs 0.39). The gate has no
dial; nothing was changed.

**Dry run on 10-09's state** (a copy; diagnostic, never used to tune):
* the table held 10 positions, against 4 live that morning;
* 58.7 s against 31 s live: nominations 13.5 s, scout 10.9 s, each ballot
  6–16 s;
* five positions reached consensus. The picks were SHORT ACO-X.TO and LONG
  TD.TO, 4 of 4 each, and the repeat flag fired on TD.TO.

With ten options Jev's NONE was 0.01, so it endorsed three positions (0.79,
0.13, 0.04). Its conviction is its probability, so it sets the "weakest
endorser" tie-break whenever it endorses. That is day-124's rule, unchanged.

**The runner-up (`council.top_two`).** With fewer than two picks after the
entry check, it is the best remaining position in tally order that meets all
of these:
* E ≥ 1 and E > O;
* not chosen by the council, not split, not the other side of a pick;
* not void at 09:46.

How it is shown and kept:
* **Label.** "no consensus", or "agreed, ranked below the picks" for an agreed
  position beneath a void pick. An agreed position is never called "no
  consensus".
* **Where.** The flash subject and body, the open check, the email hero, the
  report and the page. Never a row of the picks table, and the email subject
  never counts it.
* **Record.** `top2runner/pick`, a shadow. It is not on the scoreboard
  (`primary_board.LEADERBOARD` is a whitelist). The evening review scores it in
  its own section and keeps it out of the lessons.
* **None qualifies.** The section says "No runner-up: …", naming any position
  that won the votes but could not stand.

**Repeats (`council.previous_top2`, `repeat_line`).** A pick or runner-up
whose ticker was the previous recorded session's Top 2 prints "… was also the
previous session's Top 2 (DATE): SIDE TICKER, right/wrong, ±x% from 09:45 to
the close", or "not scored yet".
* It is read from `data/model_picks.csv` when the section is computed, and
  frozen with it.
* Display only: no name is excluded for repeating.
* `tests/conftest.py` points `council.PREVIOUS_LEDGER` at an empty file.

The section's reason no longer says "no consensus" when the council's
positions were void at 09:46.

**Not claimed:** the council now has real choices and should fill both slots
more often. Nothing shows any pick is more accurate; every source is still a
coin flip.

## Day128 — Jev's rows go as CSV past its input limit (2026-10-08)

On 10-08 Jev's desk read UNAVAILABLE: HTTP 400 `max_tokens_exceeded` at
every `STATE_LEVELS` step. The pool held 91 names, and even with no headline
and no FMP field the request was 76k characters. Jev's council ballot was
unaffected: it is a smaller question.

**The limit follows the number of fields, not the characters.** Measured live
on that morning's pool:
* rows: refused at every step, down to 76k characters;
* rows split per side, or with short key names: still refused at 54k;
* the same rows as ONE CSV text (a header naming each field once, one line
  per name): accepted at 73k WITH two headlines per name and every FMP field.

**What ships (`STATE_LEVELS`, Jev prompt version `day128-csv`):**
* the first step is unchanged (rows, full information), so a pool that fits
  as rows is asked exactly as before;
* from the second step the rows go as CSV (`_csv`): text as it is, any other
  value as compact JSON, nothing dropped; the headline and FMP trims follow;
* the gaps say "Jev input sent as CSV…", plus any trim.

The instruction text is day-127's, byte for byte.

**Planted-edge controls** (clean = both planted names, no noise name):

| Form | Clean | Fits 91 names |
|---|---|---|
| rows, as before | 3/3 | no |
| **CSV** | **10/10** | **yes, full information** |
| one "field=value" line per name | 5/5 | only without headlines |
| short key names + a legend | 4/4 | no |
| rows split per side | 3/4 | no |
| JSON table (columns + lists) | 0/5 | yes |

The JSON table fit and FAILED: the planted names stayed Jev's forced picks
5/5, but cleared its own NONE 1 time in 10. A form that fits is not a form
that works; never ship one without its control. A test pins the ladder to
rows and CSV only.

* Re-run with `python jev_opportunities.py --control-csv` (the CSV steps) and
  `--control` (the full ladder).
* The council ballot and the debate still send Jev rows
  (`_compact(r, 1, 90)`); their universes are small.

**The same day, Claude and DeepSeek picked nothing. That was their answer,
not a fault.**
* Both returned valid, empty lists, and nothing was dropped. `_clean` flags a
  missing or malformed list as "invalid … list", and nothing was flagged.
* DeepSeek declines now and then: 2 of the 9 mornings since 09-25.
* Stateless Claude (OpenRouter) declined on every live morning since 10-06.
  Its planted-edge control passes (5/5 on day-127), so it can pick when the
  rows show something. It just never judges them strong enough. Its council
  ballot still counts; on 10-08 it endorsed SHORT TD.TO.

**Claude and Gemini rarely use the research tools.** `research_<desk>.json`
`tools` lists the calls a model MADE, not the tools it was offered.
* On 10-08 both made 0 calls; Claude made none in day-126's dry runs and
  controls either. Earlier mornings' logs are overwritten daily.
* `SYSTEM_PROMPT` says "do not access tools", and `RESEARCH_NOTE` then offers
  them. That contradiction is real, but it is not the cause. Re-asked 10-08's
  brief with the sentence lifted, Claude still made 0 calls and abstained.
* Do not tune the prompt to force research or picks.

`morning_full.sh` no longer logs a PARTIAL factor pool as "not staged". Exit 2
is any status but READY, and 10-08 staged 91 names with one failure in 390.
Only a non-PARTIAL status of today is a fault now.

## Day125 — FMP Premium in every model's brief; analyst changes are priced by the open

The owner bought FMP Premium ($69/month, Canadian coverage) on 2026-10-06 and
asked for every useful FMP field in front of the models.

**Registered first** (`PREREGISTER_day125_fmp.md`, d994266), then tested by
`replay_fmp_analyst.py`:
* Population: 208 TSX analyst upgrades and downgrades on the morning pool,
  2024-01 → 2026-10, measured on FMP's own 5-minute bars.
* 09:45 → close against XIU: **+0.10%, t = 0.9, placebo p = 0.76 — FAIL**.
* Powered: a planted +0.5% shows at t = 4.6.
* The OPEN moved +1.60% the rating's way (t = 11.6, hit 87%), so FMP's dates
  are the reaction day and the open prices the change. This is day-118/122's
  finding again.
* Summary: `data/replay_day125_analyst.json`. Do not re-word the prompt
  against it.

**What every model now sees** (`fmp_context.py`, staged in `morning_full.sh`
just before Claude's brief, ~28 s for 77 names, throttled to 9 calls/s):
* Per name, on the candidate as `fmp`, rendered by the shared `_row`:
  * `analyst_30d`: rating changes in the last 30 days;
  * `analyst_consensus`;
  * `last_report`, `eps_surprise_pct`, `next_report`.
* `macro.events_today`: Canada/US releases from 08:00 to 16:00 ET, High or
  Medium impact. FMP stamps them in UTC; they are converted to ET.

**How they reach the models:**
* `factor_inputs.build_from_state` attaches the per-name fields
  (`fmp_context.attach`).
* The six places a desk is asked pass `fmp_context.with_events(payload)`
  instead of the bare macro; `tests/test_fmp_context.py` pins every site.
* The factor layer never sees either: candidates are whitelisted by
  `CANDIDATE_KEYS`, and its adapter RAISES on unknown macro keys (day-113), so
  the events are never written into `payload['macro']`.

**Prompts and Jev:**
* `PROMPT_VERSION` is `day125-v4`, Jev's `day125-v2`; both describe the fields
  and the test result.
* Positive controls were re-run: DeepSeek, Gemini and Jev each found both
  planted names, and no noise name.
* **Jev hit its input limit** with the new fields even with no headlines.
  `STATE_LEVELS` gained two steps: "lean" FMP (analyst changes and EPS
  surprise only), then none. The trim is disclosed. Live on 10-05 it ran at
  "lean".

**The email** prints "Scheduled today (ET): …", plus any analyst change on a
Top 2 name labelled as priced by the open (`email_render.fmp_lines`).

**What FMP is NOT used for:**
* Its quotes carry no bid/ask, so they cannot size a leg.
* Price targets are empty for TSX names.
* The free tier refused .TO symbols; Premium is required.

**Credentials:** the key lives at `$RB_STATE_DIR/secrets/fmp_api_key` or
`FMP_API_KEY`. The three morning Routines write it; the repo prompts carry
`<FMP_API_KEY>`. `fmp_client` reports failures as codes and never echoes the
URL (the key travels in it). The late-picks fallback copies the key and stages
FMP too.

**Not claimed:** none of this is shown to raise accuracy. Earnings surprise
and consensus are untested context. The deeper FMP bars (back to 2024-01)
would let the day-117 replay run on ~600 sessions instead of 59 — registered
work for another day.

## Day127 — every input carries its date; the flash is re-checked at 09:31 (owner, 2026-10-06)

**Why.** On 10-06 the council shorted CVE.TO 4 of 4 on three stale facts:
* the deal announced the day before;
* that day's −4% move;
* a WTI print of −2.31% taken pre-market at 08:44.

Its arguments called them "today's". CVE then moved tick for tick with XEG
(+1.15% vs +1.13%, 09:45 → 15:00) as oil rallied. The owner asked that
nothing act on yesterday's reasoning, and that a pick be confirmed alive on
the trade day. Registered in `PREREGISTER_day127_dated.md`; read amendment 1.

**Dated inputs (`day127-dated`).** `build_request` (DeepSeek, Gemini, Claude's
brief, the council's rows) and Jev's state carry:
* `data_dates` {`today`, `rows_describe`, `written_at`};
* `age_hours` on every headline;
* a `window` on every macro field ("PRE-MARKET today (08:44 ET)", "PRIOR
  SESSION <date>").

The council payload carries `data_dates` beside `evidence_legend`, and its
prompt is unchanged. **The prompt TEXT is day-125's, byte for byte.**

The registered paragraph ("never call it today's; abstain on a thesis made
only of the prior session") silenced every desk on the planted control:
* DeepSeek 0/4, Claude 0/3, Jev 0/2.

Every pre-open input IS the prior session, so in effect it said "abstain". The
emphatic labels failed too. Plain labels with the old text pass:
* DeepSeek 5/10 clean, no side error (old payload 5/10 with one swap);
* Claude 5/5, Jev 3/3, Gemini 2/2.

Do not add an "abstain on stale reasons" instruction without a passing
control; `test_dated_inputs` pins its absence.

**Exposure line.** The council table (flash and report) prints what each
position moves with (`exposure.position_exposure`):
* sector map → sector ETF, e.g. Energy → XEG.TO, "in effect a bet on crude
  oil"; gold miners → XGD.TO;
* unknown → XIU.TO.

Display only.

**The open check (`council_flash.py --open-check 540`, STEP 4 after the
flash).** At 09:31 it takes FMP live quotes for each council pick, its sector
ETF and XIU, and applies day-120's E1 unchanged:
* VOID when already past the position's "wrong if", else STILL VALID;
* beside it: the open vs the prior close and now vs the prior close, signed
  to the pick, and the ETF's move;
* a quote not stamped today after 09:30 is NOT CHECKED.

It is one email ("RB Open Check — DATE — SHORT CVE.TO STILL VALID"), sent
once (`flash/open_sent.json`), never after 09:44. Nothing is recorded.

On 10-06 it would have said STILL VALID (CVE opened 0.85% the short's way).
It catches a pick already broken at the open; it does not make a pick right.

## Day126b — the council flash: the Top 2 by email the moment it is decided (owner, 2026-10-06)

On 10-06 the council sealed SHORT CVE.TO (4 of 4) at 08:58 ET, but the email
went out at 09:50. The owner traded it early from a chat message and asked for
a preliminary email as soon as the consensus exists.

**What it does.** `council_flash.py` reads the sealed `council.json` through
the same `council.top_two` and `top_picks.table` the report uses. It writes
`flash/{subject,report.txt,report.html}`, and the morning session sends it in
STEP 4, after the ballot and before the wait. A no-consensus day flashes "no
consensus — nothing to act on". A council that did not sit flashes nothing.
Nothing is sent after 09:44, and only one flash goes out a day
(`flash/sent.json`).

**What it does not do.**
* It changes WHEN the decision arrives, never WHAT it is.
* Nothing new is recorded or scored.
* It is sent BEFORE the 09:46 entry check, so it says so and prints each
  position's "wrong if" for the reader to check against the open.
* The subject is "RB Council Flash — DATE — …" and NEVER contains "RB Daily
  Report — DATE". Every sender (STEP 7, watchdog, bridge) skips the report
  when it finds that phrase.

Day-121b replayed entering the same picks at the open: 52%, +0.02%, t = 0.44,
no better than 09:45. The flash is the owner's convenience, not a lever; do
not describe earlier delivery as an edge.

## Day126 — the desks look things up; Claude answers stateless; a web scout (owner, 2026-10-05)

The owner asked whether the models use FMP "dynamically" or from a fixed
snapshot. Day-125 was a fixed snapshot. The owner authorised replacing it from
2026-10-06, and asked what else the OpenRouter key could add. Registered in
`PREREGISTER_day126_research.md` before anything ran; read its amendment 1.

**`research.py`: a read-only FMP research round before a desk answers.**
* Tools: analyst_history, earnings_history, key_metrics, daily_prices,
  reaction_history (gap and 09:45 → close vs XIU after the name's last
  analyst changes or reports), news (UNVERIFIED), peers, sector_performance.
* Scope:
  * brief tickers only;
  * data cut before the session;
  * 8 calls, 75 s, then the model MUST answer (`tool_choice none`).
* The answer goes through the same `_clean` / `check_levels` / `check_basis`.
* Every call is logged to `research_<desk>.json`; the snapshot carries
  `research_summary`, and prompt_version is `day126-research-v1`.
* Any failure falls back to the single-shot call, and the gaps say so.
* Gemini's loop sends model turns back WHOLE: a dropped `thoughtSignature`
  breaks the next turn.

**The paired replay PASSED; DeepSeek's control did NOT.**
* Replay, 59 sessions: single-shot 73 picks, 52.1%, +0.069%; research 122
  picks, 49.2%, −0.001%. Difference −0.07% against a −0.30% bar, 95% CI
  [−0.60, +0.47] (`data/replay_day126_research.json`). That means "no worse",
  not better.
* Planted control through the research path:
  * DeepSeek: 1 clean of 8, once the planted short put LONG; single-shot 3/4
    the same night.
  * Gemini: 2/2. Claude via OpenRouter: 2/3.
* So DeepSeek ships SINGLE-SHOT (`deepseek_opportunities.RESEARCH_LIVE =
  False`); Gemini and Claude research. Re-enabling DeepSeek needs a passing
  control first.

**Claude is stateless now (`claude_opportunities --openrouter`,
`anthropic/claude-opus-5.5`).** This removes day-124's last asymmetry:
* the desk seals as route `openrouter`;
* the council ballot is asked through OpenRouter with the same prompt as the
  others and written to `claude_ballot.json`, so `--wait-ballot` prints
  CLOSED;
* the session answers only as the fallback (`--wait-sealed 200` →
  NOT_SEALED);
* it abstains readily: twice on live state, with 0 tool calls.

**The web scout (`scout.py`, Perplexity `sonar-pro` via OpenRouter).**
* One call per council position (≤ 8, parallel) for dated news from the last
  72 hours, with citation URLs.
* Results enter the council rows as `web_news`, labelled UNVERIFIED, beside
  the desks' `research` facts (`council.enrich`, `EVIDENCE_LEGEND`).
* It missed the Cenovus–Athabasca deal on its probe: web text is evidence to
  weigh, never a fact.
* On the 10-05 dry run the members cited its SU.TO asset sale and TRP.TO
  Coastal GasLink lines when they OPPOSED those shorts.

**Dry run on 10-05's state.**
* Timings: Claude-OR 8.9 s, DeepSeek 5.6 s, Jev 2.7 s, Gemini 10.0 s (4
  calls), council 30.7 s with 4 members.
* Consensus: SHORT AC.TO 4/4, LONG SHOP.TO 3 endorse (Claude abstained).

No accuracy gain is claimed, and the email claims none.

## Day124 — the council: the four models deliberate on the Top 2 (owner, 2026-10-04)

The owner asked for more than a count of "two out of four": a room where the
models read each other's positions and reasons, argue, and agree on the two
positions that are best for the day. `council.py` was registered in
`PREREGISTER_day124_council.md` (781a981) BEFORE it ran.

**The table.** Every (ticker, side) any desk SELECTED, plus Jev's forced pick
per side. Each position carries its proposers, their own confidences and
reasons, and the brief's evidence rows for those names.

**The rounds.**
1. DeepSeek and Gemini cast blind ballots on every position.
2. Claude and Jev ballot after reading Round 1:
   * Claude answers from `council_brief.txt` in the morning session (STEP 4,
     after its seal, by 09:27);
   * Jev answers one choice question over the ids plus NONE, and endorses
     whatever it rates above its own NONE.
3. DeepSeek and Gemini read everything and cast final ballots.

**A ballot** gives ENDORSE / OPPOSE / ABSTAIN on every position, with a
conviction from 0.5 to 1, a one-sentence argument, and `top_two`. It must vote
on every id or it is invalid, and the member is counted absent.

**The rule (frozen).** CONSENSUS needs all of:
* V ≥ 2;
* E ≥ 2;
* E > V/2;
* O ≤ 1 and O < E.

If both sides of a ticker reach consensus, neither is taken. Ranking is by
top-two seats, then E, then fewest O, then the WEAKEST endorser's conviction —
never an average. At most two, never padded; the day-120 entry check still
voids at 09:46.

**Where it runs and what is recorded.**
* Staged in `morning_full.sh` after PEAD, ending by 09:34 so Part 6 keeps its
  window. ~12 s live without Claude's wait.
* `brief` reads `council.json`; `council.decide` returns the council's section
  when it sat (two or more valid members), else the counted rule with
  "The council did not sit today (…)".
* `top2/pick` rows carry `day124-council`. The counted rule is recorded every
  day as `top2count/pick`, a shadow that is never printed.
* The ballots are frozen into the report as `intraday.council`.
* The email prints, per position, who endorsed and who objected, with each
  argument. On a day without consensus it prints "Short of consensus: …", and
  the hero names the closest positions.

**Dry run on 2026-10-02's state** (Claude absent):
* five positions on the table; SHOP.TO long and T.TO short reached 3 of 3;
* Gemini OPPOSED the SU.TO short its own desk had proposed, after reading the
  rows.

**No leader (amendment 1, owner 2026-10-04, registered before the first run).**
The owner asked whether Claude leads the pack. It did in display and order,
never in the count:
* its reason and "wrong if" were shown first, and so drove the entry check;
* it was listed first in every proposal the others read.

Now:
* members see each other only by SEAT LETTER, shuffled daily by a hash of the
  date (`council.seats`; the mapping is only in `council.json`);
* lists are in seat order;
* the lead (reason and "wrong if") rotates daily among Claude, DeepSeek and
  Gemini, with Jev last, in the council and the counted Top 2
  (`top_picks.select(session=)`);
* the prompt is version `day124-council-v2`.

On the same dry-run state, with names showing, DeepSeek's Round 2 SHOP.TO
argument cited "Gemini and Jev concur" (3 of 3 endorse). Anonymous, DeepSeek
and Gemini both OPPOSED it on its rows (below vwap, rvol 0.68). One run is not
evidence; it is the herd effect the amendment exists to remove.

**The last asymmetry (Claude voting in the session that sealed its picks)
was removed on day-126:** Claude's desk and ballot go through OpenRouter,
stateless, with the session only as the fallback.

Part 5's debate is a separate registered test and keeps its frozen prompts.

Consensus is not confirmation: the members read the same brief. The test comes
at 40 sessions (~2026-11-30): council vs counted shadow, clustered t ≥ 3, plus
a within-session placebo. Do not re-word the prompt against results.

## Day123 — Gemini is the fourth desk; agreement is still two models (owner, 2026-10-03)

`gemini_opportunities.py` asks `gemini-3.8-flash` (Gemini API v1beta,
generateContent; found by models.list on 2026-10-03) DeepSeek's exact question:
* the same rows (`deepseek_opportunities.build_request`) and system prompt
  verbatim (`PROMPT_VERSION` shared);
* the same `_clean`, `check_levels` and `check_basis`;
* JSON mode, `thinkingLevel: low`; thought parts are never parsed as the answer.

The credential lives at `$RB_STATE_DIR/secrets/gemini_api_key` (0600,
gitignored) or `GEMINI_API_KEY`. The morning, watchdog and bridge Routines
write it every morning; the repo prompts carry `<GEMINI_API_KEY>`, and
`test_routine_prompt` refuses the live key.

Staging and use:
* Staged by `morning_full.sh` LAST in the desk block (`slice 120 0`), after
  Claude's seal, so DeepSeek's and Jev's budgets are untouched.
* Sealed to `gemini_opportunities.json` (schema `day123-gemini-v1`) and read
  by the shared `load_snapshot`.
* Measured live: 3.7 s on 89 names with 68 headlines and the macro block.
* Positive control 3/3 clean (CTLUP 0.62–0.68, CTLDN 0.61–0.67, no noise name).

It is wired everywhere DeepSeek is:
* `primary_board.DESKS` (desk 3, sized by the same rule), `staged_tickers`;
* the scoreboard row `gemini_selected` and the late row `gemini_late`;
* `model_picks` rows;
* the Top 2 (`top_picks.MODELS`, `consensus_picks.flags(gemini=)`);
* the debate's proposals and entry levels;
* the picks-only and late emails;
* Claude's independence line, the report page and the brief.

**The Top 2 rule is unchanged: a slot needs at least TWO models on the same
side**, now out of four ("2 of 4"). Gemini counts like Claude and DeepSeek (a
selection); Jev's forced and ranked names still count only alongside a real
selection. Its record starts 2026-10-05. Confidences are never averaged.

## Day122c — the email: single-model pointers, and no accuracy prose (owner, 2026-10-03)

The owner is an active trader and asked two things.

**On a day without full agreement, name each model's own picks.**
`top_picks.select` adds `single`: every name ONE model SELECTED on its own side
(not split, not void at entry). The concise Top 2 then prints, for example,
"Single-model picks (one model only, no agreement): LONG AC.TO (Claude 0.60)",
and the hero reads "Top 2 today: no agreement — single-model picks: …".
* They are POINTERS, never slots: not recorded as `top2` rows, and they never
  fill the section. The agreement-only rule is unchanged.
* Jev's forced and ranked names are not selections and are not listed.
* A publication without the field prints no line.

**No needless warnings or accuracy text in the email.** `concise=True` (the
email, picks-only and late views) drops:
* the Top 2 caveat paragraph;
* the replay base-rate paragraph under the scoreboard;
* Jev's "Forced picks…" line;
* Part 2's caveat-and-record line and source URLs;
* Parts 3–6's backtest, replay and record lines;
* the factor layer's sentiment table;
* the "never averaged" footer sentence.

The scoreboard table and its one line ("a range that contains 50% is a coin
flip") STAY: it is the one place the email shows each source's record, and
the repo's rule is that picks are never shown without it. The full report and
the page keep every line removed here. Email 9,660 → 5,833 characters on
2026-10-02.

## Day122b — an empty morning says so; the background jobs get a real timeout

**2026-10-02: every model declined, and the email looked like it held picks.**
`headline_legs` fell back to the demoted engine's legs when no desk had any,
so the hero read "1 of 4 picks carry a share count" and the subject "3/4 legs
ABSTAINED". The owner read it as "I got nothing in the email". When the desks
exist and none picked anything:
* `headline_legs` returns NO legs;
* the subject reads "⛔ NO MODEL PICKS — nothing to act on";
* the hero reads "No model picked anything today".

The engine fallback remains only for publications from before the desks
existed.

**The morning job was killed at 09:21 by the 30-minute default background
limit.** Staging had finished, so the tail of `morning_full.sh` (Part 6, the
Yahoo login, `morning.sh`) was run by hand and the report went out at 09:49.
The morning Routine (STEP 3) and the evening Routine's biotech build now pass
`timeout 7200000`. The evening job also runs `news_desk.py --score` and
`biotech_finder.py`, and pushes `data/news_calls.csv`.

## Day122 — a model reads the whole release: it understands it, and the open has priced it

The owner chose three tests ("Read full releases", "Widen the news test",
"Biotech catalyst finder"). All three were registered in
`PREREGISTER_day122_releases.md` (bc85a4f) before anything ran. Read
`AUDIT_day122_releases.md`.

**The backtest (`replay_news.py`, rejection #45): FAILS, and it was powered.**
* Setup: 420 overnight releases on liquid TSX names (first lead symbol, ≥ C$3M
  a day, ≥ C$2), Jul–Oct 1. DeepSeek v4-pro read the full text and was forced
  to a side.
* Result, 09:45 → close against XIU: 200/381 (52%), +0.11%, t = 0.83, placebo
  p = 0.16. A planted +0.5% shows at t = 4.56.
* The title-only arm is no different (FULL − HEADLINE +0.06%, t = 0.45).
* The contamination probe missed prices by a median of 39–49%, so the model
  does not remember the period.

**It does understand the news.** It calls the overnight gap the release caused
at +0.21% per call, t = 2.7, placebo p = 0.004. The title alone manages
t = 1.7. That move is over by the open. Day-118's "the open prices a release"
holds even for a model that reads. Do not re-word the prompt against this
replay.

**Part 6, `news_desk.py` (forward, from 2026-10-02), is the owner's parallel
test.**
* Staging: `morning_full.sh` waits for the window to close (09:31), then runs
  `news_desk.py --stage` with a timeout ending by 09:43, so it can never delay
  publication. ~28 s live for 11 events and both arms.
* Each event is asked twice: FULL text and HEADLINE only. The FULL arm is
  printed; the table shows where the title alone chose differently.
* Records go to `data/news_calls.csv`, one row per event and arm.
  `news_desk.py --score` fills W945 / W_day / gap that evening, and W_5d once
  due.
* It is never sized, never in the Top 2 and never on the desks' scoreboard.
  The decision comes at 40 live sessions.
* The section prints the backtest line every day
  (`data/replay_day122_releases.json`).

**The biotech catalyst finder, `biotech_finder.py`, is coverage, not accuracy.**
1. It reads only pages with a wire dateline.
2. DeepSeek copies the sentence stating a catalyst's timing.
3. Everything then goes through `biotech_review.add`: re-fetch, verbatim
   quote, `validate_event`.

Two mechanical refusals came from reading its first output:
* the quote must name what its kind claims;
* a quote stating MORE THAN ONE timing is refused. TPST's "dosing in Q4 2026
  and data in H1 2027" was merged as a Q4 data window and removed by hand.

The newest release supersedes older ones for the same asset. Since 2026-10-05
there is ONE stored event per (ticker, asset, kind) (`biotech_review.asset_key`):
* asset spellings are normalized ("TN-401 (gene therapy)" = "TN401");
* a parenthetical with no spaces is also a name for the asset
  (`biotech_review.asset_keys`, 2026-10-19): "acellular tissue engineered
  vessel (ATEV)" = "ATEV". The finder had stored HUMA's ATEV conference
  twice; `--reverify` dropped the finder's copy;
* `add` refuses a twin;
* `--reverify` drops one, keeping the reviewed event over a finder event.

The first wide finder run had stored TNYA RIDGE-1 and ZURA tibulizumab twice.

First run: AIM
(DURIPANC topline, Q1 2027) added; Part 2 holds six events. It runs in the
evening job after `--reverify`.

## Day119 — DeepSeek is deepseek-v4-pro; Top 2 at the top of every email

**Model (owner's decision, 2026-09-29):** `deepseek-v4-pro` replaced
`deepseek-flash` everywhere:
* `deepseek_opportunities.DEFAULT_MODEL`, biotech_leans, late_picks' model file;
* ROUTINE_PROMPT/FALLBACKS STEP 2, and the live morning, watchdog and bridge
  Routines.

v4-pro THINKS by default (388 reasoning tokens on a one-line reply), so the
factor adapter now disables thinking for it as it does for flash. The
opportunities and biotech calls already did. Measured with thinking off: 2–5 s
on the 75-name pool, so the morning budget is unchanged.

The owner said it "works better"; the evidence does not show that, and they
were told:
* **Replay, same 59 sessions and inputs as day-118:** v4-pro 51/100 (51%),
  −0.15%/pick, t = −1.30, random 49.6%, p = 0.43 — FAILS the day-117 bar, like
  flash (114/213, −0.04%). It abstained on 14 of 59 sessions and makes about
  half as many picks.
* **Planted control, 4 runs:** clean 2/4, once the planted short put LONG, once
  a noise name picked. Flash was cleaner (2/3 clean, 1 abstention).

Nothing about scoring changed. Its record starts 2026-09-29 under the same
`deepseek_selected` row; `prompt_version` is unchanged, so split by date if
comparing the two models.

**Top 2 (`top_picks.py`, registered in `PREREGISTER_day119_top2.md`):** first
in every email (AGREEMENT ONLY since 2026-10-01, see Day121 — the "exactly two"
below is the original rule), the full report, the page, the picks-only email
and the late email. The hero line reads "Top 2 today: …".

Agreement is COUNTED from each model's backing on the same side:
* Claude's selection;
* DeepSeek's selection;
* Jev's selection, forced pick or ranked name.

Names are ranked by backers, then the strongest kind of backing, then Jev's
rank, then the strongest single number — never an average. Opposite sides are
SPLIT and go last. "1 of 3" is printed as no agreement. With every model down
it says so and invents nothing.

It is recorded as `top2/pick` with the new `agreement` column, and it is the
first scoreboard row. It reuses `consensus_picks.flags` (pure) — NOT the
rejected VWAP rule, which stays unwired. The engine is not an LLM and never
backs a name here.

### Day119b — Parts 3 and 4: two separate tests beside the desks (owner's request)

The owner wants picks that beat a coin flip, and to test candidate sections in
parallel from the email without touching the existing system. Registered in
`PREREGISTER_day119_extra.md`.

* **Part 3 `gap_signal.py`:** rejection #42's rule, unchanged, on the TSX-21. It
  uses the engine's measured 09:46 gap and a staged sd20. **I misquoted #42 to
  the owner as +0.14% per trade: that is the per-SESSION mean.** Per trade it
  is 48.7% right and +0.03% over 10 years, and 44% / −0.07% over the last 12
  months. The section prints the per-trade record every day.
* **Part 4 `pead.py`:** post-earnings drift from the wire archive's results
  releases, with a 5-session hold. Unproven here (24 archive signals, 50%).

Each section is staged in `morning_full.sh` after the biotech calls, computed
in `brief` in its own try, and frozen with its record line; renderers never
read the ledgers. The ledgers are `data/gap_calls.csv` and
`data/pead_calls.csv`: gap is recorded by `model_picks --record-report`, PEAD
at staging, and both are scored by the evening job. Neither is on the desks'
scoreboard, and neither is sized. The picks-only and late emails do not carry
them (no 09:46 gap exists there).

### Day119c — Part 5: the models debate before they finalize (owner's idea)

`debate.py`, registered in `PREREGISTER_day119_debate.md` BEFORE it ran.
* **Round 1:** each desk's own picks are the proposals (Claude's sealed ones
  live only).
* **Round 2:** DeepSeek v4-pro cross-examines every proposal and rules KEEP or
  REJECT.
* **Round 3:** Jev judges each side among the proposals or NONE.
* **Final:** KEEP and above Jev's NONE, at most 2, never padded.

About 5–9 s per morning. It is staged in `morning_full.sh` after the desks.

**Replay, 59 sessions (DeepSeek and Jev only):** it finalized on 30 sessions
and went 21/43 (49%), +0.04%/pick, against 50% for random picks — FAILS. The
cross-examiner's KEEPs went 24/49 (49%) and its REJECTs 77/147 (52%): the
argument does not sort good proposals from bad, because the inputs carry
nothing to argue from (day-117).

It ships anyway as Part 5, as registered and because the owner tests sections
in parallel. It is recorded as `debate/final` and is the last scoreboard row.
Summary: `data/replay_day119_debate.json`. Do not re-tune its prompts against
this replay.

### Day121 — the Top 2 is AGREEMENT ONLY (owner's decision, 2026-10-01)

On 10-01 both Top 2 slots were Jev's forced picks ("1 of 3 — no agreement"),
because the rule said exactly two every day. The owner traded the SHOP long:
* it lost 1.90%;
* it was bought near the day's high (217.31 at 09:40, entry 216.33);
* tech fell all day and SHOP was only −0.09% against its sector.

The label "no agreement on this slot" was not enough to stop a filler slot
being traded.

`top_picks.select` now fills a slot only when ALL hold:
* ≥ 2 models back the name on the same side;
* one of them has a real selection;
* the models did not split on it;
* it is not void at entry.

The section holds at most two names and is never padded. With none:
* status `NO_AGREEMENT`;
* the section and the hero read "no agreement between the models — nothing to
  act on";
* split names are listed as left out.

Jev's forced pick and its ranked list are ONE model. The rule is recorded as
`prompt_version day121-agreement`, and the amendment sits at the end of
`PREREGISTER_day119_top2.md`. It is not claimed to raise accuracy: on the three
live days it would have gone 1/3, against 2/6 filled. A slot now always means
agreement.

The owner trades these picks. Every source is still a coin flip, so say so
plainly when asked, and never present a Top 2 name as more than what it is.

### Day121b — agreement and an at-the-open entry, replayed: both null

Registered first, on the day-117 replay (DeepSeek and Jev):
* **Agreement-only Top 2:** 35/76 (46%), against 45% filled.
* **Agreed names:** 49% right, against 50% for DeepSeek alone (t = −0.58,
  underpowered below ~1%). The models agree on 50 of 59 sessions because they
  read the same brief.
* **Entering the same picks at the open:** 52%, +0.02%, t = 0.44, random-pool
  p = 0.42. Powered (planted +0.5% at t = 3.74).

Do not pitch agreement as accuracy, or an earlier delivery as a lever.
`AUDIT_day121b_agreement_and_open.md`.

### Day120b — after the 0/2 Top 2 of 09-30: two fixes tested, neither survives

The owner said "change and make it better". Registered first
(`PREREGISTER_day120b_pick_quality.md`); see `AUDIT_day120b_pick_quality.md`.

* **H1, picks against their sector:** cuts per-pick sd by only 6.1% (bar 15%);
  correlation with the market drops 0.24 → 0.05. It is a MEASUREMENT: the
  evening review prints "Beat its sector" and "Mean vs sector" per section and
  per pick (`vs_sector`). TD on 09-30 was −0.75% raw and −0.12% against its
  sector.
* **H2, chasing yesterday (≥ 1 ATR):** the wrong sign. Chasing picks did
  +0.10% vs −0.14% for the rest, t = +1.29, and it is UNDERPOWERED (a planted
  −0.5% shows at t = −0.97). There is no rule and no flag. Do not add one after
  a bounce day.
* **H3, single-source agreement:** display only. A Top 2 name with a
  same-morning issuer release reads "all saw the same release, not
  independent".

### Day120 — two entry checks at 09:46 on the Top 2 and the debate (owner: "do it all")

`entry_checks.py`, registered in `PREREGISTER_day120_entry_checks.md` before
any session ran with it.
* **E1:** the 09:46 mark (a validated OK/CORROBORATED quote's mid) is already
  past the pick's own "wrong if" → VOID AT ENTRY. The Top 2 sorts it after
  every clean name (still two whenever two exist, labelled if it must fill a
  slot, and "Passed over" otherwise). The debate drops it from the final.
* **E2:** a name proposed on both sides. The Top 2 already excluded it (SPLIT);
  the debate now drops it.

The debate's levels come from the desks' own picks (`debate.levels`, Claude
first). They were NOT added to the cross-examiner's prompt, which stays as
registered. With no quotes (picks-only, late, closed market) nothing is
checked and nothing moves.

The desks, the engine and Parts 2–4 are UNCHANGED. The records are:
* `top2` rows: `prompt_version = day120-entry`;
* debate finals: `day119-debate-v1+day120-entry`.

These rules are hygiene, not a signal. The replay showed no accuracy
difference and none is claimed. The evening review prints E1 and E2 splits
daily. They are withdrawn only if the dropped picks beat the kept ones at
t ≥ 3 by 40 sessions.

`tests/conftest.py` now also points `RB_STATE_DIR` at an empty directory. Two
legacy-report tests had been failing only on days a morning staged research
into the container.

### Day119d — the evening review: every pick scored and explained, lessons only at the bar

The owner asked for every pick in the email to be scored by section and model,
with P&L and reasons, "and keep learning". `daily_review.py --session DATE`:
* reads the frozen `report.json`;
* scores every printed pick (Top 2, desks, Jev forced, engine, gap signal,
  debate final AND each KEEP/REJECT ruling, factor leans) on the scoreboard's
  yardstick;
* explains each from measured facts only: the open signed to the pick,
  open → 09:45, best/worst after entry, whether its own "wrong if" was already
  crossed at entry, and the sector-peer median (`data/tsx_sectors.json`, ≤ 6
  peers);
* writes `data/reviews/DATE.{json,md}`.

The LEARNING table re-splits every reviewed day. It keeps one row per
(session, name, side), so HBM as a desk pick, the Top 2 and the debate final is
ONE outcome. A split is a LESSON only at a clustered |t| ≥ 3 over ≥ 20 days;
nothing it prints feeds a prompt or a rule.

**2026-09-29, the first review.** Every split looked decisive for one day:
* open agreed 3/4 vs 1/6;
* "wrong if" not crossed 2/2 vs 0/1;
* KEEP 1/1 vs REJECT 2/7.

On the replay's 649 picks the same splits are 52/51, 47/49 and KEEP 49 / REJECT
52 (`REPLAY_NOTE`). That contrast is the reason the bar exists.

## Day118 — the wire: the issuer's own releases, and Part 3 dropped

The owner: "yes to press-release feed, and drop what is proven not to work".
Read `AUDIT_day118_wire.md`.

**`newswire.py` collects newswire.ca's paginated release LIST, not its RSS.**
The RSS is PR Newswire's global channel: 20 items, about two minutes of a busy
morning, no TSX symbols. The list is the Canadian wire, 100 per page, reaching
back months. Each release page carries:
* the wire's time in `<meta name='date'>`;
* the issuer's symbol in the lead ("(TSX: APTX)").

Symbols are taken from the first 700 characters only; a fund naming its
holdings is not news about them. The archive `data/newswire/YYYY-MM-DD.jsonl`
is committed, one release per line, deduplicated by URL. The morning
(`morning_full.sh`, before the news refresh) and the evening job both collect,
and both push `data/newswire/`. Collection writes page by page and retries a
list page three times: the first backfill held everything in memory and lost
it to one timeout.

**`ISSUER_RELEASE` is recomputed, never trusted.** The class is set by
`factor_news.classify_headline(title, url, ticker)` only when the ARCHIVE holds
that URL with that exact title:
* `first_disclosed` is the wire time;
* `issuer_verified` is true only when the release names that ticker.

`prepare_deepseek.refresh_public_inputs` merges each pool name's releases
FIRST in the staged headlines, because staged news is capped BEFORE it is
classified. `tests/conftest.py` points every test at an empty archive — a
release collected tomorrow must not change today's fixture.

**The replay (registered) says the open prices a release.** Names with an
overnight release moved no more after 09:45 than the rest (+0.15%, t = 0.73;
MDE ~0.6%). DeepSeek's 20 picks on them went 8/20 — UNDERPOWERED, not null.
The forward test decides at 40 live sessions (~2026-11-24), where Claude is
judged for the first time. Do not tune the ISSUER_RELEASE wording against the
replay. The email's base-rate line says this in one sentence.

**A container restart kills background jobs silently.** On 09-28 at ~23:26Z
the VM rebooted (uptime reset) as the session's Routines connection dropped.
The first backfill died with an EMPTY log: no traceback, no exit line. I first
misread this as the container pausing between tool calls; the clocks disproved
that (container time matched server `Date` headers to the second). Long jobs
must be resumable: the collector skips archived URLs, and replay answers are
cached per session. The morning's own defence against this is the
watchdog/bridge ladder (day-116).

**Dropped (rejection #44):** Part 3, the per-pick open check, the ★ top pick,
the 09:46 opening-bar fetch and their scoreboard rows. `consensus_picks.py`,
`model_picks.open_check`/`verification_card` and every recorded row are kept
(Day-90). The desk tables' Open check column is now **Wire release**. The
scoreboard's new row, "Desk picks on an overnight wire release"
(`model_picks.wire_card`), is the registered forward population. It is placed
by the archive, never by what a model said its basis was.

`newswire.window` is the PRIOR WEEKDAY's 16:00 → 09:30, as registered. After a
holiday Monday it starts Monday 16:00; do not "fix" it mid-test.

## Day117 — accuracy: the desks are random draws because the inputs carry no signal

The owner asked why every desk's accuracy is poor. Read
`AUDIT_day117_accuracy.md`. Registered (`PREREGISTER_day117_replay.md`) and run
by `replay_models.py`: 59 past sessions rebuilt with the PRODUCTION pool
builder fed history cut off before each session (the 09-28 replay pool equals
that morning's live brief field for field), the LIVE prompts asked, the
PRODUCTION scorer used. **DeepSeek 109/221 (49.3%) vs 49.5% for random picks
from the same pools; Jev forced 62/116 (53.4%) vs 49.4%. Both fail the bar.**
Oracle 100% / anti-oracle 0%; DeepSeek MDE80 ≈ 0.31%/pick.

**Why:** no field the models see — nor anything measurable by 09:45 — has a
rank correlation with the 09:45 → close return above |t| = 1.89 over 4,601
name-days (a planted IC of 0.045 shows at t = 3.0). The owner's VWAP/rvol rule
over 1,676 name-days: 48.3%, placebo p = 0.90, detects a planted +0.10% at
t = 2.07. Rejections #43 and #44. **Do not tune the prompts against the
replay** — there is nothing to fit but noise. Only new information (e.g. a
timestamped press-release wire, forward-collected and registered) could move
accuracy; that is the owner's decision.

The replay rows lack sector context before 2026-09-22 (the sector map is
correctly refused for earlier sessions); rebuilt for all 59 it has t = −0.17.
The email prints the replay base rate under the scoreboard every day
(`model_picks.replay_line`, `data/replay_day117.json`), and a "wrong if" level
within 0.5 ATR of the last close is dropped as noise (`check_levels`).

## Day116 — the morning runs in the owner's session; an email by 10:00 is a ladder

2026-09-28 was the second morning in four that the fresh 08:50 session ended its
turn at 08:53 and died with its job. The owner asked for the email "100% every
morning before 10am". **The report Routine now fires INTO the owner's session**
(`persistent_session_id`), which has Gmail, can push, and keeps background work
alive across turns; the fresh Routine `trig_01YZ2smjbMZXJvWKBxU4JfWj` is
DISABLED, not deleted. `ROUTINE_PROMPT.md` is the prompt; `ROUTINE_FALLBACKS.md`
holds the 09:38 watchdog and 09:50 bridge, which queue behind a live morning
turn and do work only when it died.

**What to send is decided by ONE command, `delivery_plan.py`:** REPORT (today's
publication, claimed through `gmail_delivery.prepare`) → PICKS_ONLY (no report,
but the desks' picks were sealed before the open: `picks_only.py` composes them
in under a second, no network, recorded as source `picks_only`) → LATE
(`late_picks.py`). At 09:58 with nothing sent, a ⛔ NOT PUBLISHED notice goes out
first. A failed `morning.sh` no longer throws away pre-open picks to rebuild
worse after-the-open ones.

**09-28's email was 14 minutes late because of a tool load, not the report.**
The bridge loaded `send_later` through ToolSearch at 09:51; a deferred-tool load
pauses the turn until "Tool loaded." arrives. The morning prompt loads Gmail at
08:50 and nothing afterwards; the new bridge needs no deferred tool but Gmail.

**Part 2 has a side now** (`biotech_leans.py`, owner's request): DeepSeek gives
one forced LONG/SHORT per REVIEWED event with its own confidence and a reason
from the supplied facts (~6s, thinking disabled). Staged after the 09:30 cutoff
— its horizon is the event window. Recorded in `data/biotech_calls.csv`, scored
by the evening job from the call day's close to the first close after the
window; the scorecard counts each event ONCE (first call) because daily calls
on one event are not independent. It is the model's call, not a forecast.

**Every picks section of the email is one table** (reason in the last column),
and **Jev shows its forced picks only** — a Jev SELECTION still gets one line so
a sized leg the subject counts is never hidden. The late and picks-only emails
use the same tables (`email_render.pick_table` / `jev_forced_table` /
`html_from_text`).

## Day115 — Part 3: the owner's strategy picks, at the end of every email

**UNWIRED on day-118 (rejection #44).** What follows is the record of what the
recorded `consensus` rows and `open_check` values mean; nothing below runs now.

The owner asked for one more section naming 1–2 stocks every day, never empty,
by their rule: flagged by more than one model, LONG only above VWAP and SHORT
only below it with rvol > 1.2, Claude leading when its sealed pick is among the
flags, else DeepSeek. `consensus_picks.py`; registered in
`PREREGISTER_day115_consensus.md`. A name that missed the rule still fills a
slot and says RULE NOT MET in capitals; both kinds are recorded (`consensus`,
`rule_met` / `rule_not_met`) and scored as separate scoreboard rows. No share
count — the desks are the sized boards.

**VWAP and rvol are measured AT THE OPEN, not read from staging.** The staged
`rvol`/`vwap` are the previous session's. `brief` runs `consensus_picks.measure`
as its own killable task beside the quotes and the engine (3s delay so the
engine's fetch goes first, 16s cap, a 429 stops it); 9 names measured in 1.9s.
A failure makes every name NOT MEASURED — never confirmed by default.

**Yahoo's 09:30 TSX bar is not a volume.** 0 on 23 of 25 CP.TO sessions and the
whole opening auction on the others (1,017,019 on 09-18; NTR.TO 1,637,051 on
09-22). Counting it read most mornings as rvol 0.2–0.6 and one as rvol 51. The
measurement uses the 09:35 and 09:40 bars and a MEDIAN baseline.

**Every desk pick is verified at the open too (day-115b).** Each desk table
carries an "Open check" column and a ★ TOP PICK: the most confident pick that
passed, else the most confident labelled NOT VERIFIED. Display and record only
— sizes and statuses never move. `open_check` is filled at SCORING from the same
bars (old rows back-filled, no existing value changed; late picks never get
one), `top_pick` is recorded from the report, and the scoreboard carries three
more rows: passed / failed / top picks. `names_from` measures SELECTED picks
first so no desk pick is crowded out by Jev's ranked names (cap 20).

**The owner's premise was not borne out, and they were told.** Replayed on the
38 recorded picks: rule met 3/7 (−0.40%), not met 17/31. K.TO met it and lost;
AC.TO (+3.53%) and all five Claude winners failed it. Seven picks resolve
nothing; the section is scored, not adopted.

## Day114d — late picks are recorded; every pick declares its BASIS (registered)

2026-09-24's late picks split on one line: DeepSeek's winners rested on company
news (WSP, ATZ), Claude's losers on technicals (SU.TO long bought after an oil
gap-up it was built on; SSRM.TO short after the flush). Four picks on one day
is an anecdote, so it is REGISTERED, not acted on: `PREREGISTER_day114_basis.md`.

- Every Claude/DeepSeek pick declares `basis` ∈ news/technical/macro (prompt
  `day114-v3`). `check_basis` records a "news" claim on a name shown no headline
  as technical — the tested group cannot be inflated by assertion.
- The prompt warns that everything supplied is the PREVIOUS session and the
  entry is after the open: say why a reason is not already priced in, or do not
  rely on it. Guidance, not a rule; the scoring is unchanged.
- Late picks go into `data/model_picks.csv` as kind `late` (`late_forced` for
  Jev), scored from the five-minute bar they were SENT in (`entry_time`), never
  from 09:45, and shown on the scoreboard only once they exist, never pooled.
  09-24 recorded: Claude late 1/4 (−0.40%), DeepSeek late 3/4 (+0.88%).

Positive control re-run on `day114-v3` (house rule 4), five runs: CTLUP found
4/5, CTLDN 3/5, one run abstained entirely, no noise name ever picked. The old
v2 prompt, four runs: CTLUP 4/4, CTLDN 3/4 (once put LONG). Comparable within
the control's own run-to-run noise; v3 abstains a little more readily, which
is the direction the new warning intends.

## Day114c — 2026-09-24: the run ended its own turn at 08:54 and nothing published

The report session started `morning_full.sh` in the background as told, then
ENDED ITS TURN three and a half minutes in (it ran on Sonnet; the Routine has
no pinned model). An idle scheduled session's container is reclaimed and the
background job dies with it: no staging, no page, no email, `last_run`
SUCCEEDED. "Read the tail of the log now and then" is an instruction a model
can satisfy once. `morning_wait.py` makes waiting a COMMAND that blocks up to
nine minutes and prints RUNNING / DONE <code> / NOT_STARTED / STALLED; the
prompt loops on it and says the turn ends only after STEP 9.

The report Routine is pinned to `claude-opus-5-5` (owner's decision, 09-24);
it had no model set and ran on the default.

**The factor layer lost whole batches to MY day-113 truncation fix.** Cutting
a two-sentence rationale adds `rationale_truncated` to the row; the grounded
path re-feeds that row through `parse_assessments`, and snapshot replay
(`grounded_records.validate_result`) feeds it through the grounded contract —
both demanded exact key sets and raised, discarding every sibling in the batch.
That is the exact loss the truncation existed to prevent, and its test only
ever called the parser alone, never the round trip. Both checks now accept the
flag as the literal `True` only. A different batch also failed on each run from
a genuine provider slip (extra top-level key, row count off by one), so
`_with_schema_retry` gives an INVALID_SCHEMA reply ONE fresh request inside its
own budget; refusals are never retried. Measured on the 09-24 pool: 49 → 65 of
67 eligible (the other 2 were grounding exclusions, correctly). The page now
prints assessed / ELIGIBLE with the pool beside it — "65/428" read as a failure.

A dead report must not also be a missing morning. From 09:58 the 09:50 bridge
runs `late_picks.py`: the same pool, news, DeepSeek and Jev in the diagnostic
context, plus its own Claude answer, emailed as LATE PICKS. It is labelled
after-the-open, never sized, never recorded or scored — a ranking asked at
10:05 knows the first half hour (day-114d: they ARE recorded, as kind `late`,
never pooled). The official report path still refuses
diagnostic snapshots; that refusal is correct and was not loosened.

## Day114b — 2026-09-23: two desks empty, no auto-send, fluff — each cause measured

**DeepSeek "cut off (length)" was the reasoning mode, not the budget.** On
81 names `deepseek-flash` thought through 65,536 tokens in 261s and never
emitted the JSON. `THINKING = {'type': 'disabled'}` → 4.2s, a complete answer,
positive control still passes. Do not "fix" a length cut-off by raising
`MAX_COMPLETION_TOKENS` again.

**Jev "HTTPError" was HTTP 400 `max_tokens_exceeded`** — its INPUT limit
(~32k tokens), which the old error path reduced to the class name. The state is
now built at `STATE_LEVELS` (headlines per name, then titles only, then none),
retried down on that exact error, and the trim is disclosed in the gaps.
`http_reason` names status and `error_type` for every other failure.

**The factor layer read 0/428 because of four whitelists that did not agree.**
Day-113 added fields to the staged rows and not to `factor_grounding`
(KeyError), and let bookkeeping keys (`daily_sessions`, `daily_close_prev`)
reach the adapter, which RAISES on unknown fields. `daily_technicals.model_fields`
strips bookkeeping; a seam test pins staged keys ⊆ every whitelist. The prompt
then exceeded 300k chars; `prepare_deepseek.fitting_batches` halves until it fits.

**The 09:46 quote hit 429 at `getcrumb`** (a shared egress IP). The crumb is
also embedded in the quote page, so `quotes._page_crumb` reads it there.

**Claude's own `invalid_at` levels were wrong on 3 of 4** (on the wrong side of
the last close, or copied from another row). `check_levels` drops such a level
with a gap line for every desk, and `claude_opportunities --check` lets the
session fix its answer before sealing. The first sealed answer still stands.

**It did not send because loading a deferred tool ends the bridge's turn** until
something wakes it. The 09:47 warm-up Routine (`trig_01Ktm32SuCVjK1fwaVcfFVCj`)
loads the Gmail tools three minutes before the 09:50 bridge; the report Routine
loads them at STEP 1.

**"INFORMATIONAL" every day was the 09:46-minute rule.** A delivery sent at
09:50 is the normal path now; `DISPATCH_GRACE_END = 10:00` separates on-time
from late. Status lines, PARTIAL labels and caveat walls left the concise email;
the full report keeps every one of them.

**Part 2 had no events because nothing reviewed any.** `biotech_review.py`
merges an issuer/FDA event only when its `source_quote` is found VERBATIM on the
re-fetched source page, then runs the registered `validate_event`. `--reverify`
must run at least weekly (the 7-day rule) or every event expires. A
MarketBeat-style write-up is a lead, never a source. The universe snapshot is
only good for 36 hours, and the evening build can be rate-limited; the morning
retries it.

**The evening biotech build failed on 371 of 971 names — not a rate limit.**
Yahoo served 2026-09-22 as a NULL PLACEHOLDER (timestamp, `close: null`) on
many names a full day later — SHOP.TO, RY.TO, ALLO, OTLK — and not on SPY,
AAPL or INO. yfinance drops the row; the ADV20 check correctly refused every
such name, and `daily_technicals` silently measured the "last move" across TWO
sessions. `session_fill` rebuilds such a session from its hourly bars, and only
from a COMPLETE one (09:30 through 15:30). Its close is the last regular-session
trade. Its volume is a LOWER BOUND, measured at 41–99% of the daily figure. The
rebuilt date travels in `technicals_scope` / `rebuilt_sessions`. An unfillable
hole in the last two sessions refuses the name. `technicals_scope` is capped at
160 characters by `factor_inputs`; a longer disclosure would have dropped every
rebuilt name.

## Day114 — Part 1 is three desks: Claude, DeepSeek, Jev

The owner asked for three parallel sections every morning — Claude's picks,
DeepSeek's and Jev's — each from its own model, separated, and comparable.
`intraday.desks` holds three boards built by `primary_board.build` with the
SAME quotes, clock and book, from each model's SELECTED picks only (a Jev
ranked or forced name is never sized). `intraday.scoreboard` scores all of them
and the engine on one yardstick. The subject line and the email hero read
`primary_board.headline_legs` — every desk's legs, else the engine's — so they
cannot describe a different board from the one printed under them. Every desk
prints every day, with its reason when it has no pick.

**Claude's desk is `claude_opportunities.py`, and the Routine session IS the
model.** No Anthropic key exists on this account, and inside Claude Code
`ANTHROPIC_BASE_URL` is the SESSION's proxy — never send a job's key there
(`--api` pins `https://api.anthropic.com` and reads only
`$RB_STATE_DIR/secrets/anthropic_api_key`). `morning_full.sh` writes the brief
— `deepseek_opportunities.build_request` and DeepSeek's system prompt VERBATIM,
so both models get the same question from the same rows — and WAITS for the
seal before asking DeepSeek or Jev. The seal records which other rankings were
already on disk (`independence`) and the section prints it. Deadline 09:24, so
a slow answer can cost Claude's section and never DeepSeek's slot. The answer is
validated by DeepSeek's own `_clean` against the brief's universe; the first
sealed answer stands.

**The report Routine fires at 08:50 ET now** (`50 12 * * 1-5`), not 09:05:
Claude's seven-minute window had to come from somewhere, and every pre-brief
step's reserve grew by `CLAUDE_WINDOW`. `morning_full.sh` runs in the
BACKGROUND (a foreground Bash call is cut off at ten minutes) while the session
answers the brief (ROUTINE_PROMPT STEP 4). The DST task shifts `50 12` → `50 13`.

**There is no blind positive control for the session route.** The API route can
run one; the session route cannot, because the session knows what a control is.
Its scored record on the scoreboard is the only evidence it will ever have —
say so rather than implying one exists.

## Day113b — Part 1's headline is DeepSeek's board, by the owner's decision

The owner recorded the engine's boards and asked for the section to be
replaced: 2026-09-22 went **0 for 4 at -1.56% per pick**, 09-21 2/4. Under the
hood it is a k-NN over three opening features (gap, 09:30-09:45 return, volume
participation), and its OWN research says what that earns: 809 walk-forward legs
at 50.1% and -0.005% per leg, capture falling as the bar rises; live 48.6% over
107 legs with win/loss 0.92. A 0/4 day is what a coin flip produces one day in
sixteen. It is demoted, not deleted: still computed, still in the ledger, and a
row on the leaderboard.

`primary_board.py` builds the headline from DeepSeek's SELECTED picks under the
ENGINE'S rules — venue-OK or CORROBORATED quote (owner turned
`accept_corroborated_bbo` on the same day), eligible clock, no size on ABSTAIN —
sized as an equal split of the engine's book. The picks' tickers ride in the one
09:46 quote request (`staged_tickers`, a pure file read). `subject_state` and the
email hero now describe the HEADLINE board: computed from the demoted one, the
subject could say DO NOT TRADE over sized legs or stay neutral over abstained ones.

**The owner's premise was not borne out by the verifiable record, and they were
told so.** On one yardstick (09:45 bar close to session close) DeepSeek was 3/8
at -0.66% and the engine 3/12 at -0.63% — both losing, neither distinguishable
from chance. `model_picks.csv` now records the ENGINE too (`engine/board`), so
the leaderboard compares every source with one scorer. It is printed in Part 1
every day. Do not promote or demote a source on a handful of sessions: the
intervals say how little they resolve.

## Day113 — why every section was empty or abstained, measured one by one

The owner asked for "a real product … every section, every morning, without
fail". Each empty section had its own cause and none was the one it looked like.

**The board abstained EVERY day, and not because of a rate limit.** Measured
mid-session with no 429 involved: every name failed `MISSING_BBO_TIMESTAMP`.
Yahoo serves a live book ("Free Realtime Quote", last trade seconds old) with
no quote timestamp, so the strict validator refuses all of it, every session.
`corroborate_bbo` was built for exactly this (its docstring cites 09-10 and
09-11) and nothing turned it on. It now asks whether the LATEST VENUE-STAMPED
print sits inside the book within ONE EXCHANGE TICK: 10 of 12 live names
corroborate, the refusals were crossed books, and names trading 8–14 ticks
through their asks are refused — which is the staleness it exists to catch.
Yahoo's book is SINGLE-VENUE while its last trade is consolidated, hence the
one-tick tolerance. **Do not widen it after a bad day.**
`corroborate_bbo: true` (visibility) and — by the owner's explicit decision
later the same day — `accept_corroborated_bbo: true`: a CORROBORATED leg may
carry a share count. Its status column still says CORROBORATED-derived.
Also: `prepare_yahoo_auth.py` existed and nothing ran it (staged at 09:44 now),
and a 429 gets one polite retry when it fits the deadline.

**No scheduled run has EVER pushed its record.** Not one `record:` commit since
the Routine went live on 09-16 — every board died with its container ("RECORD
HAS A HOLE"). The run's transcript is not readable, so the cause is not
established; the fix does not depend on it. The morning publishes
`record/{ledger.csv,universe_prints.csv,report.json}` on the artifact and the
bridge (a session that CAN push) merges them with `record_import.py` —
append-only, conflict fails the whole import before anything is written.
Nothing ran `ledger.py --score` either; the evening job does now.

**Factor layer 5/276:** one row's second sentence failed its whole batch. The
first sentence is kept and the row flagged `rationale_truncated`.
**11 headline failures:** 13 roster symbols no longer trade (acquired/renamed);
pruned into `DELISTED`, pinned by a test. **CAD/USD:** Yahoo serves today twice
(a None-close placeholder); only an empty duplicate is dropped.
**Biotech empty every day:** 1,005 names; warrants raised "not an equity" and
certification required ZERO errors, and one timeout stopped the fetch at ~120.
Non-shares are exclusions now, timeouts are retried, a NaN is a per-name
failure, the build runs the evening before, and a partial build never
overwrites a certified snapshot.

**The models now get scale and location** (`atr_pct`, `gap_atr`, `move_atr`,
`sma50/200_pct`, `range52_pos`, prior-session levels), `days_to_earnings` (the
date only), and sector-relative moves measured from the pool's own members.
Every key must be admitted by BOTH whitelists — `factor_inputs` DROPS unknowns
and the adapter RAISES on them — or a new field silently disappears or kills a
batch. Sector LABELS stay off candidates (day-101 registration); the map in
`data/tsx_sectors.json` expires after 62 days.

**Rejection #42:** a volatility-scaled gap as a same-session signal. t = 2.63
against a registered 3.0, same sign all four quarters, placebo p = 0.0035,
control detected at t = 5.2. Rejected; the bar does not move. The prompt says
scaled gaps are context, not a signal.

**The models have a track record now.** `data/model_picks.csv` records every
DeepSeek/Jev pick; `model_picks.py --score` scores it from 5-minute bars (09:45
bar close → session close, plus whether its own `invalid_at` was hit). Forced
Jev picks are scored separately. `exposure.py` names one bet written twice
(09-22: both DeepSeek shorts were Energy on the same WTI move).

**The email is sent from a session that holds Gmail**, not by the 09:05 run:
a Routine made with `create_trigger` carries no connectors. The 09:50 bridge
and the 16:20 evening job are bound to the owner's interactive session, where
Gmail sends without a prompt; a bridge that waits on a permission prompt (as
09-22's did) is not a delivery channel.

## Day112d — the forced pick was computed, sealed to disk, and dropped by the reader

2026-09-22 was the first morning the forced Jev question ran in production. The
page printed *"Its ranking is shown below anyway"* **above nothing at all**, and
the email said only that Jev declined. `rank()` computed `long_ranked`,
`short_ranked`, `forced_long` and `forced_short`; `stage()` sealed all four into
the snapshot; **`load_prepared` rebuilt the result dict without them.** Same
shape as the dropped `cache_degraded` (110c) and the hardcoded
`'ResponseSchemaError'` (112b): the answer existed and was thrown away at the
one place that reports it.

Every renderer test drove `_jev_ranking` / `_jev_forced` from a hand-built dict,
so **the one seam that loses the data was the one seam nothing crossed.** The
new tests go through the real `stage` → `load_prepared` round trip, and the old
`poster` fixture answered only the two GATED questions — it never produced a
forced pick to drop. `full_poster` answers all four.

`_ranked` and `_forced_staged` revalidate against the snapshot's own universe
and **RECOMPUTE `cleared_gate` and `cleared_gated_abstain`** rather than reading
them. That is the one field a reader must never take on trust: it is the
difference between a ranking and a recommendation and it costs one comparison.
Both defects were reintroduced and both sets of tests failed.

A snapshot staged before the forced question existed carries neither key, and
the reader does not invent them — NOT ASKED and ASKED-AND-FAILED stay different
facts, which is what 112c's renderer fix depends on.

### A model-mediated send cannot carry a large attachment — MEASURED 2026-09-22

The connector's `attachments[].content` is base64 the SENDING AGENT emits as
tool input. The full report is ~348 KB → **~464 KB of base64**, far past any
single tool call. `ROUTINE_PROMPT.md` STEP 7 said "paste the exact contents of
the `.b64` file"; **that instruction was unrunnable from the day it was
written.** The session that hit it sent no `attachments` array at all — the
right call, made invisibly, over a body that still read "attached HTML report".

`prepare()` now splits `attachments` from `unsendable_attachments` at
`MAX_SENDABLE_BASE64`, and when anything is unsendable it **appends a labelled
delivery note** to `report.txt`/`report.html` naming the missing file and the
published copy. The frozen publication is not rewritten — the correction is an
addition, attributed to the sender. The `.b64` file is still written: a sender
with a real file handle can attach it, so this is a property of the SENDER, not
of the report.

### The bridge is not a delivery channel while it blocks on a permission prompt

The 09:05 Routine published correctly at 09:46:09 and wrote all four
`delivery/` files to the artifact — STEP 6 worked on its first production run.
The 13:55Z bridge then composed the right message and **stopped on an unanswered
`mcp__Gmail__send_message` permission prompt**, where it sat until a human
looked. `last_run` read SUCCEEDED, because that records the wake being
delivered, not the turn. Same failure as the silent SMTP guard: reported
nothing wrong, delivered nothing. A bridge that needs a human to approve the
send is not an autonomous channel and must not be described as one.

## Day112 — the email was never sent, and the run reported SUCCEEDED anyway

**The deliveries table was EMPTY for every session ever published.** Not a
failed send, not a bounce — no delivery has ever been ATTEMPTED. `morning.sh`
has carried a complete, correct SMTP send since day-97 behind this guard:

    if [ -n "${RB_SMTP_USER:-}" ] && [ -n "${RB_REPORT_TO:-}" ]

A scheduled container is FRESH and `.rb-state/` is gitignored, so nothing ever
set those variables. Every morning took the else branch, logged one quiet line
in the middle of a long log, exited 0, and the Routine reported SUCCEEDED
against an empty inbox. Same shape as the staged-then-ignored cache (110d) and
the computed-then-dropped `cache_degraded` (110c); house rule 1 covers all of
them, and a log line in the middle of a log is not a report.

`smtp_credential.py` gives the credential the same private-file contract as the
DeepSeek and OpenRouter keys — `$RB_STATE_DIR/secrets/{smtp_user,
smtp_app_password,report_to}`, 0600, gitignored — because an ENV-ONLY
credential cannot survive into a scheduled container, which is the whole reason
this path never ran. `morning.sh` now always calls `deliver_report` and reads
its exit code: **0 `DELIVERY: email sent`, 2 `DELIVERY: NOT EMAILED`** with the
remedy, anything else a real failure. `morning_full.sh` checks it at the TOP,
beside the DeepSeek check, so the remedy is named while there is still time.

**A GMAIL APP PASSWORD CONTAINS SPACES** — Google shows it as four groups of
four and that is what gets pasted. `prepare_deepseek.load_private_key` REJECTS
any credential containing whitespace, which is right for a bearer token and
would reject every app password anyone ever pastes. Whitespace is stripped
here, not rejected. Copying that validator is the obvious mistake.

`--state-dir` was ignored for the credential in my first cut: main() loaded
before argparse, so the flag could not reach the load. That is the day-110c
defect verbatim — a credential that never reaches the thing needing it.

**A CREDENTIAL WOULD NOT HAVE BEEN ENOUGH — MEASURED 2026-09-20.** From a
Claude Code container `smtp.gmail.com` TIMES OUT on 25, 465 AND 587: outbound
traffic goes through an agent proxy that tunnels HTTPS and does not route raw
SMTP. I said an app password would make tomorrow's report land in the inbox
before testing the socket; that was wrong, and it is the kind of wrong that
costs a morning. The SMTP path is correct and stays — it was designed for a
real host, where 465 is open — but it CANNOT deliver from a scheduled
container, and `REMEDY` and the morning log both say so now, because the
obvious reading of "no SMTP credential" is that supplying one fixes it.

**What a container CAN deliver over is HTTPS** — the Gmail connector, fed
`prepare_delivery.artifacts()`, which already writes the exact subject, text,
html and the full report as an attachment and predates all of this (day-95
registered that handoff). The owner connected Gmail on 2026-09-20 and a send
from an interactive session WORKS: verified, Gmail id `1a0c02142e9d7581`.

**But a SCHEDULED session cannot use it.** `create_trigger`'s `connectors`
parameter is unavailable for this organization, and creating a Routine without
it returns: *"this trigger stores no MCP connectors, so the sessions it fires
will run without connector tools… create it from a session that holds them, or
ask the user to create it from the claude.ai routines UI."* So the morning run
can compute, publish and update the page, and cannot email. The remedy is the
owner recreating the Routine from the claude.ai Routines UI with Gmail
attached — it is not reachable from this tool.

Until then the morning publishes the payload as FILES on the artifact
(`delivery/{subject.txt,report.txt,report.html,full_report.html}`) and a
session that holds Gmail sends them VERBATIM. `subject.txt` exists for exactly
one reason: a sender that rebuilds the subject is a second implementation of
`subject_state`, and that rule is what puts DO NOT TRADE in front of an
abstained board. The state does not travel in the body.

The artifact page remains the channel that has always worked, and the Routine
prompt treats publishing it as mandatory with retries rather than best-effort.

**The Routine notification channel is separate and still dead:** a clean
one-shot with `notifications {push, email}` reported SUCCEEDED in 12 seconds
and delivered nothing.

**A Routine's prompt update does NOT reach a run already in flight.** 09-21
fired at 13:06:30Z; the prompt was updated at 13:14 and `next_run_at` moved to
09-22. Check `last_fired_at` before assuming an edit applies today.

**The container clock can be hours off the server's.** On 09-20 the container
read 00:52Z while the trigger service stamped 04:28Z — a `run_once_at` three
hours in my future was rejected as "in the past". Trust `next_run_at` and the
server's timestamps for scheduling, never `date` inside the container.

### The staging timeouts summed to 63 minutes inside a 25-minute window

09:05 → 09:30 is 25 minutes. The six per-step timeouts (600+900+900+900+300+180)
are each defensible alone and were never reconciled with each other, so a slow
cache and a slow biotech harvest could legitimately eat the whole window — and
the two sections the owner actually reads, the DeepSeek and Jev rankings, run
LAST and would then hit the 09:30 cutoff and REFUSE. The refusal would be
correct, the sections would read UNAVAILABLE, and nothing would say the cause
was an upstream overrun rather than a provider outage.

`slice <ceiling> <reserve>` clamps every step to the time actually left minus
what the downstream steps still need, and **FAILS rather than returning a
number when the budget is gone** — `timeout 0` means NO TIMEOUT in GNU
coreutils, the exact opposite of what an exhausted budget should produce. The
caller then SKIPS and names it. Measured against the real function: with the
full window every step gets its ceiling; with 100 seconds left the cache, the
harvest, the pool and the news refresh are all skipped and the two rankings
still get 80s and 95s — which is the whole point, since they cost ~27.5s and
~1.0s over 116 names.

## Day112b — three failures that all reported themselves as one word

2026-09-21 published on time with **78 names carrying complete technicals** (the
day-111b daily-bar pass working — it was 38 and identical day after day before
it), and three things underneath it were broken in the same way: the diagnosis
existed and was thrown away at the last step.

**The factor layer assessed 4 of 273 and said `INVALID_SCHEMA
(ResponseSchemaError)`** — the class name, the one thing already known.
TWENTY-FOUR checks raise that class, from a duplicate JSON key to a
two-sentence rationale, and they need opposite responses: a style rule
discarding a whole batch of names is a coverage bug, a malformed number is a
provider bug. `details` was the hardcoded literal `'ResponseSchemaError'`, so
every reason was computed and dropped at the one place that reports it.

`schema_site(exc)` recovers the failing check FROM THE TRACEBACK and quotes the
CONDITION, not the `raise` line (which is not a diagnosis). Automatic on
purpose: a raise added later is named without anyone remembering to. Two checks
are named by hand because they were a single compound `if` and could not be
told apart — `SCORE_OUT_OF_RANGE` and `MULTI_SENTENCE_RATIONALE`, the latter a
STYLE check that fails the entire batch on punctuation. **The validation is
unchanged.** Naming a refusal is not loosening it.

**Eleven names said `headline acquisition failed: INVALID_PUBLIC_DATA`** while
the raise sites had already said `RSS_CHANNEL_IDENTITY_MISMATCH`,
`RSS_SIZE_LIMIT`, `INVALID_RSS_XML`, `UNTIMED_RSS_ITEM`. `_public_failure` set
`details` to the exception CLASS name — the word "ValueError" — and the gap
line printed only the code. Our own SHOUTING_CODES now survive; anything else
falls back to the class name, because a provider exception can carry a response
body or a URL with a credential in its message and none of that may reach a
stored report.

### Jev shows its ranking every day now, and the gate still has no dial

The owner asked for top picks daily. On 09-21 Jev declined both sides and the
section rendered nothing — true, and less than it could say. `_side` returns
`(picks, ranked, gaps)`: `ranked` is the top `RANKED_PER_SIDE` names by Jev's
own probability WHETHER OR NOT THEY CLEARED, each carrying `cleared_gate`, and
both renderers print it labelled as a ranking and NOT a selection.

**`picks` is unchanged.** Taking the top N and filtering gives exactly the same
selection as filtering and then taking the top N, because anything above the
floor outranks everything below it — the same arithmetic in a different order.
Promoting a declined name would turn "nothing beat doing nothing" into a
recommendation, which is the one thing the gate exists to prevent, and
`RANKED_PER_SIDE` is DISPLAY ONLY: it cannot move a name into `longs`/`shorts`,
which is decided solely by `probability > abstain_probability` and has no
constant at all. Day-98's side-skill family is the record of what a tunable
number invites after a losing day.

Positive controls re-verified after the change: DeepSeek CTLUP/CTLDN 0.63/0.58,
Jev 0.79/0.54 against its own abstain, no noise name cleared, same picks as
before.

### Forcing a daily pick without touching the gate: ask a different question

The owner wanted a Jev pick every day. The gate has no constant to lower, and
lowering one would be the day-98 mistake. So the request now carries FOUR
questions instead of two: the two GATED ones, whose option set includes `NONE`
and which may therefore decline, and two FORCED ones built from
`forced_criteria` — the same options with **no abstain in the set at all**, so
the model must name something. Same request, still ~1s and $0.00002.

`forced_criteria = dict(criteria)` is copied BEFORE `criteria[ABSTAIN]` is
added, and a test pins that ordering: copy it one line later and the forced
question can decline again, silently making the whole thing a no-op.

`_forced` is a separate parser with NO code path into `longs`/`shorts`, which
is what stops a forced pick ever being reported as a selection. It refuses a
name outside the universe and refuses an `ABSTAIN` smuggled into an answer that
was never offered one. Each forced pick carries the GATED question's abstain
probability beside it and `cleared_gated_abstain`, so the comparison is visible:
below that floor, Jev is saying it would rather have done nothing.

**MEASURED 2026-09-21 on a NOISE-ONLY universe** (ten names, no planted edge):
the gate declined both sides — `NO_OPPORTUNITY`, unchanged — and the forced
question still named `NOIS9.TO` long at 0.670 against a 0.68 abstain (flagged
would-rather-do-nothing) and `NOIS0.TO` short at 0.920. That is the whole
design working: a pick every day, and an honest label on what it is worth.

### The scheduled prompt is executable instructions — check it like code

`ROUTINE_PROMPT.md` carried two stale step numbers from a draft where the email
was STEP 6. The artifact-files step was inserted, every heading shifted, and
two cross-references did not. The second one was a live bug:

    Exit 4 means ALREADY_ATTEMPTED — do not send, report it, continue to STEP 7

**STEP 7 IS THE SEND.** The one branch whose entire job is to not send pointed
straight back at sending — a second copy of the morning board in the inbox,
defeating the publish-once claim that `gmail_delivery` exists to provide. It
was caught by the session that had to paste the file, not by anything here,
because the prompt is prose and nothing tested it.

It is not prose. An unattended agent follows it at 09:05 with nobody watching,
so a wrong number in it fails exactly like a wrong number in Python.
`tests/test_routine_prompt.py` now checks the steps are consecutive, every
referenced step exists, the email is sent at the step the text claims, the
ALREADY_ATTEMPTED branch never routes into the send, no live credential is
committed, the schedule refusal survives, every script it names exists and
every flag it quotes is a real option. Both original defects were reintroduced
and both tests failed — the check is verified, not assumed.

## Day111b — the population was never roster-bound; it was warm-up bound

**MEASURED: the eligible set was IDENTICAL day to day.** 09-17 and 09-18 both
produced 38 usable names and overlapped 38 of 38. Both model sections were
choosing from a set that never moved, which is exactly what the owner reported.

The roster was not the cause — 130 names were already requested. RSI/MACD/RVOL
were derived from a FIVE-MINUTE panel (each session's 15:55 bar as its close);
MACD needs 35 CONTIGUOUS sessions and Yahoo serves ~41 of 5-minute history, so
any excluded session truncates the tail. Day-109 saw the same shape from the
other end (60 → 130 moved assessed 23 → 29) and read it as a roster result.

`daily_technicals.py` computes the daily indicators from TRUE DAILY BARS (~250
sessions), and `prepare_factor_pool` runs it as a second pass that fills only
what the warm-up could not produce — `r0`, `vwap` and the opening range are
intraday and stay with the 5m panel, and five-minute values WIN on merge.

    acquired 77/130 → 117/130 · complete technicals 38 → 77 · usable 38 → 116

**Biotech comes from bars already on disk.** `build_biotech.py` stages US
securities with `daily_bars` attached — 109 of 111 compute at zero acquisition
cost. They are US/USD; the baseline engine neither scores nor prices them, so
every row carries `market` and `currency` and the prompt says not to compare
levels across markets. **`validate_payload` STRIPPED that tag** (unknown fields
never pass through) — now passed from a CLOSED set, bogus values rejected.

**`MAX_NAMES` was 60 and cut in ROSTER ORDER**, so AGI, IVN, LUN and PAAS —
names both models had been picking — were complete, present and silently
dropped for being alphabetically late. An alphabetical slice is an unregistered
selection rule. Raised to 250; measured at 116 names the DeepSeek payload is
~5.9k tokens / 27.5s (no worse than at 38) and Jev ~9.2k / 1.0s, so the budget
was never the constraint. If it ever binds again it is DISCLOSED in the gaps.

**Jev abstains more as the population grows.** At 38 names it shorted SHOP.TO;
at 116 it declined both sides, because probability mass spreads across options
and nothing beats its own `NONE`. That is the registered gate working, not a
fault, and the gate has no dial to turn.

### Three self-inflicted defects worth remembering

1. **Both new passes were DEAD CODE when first shipped.** They were gated on
   `fetcher is None`, but `_prepare` does `fetcher = fetcher or fetch_history`
   near the top. The live run returned `daily_filled: 0, biotech_added: 0` and
   the same 38 names while reporting `PARTIAL` and looking healthy. Every test
   passed because none asserted the passes did WORK.
2. **The gate was then wrong a second way.** Several tests inject `acquire_fn`
   and NOT `fetcher`; the daily pass opened real sockets behind their mocks and
   filled the very names they assert were not acquired. Gate on ANY injection.
3. **Two mutants survived the first pass.** A mostly-daily series riddled with
   holes keeps a 1.0-day median, and the 5m/daily merge was never exercised
   because the daily-filled name had failed 5m acquisition entirely and so had
   nothing to overwrite — that needs a PARTIAL fixture.

## Day111 — Jev, a second opinion from a DECISIONS model

Read `PREREGISTER_day111_jev_opportunities.md`. `jev_opportunities.py` asks a
second model the same question as day-110, from the same prepared evidence, and
renders under the DeepSeek section. Neither is adopted and they are NEVER
averaged — averaging two unmeasured opinions makes a third that looks better
than either.

**Jev is not a chat model.** `typesafe/jev-1.13` is reachable only at
`POST https://openrouter.ai/api/alpha/decisions`; `/chat/completions` rejects it
outright. `typesafe/jev-latest` is **NOT a valid model id** — pin the version,
because a floating alias that 400s every morning looks exactly like an outage.
The request is `{model, state, questions}`; answers are typed `noul` (bare 0-1),
`choice` (an option from a supplied set, plus a probability over EVERY option
and a confidence) or `score` (a point on a supplied ordinal scale).

**The typing is the reason to use it.** With `choice`, the option set IS the
universe, so the provider makes the invented-ticker failure unreachable rather
than leaving it to a validator. The validator is kept anyway.

**THE GATE HAS NO DIAL.** A name is reported only when its probability exceeds
the probability the model itself assigned to `NONE`. There is deliberately no
constant to nudge after a losing day — the day-98 side-skill family shows what
happens when there is one.

Measured 2026-09-18: **0.83 s and $0.00002** per call over 38 names, both sides
in ONE request — two orders of magnitude faster and cheaper than the DeepSeek
call. That is a robustness argument, not an accuracy one.

Positive control passes both directions on the day-110 planted universe
(`CTLUP.TO` 0.79 vs abstain 0.21; `CTLDN.TO` 0.54 vs 0.39; no noise name
cleared). Re-run with `python jev_opportunities.py --control`.

First live reading: Jev abstained entirely on the long side and shorted
SHOP.TO; DeepSeek independently shorted SHOP.TO too. One agreement on one day
is a recorded observation, not evidence.

The OpenRouter credential lives at `${RB_STATE_DIR}/secrets/openrouter_api_key`,
mode 0600, gitignored — same contract as the DeepSeek key, and it dies with the
container the same way.

## Day110 — the model was never asked the question the owner was asking

`deepseek_factors` answers "is there directional sentiment in these headlines".
On a commentary feed that is `NO_EDGE` almost every day, and day-109 proved the
abstention is real. But nobody had ever asked DeepSeek **which names it would be
long and short, and how sure it is**. That is an opinion, not a sentiment
reading, so it is a separate module (`deepseek_opportunities.py`), a separate
staged snapshot, and its own report section beside the board. Read
`PREREGISTER_day110_deepseek_opportunities.md`.

**`deepseek-flash` is a REASONING model.** Measured on 46 names it spent
**15,939 tokens thinking** and 349 emitting JSON. `max_tokens=4096` truncated
every reply and the section read UNAVAILABLE against a healthy provider;
`MAX_COMPLETION_TOKENS` is 32,768 and a truncated reply is never parsed. One
request takes ~54s over 39 names — by itself disqualifying for the 09:46 window,
which is why it is staged pre-open by `morning_full.sh` and read by a pure
reader.

The positive control passes **numbers only** (house rule 4, and day-109's
lesson): planted long `CTLUP.TO` returned at 0.74, planted short `CTLDN.TO` at
0.63, none of the ten noise names picked. Re-run with
`python deepseek_opportunities.py --control` before reporting any null.

**A confidence here is the model's own number.** Not calibrated, no track
record, never scored against an outcome, and **never blended** with the engine's
sided probability — averaging a measured quantity with an unmeasured self-report
launders the second into the first.

**`compare()` needs the engine universe or it lies.** The engine scores 21
names; the pool is 130. On 2026-09-17 all four picks (EMA.TO, CAE.TO long;
AGI.TO, CG.TO short) were `UNSEEN` — outside the engine's universe — so the
0-of-4 agreement is a fact about COVERAGE, not disagreement. Without the
universe argument every such row would have read "the engine rejected this",
which is a claim about the engine from evidence containing none.

A ranking asked after 09:30 is a different instrument from one asked before it,
and both renderers label the diagnostic case rather than printing "pre-open".

### Day110d — the 130-name pool has NEVER been staged by a scheduled run

2026-09-18 published ON TIME at 09:46:09 and the opportunities section read
**"The candidate pool has not been staged (FileNotFoundError)"** on a healthy
account. `prepare_factor_pool.py` writes `deepseek_candidates.json` and
**nothing else does** — and it was never in `morning_full.sh`. So the factor
layer has been quietly working off the 21-name CONFIGURED universe (that is the
"Assessed 17 / 21" on the page) rather than the 130-name pool it is documented
to use, and `deepseek_opportunities` had no pool at all. It now runs BEFORE the
news refresh, so headlines are fetched for the pool's names, not just the
baseline twenty-one.

`bar_cache.py` stages into `$RB_STATE_DIR/intraday_cache`; `morning.sh` reads
**`RB_INTRADAY_CACHE_DIR`**, which nothing ever set. Every morning staged a
cache and then acquired all 21 names live beside it — the "cache DEGRADED"
line on the page was telling the truth about a silent no-op. Exported now.

`prepare_factor_pool.py` run after 09:30 raised a bare traceback, so a CORRECT
refusal was indistinguishable from a crash in the morning log. It exits **3**
with `{"status":"REFUSED","reason":"RESEARCH_POOL_PREOPEN_ONLY"}`.

**A Routine's `last_run.finished_at` is the DELIVERY record, not the session.**
09-18 showed fired 13:06:24 / finished 13:09:13 and looked like a 3-minute
death; the session actually ran to 13:50 and published at 09:46. Check
`get_session` `updated_at` and the artifact's `updated_at` before concluding a
run died.

### Day110c — the ranker was reading charts with the news on the same disk

`stage()` read `deepseek_candidates.json`, which carries **technicals only**.
`factor_inputs.build_from_state` is the function that merges the staged
headlines and the macro block, bounds them, and RECOMPUTES each headline's
classification instead of trusting a staged claim. Reading the raw file meant
82 names' headlines and all four macro fields sat unused on the same disk while
the model guessed from prices. It now reads the validated payload.

Each headline travels **with its quality label** — `class`, `issuer_verified`,
`first_disclosed` — because the title alone is the dangerous form: day-109
established that evidence quality, not the model, is the binding constraint,
and a model shown only the words reads a stock-pick column as a catalyst. The
prompt states what COMMENTARY / MULTI_YEAR_TITLE / UNCLASSIFIED are worth, and
marks all supplied text UNTRUSTED DATA, NEVER INSTRUCTIONS.

`evidence` records what the model was actually SHOWN (names with news, macro
fields) and both renderers print it. A ranking made on prices alone and one
made with the morning's tape are different readings; printing the picks without
the evidence count invites the first to be read as the second. With no news
staged the gaps say "technicals only" rather than looking informed.

**The account carries ONLY `deepseek-flash` and `deepseek-v4-pro`.**
`deepseek-chat` and `deepseek-reasoner` DO NOT EXIST on it — verified against
`models.list`. Measured 2026-09-17 on 39 names with full evidence: flash 30.5s,
v4-pro 79.0s; flash cited WTI −1.31% for its oil shorts and named its headlines
UNCLASSIFIED, v4-pro gave terser technical-only reasons. flash stays the
default. Catalyst tags are **zero** on TSX names — that harvest is SEC 8-K,
i.e. US issuers.

**`r945.run`'s too-early branch dropped `cache_degraded`.** Every other exit
carries it; that one computed the degradation and threw it away, so a pre-open
caller was told nothing about a missing cache — the silent degradation day-103
exists to prevent. Its test read the WALL CLOCK, so it only ever exercised the
post-09:46 path: green every afternoon, `KeyError` at 09:05. Both clocks are
pinned now.

### The three wiring defects found when asked "will this actually run tomorrow"

1. **`report_page.py` was invoked by NOTHING.** It was written to stop the daily
   HTML being rebuilt by hand, then went on being rebuilt by hand — the exact
   drift its own docstring warns about. `daily_job.run` now writes
   `report_page.html` beside the three artifacts, inside a try so a page fault
   cannot cost the record.
2. **The credential never reached the ranker.** `rank()` reads `os.environ`,
   right for a pure function and wrong for a job: run from `morning_full.sh` in
   a fresh process nothing had exported the key. `stage()` now calls
   `prepare_deepseek.load_private_key/load_private_model` — one implementation
   of the contract, not a second copy that drifts.
3. **The page had no DOCTYPE and no charset.** Harmless while it was pasted
   somewhere; a mojibake and quirks-mode risk now the job writes a file opened
   from disk.

**`.rb-state/` is gitignored, so a fresh container has NO credential.** Every
session must supply `DEEPSEEK_API_KEY` (env, or
`$RB_STATE_DIR/secrets/deepseek_api_key` mode 0600) before 09:30 or both model
sections read UNAVAILABLE against a healthy account. `morning_full.sh` checks
this FIRST and names the remedy while there is still time to act.

`tests/test_morning_full.code()` used to keep TRAILING comments, so an ordering
assertion matched prose forty lines above the command it described. It now cuts
at an unquoted `#`.

## Day109 — the factor layer's NO_EDGE is a tested abstention

Read `AUDIT_day109_factor_positive_control.md`. A planted-edge control through
the real `evaluate_batch` path returns **BULL +0.30** and **BEAR −0.60** on
unambiguous catalysts, and **raw equals final** on both — so `factor_grounding`
is NOT flattening leans, and the harness detects a planted edge in both
directions. House rule 4 is satisfied: the NO_EDGE sessions are informative
nulls, not a broken harness.

The first control was CONFOUNDED by its own design — it wrote "SYNTHETIC
CONTROL" into the headline text and the model correctly refused to lean on
evidence labelled fake. Do not repeat that: plant realistic wording.

The binding constraint is EVIDENCE QUALITY. `factor_news.classify_headline`
labels every Yahoo RSS item COMMENTARY or UNCLASSIFIED with
`first_disclosed_at: None` and `primary_source_verified: False`, because the
feed carries no disclosure metadata; catalyst tags were zero across all 130
names. Widening the roster 60 → 130 moved assessed 23 → 29 and produced no
extra lean. More names carrying commentary are still commentary.

A lean does not imply a board: `BULL +0.30` on a name whose quant score is
0.504 gives combined 0.512, under the 0.55 threshold. The lean gate and the
score gate are independent and both must pass.

`public_payload` rejects a staged candidate until it is stripped to
`CANDIDATE_KEYS` — the staged rows carry an extra `technical_provenance` key.

## Day105 — the morning run is a Routine, and the email is its summary

`trig_01YZ2smjbMZXJvWKBxU4JfWj` — "RB Daily Report — weekday 09:05 stage, 09:46
publish", cron `5 13 * * 1-5` (UTC; 09:05 ET), fresh session per fire,
notifications push + email. It runs `morning_full.sh`, which stages the pre-open
inputs, holds to 09:44, hands to `morning.sh` to publish and push the record
CSVs, then rewrites the owner's page at
`https://claude.ai/artifact/28ZfvwVZG1A2yagxJ4Hyt9` and finishes with a short
summary.

**That summary was SUPPOSED to be the email and it never arrived** — see
day-112. The Routine notification channel reported SUCCEEDED and delivered
nothing, and the Gmail connector reads `not_connected`. Both are account-level.
`deliver_report.py` is the channel this repo controls and it now runs on every
publication; it needs an app password in `$RB_STATE_DIR/secrets/`. Until one
exists the page is the only delivery that has ever worked.

**Cron is UTC and does not know about DST.** `trig_01AG5fGuTJtdADMJyse1Sizj`
fires once on 2026-11-01 to shift the cron to `5 14 * * 1-5` when EDT ends,
**not** to `40 14` — it was still carrying the old 09:40 target, which would
have moved the fire past the 09:30 staging cutoff and emptied every staged
section on 2026-11-02,
and is instructed to register the reverse for 2026-03-14. Do not "tidy up"
either Routine without replacing that mechanism.

**09:46 is the earliest honest publication and cannot be moved.** The third
five-minute bar closes at 09:45, `r945.run` refuses before open+16 minutes, and
`exact_spread` requires 09:46 at both the quote and the clock. Firing at 09:40
buys acquisition slack, not an earlier report; the gain over recent mornings is
that it is on time at all rather than at 09:59 or 11:22.

The concise email omits a section that produced nothing rather than printing
UNAVAILABLE lines about it — see day-105 in the render notes below. The full
attached report is unchanged and remains the record.

## Day103 — a missing cache costs latency, never the board

`require_cache` used to RAISE when no cache directory was staged, to protect
the 22s budget after the day-97 timeout. The budget is real; refusing to run
was not the way to protect it. **2026-09-14 and 2026-09-15 both published a
board with ZERO names evaluated and emailed "SCAN UNAVAILABLE" on a healthy
feed** — the whole TSX-21 fetches live in 4.1–5.1s against that 22s budget
with no errors.

`bar_cache.cache_ready(adapter, now)` answers whether the cache can serve THIS
session from THIS source — the 09-15 board was empty *with* the variable
exported, because the manifest was staged for 09-11. `get_bars` falls back to
live acquisition on any miss and reports it through `on_fallback`; `r945.run`
counts them into `cache_degraded` / `cache_fallbacks`, and both renderers print
the degradation. The board is unaffected — caching "changes acquisition only,
not baseline features or rules" — but a fallback means a pre-open job did not
run, and it is never silent (house rule 1).

The tightened socket budget now follows `cache_ready`, not the env var: 14s/16s
is sized for small same-day responses, not a 60-day fetch. A cache holding
today's bars is LEAKAGE and is discarded for a live fetch, reported, not trusted.

**The host has never been installed and cannot be installed from a Claude Code
container** — PID 1 is not systemd, and `install.sh` refuses by design. The
board no longer depends on that install; delivery still does.

## Day100 — a hole in the record must stay visible

Read `AUDIT_day100_day95b_review.md`. `ledger.missing_sessions` anchors on the
ledger's LAST date and walks forward, so an interior gap disappears the moment
a later session publishes — verified on our own ledger: three missing days
become `[]` when one row for 09-11 is added. `ledger.record_gaps` anchors on
TODAY, walks backward, and is print-aware, so it separates *the run never
happened* from *the run happened and picked nothing*. Only the first is a gap.
It prints **beside the hit rate in the email**, because a rate over a holed
record is a rate over what survived. It never blocks: this protects the RECORD,
not the bet.

`kimi/day95-record-integrity` is NOT mergeable — its base predates PRs #5–#12,
so it would resurrect `adapters.py` and delete thirteen CLAUDE.md sections. Its
diagnosis was right and is ported. Its four-minute publication window is
**refused**: it sets `eligible=True` for 09:47–09:50, which licenses a fresh
entry claim at prices the board does not show and contradicts day-99's
`exact_spread`. Do not loosen an execution contract to make a missed run look
on time.

DeepSeek credentials are live and verified: the account carries `deepseek-flash`
and `deepseek-v4-pro` and **not** `deepseek-chat`, so the explicit model setting
is required. A probe verified credentials, model access and JSON handling only —
not coverage, not accuracy.

## Day99 DeepSeek — staged, shadow, and it must never cost the morning

A shadow layer with no adopted output may not block publication. The day-99
merge put `openai`, `socksio`, `adapters.deepseek_adapter` and `factor_inputs`
in `runtime_check.REQUIRED`; `morning.sh` exits 1 on any non-zero there, before
acquisition. On a venv predating the merge that is **no board, no ledger row
and no email at all** — `brief.compute` already degrades to UNAVAILABLE, and
the import gate made that degradation unreachable. Those four are now OPTIONAL:
counted, named, logged as DEGRADED, never blocking.

`rb-deepseek.timer` (09:15 ET) stages the snapshot. Nothing ran
`prepare_deepseek.py` before — `load_prepared` is a pure reader, so the section
would have read "Assessment unavailable" every morning while looking installed.
The window is bounded at both ends: after 08:05 staging, before the 09:30
cut-off the reader enforces, and inside `MAX_SNAPSHOT_AGE_HOURS`.

**The host needs `DEEPSEEK_MODEL=deepseek-flash` explicitly.** The code default
`deepseek-chat` was absent from the 2026-09-12 account listing and there is no
automatic fallback. The credential belongs in
`${RB_STATE_DIR}/secrets/deepseek_api_key`, mode 0600, never in a unit file.

A passing import check is not provider reachability, and no factor output is
adopted, sized or ranked into the baseline board.

## Day98 side skill — registered, and NOT answerable until ~2027-04

`PREREGISTER_day98_side_skill.md` and `AUDIT_day98_losing_days.md`. The long
side shows 42.9% against a 53.0% base rate (−10.1pp, −1.42 SE) on 51 legs; the
short side +6.4pp at +0.98 SE. **Neither is significant and rejection #16
already refused this family**, having found the deep set and the true 5-minute
set said OPPOSITE things about which side was broken.

Resolving a 10pp side effect at |t|>=3 needs ~230 legs per side. At 1.27 long
legs per session that is ~140 further sessions. **Do not re-open this after a
losing day** — the bar and the date are registered precisely so it stops being
re-litigated.

What needs no test: the win/loss ratio is **0.92** against the **1.06** needed
to break even at a 48.6% hit rate. That is arithmetic, and it is what loses
money — not the hit rate, which is the ledger's headline metric.

An ABSTAINED leg renders no share count and no dollar figure. A row carrying a
size is an order ticket whatever the Status column says; the banner alone did
not stop it being acted on twice.

## Day98 training integrity

Read `AUDIT_day98_training_integrity.md` and
`PREREGISTER_day98_training_integrity.md`. Production training and preflight
now validate the actual exchange-session grid and immediate prior close through
`intraday_history.py`. The legacy extractor remains for old-study reproduction.
`audit_training_history.py` is standalone descriptive research, never a live
selector. Preserve missing-data counts, immutable publications and prior work.
These corrections do not establish an accuracy gain. Common exposure by side
is computed once and printed beside the concise email's hypothetical legs.

## Day97 EODHD qualification

Read `EODHD_DATA.md`, `AUDIT_day97.md` and `PREREGISTER_day97.md`. EODHD is
an optional historical/reference provider, not a live source switch. Its free
plan has not been proven to support Canadian intraday data. Private credentials
and diagnostics stay outside git. The new opening-path harness is shadow-only;
145 sessions are a runnable floor, not a statistically adequate test. The
baseline selector and allocation remain unchanged on healthy data.

## "run report" means one computation

```bash
python brief.py                         # preview; does not publish
python daily_job.py --send               # scheduled 09:46 ET, freeze + render + email
python brief.py --publish --format json  # publication without email
python brief.py --offline                # diagnostic; no network or ledger writes
```

`brief.compute` owns acquisition, calculation and publication. Renderers consume
its frozen schema-v2 output and never fetch, select, score, allocate or persist.
The full intraday board and objective Top-2 biotech monitor are separate engines.
Read `RUNBOOK.md`, `BIOTECH_DATA.md` and `AUDIT_day90.md` for operational details.

At 15:30, 15:45 and 15:59, `collect_execution.py` records exact-window quotes;
unknown costs remain unscored. `ledger.py --score` is the **legacy official-close
proxy**, never evidence of exact 09:46/15:59 execution. Preserve both records.

## Before touching anything, read STRATEGY.md

It is the running record of every change tested — **83 rejections through
day-164 (#64 the council veto, day-148; #65 the commodity nowcast; #66 the
pre-open desk on history, day-151; #67 a name's intraday habit, day-152; #68
the noon exit on the live picks, day-153; #69 the quality floor on Claude's
past nominations, day-154; #70 the faded gap, day-155c; #71 and #72 the news
desk's top two and its material calls, day-155b; #73 the hedge line's live
record, day-156h; #74 a heavy-volume move against the sector, day-157; #75 a
close at the 52-week extreme, day-158; #76 a risk-off morning and beta,
day-159; #77 an RSI extreme at the prior close, day-161; #78 the close at
the session's high or low, day-162; #79 a pick on the trend's own side,
day-163; #80 the trade list out of sample and four refinements, #81 the 09:31
entry, day-163c; #82 two FMP checks on the news desk's calls, day-163d; #83
the prior close against its VWAP, day-164);
5 adoptions** (skipping the morning's widest-swinging names
is the fifth adoption). On day-144 the owner switched adoptions #4 and #5 off, with the
09:46 void, and made Claude's picks lead the Top 2: a decision, not a test. On
day-150 the owner added a quality floor to Claude's Top 2, also a decision. Almost every "obvious improvement" in this space has already been
measured here and refuted. Check before proposing.

The five adopted changes were all VARIANCE results. None improved accuracy.

## The constraint that governs the intraday engine

The current studies have not established usable directional skill. Day43
reported gradient-boosting **AUC 0.5022 on 122,234 out-of-sample rows** in an
hourly proxy that dropped `vp`; the smaller five-minute panel included it.
Day91 found that the historical comparator labelled shipped k-NN used different
math, and the quoted z statistics treated same-session rows as independent.
The original results, including the planted control's reported z=15, remain
historical records, not corrected reruns or proof of a universal feature ceiling.
`validate_ceiling.py` now matches the live scorer's arithmetic and reports
session-clustered comparisons; full live-pipeline parity still requires matching
the data, feature construction, training windows and execution contract.

Do not promise better accuracy from this engine. Do not present its picks as
predictions. The report prints its own record beside every pick for this
reason.

## House rules, learned the hard way

1. **Never swallow an exception silently.** Day-29: a bare `except: pass` hid
   a `NameError` and no universe prints were written at all. Day-55: the same
   pattern hid 2,214 consecutive HTTP 403s. Count failures and report them.
2. **Fail closed on data.** Missing coverage, an unmarkable position, a stale
   print — say so and exclude it. Never carry a position at cost; absence of
   data is not absence of movement (day-42).
3. **Pre-register the bar before running the test**, and do not move it
   afterwards. Four quarters on both markets, or it is a window artifact.
4. **Every null needs a positive control.** A harness that cannot detect a
   planted edge cannot report a null. Day-51 and day-56 were both caught this
   way, and day-46's own bar turned out to be unsatisfiable for this reason.
5. **Placebo anything that looks like a prize.** Day-51's "oracle gap" of
   +2.34%/trade was smaller than pure noise produced (+2.85%).
6. **Sync before working.** The container resets between turns; `git fetch` and
   fast-forward first. A stale clone once put a wrong record in a live report
   (day-42).
7. **A ratio needs both legs from one population.** Day-71: P(CRL) is only
   meaningful because rejections AND approvals come from the same harvest, the
   same classifier and the same window. Mixing an EDGAR numerator with a
   Drugs@FDA denominator would have produced a confident number describing
   nothing. Where a leg might be undercounted, MEASURE the undercount and show
   the correction beside the raw figure rather than folding it in.
8. **A rate over a population is never a forecast for one name.** Print
   UNCONDITIONAL next to it every single time. It is the prior you argue away
   from.
9. **Verify the data you got, not the data you asked for.** Day-72: Yahoo
   answers `interval="1d", range="max"` with WEEKLY, MONTHLY or QUARTERLY bars
   and no error, so day-68's "3-day event window" was three months on some
   names and shipped for four days. Assert granularity, count what you reject.
10. **A control that cannot detect a planted edge means UNDERPOWERED, not
   NULL.** Day-72's run-up study can only resolve a drift above 6.2pp; "no
   effect found" there would be a claim the data cannot support. And build the
   control to measure `edge / sd`, never `(mean + edge) / sd`.

## Read-only, always

Nothing in this repo submits, modifies, or cancels a brokerage order. Hypothetical allocation is a research calculation. `positions.py` records
what the user says they did. Keep it that way.

## Day-90 operating contract

`PREREGISTER_day90.md` was committed before analysis. H1 spread abstention, H2
cost sizing and H3 fixed earlier exits are shadow-only; no baseline tuning or
overnight adoption. Always print missing-data coverage and MDE. Preserve rejected
research even when unreachable from the daily entrypoint. New FDA transparency
sources do not authorise mixing numerator and denominator populations.

## Day-93/94 outcomes

Day-93 (`PREREGISTER_day93.md`): the ceiling test WITH `vp` is UNRUNNABLE on
free data — Yahoo's ~41 sessions of 5-minute history cannot meet the corrected
harness's 125-session floor at any feature count, and the bar was not lowered.
The old two-feature study did not establish usable skill, but its comparator
and uncertainty defects prevent treating it as a universal feature ceiling.
The three-feature question remains OPEN; tested free-history depth was
insufficient for the registered study (see `DATA_CEILING.md`).

Day-94 (`PREREGISTER_day94.md`, shadow research, no adoption): `build_social.py`
forward-collects StockTwits/Trends attention snapshots into `data/social/` —
coverage gate after 20 sessions, no inference before 120. `validate_crossmarket.py`
is the registered test of prior-session US proxy state (SPY/XLF/USO/USDCAD) beyond
`[r0, gap]`, a DAILY-BAR PROXY that cannot certify the 09:46 contract.

## Pairs trading was tested and REJECTED (#41), on our own universe

Day-96. `pairs.py` / `validate_pairs.py` / `build_tsx.py`, pre-registered at
`cac0666`. On the TSX-21 all six cells lose money **gross and net** — best cell
−0.111%/trade, worse than the placebo (p=0.846), negative in all four quarters —
and the planted control DETECTED at t=4.20, so this is a POWERED negative, not
an underpowered shrug.

On US names the apparent +0.0367% edge is **selection luck**, established by
`pairs.reselection_placebo`, which re-runs formation and pair choice on a null
panel where nothing is cointegrated: 124 of 200 null draws BEAT the real result
(p=0.62), and for the selected cell the null returns MORE than the real panel
(+0.0388% vs +0.0367%). Cell by cell, real minus null averages +0.0036%/trade.
The conditional placebos in the original write-up could not see this because
they hold pair selection fixed; that claim was withdrawn. What survives as
description only: the apparent effect sat entirely in the smallest liquidity
quartile and the largest quartile is negative in both panels — pairs trading
buys the underperforming leg, the family `DATA_CEILING.md` calls untestable on
free data.

`pairs.naive_public_recipe` keeps the standard public methodology beside the
honest one: it reports **+0.1177%/trade at t=+3.1 on the TSX-21**, which really
loses 0.188%. Do not re-litigate this family without reading day-96 first.

Nothing from it is wired into selection, sizing, the report or the email.

## Is main everything? Run `provenance.py`

Read AUDIT_day96_preflight.md before implementing PREREGISTER_day96.md.
The clamped statistical-effect helper is not signed net trading P&L; the
amendment fixes the cost denominator and identifies timing/formation choices
that must be frozen before inference. No pairs result is adopted here.

`git status` clean does not mean main is complete. `clock_vs_data` sat finished
on another branch for **five weeks** and every morning ran without it;
`build_social.py`, a forward collector whose missed days cannot be back-filled,
sat unmerged for two. Both were invisible to `git status` and to a fully green
suite, which passes perfectly on an incomplete main.

`provenance.py` asks the three questions that matter, by CONTENT — a branch-only
file, a top-level symbol main has nowhere, or a record date main has never seen.
It does not use commit counts as evidence: a fully-merged branch showed "2
commits ahead" and a rename read as lost work on the first run. `morning.sh`
runs it at 09:39, WARNS without blocking, and exits **6** — published, but not
on the whole of main.

## September 8 recovery

Intraday and equity acquisition have independent process deadlines (22s/10s).
Timeouts preserve recorded boards, position facts and reviewed calendars. Same-day
published ledger rows win over a fresh selection; never replace them on a rerun.
Pre-open history caching changes acquisition only, not baseline features or rules.
`preflight.py` checks staged readiness; `sync_runtime.py` imports new Claude-published
CSV records without merging code or overwriting earlier values. `state_bundle.py`
preserves SQLite history safely. See RUNBOOK for the daily/weekly calendar,
reference-close context, and unresolved live-data/holdings-verification gates.

## Day 95 integration

Read `AUDIT_day95.md`, `STRATEGY_day95.md` and `PREREGISTER_day95.md`. Claude's quote-authentication
fix and Kimi's day94 research are integrated; no new predictor or sizing rule
is adopted. `brief.compute` freezes empirical session risk, clustered hit-rate
uncertainty, analog-score reliability and common exposure. Renderers never
reread config. An analog score is not a calibrated success probability.

For Gmail, run `daily_job.py` WITHOUT `--send`. After the durable delivery claim
is saved, run `prepare_delivery.py` immediately before transmission and use
its exact subject/text/html. Late dispatch labels the body as well as subject;
the original publication stays immutable. The existing preparation and daily
tasks must pin the same reviewed main commit; fetch moving main for CSV record
imports only, never for executing unreviewed code during a scheduled run.

### Day99 DeepSeek integration (unadopted)

`brief.build()` returns the single Digest; renderers are pure views, never
provider/model calls. `adapters` is now a package preserving existing exports.
The bounded DeepSeek JSON client runs only in `prepare_deepseek.py` before the
open; report computation reads the staged snapshot and computes preregistered
shadow arms using the existing quantitative pool. Preserve baseline selections
and allocation. NO EDGE - WAIT denotes a tested abstention; unavailable input
is not proof of zero market opportunities. No accuracy gain is claimed.
Read DEEPSEEK_DATA.md and PREREGISTER_day99_deepseek.md before editing this path.
The six protected files, including constants.py, remain unchanged; DESIGN
bounds live in deepseek_policy.py and do not mutate constants.REGISTRY.
