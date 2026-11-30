# AUDIT day-156 — the sector-fund hedge on the live record: UNDERPOWERED (rejection #73); the swing holds, the money cannot be seen

Council lab item 18, registered 2026-11-27
(`PREREGISTER_day156_hedge_live.md`), run once on 2026-11-30 by
`python hedge_live.py --run` (8988219, committed before it ran). Summary:
`data/hedge_live_day156.json`.

## The question

Under every one-sided Top 2 the hedge line (`top_picks.hedge_line`,
day-148c) prints the lab's live running record: "On the record so far (181
picks, the hedge sized by each stock's beta to its fund) the hedged pick made
0.23% a pick more than the unhedged one and swung 21% less". Beside it is the
replay's failure (day-130 H2). The live sentence had no t, no placebo and no
cost for the hedge's own leg. Does it hold?

* **The population.** The committed execution lab at 150a72c (sha256 begins
  `eebb2b8bb207b99d`; the run refuses any other blob). The hedge line's own
  rows (`execution_lab._model_picks`), sessions 09-17 → 11-26:
  * 624 rows read, 311 of the line's rows, 229 unique (session, side,
    ticker);
  * 48 missing a window, so 181 positions over 44 sessions, every one with a
    beta. As counted at registration.
* **The measures,** both from the 09:45 entry to the close, signed to the
  pick:
  * d = (r_vs_etf − r) − 0.13% × |beta|: the hedge's gain net of its own leg.
    Its mean is clustered by session;
  * the swing ratio sd(r) / sd(r_vs_etf). Above 1 means the hedged position
    swings less.
* **Choices fixed in the code before the run,** where the registration left
  them open:
  * 44 sessions, so the halves are 22 and 22 with no middle session;
  * the order of labels: CONFIRMED, then UNDERPOWERED (control short of
    t = 3), then WORSE, then NOT_CONFIRMED; WORSE and BETTER also print as
    flags;
  * |beta| is charged;
  * "improved" means d > 0.
* **A false start, with no look.** The first command called `/usr/bin/time`,
  which is not installed here. Bash failed before Python started, and no
  output file existed afterwards (checked). The run then happened once.

## Result: UNDERPOWERED

| Leg | Bar | Value | Met |
|---|---|---:|---|
| Mean d, net of the hedge's leg, clustered | ≥ −0.05% and t > −2 | **+0.105%**, t = 0.73 | yes |
| Swing ratio sd(unhedged) / sd(hedged) | ≥ 1.15 | **1.27** | yes |
| Session-block bootstrap, 5th percentile (2,000 draws, seed 156) | > 1.0 | 1.105 (median 1.27, 95th 1.43) | yes |
| First half (22 sessions, 80 positions) | ratio > 1.0 and mean d ≥ −0.05% | ratio 1.19, d +0.13% (t = 0.85) | yes |
| Second half (22 sessions, 101 positions) | the same | ratio 1.31, d +0.08% (t = 0.36) | yes |
| Planted 0.20% cost: 0.20 / se | t ≥ 3 | **1.38** | no |
| Smallest effect detectable at 80% power (2.8 × se) | printed | 0.41% | |

* **The swing holds.** Unhedged sd 2.68% a position, hedged 2.12%: 21% less.
  The bootstrap keeps the ratio above 1.10, and both halves agree.
* **The money cannot be seen.**
  * Gross, the hedged position made +0.23% a position more (t = 1.61).
  * Net of the hedge's own leg it made +0.11% (t = 0.73).
  * The standard error is 0.145%, so the record cannot tell a gain from a cost
    smaller than about 0.41% a position.
* **The control decides the label.** A planted 0.20% cost shows only at
  t = 1.38, below 3. As registered, the verdict is UNDERPOWERED, rejection
  #73.
* **Neither flag is up:** not WORSE, not BETTER.

## Beside it, never judged

| Slice | Positions | Sessions | Mean d (net) | t | Gross | Swing ratio |
|---|---:|---:|---:|---:|---:|---:|
| Day-153's population (no runner-up) | 178 | 44 | +0.10% | 0.70 | +0.23% | 1.27 |
| The Top 2's own picks | 19 | 15 | −0.10% | −0.28 | +0.01% | 1.09 |
| The Top 2 on one-sided mornings (the line's occasion) | 3 | 3 | −1.83% | −1.42 | −1.69% | 6.17 |
| LONG | 81 | 41 | +0.08% | 0.42 | +0.19% | 1.29 |
| SHORT | 100 | 43 | +0.13% | 0.56 | +0.26% | 1.27 |
| Hedged with a sector fund | 155 | 44 | +0.14% | 0.86 | +0.28% | 1.34 |
| Hedged with XIU.TO (no sector fund applies) | 26 | 15 | −0.12% | −1.70 | −0.07% | **0.93** |
| September | 23 | 6 | +0.27% | 3.01 | +0.39% | 1.25 |
| October | 73 | 21 | −0.03% | −0.19 | +0.10% | 1.21 |
| November (to 11-26) | 85 | 17 | +0.18% | 0.66 | +0.30% | 1.30 |

* **By fund, the swing ratio:**
  * every sector fund damped it: XST.TO 1.01, XUT.TO 1.02, XFN.TO 1.09,
    XEG.TO 1.18, XIT.TO 1.49, XMA.TO 1.58, XGD.TO 1.96, URNM 2.18 (6
    positions); XRE.TO has one position;
  * XIU.TO did not (0.93).
* **Improved:** 50.3% of positions net, 54.7% gross.
* **The means:** unhedged −0.115% a position, hedged +0.118%. The picks' own
  sectors moved against them slightly on average, as day-137 found; taking the
  sector out shows as the gross gain.
* **What the slices suggest (descriptive only):**
  * Where no sector fund applies, the line names XIU.TO, and on this record
    the index did not damp the swing (0.93 over 26 positions). That matches
    day-135: an index fund is not a stand-in for a sector. The slice is names
    without a sector fund, not a choice of XIU.TO over an available fund.
  * The Top 2's own picks damped only 9% (19 positions), and the line's own
    occasion holds 3 positions: far too few to judge.
  * September's t = 3.01 is one month of six sessions; the other months are
    far below it.

## What it says

* On the live picks, a beta hedge in the stock's own sector fund swung about
  21% less, as the replay said (18%). That half of the line's live sentence
  holds.
* "Made 0.23% a pick more" is a gross running mean with t = 1.6. Net of the
  hedge's own leg it is +0.11% with t = 0.7. The record cannot tell a gain from
  a cost below about 0.41% a position.

## What changes

* **Nothing live.** No pick, size, record or rule changes, and the hedge line
  is unchanged.
* **A wording proposal goes to the owner** (the registered consequence of a
  failure). The line's live sentence would read, for example: "On the live
  record (181 picks to 11-26, tested day-156) the hedged pick swung 21% less;
  whether the hedge made or cost money cannot be told yet (+0.11% a pick after
  its own cost, t = 0.7)." The replay's sentence stays. The line is not changed
  until the owner says yes.
* **A second point for the owner, descriptive:** for a name with no sector
  fund the line offers XIU.TO, and on this record XIU.TO did not damp the
  swing (26 positions).

## Not blind, said plainly

The line has printed the gross running mean and the swing since 11-10 (on
11-27: 181 picks, +0.23%, 21% less). The run reproduced both exactly
(+0.2325%, ratio 1.269). Nothing else was computed before this look: not the
net mean, the t, the bootstrap, the halves or the control.

## Cost

None: the committed lab file at 150a72c, 0.7 s, no API call, no model.

## Not claimed

That the hedge makes a pick right more often, or that it earns money. Say so
plainly when asked.
