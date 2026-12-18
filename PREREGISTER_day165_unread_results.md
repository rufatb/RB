# PREREGISTER day-165: the issuer's text from PR Newswire, and a results release read without figures is never flagged (owner, 2026-12-18)

Registered on 2026-12-18 at the owner's "yes build", before the code. Both
changes go live on the next session, 2026-12-21. Nothing here changes the
ledger's existing rows, the registered flag, or any verdict's population.

## Why

On 12-18 the trade list held one call, LONG ENGH.TO at 0.60 ("The quarterly
results were released after the close; without clear earnings figures, the
market may interpret the announcement as positive and continue the trend").
The 09:20 read had it at 0.65, so it led the 09:31 list too. ENGH opened 4.5%
below its prior close and was −5.33% against XIU's +0.69% from 09:45 to 14:00.

* **The model read the title alone.** newswire.ca has refused release pages to
  this host since 11-04 (HTTP 403, a bot challenge, never bypassed). FMP's press
  feed holds copies only for the 81 names that also trade in New York; Enghouse
  is not one. With no text, the FULL arm sends the item with an empty `text`.
* **The release said:** "Revenue was $112.6 million as compared to $124.5
  million in the fourth quarter last year … Net income was $18.5 million
  compared to $21.1 million".
* **Re-asked for diagnosis** (not recorded): on the title alone, SHORT 0.55 and
  SHORT 0.60, where the morning had said LONG three times; with the release's
  text, SHORT 0.60 and SHORT 0.70, citing the declines.
* **The flag** (day-160: material, own confidence ≥ 0.60) reads only those two
  fields, so it flagged a guess the model itself called one.

## Change 1: the issuer's text from PR Newswire (`prn_copy.py`)

PR Newswire (prnewswire.com) is Cision's US site; newswire.ca is its Canadian
one. On 12-18 its news sitemap held Enghouse's, Hemlo's, Lightspeed's and
Agnico Eagle's releases at the same minute and under the same slug as
newswire.ca, and its release page answered an ordinary request with the full
text. Its robots.txt (read 12-18) disallows `/search/`, `/multivu/` and a few
templates, and names `sitemap-news.xml` for crawlers.

* **When:** a release whose newswire.ca body is refused and which FMP holds no
  copy of (amendment 3, day-157), in this order: newswire.ca, FMP, PR Newswire.
* **The match:** the same slug (the URL path's last segment less its trailing
  numeric id) and publication times within five minutes; the page's release body
  (`newswire._BODY`, the same container as newswire.ca's) of at least 300
  characters. Several matches are tried in order, the same numeric id first.
* **Requests, and nothing else on the site:** the news sitemap's pages, newest
  first, until one reaches back past the oldest release sought (at most 25, a
  pause between pages), then one GET per matched release page. Each request
  once, no retry, a short timeout. A copy found is cached on disk beside the
  bodies, keyed by the newswire.ca address.
* **Who reads it:** the research arm's 09:32 FULL read (arm `full`), the 09:20
  read (arm `preopen`), and the edition's issuer text (`news_edition.issuer_text`,
  labelled "Matched PR Newswire copy"). The HEADLINE arm still reads titles only.
* **Registered as amendment 5 of `PREREGISTER_day155b_newsdesk_confidence.md`.**
  It changes the research arm's input from 12-21, as amendment 3 did; the
  population, the question and the bars are unchanged. The day-139 pre-open
  test and day-163c's forward test (amendment 1) read the same arm, so their
  input changes from 12-21 too. Day-139 decides on its first 40 sessions with a
  pre-open call: 36 are recorded through 12-18, so its last four will be read
  with PR Newswire's copies where one exists, as amendment 3's FMP copies were
  from 12-03. Its verdict is unchanged; each call carries `read_from`, so the
  calls read from a PR Newswire copy can be counted beside it (descriptive).

## Change 2: a results release read without figures is never flagged (display)

* **The rule.** A call is held off the trade list when both hold:
  * its release is a results release: day-163d's rule
    (`fmp_checks.is_results`) on the event's newest title;
  * what the model read states no result: no money amount, percentage, amount
    in thousands, millions or billions, per-share or per-unit amount, and no word
    stating the result's direction (record, strong, weak, higher, lower,
    increase, decrease, grew, growth, rose, fell, decline, beat, missed, raise,
    surge, profit, loss), in its titles and any text it was given
    (`news_desk.RESULT_STATED`).
* **Where:** the 09:31 list (the 09:20 read), the 09:48 trade list, the Top 2
  pair drawn from it, and the website export's research calls. A held call
  prints below the list as "⚠ Held off the trade list: … a results release read
  from its title alone, with no figure" (side and ticker, no confidence), and
  travels in the export as `trade_list.held`.
* **Unchanged:** the registered flag (`clears_bar`) and its forward verdict
  (`flag_verdict`, PREREGISTER_day160_newsdesk_bar.md), its record line, every
  call and its ledger row. The held call stays in the ledger and is scored.
* **The record before (descriptive, the rule as built, 09:45 → close against
  XIU, FULL arm through 12-17; whether text was read is rebuilt from the wire
  archive: a row archived from its page, or FMP's copy from 12-03):**
  * flagged 155: 90 right (58%), +0.60% a call;
  * held by the rule 15: 6 right (40%), +0.29% a call, all at 0.60–0.65,
    11-06 → 11-25 (NGEX +7.25% and KEY +5.53% among them);
  * kept 140: 84 right (60%), +0.63% a call.

  The record does not show the held calls lose money; it shows a coin flip,
  which is what a guess is. The rule rests on the house rule to fail closed on
  missing data, not on this record.
* **Counted forward, never a bar:** each evening's review can read the held
  calls' w945 beside the kept flagged calls' from the ledger.

## The ledger

`data/news_calls.csv` gains two last columns, blank on every older row:
* `read_from`: `title` when the model was given no release text, else the text's
  sources joined by '+' (`newswire`, `fmp`, `prnewswire`);
* `figures`: `yes` or `no`, whether what the model read states a result
  (`RESULT_STATED`).

A row with a blank `figures` is never held, so every section from before renders
and exports as it did.

## Switches

`prn_copy.ENABLED` and `news_desk.UNREAD_GATE`, both True in production.
`tests/conftest.py` pins both off unless a test is marked `day165`; no test asks
prnewswire.com.

## The dry run (12-18's releases, 14:56 ET, scratch state and ledger, not recorded)

* PR Newswire gave the issuer's text for 3 of the 9 events (Enghouse, Hemlo,
  Lightspeed) in 5.6 s: the index, 5 sitemap pages and 3 release pages. FMP gave
  Agnico Eagle's; CIBC, IGM, National Bank, Rockpoint and TD had no copy there.
* Asked once more through `news_desk.stage` with the copies: SHORT ENGH.TO 0.65,
  material ("Revenue and net income declined year-over-year"), where the
  morning, on the title alone, had said LONG 0.60; LONG HMMC.TO 0.60, material.

## Not claimed

That either change makes a call right. On day-122's replay the full text did no
better than the title (FULL − HEADLINE +0.06%, t = 0.45). What changes is that a
results call is no longer flagged on a title the model could not read.
