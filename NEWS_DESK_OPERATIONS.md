# Morning News Desk operations

The 09:46 report uses one frozen News Desk edition. The edition reads the CNW
archive, the durable worker archive and verified issuer releases saved by the
FMP pre-open job. The production edition records its own prompt version,
candidate counts, coverage, evidence, request and answer times, and seal.
The separate CNW research arm retains its registered inputs and scoreboard.

A call's evidence quote must be the issuer's own words. Since day-158 a quote that
leaves out one of the text's parenthetical asides, such as '(the "Assets")', or
differs only in curly quotes, dashes or spacing, is matched to the text and printed
as the text's own span (`news_edition.verbatim_span`). Since day-159 a quote that
leaves words out is read as well, in two shapes only: an ellipsis it marks ('...',
'…', '[...]'), each piece three words or more, in order, at most two gaps of at
most 120 characters; or one aside set off by commas or dashes that it skips
unmarked, within one sentence. An ellipsis at either end only trims the quote.
The edition prints the text's own span, the words left out included. A paraphrase,
an added word, or a word dropped anywhere else (a 'not', say) still fails.

Since day-159b the sealed edition also keeps `lost` (`news_edition.rejections`).
For each release it asked about and still has no valid answer for, it records every
attempt with the first check that refused it, and the model's own side, confidence
and quote. The checks are: not answered, answered twice, invalid side, confidence
outside 0.5-1, ticker does not match, material is not true or false, no reason, no
invalidation, quote length outside 16-180, and quote not in the issuer text; a
failed request or the deadline is named as such. The stage command's log line names
them (`stage_summary`). Validation, the labels, the email and the DDA export are
unchanged, and `lost` is never exported. On 12-07 (OTEX.TO) and 12-08 (CP.TO) an
asked release was lost after its retry and nothing said why.

| Time ET | Worker check | Receipt |
|---|---|---|
| Overnight, every 10 minutes | Capture permitted CNW channels on a persistent host | `$RB_STATE_DIR/news_wire` and `newswire_reads.jsonl` |
| 08:40 | Run Yahoo, FMP and DeepSeek capability probes. Check the designated mail path. | `news_editions/<session>.preflight.json` |
| 09:31 | Reconcile CNW and the FMP cross-listed issuer feed through the overnight cutoff | `newswire.log`, `news_desk.log`, and `news_editions/<session>.press.json` |
| By 09:43 | Seal one edition with its explicit coverage status | `news_editions/<session>.morning.json` |
| 09:46 | Render and publish once from the frozen report | Report database and dated DDA export |
| 09:48 | Compare the frozen report, export and received Gmail HTML | `news_editions/<session>.delivery.json` and audit status |

On a persistent morning worker running the full morning routine, include the
three News Desk timers with `sudo deploy/install.sh --news-desk` after confirming
that the collector, report process, and delivery verification use the same
writable state directory. Include `--check --news-desk` in the status check and
add the failed units to the host's alerting. Use one designated primary sender.
The News Desk timers read and record status without sending email.
The existing interactive morning runner can use the final capture and edition
without the timers. Persistent capture and timed alerts require the host.

The research table's flag (day-160, the owner's request of 2026-12-08). A research
call that the model marked material, with its own confidence of 0.60 or more, carries
"★" in the table's Flag column. A release saying the issuer's own takeover has closed is
never marked. Under the table one line names the flagged calls and one gives the
flag's record, frozen at publication; the DDA export gives each `research_calls` row
`flagged` and adds `research_flag`. Every flagged call is marked, and none is singled
out: on the record the table's order did not pick among them. Display only; judged
forward from 12-09 (`PREREGISTER_day160_newsdesk_bar.md`, `news_desk.flag_verdict`).

The trade list (day-163, the owner's request of 2026-12-16: the flagged calls are the
ones they trade, and the only ones the website should show). From the 12-17 morning
every edition, READY included, carries the research arm's whole section and `trade`:
its flagged calls in the email's order (`news_desk.trade_list`), frozen with the report.
- The email's Part 6 is one table, the "★ Trade list", then two short lines: the flag's
  record (`news_desk.trade_record_line`: so far, the desk's other calls, since the forward
  test began) and one line counting what is not on the list (the edition's verified
  reads, the calls below the flag, routine releases) with the edition's receipt
  (day-163b: "why is it not just one table that consolidates all?"). Titles and reasons
  are cut at a word, never mid-word. A name the edition read the other way, and releases
  the model left unanswered, each get a ⚠ line. The full report keeps the long record.
- The full report and the page print the list first, then the edition's lines and the
  calls below the flag under "Also read today, not on the trade list".
- The DDA export gives `research_calls` the flagged calls alone, in the list's order,
  `calls` empty, the edition's verified reads as `verified_reads`, and `trade_list`.
- `verify_render` checks the list (side, ticker and confidence, in order) between Part
  6's title and the receipt, and that no verified read prints there. `verify-delivery`
  checks the received HTML against the published section, which carries the list.
  `audit` compares the export's research calls with the list and adds `trade_list`.
- The subject's NEWS DESK PARTIAL or UNAVAILABLE label still reports the edition.
- Display and export only: no call, ledger row, flag or order changes, and a section
  from before renders and exports as it did (`news_desk.TRADE_LIST = False` restores it).

The early list (day-163c, the owner's request of 2026-12-16: "update early to enter at
9:31"). Only the news desk's 09:20 read (arm `preopen`, `morning_full.sh`) exists before
the open, so from the 12-17 morning:
- The 09:31 email (`council_flash.py --open-check`) leads with "★ Trade list for an entry
  now": that read's flagged calls (`news_desk.early_list`: the same rule, the email's
  order, never a closed takeover), each with where it opened and stands against the prior
  close. A name on it is not repeated among the release reads. The email now sends when
  this list is all there is. A read that did not run, or flagged nothing, is said. Before
  09:31 the check waits for the 09:20 read instead of calling a pick-less morning empty at
  09:01 (the session first asks right after the 09:00 email).
- The 09:48 email's Part 6 adds one line under the table (`news_desk.early_line`, frozen
  as `trade['early']`): which of the 09:31 names the 09:32 read flags again, turns, drops
  or adds. It names tickers only, never a confidence, so `verify_render` still reads the
  table alone.
- Display only: the trade list, the website export (still at 09:46), the ledger and
  every test are unchanged. `council_flash.EARLY_TRADE = False` and
  `news_desk.EARLY_TRADE = False` restore both emails.
- On history the 09:31 entry added +0.25% a call over 09:50 (July–September, t = 2.44)
  and +0.36% live since 10-27 (t = 2.11): UNDERPOWERED as registered
  (`PREREGISTER_day163c_tradelist.md`, amendment 2); amendment 1 judges it forward.

The Top 2 by confidence (day-163e, the owner's request of 2026-12-17: "make sure our
system and email align with those top 2 clearly and will show downstream in banriq").
The website (Catalyst) marks in gold the two highest own confidences on the trade list
whenever three or more calls are flagged, equal confidences in alphabetical ticker
order. The list was already in that order (`order_key`). From the 12-18 morning:
- `trade['top2']` is frozen with the list (`news_desk.top_two`): the pair, how many were
  flagged, and `tie` (every call at the second one's confidence) when a tie chose it.
  Fewer than three flagged: no pair.
- The 09:48 email's Part 6, the full report and the page: one line above the table names
  the pair and the tie ("Top 2 by confidence (the gold pair on Catalyst): …"), and the two
  rows read "TOP 2 · LONG …" with the label in gold. With one or two flagged calls the
  line says there is no pair, as on Catalyst. The line names no confidence beside a side
  and ticker, so `verify_render` still reads the table alone.
- The DDA export adds `trade_list.top2_by_confidence` (calls, rule, flagged, tie); the
  research calls are unchanged. `audit` prints `top2` and reads `report_matches_export`
  false when the export lacks the email's pair.
- The 09:31 email is unchanged: its list is the 09:20 read, which Catalyst does not use.
- Display and export only: no call, ledger row, flag or order changes, and a section from
  before renders and exports as it did (`news_desk.TOP2_SHOW = False` restores it).
- Not proven: the top two by confidence did no better than all flagged calls on our
  July–September replay (day-163c), and Catalyst's own 22-session backtest found no
  reliable advantage either.

Held off the trade list (day-165, the owner's "yes build" of 2026-12-18, after LONG
ENGH.TO 0.60, Enghouse's results read from the title alone, was the list's one call).
From the 12-21 morning (`news_desk.UNREAD_GATE = True`, `HELD = 'day165'`):
- A flagged call is held off when its release is a results release (day-163d's
  `fmp_checks.is_results` on its newest title) and what the model read states no result:
  no amount, percentage, per-share figure or word of the result's direction
  (`news_desk.RESULT_STATED`) in its titles or the text it was sent. The ledger's
  `figures` column records it (`yes`/`no`); a row from before is blank and never held.
- Held from the 09:31 list (`early_list`; `early_held` gives the held ones), the 09:48
  list (`trade['held']`, frozen), the Top 2 pair (drawn after) and the export's
  research calls (`trade_list.held` carries them apart).
- Each email names a held call under its list: "⚠ Held off the trade list: LONG ENGH.TO,
  a results release the model read from its title alone, with no figure …", side and
  ticker without a confidence, so `verify_render` reads the table alone. The full report
  and the page print it with its confidence in its own table, below the flag's.
- Unchanged: the flag (`clears_bar`), its forward verdict and record line, every call and
  ledger row. `UNREAD_GATE = False` restores the list as it was.

PR Newswire's copy (day-165, from the 12-21 morning; `prn_copy.ENABLED = True`): when
newswire.ca refuses a release's body and FMP holds no copy, the 09:20 and 09:32 reads and
the edition read PR Newswire's copy of the same release: the same slug (the address's last
segment less its number) published within five minutes, at least 300 characters of
release body. `prn_copy.Lookup` reads the news sitemap's pages, newest first, only until
one reaches back past the oldest release sought (at most 25, a 0.3 s pause), then one GET
per matched release; each request once, a 60-second budget a staging (45 s for the
edition), and it stops asking after 2 refusals. A copy is kept in
`$RB_STATE_DIR/news_bodies/prn-<sha1 of the newswire.ca address>.json`, so the later reads
of the morning ask nothing. The staged files count `bodies_from_prnewswire` and
`prnewswire_failed`; the ledger's `read_from` names the text's source (`title`,
`newswire`, `fmp`, `prnewswire`). The edition labels the text "Matched PR Newswire
copy". On 12-18 it covered 3 of 9 events (Enghouse, Hemlo, Lightspeed); Canada-only
releases (the banks' notices, fund distributions) are not on PR Newswire.

Issuer text (day-157, 2026-12-02): newswire.ca refuses its release pages to
this host, so a CNW release is verified from FMP's copy of the same release:
FMP's press row at the same address or, since FMP's copies sit on PR Newswire,
with the same normalized title, published within five minutes, at least 300
characters (`news_edition.fmp_issuer_text`). PR Newswire is an allowed
publisher. A CNW release whose opening names no symbol takes the issuer's
sitemap tags (`newswire.fill_tickers`). On 12-02 these would have verified
BMO, Enbridge, CGI, Manulife and TELUS instead of nothing. A TSX-only issuer
(no US listing, so no FMP copy) on CNW still cannot be verified from here.

A verified quiet morning requires complete receipts from both configured
source reads. The FMP receipt gives the checked and expected counts for the
same-ISIN cross-listed universe. If FMP times out, returns unreadable rows, or
hits a cap inside the window, a morning with verified calls is marked
`PARTIAL`. An empty result with an incomplete source check is `UNAVAILABLE`.

For connector delivery, obtain the full received HTML MIME part and record it
with `python news_edition.py verify-delivery --received-html PATH --message-id ID`.
The verification command expects the actual received HTML, separate from the
locally rendered dispatch file. A `RECONCILE` delivery plan requires checking
Sent for the existing primary report. An uncertain send needs operator
reconciliation before any retry. Keep the existing morning, bridge, and rescue
Routine prompts aligned with that rule.

When a partial or unavailable edition gains new verified material calls, run
`python news_edition.py final-capture` and `python news_edition.py addendum` before
16:00 ET. The addendum keeps its actual answer times. Export it separately
with `python dda_desk.py --export news-addendum --publish`. The designated sender
can claim it once with `python news_edition.py claim-addendum` and reply in the
original Gmail thread using the provider ID in the claim. The morning report,
website edition and research ledger keep their original timestamps.

On every deployment, replay `python -m pytest -q tests/test_news_edition.py
tests/test_dda_news_publication.py` and verify the actual host probes. A successful
public feed response covers its measured source window. Independent newswire
and issuer entitlements still determine the total universe the worker can see.
