# PREREGISTER day-155b: the news desk's top two by its own score (owner, 2026-11-24 evening)

Registered 2026-11-24 at about 22:30 ET, before any return in the record was
split by confidence or by materiality. The script, `newsdesk_confidence.py`,
is committed in its own commit before it runs. It gets one look, tonight, and
reads the committed record only (`data/news_calls.csv`), so it costs nothing.

## The question

The owner, after 11-24: look at the confidence scores "to see the ones that
are actually tested to be the most correct … maybe the top two news desk picks
that will have a highest score".

* **The rule as the owner would see it.** The email already orders the news
  desk's calls by material first, then the model's own confidence, then ticker
  (`news_desk.lines`). So "the top two by score" are the table's first two
  rows. Do they beat the rest of the same morning's calls?
* **A second split:** the calls the model marks material against the ones it
  marks routine.

## What is already known

* **On the day-122 replay** (419 releases, the same prompt; `AUDIT_day122_releases.md`),
  09:45 → close against XIU:
  * all calls: +0.11% a call, t = 0.83;
  * confidence ≥ 0.6: 123/222 right (55%), +0.06%, t = 0.34;
  * material only: 129/256 right (50%), +0.04%, t = 0.20.

  Neither split did better than the whole.
* **On day-142's replay** (the open wording), the splits were descriptive and
  short of any bar: material +0.14% (day-122 wording), routine −0.11%.
* **Model confidence has not sorted outcomes elsewhere in this record:**
  * day-117: DeepSeek's desk confidence was not calibrated;
  * day-132b T1: the top-confidence pick did 0.20% worse than the rest;
  * day-145c: a model's first-named nomination was no better than its second;
  * day-154: Claude's confidence ≥ 0.50 leaned the wrong way.
* **Expect UNDERPOWERED.** The live record is short.

## The population

* **The FULL arm** of `data/news_calls.csv`, sessions 2026-10-02 → 2026-11-24.
  It is what the email prints, under prompt version `day122-v1`.
* **Counted at registration** (no return read): 221 calls over 35 sessions,
  208 with a 09:45 → close outcome. 141 are LONG and 80 SHORT; 131 are
  material and 90 routine. 32 sessions have three or more calls.
* **The outcome** is the ledger's `w945`: side × (the name's 09:45 → close
  minus XIU's), in %. It is the window the scoreboard's news desk line uses.

## H1 (primary): the top two against the rest of the morning

* **The order.** Each session's FULL calls, all of them whether scored or not,
  are sorted with the email's own key:
  * material first;
  * then confidence, highest first;
  * then ticker.

  The first two are the top two; the others are the rest.
* **The statistic.** For each session with at least one scored top-two call
  and one scored other call:
  `d = mean(w945 of the scored top two) − mean(w945 of the scored rest)`.
  The test is over the session series of d.
* **The machinery** is day-145's (`best_first.py`): a paired t over session
  means, a one-sided sign-flip placebo with 10,000 draws at seed 156, and the
  halves in session order.
* **TOP2_BETTER needs all of:**
  * mean d > 0 with t ≥ 3;
  * placebo p < 0.01, upper;
  * both halves positive;
  * the top two's own mean w945, over every scored top-two call, above the
    0.13% round trip.
* **TOP2_WORSE** is the mirror: t ≤ −3, the lower placebo p < 0.01, and both
  halves negative. It is reported to the owner.
* **The control.** Every d is centred on zero and 1.0% is added, then the same
  t is taken. If that t is below 3 the verdict is UNDERPOWERED. The smallest
  difference detectable at 80% power is printed: (3 + 0.84) × sd / √n.
* **Anything but TOP2_BETTER is rejection #71.** Rejection #70 is held by lab
  item 17, the faded gap, which was registered first and runs on 11-25.

## H2 (secondary): material against routine

* **The groups.** Every scored FULL call, labelled material or routine by the
  model, each in its session's cluster.
* **The test.** Day-140's arm A (`fixpack.arm_a`, seed 156, 2,000 label
  shuffles): material minus routine, a session-clustered t, the one-sided
  placebo, both halves in session order, and at least 10 calls in each group.
* **MATERIAL_BETTER needs:**
  * arm A to PASS;
  * the material calls' mean above the 0.13% round trip;
  * a planted 1.0% (each group centred, then 1.0% added to the material
    calls) to show at t ≥ 3. Without that the verdict is UNDERPOWERED.
* **Anything but MATERIAL_BETTER is rejection #72.**

## Beside the verdicts (descriptive, never a verdict)

* **Confidence:**
  * buckets (≥ 0.65, 0.60, 0.55, below 0.55);
  * the rank correlation of confidence with w945.
* **The same splits on other bases:**
  * the raw return, `w945_raw` (unhedged, the way the owner trades it);
  * the PREOPEN arm (asked at 09:20), on its own registered window, open →
    close against XIU (`w_day`);
  * the HEADLINE arm.
* **The market:**
  * LONG against SHORT, and the share of LONG calls;
  * each session's mean raw result against XIU's own 09:45 → close.
* **When the FULL and HEADLINE arms take opposite sides** (the email's "From
  the title alone" column): how often the FULL side was right, against the
  sessions where the two agree.
* **11-24 itself.**

## What a result changes

* **TOP2_BETTER** goes to the owner as a proposed "top two of the news desk"
  line. The owner has already asked for one, so it can ship as display, saying
  what the record shows and no more.
* **MATERIAL_BETTER** goes to the owner as a proposal to show material calls
  only.
* **Otherwise nothing is selected by score.** The table's order already puts
  the highest scores first, and the owner is told the record does not show
  that they are better.
* **The display fixes the owner asked for tonight do not depend on either
  verdict.** They are a clarity change, made for the high-stress morning, and
  are not a claim that any call is more accurate:
  * the conflicting second side column comes out of the email;
  * the releases the model itself calls routine ("no expected impact") get
    their own line rather than a row that looks like a call;
  * a call that contradicts a Top 2 pick on the same name is flagged.

## Not blind, said plainly

* **Known before this registration:**
  * the scoreboard's news desk total (106/208 right, +0.15% a call);
  * the replay's splits above;
  * 11-24's six calls and their results. The 11-24 top two were GIB-A.TO
    (−0.43%) and CM.TO (+0.42%); the rest were JWEL.TO +0.37%, SCR.TO
    −1.01%, DOL.TO (short) +0.28% and TOY.TO −1.50%.
* No other session's confidence or materiality split has been computed.

## Cost

* None: the committed ledger, no API call, no model.

## Amendment 1 (2026-11-24, after the verdict, before any session it covers): the forward look

* **The verdicts were NULL** (`AUDIT_day155b_newsdesk_confidence.md`). H1's top
  two minus the rest was +0.56% a session (t = 1.93). H2's material minus
  routine was +0.75% (t = 2.88). Both were powered for 1.0%.
* **A fresh sample decides.** H1 and H2 are judged again, unchanged, on
  sessions from 2026-11-25 only:
  * the same population rule, the same order, the same machinery, the same
    bar, the same controls and seed 156;
  * the look comes at the 60th new session with a scored FULL-arm call, and
    there is one look;
  * no session up to 2026-11-24 enters it.
* **Why 60.** At the live record's spread, a true 0.75% material edge reaches
  t = 3 with about 80% power near 60 sessions. A true 0.56% top-two edge needs
  about 130 sessions, so H1 may read UNDERPOWERED at the look.
* **What it changes.** A pass goes to the owner as a proposal: show only
  material calls, or mark the top two. Nothing live changes from it.

## Amendment 2 (2026-11-26, before any session it covers): the wire read from its sitemap and feeds

* **Why.** From about 09:31 ET on 2026-11-25, newswire.ca refuses the
  collector's list pages (HTTP 403), as it has refused the release pages since
  11-04. The 11-26 news desk read an empty window. The site's machine channels
  answer:
  * its RSS feeds, each the latest 20 releases with their openings;
  * the news sitemap named in its robots.txt: every release of about the last
    72 hours, with its minute, title and the issuer's tagged tickers.
* **From the 2026-11-27 session** (`newswire.collect`, day-156b):
  * the feeds are read first, and a release they hold takes its symbols from
    its opening, as a list card's did (`tickers_from` = 'opening');
  * the sitemap is read next. A release only it holds takes the issuer's
    tagged Toronto and Venture tickers, in their order ('tag'). A notice of
    the Canadian Investment Regulatory Organization (a halt or a resumption)
    takes none, as its opening names none;
  * the list is read only when the sitemap does not reach back to the last
    archived day.
* **Measured before this amendment** (11-26, on the archive's stretch from the
  list, 11-23 11:00 → 11-25 09:26, 277 releases; no return was looked at):
  * the sitemap held all 276 archived releases at the same minute, plus one
    correction notice;
  * where the opening named a TSX symbol (34 releases), the first tagged TSX
    symbol was the same on all 34;
  * the tags name a symbol on 38 releases whose opening named none:
    * the regulator's halts and resumptions (given none here);
    * fund families' distribution notices (their first tag is usually a
      fund, which the desk's equity filter drops);
    * some corporate notices of large issuers (RBC's poll, Scotiabank's
      Madrid branch, TD Asset Management's ETF launch).
* **So the population's rule becomes:** the release's first symbol from its
  opening when read, else the first of the issuer's tags. It differs from the
  registered rule only on a release whose opening names no symbol and whose
  issuer tagged one.
* **The verdicts read every call, unchanged.** That covers amendment 1's H1
  and H2 at the 60th new session, and day-122's Test 2 decision.
  * Each call records `tickers_from`: 'opening' or 'tag'. A row before 11-27
    is blank, which means 'opening'.
  * Each verdict prints the same statistic on the 'opening' calls alone beside
    it, as a description.
* **Nothing is known of a 'tag' call's return:** none was recorded before
  11-27.

## Amendment 3 (2026-12-02, before any session it covers): the tags as amendment 2 states them; FMP's copy of a refused release

* **Why.** On 2026-12-02 Part 6's edition read UNAVAILABLE (0 verified reads
  across 11 candidates: newswire.ca refuses release pages to this host), and
  the research arm's 09:31 calls missed the morning's biggest releases.
  * Scotiabank's and BMO's fourth-quarter results and TELUS's sale of a TELUS
    Health business reached the archive from the RSS feeds with no symbol.
    Their openings name none, and the sitemap's tags reached only releases the
    sitemap alone held.
  * Amendment 2's rule covers them ("the release's first symbol from its
    opening when read, else the first of the issuer's tags"). The collector
    fell short of it.
  * Every body was refused, so the FULL arm read each release by its title
    alone. Its BMO call (LONG 0.60) was made without BMO's results.
* **From the 2026-12-03 session:**
  1. **The symbol, as amendment 2 states it** (a correction of the collector,
     `newswire.fill_tickers`).
     * A release a feed holds, whose opening names no TSX symbol, takes the
       issuer's tagged Toronto and Venture tickers from the sitemap
       (`tickers_from` 'tag').
     * A regulator's notice still takes none.
     * A release whose opening named a symbol is never changed.
  2. **FMP's copy of a refused release (new).** When newswire.ca refuses a
     release's body, the FULL arm reads FMP's copy of the same release. The
     day-139 pre-open arm, which asks the same question, does the same.
     * The copy is FMP's press row for the issuer's US listing, at the same
       address or with the same normalized title.
     * It must be published within five minutes and carry at least 300
       characters. This is the edition's own match
       (`news_edition.fmp_issuer_text`).
     * FMP holds copies only for the 81 names with a US listing. Any other
       release still goes with its title only, as registered.
     * The HEADLINE arm is unchanged.
* **Measured before this amendment** (12-02's window, on a scratch copy of the
  archive; no return was looked at):
  * the sitemap filled 26 archived releases that had no symbol. Among them
    were Scotiabank's results and its dividend notice, BMO's results, TELUS's
    sale, and Manulife's and Bell's releases;
  * FMP held the text of 8 of the 24 candidate releases: BMO 2, Enbridge 3,
    CGI, Manulife and TELUS. It held none of Scotiabank's.
* **The verdicts read every call, unchanged, and the bars are unchanged.**
  * Each call keeps `tickers_from`.
  * The FULL arm's text source is counted per staging (`bodies_from_fmp` in
    the staged file), not per call.
* **Nothing is known of a return under this amendment:** no call was recorded
  under it before 12-03.
* **The 12-02 rerun is not in the ledger.** It was asked at 09:58 ET with this
  rule applied by hand, emailed to the owner, and labelled.

## Amendment 4 (2026-12-04, before any session it covers): an event the reply lost is asked once more

* **What happened on 2026-12-04.** The FULL arm's reply at 09:32 answered
  National Bank's two releases (its Q4 results and its dividend increase) as
  two rows with one id. `news_desk.parse` drops an id answered twice, so the
  event went unrecorded ("id answered twice": 2), and the morning's most
  material release was never in the ledger. The pre-open arm (09:20) had
  answered it once (LONG NA.TO 0.60).
* **From the 2026-12-07 session** (`news_desk.answer`, all three arms: FULL,
  HEADLINE and the day-139 pre-open arm, which share it):
  * an event a reply came back without a valid answer for (not answered,
    answered twice, an invalid side or confidence) is asked once more in the
    same run, alone with the others lost;
  * the first valid answer stands, and an event is never asked a third time;
  * a request that fails is not asked again: its events are lost and counted,
    as before;
  * the first ask's problems are kept, as "asked again: …", and what the
    second ask leaves is counted as before. The research section reads
    PARTIAL only for what is left (`news_desk.unresolved`).
* **The question, the prompt and the scoring are unchanged.** The second ask
  is day-122's question, byte for byte, on the same items. Whether a reply is
  valid has nothing to do with the session's outcome, which comes hours
  later.
* **The pre-open arm's guard is unchanged:** a call answered at or after 09:30
  is still not recorded.
* **The verdicts read every call, and the bars are unchanged.** A call a
  second ask recovered is not marked apart: the staged file's problems show
  how many were asked again each morning.
* **Nothing is known of a return under this amendment:** no call was recorded
  under it before 12-07. The 12-04 rerun (asked at 09:54 ET, emailed, not in
  the ledger) answered National Bank once, LONG 0.70.

## Amendment 5 (2026-12-18, before any session it covers): PR Newswire's copy of a refused release

* **What happened on 2026-12-18.** The trade list's one call, LONG ENGH.TO 0.60,
  was Enghouse's fourth-quarter results read from the title alone: newswire.ca
  refuses release pages to this host (HTTP 403 since 11-04, never bypassed),
  and FMP holds no copy because Enghouse does not trade in New York. The
  release said revenue and net income fell.
* **The input, from 2026-12-21.** When newswire.ca refuses a release's body and
  FMP holds no copy (amendment 3), the FULL arm (09:32) and the pre-open arm
  (09:20) read PR Newswire's copy of the same release (`prn_copy.py`): the same
  slug, published within five minutes, at least 300 characters of release body.
  PR Newswire is Cision's US site; on 12-18 it held Enghouse's, Hemlo's and
  Lightspeed's releases at the same minute as newswire.ca. Requests: its news
  sitemap's pages until one reaches back past the oldest release sought, then
  one GET per matched release page; each once, inside a 60-second budget.
  Full terms: `PREREGISTER_day165_unread_results.md`, change 1.
* **The ledger** gains two last columns, blank on every older row: `read_from`
  (`title`, or the text's sources: `newswire`, `fmp`, `prnewswire`) and
  `figures` (whether what the model read states a result).
* **The question, the prompt and the scoring are unchanged,** and so are the
  verdicts' populations and bars. The HEADLINE arm still reads titles only.
* **Nothing is known of a return under this amendment:** no call was recorded
  under it before 12-21. A diagnostic re-ask of 12-18's releases with the copies
  (scratch ledger, not recorded) read ENGH.TO SHORT 0.65.
