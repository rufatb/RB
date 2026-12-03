"""Day-158, lab item 20: the counting code of the 52-week-extreme test.

Offline: synthetic daily rows only."""
import datetime as dt

import range52_extreme as R


def days(n, start=dt.date(2025, 1, 1)):
    return [(start + dt.timedelta(days=i)).isoformat() for i in range(n)]


def rows_from(closes, dates):
    return [[d, c, c, c, c, 1000.0] for d, c in zip(dates, closes)]


def test_the_position_uses_the_252_closes_ending_at_the_prior_session_and_lands_on_the_next():
    dates = days(260)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    closes = [10.0 + i * 0.01 for i in range(260)]       # a steady rise: every close a new high
    closes[100] = 50.0                                   # one spike inside the window of the last rows
    pos = R.positions(rows_from(closes, dates), nx, dates[0], dates[-1])
    assert dates[251] not in pos                         # d-1 = row 250: only 251 rows up to it
    assert dates[252] in pos                             # d-1 = row 251: the first with 252 rows
    # d-1 = row 251 holds the spike in its window, so its close sits well below the high
    lo, hi = min(closes[0:252]), max(closes[0:252])
    assert abs(pos[dates[252]] - (closes[251] - lo) / (hi - lo)) < 1e-12
    # row 259 is the last row, and there is no next session for it in nx
    assert dates[-1] in pos and len(pos) == 259 - 251


def test_a_flat_range_has_no_position_and_rows_with_a_bad_price_are_dropped():
    dates = days(255)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    pos = R.positions(rows_from([20.0] * 255, dates), nx, dates[0], dates[-1])
    assert pos and all(v is None for v in pos.values())
    bad = rows_from([20.0 + i for i in range(255)], dates)
    bad[10][4] = 0.0                                     # a zero close is dropped, so 254 rows remain
    # rows 251..253 of the 254 qualify; the last one (dates[254]) has no next session
    assert len(R.positions(bad, nx, dates[0], dates[-1])) == 2


def test_the_window_bounds_the_session_d_not_the_prior_session():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    pos = R.positions(rows_from([10.0 + i for i in range(300)], dates), nx, dates[280], dates[285])
    assert sorted(pos) == dates[280:286]


def test_setups_take_the_band_at_both_ends_and_follow_the_trend():
    pos = {'A.TO': {'2025-06-02': 1.0, '2025-06-03': 0.95, '2025-06-04': 0.949, '2025-06-05': None},
           'B.TO': {'2025-06-02': 0.0, '2025-06-03': 0.05, '2025-06-04': 0.051, '2025-06-05': 0.5}}
    ev = R.setups(pos)
    assert [(t, d, s) for t, d, s, _ in ev] == [
        ('A.TO', '2025-06-02', 'LONG'), ('B.TO', '2025-06-02', 'SHORT'),
        ('A.TO', '2025-06-03', 'LONG'), ('B.TO', '2025-06-03', 'SHORT')]
    assert R.exact(ev) == 2
    only_a = R.setups(pos, member=lambda d, t: t == 'A.TO')
    assert {t for t, _, _, _ in only_a} == {'A.TO'}
