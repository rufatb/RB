# PREREGISTER day-159: a risk-off morning and beta, Claude's VIX thesis (council lab item 21)

Registered 2026-12-07 in the council-lab slot, before any return in it was
computed.
* **The counting code** (`python riskoff_beta.py --count`) is committed with
  this file. It reads the morning's risk read and prior-session closes only.
* **The scoring** is added to the same script in its own commit, before it
  runs next weekday, with the counting code moved into it unchanged. It gets
  one look.
* **Data.** The outcome and the betas come from cached bars
  (`.rb-state/report_day_cache`, as items 17, 19 and 20). The risk read comes
  from FMP's 5-minute bars for SPY (extended hours) and the VIX and FMP's SPY
  dividends, fetched once into `.rb-state/riskoff_cache`
  (`python riskoff_beta.py --fetch`).

## The question

* **Why.** On 12-07 all four of Claude's nominations rested on one reading of
  the morning: the VIX's rise before the open (+5.03% in the brief).
  * LONG FTS.TO: "VIX is +5.03% pre-market, favouring defensives … Risk-off
    rotation can build through the day".
  * SHORT CLS.TO, the Top 2: "With VIX +5.03% pre-market, high-beta weakness
    can extend past 09:46." The council endorsed it 4 of 4.
  * SHORT HUT.TO: "Its 10.6% ATR name plus risk-off VIX makes continued
    we[akness] …".
  * LONG TRP.TO, the Top 2: "A trend in a defensive name is not a single-open
    event, so not fully priced."

  The thesis: on a morning the market reads risk-off before the open, the
  low-beta names beat the high-beta names after the open; on a risk-on
  morning, the mirror. The brief shows every model the VIX's pre-market move
  (`macro.vix`).
* **Does following the morning's risk read through beta earn anything after
  the open?** That means, on a risk-off morning, LONG the low-beta fifth and
  SHORT the high-beta fifth, and the mirror on a risk-on morning, from 09:45 to
  the close, against XIU.
* **If it does,** it could break ties among Claude's nominations: on such a
  morning, prefer the nomination that follows the read through beta. **If it
  reverses,** a remove-only pass-over could be proposed: on such a morning,
  pass over a Claude pick that follows it. Either goes to the owner as a
  proposal, never live from this slot.
* **What is known so far.**
  * Day-147c (#62): nothing at 09:45 reads the market's direction after
    09:45. Following XIU's move from the prior close to 09:45: −0.030%,
    t = −1.41; SPY's own version t = −0.72; the gap, the first fifteen
    minutes, breadth and each sector's morning: Holm p = 1.0, powered.
  * A beta spread is in large part that market bet, scaled by the beta gap.
    What it adds is a rotation between the low- and high-beta names beyond
    their betas, never measured here. Expect the primary near null unless that
    rotation is real; the market-neutral version is printed beside it.
  * The market's and the sector's part of a pick's move are most of its
    variance (day-147c: 60% for the Top 2).
  * Published work: low-beta stocks earn more per unit of risk over months
    (Frazzini and Pedersen, 2014). Nothing I know measures the session after
    a pre-market risk read.

## The definitions

* **The risk read.** The brief's VIX is Yahoo's ^VIX at about 08:44 ET against
  its prior close. FMP serves no VIX bar before 09:30, so the registered read
  is SPY's pre-market move at the same minute:

  `spy_pre = 100 × ((SPY's 08:40 extended-hours 5-minute close on d, plus the
  dividend on an ex-date) / SPY's last regular 5-minute close on the US
  session before d − 1)`
  * The 08:40 bar closes at 08:45. The read takes the last bar stamped 08:00
    to 08:40; a morning with none has no read.
  * The prior close is the session's last bar before the NYSE's regular close:
    13:00 on its six early closes in the window, 16:00 otherwise. FMP serves
    after-hours bars past an early close.
  * The ex-date's dividend is FMP's; a dividend would otherwise read as a fall
    of about 0.3% on 11 mornings.
  * **risk-off** when spy_pre ≤ −0.40; **risk-on** when spy_pre ≥ +0.40.
    Anything between is not a setup. A TSX session on which the US is closed
    has no read.
  * The band holds the case above: on 12-07 SPY read −0.44% at 08:45 (the
    brief's VIX +5.03%).
* **The beta.** The OLS slope of the name's daily close-to-close returns on
  XIU's over the 60 market sessions ending at d − 1, on dividend-adjusted daily
  bars, with 50 pairs or more. No price on d.
* **The setups.** Of the names with a beta on d, the low fifth and the high
  fifth (n // 5 each, ranked by beta):
  * risk-off: the low fifth LONG, the high fifth SHORT;
  * risk-on: the high fifth LONG, the low fifth SHORT.
* **The outcome** on session d:
  `y = side × (the name's 09:45 → close − XIU's 09:45 → close)`, in %.
  * The 09:45 price is the close of the 09:30 fifteen-minute bar. The close is
    the session's last bar (the record's window), as items 17, 19 and 20.
  * An event whose name or XIU has no such bar on d is not scored, and it is
    counted.
  * Each (name, session) is one event, and each event is one pick.

## The data

* **Primary.** The 150 names (`data/report_day143_names.json`); FMP 15-minute
  session prices, 2024-01-02 → 2026-10-29, for the outcome; FMP
  dividend-adjusted daily bars for the beta; SPY's 5-minute bars and dividends
  for the read.
  * **Counted at registration** (`python riskoff_beta.py --count`; the reads
    and prior closes only; no price on d after the open was read):
    * 711 market sessions in the window; 696 of them US sessions too, every
      one with a read (its quartiles −0.23%, +0.11% and +0.34%);
    * 102 risk-off and 141 risk-on mornings: 243 sessions with setups;
    * 14,170 setups, 7,085 LONG and 7,085 SHORT (the fifths are equal by
      construction), on 148 names.
* **Beside it, the VIX's own read** (descriptive): its first regular 5-minute
  close (09:35) against its last regular close of the US session before:
  ≥ +5% risk-off, ≤ −5% risk-on. On 12-07 it read +7.99%. Counted:
  * 686 sessions with a read. FMP's VIX bars for 5 sessions have no 09:30 bar
    (2024-03-08, 2024-09-18, 2025-01-22, 2025-07-16 and 2026-03-18), which
    also takes the prior close from the session after each;
  * 105 risk-off and 66 risk-on mornings: 9,976 setups over 171 sessions;
  * where both read a side, the VIX agrees with SPY on 125 mornings and
    disagrees on 3.
* **Secondary, signs only.** Daily bars have no 09:45 price, so the outcome
  there is open → close on d, and the read is SPY's opening gap (its open on
  its prior close, dividend-adjusted daily bars) at the same ±0.40.
  * **(a) The same 150 names over ten years,** 2016-01-04 → 2026-10-29,
    against XIU's open → close. Counted: 56,496 setups on 992 sessions
    (28,248 LONG, 28,248 SHORT), on 150 names. SPY's gap reads 443 risk-off
    and 571 risk-on mornings over the window's US sessions.
  * **(b) The point-in-time S&P 500** (day-138's rule: members on d by
    day-138's membership intervals), beta on SPY over 60 sessions, against
    SPY's open → close. Counted: 201,130 setups on 1,014 sessions, on 672
    names.

## The bar (seed 159)

* **The statistic** is the mean of y over the events, with a
  session-clustered t (`replay_fmp_analyst.clustered`).
* **FOLLOWS (supports a tie-break by the read)** needs all of:
  * mean > 0 with t ≥ 3;
  * all four blocks positive. The blocks are equal numbers of events in date
    order;
  * a placebo p < 0.01, one-sided. Each event moves to a random session of
    the same name at least 5 sessions away, keeping its side, and the mean is
    recomputed. There are 2,000 draws, and p is the share at or above the
    observed mean. A name that drifted all window drifts on its placebo
    sessions too;
  * the per-pick edge above the measured cost: mean − 0.13% > 0;
  * **both reads' legs positive**, the risk-off mornings' events and the
    risk-on mornings' events apart. A drift in the beta spread itself (the
    low-beta names beating the high-beta ones all window, or the reverse)
    lifts one leg and sinks the other, so it cannot make both positive;
  * both secondary panels' means positive.
* **REVERSES (supports a remove-only pass-over)** needs:
  * mean < 0 with t ≤ −3;
  * all four blocks negative;
  * the placebo p < 0.01 the other way: the share of draws at or below the
    observed mean;
  * both reads' legs negative;
  * both secondary panels' means negative.
* **The control.** A planted 0.20% an event must show at t ≥ 3. It is
  computed as 0.20 / se, never (mean + 0.20) / se. Otherwise the verdict is
  UNDERPOWERED. The smallest effect detectable at 80% power (2.8 × se) is
  printed beside it. 0.20% clears the 0.13% round trip, as items 18 to 20.
* **Everything else is NULL.** Anything but FOLLOWS or REVERSES is rejection
  #76.

## Beside the verdict (descriptive, never a verdict)

* The two reads apart (risk-off, risk-on) and the two beta legs apart (the low
  fifth, the high fifth).
* **The market's part removed:** `side × (r − β × r_XIU)`, the same setups.
  Whether the fifths differ beyond their betas: the rotation the thesis names.
* **The market alone:** XIU's own 09:45 → close, SHORT on a risk-off morning
  and LONG on a risk-on one: day-147c's question on these mornings.
* The VIX's read; the band at ±0.25% and ±0.75%; the read's size (0.40 to
  0.75, 0.75 or more).
* **Before the entry:** open → 09:45 on the same setups, what the open had
  already done.
* Claude's four nominations of 12-07 with their beta fifths that morning: an
  anecdote.

## What a result changes

* **FOLLOWS** goes to the owner as a proposed tie-break among Claude's
  nominations, under its own registration and forward bar.
* **REVERSES** goes to the owner as a proposed remove-only pass-over, under its
  own registration.
* **Nothing live changes from this slot.** No prompt is re-worded against the
  result.

## Not blind, said plainly

* Day-147c's null on the market's direction after 09:45 is known, and so is
  its corollary for a beta spread. The beta spread itself, on a risk read
  before the open, was never computed here. No 09:45 → close of any setup was
  read before this file was committed.
* SPY's pre-market moves were read to fix the band (the 12-07 case and the
  counts); no outcome was.

## Cost

FMP calls only: one a symbol and session for the 5-minute bars (about 1,460)
and one for the dividends. No model.
