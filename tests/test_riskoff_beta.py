"""Day-159 (PREREGISTER_day159_riskoff_beta.md, council lab item 21): the
registration's counting code: the morning's risk read, the betas and the setups."""
import numpy as np

import riskoff_beta as R


def bar(day, hhmm, close):
    return {'date': f'{day} {hhmm}:00', 'open': close, 'high': close, 'low': close, 'close': close}


def test_spy_pre_reads_the_0840_bar_against_the_prior_regular_close():
    prior = [bar('2026-12-04', '15:50', 729.0), bar('2026-12-04', '15:55', 728.19),
             bar('2026-12-04', '16:00', 727.0), bar('2026-12-04', '19:55', 726.0)]   # after hours: not the close
    today = [bar('2026-12-07', '04:00', 720.0), bar('2026-12-07', '08:35', 725.5),
             bar('2026-12-07', '08:40', 724.99), bar('2026-12-07', '08:45', 700.0)]  # 08:45 is after the read
    assert round(R.spy_pre(today, prior), 2) == -0.44                                # 12-07's read
    # on an ex-date the dividend is added back
    assert round(R.spy_pre(today, prior, dividend=1.99), 3) == round(100 * ((724.99 + 1.99) / 728.19 - 1), 3)
    # an early close: the half day's last regular bar
    half = [bar('2026-11-27', '12:55', 730.0), bar('2026-11-27', '13:05', 731.0)]
    assert R.last_regular(half, '13:00') == 730.0 and R.regular_close('2026-11-27') == '13:00'
    assert R.regular_close('2026-12-04') == '16:00'
    # no bar from 08:00 to 08:40, or no prior close: no read
    assert R.spy_pre([bar('2026-12-07', '07:55', 725.0)], prior) is None
    assert R.spy_pre(today, [bar('2026-12-04', '17:00', 1.0)]) is None


def test_vix_move_reads_the_0935_close_and_the_thresholds_hold_12_07():
    prior = [bar('2026-12-04', '15:50', 21.5), bar('2026-12-04', '15:55', 21.77)]
    today = [bar('2026-12-07', '09:30', 23.51), bar('2026-12-07', '09:35', 30.0)]
    move = R.vix_move(today, prior)
    assert round(move, 2) == 7.99
    assert R.vix_risk(move) == 'off' and R.vix_risk(-5.0) == 'on' and R.vix_risk(4.9) is None
    assert R.risk(-0.44, R.RISK) == 'off' and R.risk(0.40, R.RISK) == 'on'
    assert R.risk(-0.39, R.RISK) is None and R.risk(None, R.RISK) is None
    assert R.vix_move([bar('2026-12-07', '09:35', 23.0)], prior) is None


def calendar(n):
    days = np.arange(np.datetime64('2024-01-01'), np.datetime64('2024-01-01') + 2 * n)
    return [str(d) for d in days[:n]]


def test_betas_use_the_sixty_returns_ending_the_session_before():
    cal = calendar(80)
    rng = np.random.default_rng(159)
    rm = rng.normal(0, 0.01, len(cal))
    m = 100 * np.cumprod(1 + rm)
    two = 50 * np.cumprod(1 + 2 * rm)                      # beta 2 throughout
    market = dict(zip(cal, m))
    closes = {'TWO': dict(zip(cal, two))}
    jump = two.copy()
    jump[70:] *= 1.5                                       # a jump on cal[70] only
    closes['JUMP'] = dict(zip(cal, jump))
    out = R.betas(closes, market, cal)
    assert set(out['TWO']) == set(cal[61:])                # 60 returns need 61 closes before d
    assert all(abs(b - 2.0) < 1e-9 for b in out['TWO'].values())
    assert abs(out['JUMP'][cal[70]] - 2.0) < 1e-9          # d's own move is not in its beta
    assert abs(out['JUMP'][cal[71]] - 2.0) > 0.1           # the next session's is
    holes = dict(closes['TWO'])
    for d in cal[50:62]:
        del holes[d]                                       # too few pairs before cal[65]
    assert cal[65] not in R.betas({'H': holes}, market, cal)['H']


def test_setups_take_the_fifths_sided_by_the_read():
    beta = {f'N{i}': {'d1': i / 10, 'd2': i / 10, 'd3': i / 10} for i in range(10)}
    reads = {'d1': 'off', 'd2': 'on', 'd3': None}
    ev = R.setups(beta, reads)
    by = lambda d: sorted((t, side) for t, dd, side, _ in ev if dd == d)
    assert by('d1') == [('N0', 'LONG'), ('N1', 'LONG'), ('N8', 'SHORT'), ('N9', 'SHORT')]
    assert by('d2') == [('N0', 'SHORT'), ('N1', 'SHORT'), ('N8', 'LONG'), ('N9', 'LONG')]
    assert by('d3') == []
    members = R.setups(beta, reads, member=lambda d, t: t != 'N0')
    assert ('N0', 'd1', 'LONG') not in [(t, d, s) for t, d, s, _ in members]
    assert sorted(t for t, d, s, _ in members if d == 'd1') == ['N1', 'N9']   # 9 members: one each
