# AUDIT day-164 — the prior close against its VWAP: NULL (rejection #83); the council's "closed above VWAP" reading earns nothing after 09:45

Council lab item 25 was registered on 2026-12-17 (`PREREGISTER_day164_vwap.md`).
It ran once on 2026-12-18 with `python vwap_side.py --run`.
* **Commits, both before any return was computed:** the counting code
  (2aa8ec7, with the registration) and the scoring (24794d4, 24 tests; each
  of 35 deliberate breaks fails one).
* **Summary:** `data/vwap_side_day164.json`.
* **Run:** 36 s. It used FMP's fifteen-minute bars downloaded for this test
  (`.rb-state/vwap_day164`), day-143's cache for the outcome, and about 150 FMP
  calls for the live count. No model was asked.

## The question

On 12-17 the Top 2's SHORT ATD.TO was Claude's, and its reason ended on the
VWAP: "Closed 83.80, below VWAP 84.06. A weak close with no new catalyst may
see continued distribution." Its LONG CLS.TO was endorsed on the mirror: "a
close … above VWAP 323.56".
* **How common the reading is:** across the 17 councils frozen since 11-25,
  149 of 828 final votes cite the VWAP, on 15 of them. 100 read it on the
  close's own side and 9 the other way. 50 of the 207 proposers' reasons cite
  it too.
* **The members' reading:** a close above the session's VWAP is buying that
  carries on after the next open, and a close below it is selling that does.

Does a pick on the prior close's VWAP side win after the entry?

* **The setup.** On d−1's FMP fifteen-minute bars, with `metrics.vwap`'s
  arithmetic over the complete 26-bar session:
  * LONG when the last close sat above the VWAP;
  * SHORT when it sat below.
* **The outcome.** The side times (09:45 → close) less XIU's 09:45 → close,
  on session d. FOLLOWS (above zero) is the members' reading.
* **Data.** The 150 names, 2024-01-02 → 2026-10-29. Two secondary panels read
  the one-bar proxy, the close against (H + L + C) / 3:
  * the ten-year daily panel, open → close against XIU;
  * the point-in-time S&P 500, open → close against SPY, members on the day
    only.

## The counts, as registered

Every count matched its registration exactly:

| Population | Registered | Now |
|---|---:|---:|
| Setups (LONG / SHORT) | 99,442 (51,971 / 47,471) | 99,442 (51,971 / 47,471) |
| Sessions / names | 709 / 150 | 709 / 150 |
| Closed 1% or more from the VWAP | 12,010 | 12,010 |
| Ten-year daily panel | 384,045 over 2,717 sessions | the same |
| Point-in-time S&P 500 | 1,348,718 over 2,722 sessions, 677 names | the same |

* **Not scored:** 572 setups had no 09:45 bar for the name or for XIU on d, so
  98,870 were scored over 707 sessions.
* **The daily panels** lost 31 and 18.

## Result: NULL

| Leg | FOLLOWS needs | REVERSES needs | Value |
|---|---|---|---:|
| Mean, clustered by session | > 0 with t ≥ 3 | < 0 with t ≤ −3 | **−0.013%**, t = −1.34, 49.7% right |
| The four blocks | all positive | all negative | +0.02, −0.05, −0.02, −0.00% |
| Same-name placebo, 5+ sessions away (2,000 draws, seed 164) | p < 0.01 | p < 0.01 | follows p = 0.998, reverses p = 0.002 (draws +0.003% ± 0.006%) |
| Net of the 0.13% round trip | above 0 | — | no |
| Both legs | positive | negative | LONG +0.004% (t = 0.24), SHORT −0.032% (t = −2.08) |
| Both secondary panels | positive | negative | ten-year list +0.009% (t = 1.35), S&P 500 −0.003% (t = −0.66) |
| Planted 0.20% | shows at t ≥ 3 | | **t = 20.22** (smallest detectable 0.028%) |

* **FOLLOWS fails every leg.** A pick on the prior close's VWAP side earned
  −0.013% a setup after 09:45, just over one standard error from zero, and
  was right 49.7% of the time.
* **REVERSES fails all but the placebo.** The placebo puts the setups below
  99.8% of the draws. The rest fails:
  * the mean is 1.3 standard errors from zero, not three;
  * the blocks split one and three;
  * the legs and the secondary panels disagree in sign.
* **What the placebo sees is small.** The draws average +0.003% with a spread
  of 0.006%, narrower than the session-clustered standard error (0.010%), as
  on day-152b. A setup's own session sits about 0.016% below the same names'
  other sessions: an eighth of the 0.13% round trip. The registered bar asks
  for the mean itself and both legs as well, and neither moves.
* **Powered, more than any item before it.** A planted 0.20% shows at
  t = 20.22. The smallest detectable effect is 0.028% a setup, a fifth of the
  round trip. This is a null, not a shortfall of data.
* **The secondary panels.**
  * The list's ten years read +0.009%, all from its LONG leg: +0.026%
    (t = 2.57), against SHORT −0.009%. That is the long lean on today's list,
    the survivor shape (day-138), as on items 20 to 24.
  * On the point-in-time S&P 500 both legs read nothing: LONG −0.011%, SHORT
    +0.005%.

## Beside the verdict (descriptive)

| Split | Setups | Mean | t | Right |
|---|---:|---:|---:|---:|
| Far from the VWAP (a close 1% or more from it) | 11,960 | −0.100% | −2.30 | 48.5% |
| Nearer the VWAP | 86,910 | −0.001% | −0.16 | 49.9% |
| Also in the range's tenth on the same side (item 23's setup) | 22,550 | −0.024% | −1.27 | 49.5% |
| Not in the range's tenth | 76,320 | −0.010% | −1.08 | 49.8% |
| On heavy volume (d−1's rvol 1.5 or more) | 13,686 | −0.048% | −2.48 | 48.6% |
| Not on heavy volume | 85,042 | −0.008% | −0.74 | 49.9% |
| After a move of 1 ATR or more the close's way (#47's setup) | 12,051 | −0.040% | −1.23 | 49.1% |
| No such move | 86,799 | −0.009% | −1.00 | 49.8% |
| Against the sector's median | 98,355 | −0.010% | −1.68 | 48.3% |
| Raw, no benchmark | 98,870 | −0.030% | −2.10 | 49.0% |
| **Open → 09:45, before the entry** | 98,870 | **−0.006%** | **−0.77** | 50.0% |
| 09:45 → noon | 98,870 | −0.014% | −1.67 | 49.5% |
| 2024 / 2025 / 2026 | 33,426 / 34,807 / 30,637 | +0.016 / −0.041 / −0.013% | 1.21 / −2.76 / −0.58 | |

* **Nothing carries, even before the entry.** From the open to 09:45 the setup
  moved −0.006% (t = −0.77). Items 20, 22 and 24 carried before the entry and
  were spent by 09:45; this one, like item 23, carries nothing at all.
* **Where the reading is strongest, it leans the other way.** Each is below
  any bar, and each is one of a dozen splits:
  * a close far from the VWAP, CLS.TO's case (2.9% above): −0.100%
    (t = −2.30);
  * on heavy volume: −0.048% (t = −2.48), item 19's lean (#74) again;
  * 2025: −0.041% (t = −2.76), against 2024's +0.016%.
* **The official close** sat on the other side of the VWAP from the 15:45
  bar's close on 3,874 of the setups (3.9%). The closing auction moves a name
  across its VWAP about one time in 25.
* **The live record.** Claude's council nominations since 10-14, 179 scored,
  on FMP fifteen-minute bars of each prior session (68 names, none unread).
  The record's own yardstick: 09:45 → close, raw. A count only.

  | Claude's nomination | Picks | Right | Mean |
  |---|---:|---:|---:|
  | On the prior close's own side (ATD.TO's case) | 133 | 78 | +0.20% |
  | Against it | 46 | 21 | −0.46% |

  * Three in four of Claude's nominations sit on the close's own side, the
    members' habit.
  * The 46 against it include SHORT HUT.TO on 11-25 (−11.41%). Without it the
    46 average −0.22%.
  * It leans the members' way. It is 179 picks over 45 sessions, against
    98,870 setups over 707 sessions on history that read nothing. Far too few
    to judge.

## So

* **Nothing live changes.** No remove-only pass-over is proposed, and nothing
  supports a tie-break either.
  * A pick against its prior close's VWAP side did no worse after 09:45 on the
    list.
  * The same holds on ten years of the same names (whose LONG leg is the
    list's survivor drift) and on the point-in-time S&P 500.
* **"Closed above (or below) VWAP" is a reason in neither direction after the
  entry.** The same holds for a move already made (day-132, #47), a three-day
  run (#61), a 52-week extreme (#75), an RSI extreme (#77), a close at the
  session's extreme (#78) and the trend (#79). The VWAP stays in the brief as
  context.
* **The members' prompts are not re-worded** against this result.
* **Rejection #83.**

## Not blind, said plainly

The registration expected a null. These results were known before it:
* day-117's field scan, where "last vs VWAP" ranks nothing;
* #44, the owner's VWAP rule at 09:45 on session d's own VWAP;
* #47, #53, #61, #67, #74, #75, #77, #78 and #79, and day-130 H5.

The counts were computed at registration, and no return was read before this
one look. The live record's totals ("Claude (nominated, forced)" 97/175 on
12-17's scoreboard) were known; its split by the VWAP side was not.
