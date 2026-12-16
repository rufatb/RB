# AUDIT day-163 — a pick on the trend's own side: NULL (rejection #79); the council's "trend intact" reading earns nothing after 09:45

Council lab item 24 was registered on 2026-12-15 (`PREREGISTER_day163_trend.md`).
It ran once on 2026-12-16 with `python trend_align.py --run`.
* **Commits, both before any return was computed:** the counting code
  (36357b5) and the scoring (2a59e31, 19 tests).
* **Summary:** `data/trend_align_day163.json`.
* **Run:** 31 s, on cached bars plus FMP daily bars for the live count. No
  model was asked.

## The question

On 12-15 the Top 2's only pick was Claude's LONG SHOP.TO (its own 0.42).
* **Its reason was the trend:** "trend intact (rsi 65, macd_hist +4.8, sma200
  +28%)". All four members endorsed it.
* **The mirror:** DeepSeek's and Gemini's shorts on BMO.TO rested on "below
  both 50 and 200 SMAs".
* **How common the reading is:** across the 15 councils frozen since 11-25,
  133 of 736 final votes cite the 50- or 200-day average or the MACD
  histogram, on every council. 76 read it on the trend's own side and 9 the
  other way.
* **The members' reading:** a close above both averages with a positive MACD
  histogram is strength that carries on after the next open, and the mirror is
  weakness that does.

Does a pick on the trend's own side win after the entry?

* **The setup.** At d−1's close, with the brief's own arithmetic on at least
  252 daily closes:
  * LONG when `sma50_pct`, `sma200_pct` and `macd_hist` are all above zero;
  * SHORT when all three are below.
* **The outcome.** The side times (09:45 → close) less XIU's 09:45 → close,
  on session d. FOLLOWS (above zero) is the members' reading.
* **Data.** The 150 names' cached bars, 2024-01-02 → 2026-10-29. Two
  secondary panels are beside it:
  * the ten-year daily panel, open → close against XIU;
  * the point-in-time S&P 500, open → close against SPY, members on the day
    only.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (LONG / SHORT) | 46,935 (34,638 / 12,297) | 46,935 (34,638 / 12,297) |
| Sessions / names | 711 / 149 | 711 / 149 |
| In the full stack | 37,331 | 37,331 |
| Ten-year daily panel | 162,499 over 2,613 sessions | the same |
| Point-in-time S&P 500 | 567,990 over 2,620 sessions, 662 names | the same |

* **Not scored:** 599 setups had no 09:45 bar for the name or for XIU on d, so
  46,336 were scored over 709 sessions.
* **The daily panels** lost 3 and 16.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | > 0 with t ≥ 3 | < 0 with t ≤ −3 | **−0.009%**, t = −0.48, 50.0% right |
| The four blocks | all positive | all negative | +0.02, −0.01, +0.02, −0.06% |
| Same-name placebo, 5+ sessions away (2,000 draws, seed 163) | p < 0.01 | p < 0.01 | follows p = 0.9995, reverses p = 0.0005 (draws +0.019% ± 0.008%) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both legs | positive | negative | LONG +0.003% (t = 0.14), SHORT −0.042% (t = −0.98) |
| Both secondary panels | positive | negative | ten-year list +0.031% (t = 2.63), S&P 500 −0.002% (t = −0.20) |
| Planted 0.20% | shows at t ≥ 3 | | **t = 10.73** (smallest detectable 0.052%) |

* **FOLLOWS fails every leg.** A pick on the trend's own side earned −0.009% a
  setup after 09:45, half a standard error from zero, and was right exactly
  half the time.
* **REVERSES fails all but the placebo.** The placebo puts the setups below
  99.95% of the draws. The rest fails:
  * the mean is half a standard error from zero, not three;
  * the blocks split two and two;
  * the legs and the secondary panels disagree in sign.
* **What the placebo sees is the list's drift, not a reversal.**
  * The setups are 74% LONG on today's list.
  * The same names' other sessions average +0.019%: the survivor drift
    day-138 warns about.
  * A setup's own session sits about 0.03% below that, about a quarter of the
    0.13% round trip. The registered bar asks for the mean itself and both
    legs as well, and neither moves.
* **Powered.** A planted 0.20% shows at t = 10.73. The smallest detectable
  effect is 0.052% a setup, well under the 0.13% round trip. This is a null,
  not a shortfall of data.
* **The secondary panels.**
  * The list's ten years read +0.031% (t = 2.63), all from its LONG leg:
    +0.041% (t = 3.41), against SHORT +0.014% (t = 0.55). That is a long lean
    on today's list, the survivor shape (day-138).
  * On the point-in-time S&P 500 both legs read nothing: LONG −0.007%, SHORT
    +0.007%.

## Beside the verdict (descriptive)

| Split | Setups | Mean | t | Right |
|---|---:|---:|---:|---:|
| The full stack (LONG with the 50-day above the 200-day; SHORT the mirror) | 36,883 | −0.011% | −0.60 | 50.0% |
| Not the full stack | 9,453 | +0.000% | 0.01 | 50.1% |
| The full stack, LONG / SHORT | 29,596 / 7,287 | −0.005% / −0.036% | −0.27 / −0.82 | |
| Far from the 200-day (\|sma200_pct\| ≥ 20%, SHOP.TO's +28%) | 15,697 | −0.040% | −1.06 | 49.5% |
| Nearer the 200-day | 30,639 | +0.007% | 0.44 | 50.3% |
| Also at the 52-week extreme on the same side (item 20) | 18,710 | −0.029% | −1.12 | 49.9% |
| Not at the 52-week extreme | 27,626 | +0.005% | 0.23 | 50.1% |
| Also at an RSI extreme on the same side (item 22) | 11,232 | −0.065% | −1.73 | 49.2% |
| Not at an RSI extreme | 35,104 | +0.009% | 0.51 | 50.3% |
| A d−1 move of 1 ATR or more the trend's way (#47's setup) | 5,225 | −0.059% | −1.26 | 49.7% |
| No such move | 41,111 | −0.003% | −0.15 | 50.1% |
| Against the sector's median | 46,044 | −0.002% | −0.17 | 48.8% |
| Raw, no benchmark | 46,336 | −0.017% | −0.58 | 50.0% |
| **Open → 09:45, before the entry** | 46,336 | **+0.034%** | **3.20** | 51.8% |
| 09:45 → noon | 46,336 | −0.011% | −0.78 | 50.1% |
| 2024 / 2025 / 2026 | 16,191 / 16,579 / 13,566 | +0.022 / −0.005 / −0.050% | 1.13 / −0.16 / −1.17 | |

* **What the trend carries is spent by 09:45.**
  * From the open to 09:45 the setup moved the trend's way: +0.034%, t = 3.20,
    51.8% right. Items 20 (#75) and 22 (#77) read the same before the entry.
  * After the entry it reads nothing. The members see a real drift and price
    it as if the open had not.
* **The members' strongest form reads no better.**
  * The full stack: −0.011%.
  * Far above the 200-day, as SHOP.TO was: −0.040%.
  * Stacked on another setup leans the other way, each below any bar:
    * also at the 52-week extreme −0.029%;
    * also at an RSI extreme −0.065% (t = −1.73);
    * after a big move the trend's way −0.059%.
* **2026 alone leans the other way** (−0.050%, t = −1.17). That is one year of
  three, and a split chosen after the verdict.
* **The live record.** Claude's nominations since 10-14, 171 scored, on FMP
  daily bars. A count only; 2 had no prior session to read.

  | Claude's nomination | Picks | Right | Mean |
  |---|---:|---:|---:|
  | On the trend's own side (SHOP.TO's case) | 80 | 43 | −0.08% |
  | Against it | 24 | 13 | −0.09% |
  | Neither | 65 | 38 | +0.29% |

  * The 24 against the trend are mostly shorts on names above both averages.
    They run from SHORT SU.TO on 10-15 (+0.69%) to SHORT BB.TO on 12-10
    (+1.16%), and include the two CLS.TO longs (−1.68%, −5.21%).
  * Far too few to judge.

## So

* **Nothing live changes.** No remove-only pass-over is proposed, and nothing
  supports a tie-break either.
  * A pick against its prior session's trend did no worse after 09:45 on the
    list.
  * The same holds on ten years of the same names (whose LONG leg is the
    list's survivor drift) and on the point-in-time S&P 500.
* **"Trend intact" is a reason in neither direction after the entry.** The
  same holds for a move already made (day-132, #47), a three-day run (#61), a
  52-week extreme (#75), an RSI extreme (#77) and a close at the session's
  extreme (#78).
* **The members' prompts are not re-worded** against this result.
* **Rejection #79.**

## Not blind, said plainly

The registration expected a null. These results were known before it:
* day-117's field scan, where each of the three readings alone ranks nothing;
* #47, #53, #61, #67, #74, #75, #77 and #78.

The counts were computed at registration, and no return was read before this
one look.
