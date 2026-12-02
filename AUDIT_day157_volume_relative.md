# AUDIT day-157 — a heavy-volume move against the sector: NULL (rejection #74); it leans toward reversal

Council lab item 19, registered 2026-12-01
(`PREREGISTER_day157_volume_relative.md`), run once on 2026-12-02 by
`python volume_relative.py --run`. The counting code (d177eae) and the scoring
(694519f, 11 tests) were each committed before any return was computed.
Summary: `data/volume_relative_day157.json`.

## The question

Claude's only pick on 11-30 (SHORT ERO.TO) and on 12-01 (SHORT EMP-A.TO)
rested on one reading: "heavy-volume relative weakness can persist after the
open". The council endorsed both 4 of 4 on the same numbers. Every model sees
`rel_sector_pct` and `rvol` in its brief. Does a heavy-volume move against the
sector carry into the next session after 09:45?

* **The setup.** A name moved 1% or more against its sector's median in the
  prior session (`rel`), on 1.5 times or more its 20-session average volume
  (`rvol`). The bet follows `rel`. This is day-137 H1's population (#53), cut
  by volume.
* **The outcome.** The side times (09:45 → close) less the sector's median
  09:45 → close, the next session. Counted from prior-session data only.
* **Data.** The 150 names' cached bars, 2024-01-02 → 2026-10-29. The ten-year
  daily panel and the point-in-time S&P 500 (market-relative: no sector
  labels there) are beside it.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (short / long) | 7,580 (3,594 / 3,986) | 7,580 (3,594 / 3,986) |
| Sessions / names | 698 / 149 | 698 / 149 |
| The parent (any rvol) | 40,566 | 40,566 |
| Ten-year daily panel | 29,864 over 2,683 sessions | the same |
| Point-in-time S&P 500 | 93,056 over 2,701 sessions, 674 names | the same |

93 setups had no 09:45 bar or sector median on the next session, so 7,487 were
scored over 696 sessions.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | ≥ 0 with t ≥ 3 | ≤ 0 with t ≤ −3 | **−0.087%**, t = −2.88 |
| The four blocks | all positive | all negative | +0.00, −0.20, −0.01, −0.15% |
| Same-name placebo, 5 sessions away (2,000 draws, seed 157) | p < 0.01 | p < 0.01 | below every draw (reverses p < 0.0005) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both secondary panels | positive | negative | −0.04% and −0.04% (REVERSES met) |
| Planted 0.20% | shows at t ≥ 3 | | **t = 6.58** (smallest detectable 0.085%) |

* **REVERSES fails two legs.** The t is −2.88, not −3, and the first block is
  flat (+0.003%).
* **FOLLOWS fails every leg.** Claude's thesis is the wrong way round on
  history: following the move lost 0.087% a setup, 47% right.
* **The test was powered.** A planted 0.20% shows at t = 6.58. This is a
  powered null that leans toward reversal, not an underpowered one.

## Beside it (descriptive, after the verdict)

* **The secondary panels lean the same way.**
  * The list's ten years, daily open → close against the sector: −0.037%,
    t = −1.64 (29,861 setups). Shorts −0.046%, longs −0.030%.
  * The point-in-time S&P 500, daily against SPY: −0.042%, t = −2.09 (93,042).
    The longs after a heavy-volume rise reversed (−0.089%, t = −3.99); the
    shorts were flat (+0.001%).
* **The heavier the volume, the more it reverses.** Day-137 H1's parent,
  every |rel| ≥ 1%, split by volume:

  | rvol | Setups | Mean | t |
  |---|---:|---:|---:|
  | under 1.0 | 20,430 | −0.017% | −1.04 |
  | 1.0–1.5 | 11,958 | −0.061% | −2.54 |
  | 1.5–2.0 | 4,223 | −0.085% | −2.39 |
  | 2.0 and over | 3,264 | −0.091% | −2.27 |

  * The parent as a whole: −0.044%, t = −2.82. Day-137 H1 read −0.044%,
    t = −2.75.
  * Heavy minus low by session: −0.061%, t = −1.67.
* **By side** (primary): SHORT after a fall against the sector −0.113%
  (t = −2.71, 46% right); LONG after a rise −0.065% (t = −1.78).
* **Larger and more extreme:** |rel| ≥ 2% −0.100% (t = −2.34). A close at the
  day's extreme −0.100% (t = −2.62); not at the extreme −0.074%.
* **Other measures of the same setups:** against XIU −0.093% (t = −2.89); raw
  −0.100% (t = −2.86).
* **When it happens:** the open → 09:45, before the entry, −0.017%
  (t = −0.95); 09:45 → noon −0.054% (t = −2.47).
* **By year:** 2024 −0.009%; 2025 −0.121% (t = −1.97); 2026 −0.140%
  (t = −2.63).
* **The live record** (Claude's 132 scored nominations, 10-14 → 12-02, from
  FMP's daily bars; a count, never a verdict):
  * the 40 that followed a heavy-volume move made +0.22% (22 right);
  * the other 92 made −0.09% (52 right);
  * the 5 against such a move made −0.34%.

  That is far too few to judge, and it leans the other way from history.

## So

* **Nothing live changes.** No tie-break among Claude's nominations (FOLLOWS)
  and no remove-only pass-over (REVERSES) is proposed.
* **Claude's recurring short thesis is not supported.** On history, following
  a heavy-volume move against the sector lost money from 09:45, more the
  heavier the volume. The lean is not at the registered bar.
* **The reversal lean matches day-137 H1 (#53) and day-152's habit (#67).** It
  is not a finding.
* **Do not re-open it as a reversal rule** without a new registration.
* **Next lab step:** no free row is left. The next slot proposes and registers
  a new free item.
