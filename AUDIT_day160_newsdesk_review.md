# AUDIT day-160 — the news desk, end to end: what is measured, what separates the right calls, and the flag (owner, 2026-12-08)

The owner, after 12-08: review the news desk's logic and its whole data flow, find
what makes the most accurate calls (GRGD.TO was a great call, APTX.TO a big miss),
and add a flag in the email and in their app (banriq) naming the one or two calls
best supported by the past. They take the top two rows of the table today.

Descriptive review; the flag it led to is registered in
`PREREGISTER_day160_newsdesk_bar.md` and judged forward. Data: `data/news_calls.csv`
(the FULL arm, 10-02 → 12-07: 272 calls, 257 scored at 09:45, 43 sessions), plus
FMP daily and five-minute bars for every call (382 requests, none failed). No model
was asked.

## 1. The data flow

| Step | When (ET) | What | Where it lands |
|---|---|---|---|
| The wire | 08:12, 08:52, 09:31, 16:20 | `newswire.py --collect`: 13 RSS feeds (their openings give the TSX symbol), then the news sitemap (~72 hours, the issuer's tags); the release list only as a fallback. FMP's press feed for the 81 cross-listed names | `data/newswire/YYYY-MM-DD.jsonl`, `data/newswire/press/` |
| The window | — | the prior weekday 16:00 → 09:30 | — |
| The events | 09:20, 09:31 | `news_desk.events`: one per issuer, its first lead symbol (else its tag); C$3M a day, C$2 and 21 prior sessions or more | — |
| Three asks | 09:20, ~09:32 | DeepSeek v4-pro, day-122's prompt byte for byte: the pre-open arm (releases out by 09:20), FULL (title plus the body when there is one: newswire.ca refuses bodies here, so FMP's copy for cross-listed issuers, else the feed's summary) and HEADLINE (title only). Each: LONG or SHORT, its own confidence 0.50–1, material or routine, a reason | `data/news_calls.csv` |
| The edition | 09:31 | `news_edition.py`: its own prompt on verified issuer text, an evidence quote, up to two featured material calls; READY, PARTIAL or UNAVAILABLE | `.rb-state/news_editions/` |
| The report | 09:46 | Part 6: the edition, then (when not READY) the FULL arm's calls in the email's order: material first, then the model's own confidence; routine releases on one line; the record lines. Frozen | `report.json` |
| Delivery | ~09:48 | the email; the page; the DDA export: `calls` = the edition's featured calls, `research_calls` = the FULL arm's calls | Gmail; the artifact; `data/reviews/dda/<date>.report.json`, which the app reads |
| The score | 16:20 | `news_desk.py --score`: `w945` = side × (09:45 → close) against XIU; `w_day` open → close against XIU; `gap`; raw versions; `w5d` later | `data/news_calls.csv` |

The owner trades the research table: on PARTIAL and UNAVAILABLE mornings (every
morning recently) it is printed; on a READY morning only the edition's two featured
calls are.

## 2. The window decides the number

The owner's audit (+0.58% a pick, 57.3% right) measured from the open. The call is
made at ~09:32 and emailed at ~09:48, so the open cannot be traded.

| Window, FULL arm through 12-07 | Calls | Right | Mean a call | t (by session) |
|---|---:|---:|---:|---:|
| open → close, raw (the audit's basis) | 272 | 55.9% | +0.49% | 2.74 |
| open → close against XIU | 272 | 55.9% | +0.37% | 2.32 |
| 09:45 → close, raw | 257 | 55.3% | +0.26% | 1.73 |
| **09:45 → close against XIU (registered)** | 257 | **50.6%** | **+0.13%** | 1.02 |

About half of the open-to-close gain comes before 09:45, and a further part is
the market's own drift (two calls in three are LONG). From the entry the email
allows, the desk as a whole makes +0.13% a call against the market, which is
the round trip.

## 3. What separates the right calls (09:45 → close against XIU)

"Paired" is the per-session difference, group minus the rest of the same morning,
over sessions with both.

| Split | In | Out | Paired |
|---|---|---|---|
| **material and own confidence ≥ 0.60** | **122 calls, +0.59%, t = 3.06, 56.6% right** | 135, −0.28% | +0.65%, t = 2.67 (39) |
| own confidence ≥ 0.60 | 128, +0.55%, t = 2.80 | 129, −0.28% | +0.65%, t = 2.67 |
| material | 151, +0.43%, t = 2.36 | 106, −0.29% | +0.53%, t = 1.82 |
| the table's top two rows (the owner's practice) | 80, +0.36%, t = 1.48 | 177, +0.03% | +0.44%, t = 1.71 |
| row 1 alone | 40, +0.01% | | −0.06% |
| row 2 alone | 40, +0.70%, t = 2.32 | | +0.84%, t = 2.82 |
| the HEADLINE ask agrees | 187, +0.15% | 70, +0.09% | −0.19%, t = −0.67 |
| the pre-open ask agrees | 133, +0.08% | 124, +0.19% | −0.39%, t = −0.76 |
| released the evening before | 96, +0.45%, t = 2.20 | 161, −0.06% | +0.32%, t = 1.09 |
| results releases | 71, +0.19% | 186, +0.11% | +0.02% |
| financing / deals / capital return / guidance | 10 / 21 / 26 / 4 | | all \|t\| ≤ 1.03 |
| the gap already ran > 1% the call's way | 44, −0.04% | 213, +0.16% | −0.06% |
| open → 09:45 ran the call's way | 131, +0.19% | 126, +0.07% | −0.11% |
| LONG | 168, +0.16% | 89 SHORT, +0.08% | +0.04% |

**The confidence buckets** (a two-state signal, as the owner's audit found):

| Own confidence | Calls | Right | Mean |
|---|---:|---:|---:|
| 0.50 | 56 | 44.6% | −0.35% |
| 0.55 | 73 | 46.6% | −0.23% |
| 0.60 | 74 | 56.8% | +0.49% (t = 2.82) |
| 0.65 | 21 | 42.9% | +0.77% |
| 0.70 | 26 | 61.5% | +0.88% |
| 0.75 | 4 | 50.0% | −1.12% |
| 0.80 and over | 3 | 66.7% | −0.31% |

**Both halves hold** (split at 11-04): material and ≥ 0.60 made +0.77% (t = 2.33)
and +0.49% (t = 2.00). From 11-25 on (8 sessions): +0.33%, 45.5% right. The top
two rows from 11-25 on: −0.22%, 6 of 16 right.

## 4. The new data points: nothing separates

Gathered for every call from FMP bars (terciles; the high third against the rest
and the low third against the rest, paired):

| Data point | Range of the thirds | Paired \|t\| at most |
|---|---|---:|
| liquidity (median traded value, 20 sessions) | C$10.7M / C$63.3M | 0.89 |
| volatility (sd of daily returns, 20 sessions) | 1.44% / 2.28% | 0.39 |
| the run into the news, five sessions, signed to the call | −1.8% / +1.4% | 0.75 |
| the prior session's move, signed | −0.6% / +0.7% | 0.20 |
| 52-week position | 0.40 / 0.67 | 0.71 |
| volume in 09:30–09:45 against a normal day | 2.6% / 6.5% | 1.22 |
| the range in 09:30–09:45 | 1.0% / 2.1% | 0.80 |
| the move in 09:30–09:45, signed | −0.4% / +0.7% | 0.56 |

The market data a call can be read with at 09:45 adds nothing on this record. What
separates is the model's own reading of the release: whether it calls it material,
and whether its confidence reaches 0.60.

## 5. Choosing among the flagged calls: the order picks nothing

| Rule (every session, equal weight) | Calls | Right | Mean a call | t |
|---|---:|---:|---:|---:|
| every call | 257 | 50.6% | +0.13% | 1.02 |
| the top two rows (today's practice) | 80 | 55.0% | +0.36% | 1.48 |
| the top two rows that are flagged | 71 | 54.9% | +0.48% | 1.88 |
| **every flagged call** | 122 | 56.6% | **+0.59%** | **3.06** |
| only the first flagged | 37 | 51.4% | +0.18% | 0.61 |
| only the second flagged | 34 | 58.8% | +0.82% | 2.35 |

The first flagged row (the model's most confident material call) has been the
weakest of the flagged calls. Nothing on the record picks one or two among them,
so the flag marks them all; a rule built on "the second row" would be fitted to
noise.

## 6. 12-08, the case that prompted this

* Six calls were flagged: SHORT APTX.TO 0.75, LONG ALA.TO 0.70, LONG GRGD.TO 0.65,
  LONG CP.TO, MDA.TO and MFI.TO 0.60. RGSI.TO (0.55) and the routine releases
  were not.
* The top two rows were APTX and ALA. By the app's measure APTX lost 3.36% and
  ALA made 0.34%.
* Among the flagged, GRGD (+7.62%) and MDA (+2.27%) were the day's winners.
  The day's own scores come from tonight's scorer.
* APTX was a bought deal priced at the open (it opened 4.6% lower) and the most
  confident call of the morning. The record has 7 calls at 0.75 or more (mean
  −0.9%), too few to make a rule of.
* The app's own write-up of 12-08 called the APTX short a win in its prose, while
  its table shows it opposed (36.65 → 37.88). The table is right.

## 7. What changed (display only)

* **Email and page.**
  * A "★ Flag" column on Part 6's research table marks every call that is
    material with its own confidence of 0.60 or more. A release saying the
    issuer's own takeover has closed is never marked.
  * Under the table, one line names the flagged calls and one gives the flag's
    record: flagged against the rest; the first flagged row against the others;
    and, from 12-09, the forward test.
  * Both are frozen with the section (`news_desk.bar_section`, `bar_lines`).
* **The app.**
  * Each `research_calls` row in the DDA export carries `flagged` (true/false).
  * A `research_flag` object carries the rule, its frozen record and the
    registration.
  * The app has to display the field.
* **Unchanged:** the order, the ledger, the edition, every registered test, and
  day-155b's record line. A section from before renders and exports as it did.
* **The forward test** (`news_desk.flag_verdict`): flagged against the rest of
  the same morning, from 12-09.
  * Harm check at 20 sessions.
  * Decision at 40 (about early February): t ≥ 3, a sign-flip placebo p < 0.01,
    both halves, and the flagged calls above the 0.13% round trip, with a planted
    0.50% control.

## 8. Not claimed

The flag was chosen on the record it is described with, and the record is 43
sessions. +0.59% a call is in-sample; from 11-25 the flagged calls made +0.33% on 22.
The flag says which calls the past supports, not which will be right. Say so plainly
when asked.
