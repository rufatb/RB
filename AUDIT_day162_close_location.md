# AUDIT day-162 — the close at the session's high or low: NULL (rejection #78); the council's "closed at its low" objection reads nothing after 09:45

Council lab item 23, registered 2026-12-11
(`PREREGISTER_day162_close_location.md`), run once on 2026-12-14 by
`python close_location.py --run`. The counting code (6b4b3cc) and the scoring
(ae2e7f5, 17 tests) were each committed before any return was computed.
Summary: `data/close_location_day162.json`. The run took 24 s: cached bars,
plus FMP daily bars for the live count. No model was asked.

## The question

On 12-11 no council member endorsed the Top 2's LONG NA.TO, and three objected
(Claude 0.60, DeepSeek 0.60, Gemini 0.55). Each cited its close the session
before, 206.84, three cents above the 206.81 low ("closed right at its session
low"; "the r0 +1.19 strength faded completely"). Across the 13 councils frozen
since 11-25, about 21 of 320 final votes cite a close at the session's high or
low, 15 of them on the close's own side. The members' reading: a close at the
low says the name keeps falling, a close at the high that it keeps rising.
Does a pick on the close's own side win after the entry?

* **The setup.** The close's place in d−1's range, `clv = (close − low) /
  (high − low)`, on the dividend-adjusted daily bar (the brief's `prev_high`,
  `prev_low` and close), with at least 252 bars up to d−1. LONG after a close
  in the top tenth (clv ≥ 0.90), SHORT after one in the bottom tenth (clv ≤
  0.10).
* **The outcome.** The side times (09:45 → close) less XIU's 09:45 → close, on
  session d. FOLLOWS (above zero) is the members' reading.
* **Data.** The 150 names' cached bars, 2024-01-02 → 2026-10-29. The ten-year
  daily panel (open → close against XIU) and the point-in-time S&P 500 (open
  → close against SPY, members on the day only) are beside it.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (LONG / SHORT) | 24,180 (13,502 / 10,678) | 24,180 (13,502 / 10,678) |
| Sessions / names | 711 / 149 | 711 / 149 |
| Deep tier (clv ≥ 0.98 or ≤ 0.02) | 5,498 | 5,498 |
| Ten-year daily panel | 87,334 over 2,613 sessions | the same |
| Point-in-time S&P 500 | 309,734 over 2,619 sessions, 662 names | the same |

366 setups had no 09:45 bar for the name or for XIU on d, so 23,814 were
scored over 709 sessions. The daily panels lost 7 and 5.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | > 0 with t ≥ 3 | < 0 with t ≤ −3 | **−0.013%**, t = −0.71, 49.6% right |
| The four blocks | all positive | all negative | +0.05, −0.10, −0.02, +0.02% |
| Same-name placebo, 5+ sessions away (2,000 draws, seed 162) | p < 0.01 | p < 0.01 | follows p = 0.947, reverses p = 0.053 (draws +0.004% ± 0.011%) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both legs | positive | negative | LONG +0.011% (t = 0.44), SHORT −0.044% (t = −1.51) |
| Both secondary panels | positive | negative | ten-year list +0.019% (t = 1.48), S&P 500 −0.001% (t = −0.11) |
| Planted 0.20% | shows at t ≥ 3 | | **t = 10.58** (smallest detectable 0.053%) |

* **FOLLOWS fails every leg.** A pick on the close's own side earned nothing
  after 09:45: −0.013% a setup, under one standard error from zero.
* **REVERSES fails every leg too.** The blocks split two and two, the legs
  disagree in sign, the placebo puts the setups at the draws' 5th percentile
  (not below the 1st), and the secondary panels disagree in sign.
* **Powered.** A planted 0.20% shows at t = 10.58, and the smallest detectable
  effect is 0.053% a setup, well under the 0.13% round trip. This is a null,
  not a shortfall of data.
* **The secondary panels.** On the list's ten years the LONG leg reads +0.038%
  (t = 2.26) and the SHORT leg −0.0003%: a long lean on today's list, the
  survivor shape day-138 warns about. On the point-in-time S&P 500 both legs
  read nothing (LONG −0.009%, SHORT +0.008%).

## Beside the verdict (descriptive)

| Split | Setups | Mean | t | Right |
|---|---:|---:|---:|---:|
| Deep tier (at the high or the low: clv ≥ 0.98 or ≤ 0.02) | 5,377 | +0.022% | 0.69 | 50.6% |
| The rest of the band | 18,437 | −0.024% | −1.23 | 49.4% |
| Deep tier, LONG / SHORT | 3,040 / 2,337 | +0.058% / −0.024% | 1.26 / −0.59 | 50.9% / 50.2% |
| A wide d−1 (range of 1 ATR or more) | 11,289 | −0.026% | −0.89 | 49.3% |
| A narrower d−1 | 12,525 | −0.002% | −0.10 | 50.0% |
| A d−1 move of 1 ATR or more the close's way | 6,497 | −0.021% | −0.56 | 49.5% |
| No such move | 17,317 | −0.011% | −0.58 | 49.7% |
| Also at the 52-week extreme on the same side (item 20) | 4,800 | −0.056% | −1.42 | 49.7% |
| Not at the 52-week extreme | 19,014 | −0.003% | −0.14 | 49.6% |
| Against the sector's median | 23,649 | −0.016% | −1.31 | 48.0% |
| Raw, no benchmark | 23,814 | −0.044% | −1.62 | 48.6% |
| **Open → 09:45, before the entry** | 23,814 | **+0.001%** | **0.10** | 50.3% |
| 09:45 → noon | 23,814 | −0.022% | −1.37 | 49.2% |
| 2024 / 2025 / 2026 | 8,003 / 8,714 / 7,097 | +0.020 / −0.060 / +0.006% | 0.75 / −2.02 / 0.13 | |

* **Nothing carries, not even before the entry.** Items 20 (#75) and 22 (#77)
  found their setups carrying from the open to 09:45 (+0.040%, t = 3.12;
  +0.062%, t = 4.07). A close at the high or low does not: +0.001%, t = 0.10.
  Whatever the close's place says, the open has priced.
* **The members' exact case reads nothing.** At the high or the low itself
  (the deep tier, NA.TO's 206.84 against 206.81) the setup made +0.022%
  (t = 0.69): the members' way on the long side (+0.058%, t = 1.26) and the
  other way on the short side (−0.024%).
* **2025 alone leans the other way** (−0.060%, t = −2.02), one year of three
  and a split chosen after the verdict.
* **Item 19's split does not generalise.** Inside heavy-volume moves against
  the sector, a close at the day's extreme the move's way made −0.100%
  (t = −2.62, #74's descriptive table). On the whole population the close's
  place reads nothing.
* **The live record** (Claude's nominations since 10-14, 163 scored, FMP daily
  bars, a count only; 2 had no prior session to read):

  | Claude's nomination | Picks | Right | Mean |
  |---|---:|---:|---:|
  | On the prior close's own side | 46 | 25 | +0.22% |
  | Against it (NA.TO's case) | 7 | 5 | +0.29% |
  | Neither | 108 | 61 | −0.06% |

  The seven against the close: SHORT TOU.TO 10-19 −1.04%, LONG ENB.TO 11-06
  +0.44%, SHORT CNQ.TO 11-16 +0.95%, LONG AEM.TO 11-23 +0.48%, LONG SLF.TO
  11-23 +0.80%, SHORT ERO.TO 11-30 −0.39%, LONG NA.TO 12-11 +0.77%. NA.TO, the
  case that prompted the test, made +0.77%. Far too few to judge.

## So

* **Nothing live changes.** No remove-only pass-over is proposed: a pick
  against its prior close's side did no worse after 09:45 on the list, on ten
  years of the same names, or on the point-in-time S&P 500.
* **The objection is a reason in neither direction.** A close at the session's
  high or low, like a move already made (day-132), an RSI extreme (#77) and a
  52-week extreme (#75), says nothing about 09:45 → close.
* **The members' prompts are not re-worded** against this result.
* **Rejection #78.**

## Not blind, said plainly

Item 19's descriptive split, #47, #53, #61, #67, #74, #75, #77 and day-130 H5
were known before registration, and the registration expected a null. The
counts were computed at registration; no return was read before this one look.
