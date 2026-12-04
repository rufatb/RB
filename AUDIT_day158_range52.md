# AUDIT day-158 — a close at the 52-week extreme: NULL (rejection #75); it carries only before the entry

Council lab item 20, registered 2026-12-03 (`PREREGISTER_day158_range52.md`),
run once on 2026-12-04 by `python range52_extreme.py --run`. The counting
code (8744347) and the scoring (c23b154, 10 more tests) were each committed
before any return was computed. Summary: `data/range52_day158.json`. The run
took 29 s: cached bars, plus FMP daily bars for the live count. No model was
asked.

## The question

Claude's longs on 12-02 (CNR.TO, CP.TO) and 12-03 (BAM.TO) rested on one
reading: a close at the 52-week high (`range52_pos` 1.0) carries on after the
open. Its shorts on GIL.TO (12-02, 0.04) and IVN.TO (12-03, 0.025, the
council's own short, 4 of 4) rested on the mirror. The council endorsed BAM
and CNR 4 of 4. Every model sees `range52_pos` in its brief. Does following
the 52-week extreme earn anything the next session after 09:45?

* **The setup.** `pos = (close(d−1) − L) / (H − L)`, H and L the highest and
  lowest of the 252 closes ending at d−1, the brief's own arithmetic. LONG
  when pos ≥ 0.95, SHORT when pos ≤ 0.05.
* **The outcome.** The side times (09:45 → close) less XIU's 09:45 → close,
  on session d.
* **Data.** The 150 names' cached bars, 2024-01-02 → 2026-10-29. The ten-year
  daily panel (open → close against XIU) and the point-in-time S&P 500 (open
  → close against SPY, members on the day only) are beside it.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (LONG / SHORT) | 25,466 (22,584 / 2,882) | 25,466 (22,584 / 2,882) |
| Sessions / names | 711 / 149 | 711 / 149 |
| At the exact extreme (pos = 1.0 or 0.0) | 10,817 | 10,817 |
| Ten-year daily panel | 77,727 over 2,613 sessions | the same |
| Point-in-time S&P 500 | 267,283 over 2,620 sessions, 655 names | the same |

313 setups had no 09:45 bar for the name or for XIU on d, so 25,153 were
scored over 709 sessions. The daily panels lost 2 and 11.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | > 0 with t ≥ 3 | < 0 with t ≤ −3 | **−0.013%**, t = −0.58, 50.2% right |
| The four blocks | all positive | all negative | +0.03, −0.08, +0.02, −0.02% |
| Same-name placebo, 5+ sessions away (2,000 draws, seed 158) | p < 0.01 | p < 0.01 | below every draw (draws +0.030% ± 0.011%) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both legs | positive | negative | LONG +0.002% (t = 0.08), SHORT −0.13% (t = −1.37) |
| Both secondary panels | positive | negative | ten-year list +0.043%, S&P 500 −0.014% |
| Planted 0.20% | shows at t ≥ 3 | | **t = 8.77** (smallest detectable 0.064%) |

* **FOLLOWS fails every leg.** Claude's thesis does not hold on history:
  following the extreme made −0.013% a setup, half right.
* **REVERSES meets only the placebo.** The draws average +0.030%: the same
  names, on the same side, on their other sessions. That is the list's long
  drift (89% of the setups are LONG), the survivor shape day-138 warns about,
  and the guard was registered for it. The setup session sits 0.04% below
  that drift, but its own t is −0.58 and the blocks disagree.
* **The test was powered.** A planted 0.20% shows at t = 8.77, and the
  smallest detectable effect is 0.064% a setup. This is a powered null.

## Beside it (descriptive, after the verdict)

* **The two legs.** LONG at or near the high: 22,306 setups, +0.002%, 50.4%
  right. SHORT at or near the low: 2,847, −0.13%, 48.8% right.
* **The secondary panels disagree in sign.**
  * The list's ten years, daily open → close against XIU: +0.043%, t = 2.71
    (77,725). LONG +0.039% (t = 2.89), SHORT +0.060% (t = 1.09). That is a
    long rule on today's list (day-138).
  * The point-in-time S&P 500, daily open → close against SPY: −0.014%,
    t = −1.04 (267,272). LONG −0.018% (t = −1.87), SHORT +0.002%. The
    survivor check gives nothing.
* **The exact extreme does a little worse than the rest of the band:**

  | Tier | Setups | Mean | t | Right |
  |---|---:|---:|---:|---:|
  | At the extreme (pos = 1.0 or 0.0) | 10,696 | −0.072% | −2.00 | 49.1% |
  | Within 0.02 of it | 5,891 | −0.003% | −0.11 | 50.6% |
  | 0.02 to 0.05 away | 8,566 | +0.053% | +2.33 | 51.2% |

  * At the exact high, LONG: −0.045% (t = −1.41, 9,675). At the exact low,
    SHORT: −0.33% (t = −1.57, 1,021, 46% right).
  * The cases that prompted the test (BAM, CNR and CP at 1.0) sit in the tier
    that did worst. Below every bar.
* **On a big move the trend's way** (d−1 moved 1 ATR or more, as CNR.TO on
  12-02): −0.085% (t = −1.53, 3,322); the rest −0.002%.
* **On heavy volume** (rvol 1.5 or more on d−1, as BAM.TO on 12-03): −0.054%
  (t = −1.12, 4,008); the rest −0.006%.
* **Against the sector's median:** −0.018% (t = −1.30, 48.4% right). Raw:
  −0.018% (t = −0.58).
* **Other windows on d:**
  * open → 09:45, before the entry: **+0.040%, t = 3.12, 52.5% right.** The
    extreme carries in the first fifteen minutes, before any pick can be
    entered;
  * 09:45 → noon: −0.006% (t = −0.34).
* **By year:** 2024 +0.019% (t = 0.80), 2025 −0.051% (t = −1.19), 2026
  −0.003% (t = −0.05).
* **The live record** (Claude's council nominations, 10-14 → 12-04, on FMP
  daily bars fetched at the run; one prior session unread):
  * 37 nominations followed a 52-week extreme: 24 right (65%), +0.17% a pick;
  * the other 102: 54 right (53%), −0.05%; 10 went against an extreme: 5
    right, +0.21%;
  * far too few to judge, and a long run on today's list. An anecdote.

## So

* **Nothing live changes.** No tie-break and no pass-over is proposed.
* Claude's reading of `range52_pos` is not supported on history. What the
  extreme carries is in the price by 09:45: the first fifteen minutes follow
  it (t = 3.12), and from the entry on it is a coin flip.
* That is day-118's and day-122's finding in another field: the open prices
  what the prior session showed. It matches #47 and #61 (following the last
  move was null) and is not a finding.
* The setup stays in the brief as context. The prompts are not re-worded
  against this result.

## Process

* `range52_extreme.py --run` refuses a second look: its summary file exists.
* The planted control is computed as 0.20 / se, never (mean + 0.20) / se.
* The live count fetched 56 names' daily bars from FMP; none failed.
* Cost: none beyond FMP calls on the existing plan.
