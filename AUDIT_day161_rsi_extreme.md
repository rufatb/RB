# AUDIT day-161 — an RSI extreme at the prior close: NULL (rejection #77); the council's overbought objection leans its way and stays below the bar

Council lab item 22, registered 2026-12-09 (`PREREGISTER_day161_rsi_extreme.md`),
run once on 2026-12-10 by `python rsi_extreme.py --run`. The counting code
(7851667) and the scoring (c0c4df3, 9 more tests) were each committed before
any return was computed. Summary: `data/rsi_extreme_day161.json`. The run took
24 s: cached bars, plus FMP daily bars for the live count. No model was asked.

## The question

On 12-09 no council member endorsed the Top 2's LONG CAE.TO, and each cited
its RSI of 74.7 ("overbought", "stretched"). Across the 11 councils frozen
since 11-25, 83 of 1,310 ballot arguments cited an RSI extreme, 56 of them
objections. The members' reading: a pick on the extreme's own side (LONG at
RSI ≥ 70, SHORT at RSI ≤ 30) loses after the entry. Does it?

* **The setup.** RSI(14) at d−1 with the brief's own arithmetic
  (`metrics.rsi` on daily closes). LONG at RSI ≥ 70, SHORT at RSI ≤ 30.
* **The outcome.** The side times (09:45 → close) less XIU's 09:45 → close,
  on session d. REVERSES (below zero) is the members' reading.
* **Data.** The 150 names' cached bars, 2024-01-02 → 2026-10-29. The ten-year
  daily panel (open → close against XIU) and the point-in-time S&P 500 (open
  → close against SPY, members on the day only) are beside it.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (LONG / SHORT) | 13,108 (10,714 / 2,394) | 13,108 (10,714 / 2,394) |
| Sessions / names | 711 / 149 | 711 / 149 |
| Deep tier (RSI ≥ 80 or ≤ 20) | 1,581 | 1,581 |
| Ten-year daily panel | 44,491 over 2,609 sessions | the same |
| Point-in-time S&P 500 | 140,152 over 2,616 sessions, 655 names | the same |

140 setups had no 09:45 bar for the name or for XIU on d, so 12,968 were
scored over 709 sessions. The daily panels lost 0 and 8.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | > 0 with t ≥ 3 | < 0 with t ≤ −3 | **−0.051%**, t = −1.49, 49.5% right |
| The four blocks | all positive | all negative | +0.06, −0.16, −0.04, −0.06% |
| Same-name placebo, 5+ sessions away (2,000 draws, seed 161) | p < 0.01 | p < 0.01 | below every draw (draws +0.026% ± 0.015%) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both legs | positive | negative | LONG −0.027% (t = −0.88), SHORT −0.16% (t = −1.31) |
| Both secondary panels | positive | negative | ten-year list +0.005% (t = 0.23), S&P 500 +0.0001% (t = 0.01) |
| Planted 0.20% | shows at t ≥ 3 | | **t = 5.78** (smallest detectable 0.097%) |

* **FOLLOWS fails every leg but one.** A pick on an RSI extreme's own side
  earned nothing after 09:45.
* **REVERSES meets two of five.** Both legs lean the members' way and the
  placebo puts the setup sessions below every draw. But t is −1.49 against a
  bar of −3, the first block is positive, and neither secondary panel moves:
  the list's ten years read +0.005% and the S&P 500 +0.0001%, both with t
  under 0.3. The placebo draws average +0.026%: the list's long drift (82% of
  the setups are LONG), the shape the guard was registered for.
* **Powered.** A planted 0.20% shows at t = 5.78, and the smallest detectable
  effect is 0.097% a setup. An effect the size of the round-trip cost would
  have shown. This is a null, not a shortfall of data.

## Beside the verdict (descriptive)

| Split | Setups | Mean | t | Right |
|---|---:|---:|---:|---:|
| Deep tier (RSI ≥ 80 or ≤ 20) | 1,566 | −0.11% | −1.73 | 48.7% |
| The rest of the band | 11,402 | −0.04% | −1.27 | 49.7% |
| Also at the 52-week extreme on the same side (item 20) | 9,458 | −0.06% | −1.43 | 49.9% |
| Not at the 52-week extreme | 3,510 | −0.04% | −0.97 | 48.5% |
| A d−1 move of 1 ATR or more the extreme's way | 2,285 | −0.14% | −2.00 | 49.5% |
| No such move | 10,683 | −0.03% | −0.96 | 49.6% |
| Against the sector's median | 12,800 | −0.05% | −2.18 | 48.3% |
| Raw, no benchmark | 12,968 | −0.08% | −1.53 | 49.2% |
| **Open → 09:45, before the entry** | 12,968 | **+0.062%** | **4.07** | 53.0% |
| 09:45 → noon | 12,968 | −0.04% | −1.51 | 50.1% |
| 2024 / 2025 / 2026 | 4,657 / 5,079 / 3,232 | +0.04 / −0.13 / −0.06% | 1.24 / −1.87 / −0.80 | |

* **The extreme carries before the entry, then nothing.** From the open to
  09:45 a pick on the extreme's side made +0.062% (t = 4.07); from 09:45 on, a
  little less than nothing. Item 20 (#75) found the same shape at the 52-week
  extreme (+0.040%, t = 3.12, before the entry).
* **The lean is strongest where the move was biggest** (a d−1 move of 1 ATR or
  more, t = −2.00) and in the deep tier (t = −1.73). Both are splits chosen
  after the verdict and below every bar. Day-132 (#47) found no reversal
  after a ≥ 1 ATR move on its own.
* **73% of the setups are also at the 52-week extreme.** An RSI extreme reads
  almost the same population as item 20, and the same null.
* **The live record** (Claude's nominations since 10-14, FMP daily bars, a
  count only): 32 on an RSI extreme's own side, 16 right, −0.45% a pick;
  the other 121, 69 right, +0.10%; the 13 that faded an extreme, 8 right,
  +0.42%. CAE.TO on 12-09, the case that prompted the test, made +0.06%.
  Far too few to judge.

## So

* **Nothing live changes.** No remove-only pass-over is proposed: the
  members' objection leans the right way on the list, but it is 1.5 standard
  errors from zero, the first block disagrees, and on ten years of the same
  names and on the point-in-time S&P 500 it reads exactly nothing.
* **The members may keep citing RSI; it is not evidence.** An objection on an
  RSI extreme alone is a reason in neither direction, as day-132 found for a
  move already made.
* **The members' prompts are not re-worded** against this result.
* **Rejection #77.**

## Not blind, said plainly

Day-117's field scan (RSI ranks nothing), #47, #61, #67, #74 and #75 were
known before registration, and the registration expected a null. The counts
were computed at registration; no return was read before this one look.
