# AUDIT day-159 — a risk-off morning and beta: NULL (rejection #76); the morning's risk read, followed through beta, earns nothing after 09:45

Council lab item 21, registered 2026-12-07 (`PREREGISTER_day159_riskoff_beta.md`),
run once on 2026-12-08 by `python riskoff_beta.py --run`. The counting code
(9f94f0f) and the scoring (7774a68, 5 more tests) were each committed before
any return was computed. Summary: `data/riskoff_beta_day159.json`. The run
took 32 s: cached bars, plus FMP daily bars for the 12-07 anecdote. No model
was asked.

## The question

On 12-07 all four of Claude's nominations rested on one reading of the
morning, the VIX's rise before the open (+5.03% in the brief): LONG TRP.TO and
FTS.TO as defensives, SHORT CLS.TO and HUT.TO as high beta ("high-beta weakness
can extend past 09:46"). The Top 2 was TRP and CLS, and the council endorsed CLS
4 of 4. Does following the morning's risk read through beta earn anything from
09:45 to the close?

* **The read.** SPY's pre-market move at 08:45, the brief's minute: its 08:40
  extended-hours bar (plus the dividend on an ex-date) on its last regular
  close of the US session before. Risk-off at −0.40% or lower, risk-on at
  +0.40% or higher. FMP serves no VIX bar before 09:30.
* **The setups.** The beta is the slope on XIU over the 60 sessions ending at
  d − 1. On a risk-off morning the low-beta fifth LONG and the high-beta fifth
  SHORT; the mirror on a risk-on one.
* **The outcome.** The side times (09:45 → close) less XIU's 09:45 → close, on
  session d.
* **Data.** The 150 names' cached bars, 2024-01-02 → 2026-10-29. The ten-year
  daily panel (open → close against XIU) and the point-in-time S&P 500 (open
  → close against SPY, members on the day only, beta on SPY), both read by
  SPY's opening gap at the same ±0.40%, are beside it.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (LONG / SHORT) | 14,170 (7,085 / 7,085) | 14,170 |
| Sessions: risk-off / risk-on | 243: 102 / 141 | 243: 102 / 141 |
| Names | 148 | 148 |
| The VIX's read | 9,976 over 171 | the same |
| Ten-year daily panel | 56,496 over 992 sessions | the same |
| Point-in-time S&P 500 | 201,130 over 1,014 sessions, 672 names | the same |

175 setups had no 09:45 bar for the name or for XIU on d, so 13,995 were
scored over 243 sessions. The daily panels lost 5 and 14.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | > 0 with t ≥ 3 | < 0 with t ≤ −3 | **−0.018%**, t = −0.30, 50.3% right |
| The four blocks | all positive | all negative | +0.10, −0.12, −0.18, +0.13% |
| Same-name placebo, 5+ sessions away (2,000 draws, seed 159) | p < 0.01 | p < 0.01 | p = 0.92 and 0.08 (draws +0.005% ± 0.016%) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both reads' legs | positive | negative | risk-off −0.022% (t = −0.21), risk-on −0.015% (t = −0.21) |
| Both secondary panels | positive | negative | ten-year list +0.067%, S&P 500 −0.0001% |
| Planted 0.20% | shows at t ≥ 3 | | **t = 3.30** (smallest detectable 0.17%) |

* **FOLLOWS fails every leg.** Claude's thesis does not hold on history:
  following the morning's read through beta made −0.018% a setup, half right,
  on the risk-off mornings and on the risk-on ones alike.
* **REVERSES meets only the reads' legs**, each at t = −0.21. The blocks
  disagree and the placebo sits inside its draws.
* **The test was powered.** A planted 0.20% shows at t = 3.30, and the
  smallest detectable effect is 0.17% a setup. This is a powered null.

## Beside it (descriptive, after the verdict)

* **The two fifths.** The low-beta fifth (either side, by the read): 7,036
  setups, +0.009% (t = 0.21). The high-beta fifth: 6,959, −0.046% (t = −0.50).
* **The market's part removed** (`side × (r − β × r_XIU)`, the rotation the
  thesis names): +0.045%, t = 0.89. Risk-off mornings +0.13% (t = 1.66, 54.1%
  right); risk-on −0.019% (t = −0.30). Below every bar.
* **The market alone** (XIU's own 09:45 → close, SHORT on a risk-off morning
  and LONG on a risk-on one): −0.059% a session, t = −1.23, over 243 sessions.
  Day-147c's question on these mornings, with day-147c's answer: the morning's
  read says nothing about the market after 09:45.
* **The VIX's own read** (its 09:35 close on the prior close, ±5%): −0.010%,
  t = −0.15, over 9,866 setups. Risk-off +0.05%, risk-on −0.11%.
* **The band.** At ±0.25%: +0.016% (t = 0.36, 405 sessions). At ±0.75%:
  −0.12% (t = −1.09, 94 sessions).
* **The read's size.** 0.40 to 0.75: +0.046% (t = 0.66). 0.75 or more: −0.12%
  (t = −1.09). The bigger the morning's move, the worse the setup did, below
  every bar.
* **Before the entry** (open → 09:45): +0.004%, t = 0.12. Unlike the 52-week
  extreme (item 20), nothing was carried in the first fifteen minutes either.
* **Raw**, not against XIU: −0.018% (t = −0.30).
* **By year:** 2024 +0.08% (t = 1.30), 2025 −0.11% (t = −1.01), 2026 −0.01%
  (t = −0.11).
* **The secondary panels disagree.**
  * The list's ten years, daily open → close against XIU: +0.067%, t = 2.05
    (56,491). Risk-off +0.107% (t = 2.03), risk-on +0.036%. That is today's
    list (day-138).
  * The point-in-time S&P 500: −0.0001%, t = 0.00 (201,116). Risk-off
    −0.018%, risk-on +0.013%.
* **The 12-07 anecdote.** SPY read −0.44%, a risk-off morning; 149 names had a
  beta. Only FTS.TO (beta −0.05, the low fifth) followed the read through beta.
  TRP.TO (0.20) sat in the middle, and so did CLS.TO (1.91) and HUT.TO (1.96):
  the high fifth's betas ran higher still that morning. One morning; an
  anecdote.

## So

* **Nothing live changes.** No tie-break and no pass-over is proposed.
* Claude's reading of the pre-market VIX is not supported on history. A beta
  spread on a risk read is mostly a bet on the market's direction after 09:45,
  which day-147c showed nothing at 09:45 can read (#62); what is left beyond the
  betas, the rotation, does not show either (t = 0.89).
* The VIX stays in the brief as context. The prompts are not re-worded against
  this result.

## Process

* `riskoff_beta.py --run` refuses a second look: its summary file exists.
* The planted control is computed as 0.20 / se, never (mean + 0.20) / se.
* The anecdote fetched the 150 names' daily bars from FMP; 149 had a beta on 12-07.
* Cost: none beyond FMP calls on the existing plan.
