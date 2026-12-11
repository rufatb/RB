"""Day-162, lab item 23: the counting code of the close-location test.

Offline: synthetic bars only; no network, no return read."""
import datetime as dt

import close_location as C


def days(n, start=dt.date(2025, 1, 1)):
    return [(start + dt.timedelta(days=i)).isoformat() for i in range(n)]


def bar(d, h, l, c, o=None):
    return [d, o if o is not None else c, h, l, c, 1000.0]


def test_the_place_is_zero_at_the_low_one_at_the_high_and_none_without_a_range():
    assert C.location(bar('2025-06-02', 110.0, 100.0, 100.0)) == 0.0
    assert C.location(bar('2025-06-02', 110.0, 100.0, 110.0)) == 1.0
    assert abs(C.location(bar('2025-06-02', 110.0, 100.0, 107.5)) - 0.75) < 1e-12
    assert C.location(bar('2025-06-02', 100.0, 100.0, 100.0)) is None
    # NA.TO on 12-10: a 206.84 close three cents above its 206.81 low
    assert C.location(bar('2026-12-10', 209.0, 206.81, 206.84)) < C.LOW


def test_a_constant_adjustment_factor_leaves_the_place_unchanged():
    raw = bar('2025-06-02', 52.0, 48.0, 51.0)
    adj = [raw[0]] + [x * 0.93 for x in raw[1:5]] + [raw[5]]
    assert abs(C.location(raw) - C.location(adj)) < 1e-12


def test_locations_need_252_bars_up_to_the_prior_session_and_land_on_the_next():
    dates = days(270)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0 + i % 3, 9.0, 10.0 + (i % 5) * 0.4) for i, d in enumerate(dates)]
    got = C.locations(rows, nx, dates[0], dates[-1])
    assert dates[251] not in got                          # d-1 = row 250: only 251 rows
    assert dates[252] in got                              # d-1 = row 251: the first with 252 rows
    assert abs(got[dates[252]] - C.location(rows[251])) < 1e-12   # d's value is d-1's bar
    assert len(got) == 269 - 251                          # the last row has no next session
    bad = [list(r) for r in rows]
    bad[3][4] = 0.0                                       # a bad bar is dropped before counting
    assert dates[252] not in C.locations(bad, nx, dates[0], dates[-1])


def test_the_window_bounds_the_session_d_not_the_prior_session():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0, 9.0, 10.0) for d in dates]
    got = C.locations(rows, nx, dates[280], dates[285])
    assert sorted(got) == dates[280:286]


def test_a_prior_session_the_name_missed_gives_no_reading_for_d():
    dates = days(300)
    nx = {dates[i]: dates[i + 1] for i in range(len(dates) - 1)}
    rows = [bar(d, 11.0, 9.0, 10.0) for i, d in enumerate(dates) if i != 290]
    got = C.locations(rows, nx, dates[0], dates[-1])
    assert dates[291] not in got                          # its d-1 (290) has no bar for the name
    assert dates[290] in got and dates[292] in got


def test_setups_take_both_tenths_inclusive_on_the_closes_own_side():
    cl = {'A.TO': {'2025-06-02': 0.90, '2025-06-03': 1.0, '2025-06-04': 0.8999, '2025-06-05': None},
          'B.TO': {'2025-06-02': 0.10, '2025-06-03': 0.0, '2025-06-04': 0.1001, '2025-06-05': 0.5}}
    ev = C.setups(cl)
    assert [(t, d, s) for t, d, s, _ in ev] == [
        ('A.TO', '2025-06-02', 'LONG'), ('B.TO', '2025-06-02', 'SHORT'),
        ('A.TO', '2025-06-03', 'LONG'), ('B.TO', '2025-06-03', 'SHORT')]
    assert C.deep(ev) == 2                                # 1.0 and 0.0
    only_b = C.setups(cl, member=lambda d, t: t == 'B.TO')
    assert {t for t, _, _, _ in only_b} == {'B.TO'}
