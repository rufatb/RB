"""Day-163d: two FMP checks on the news desk's calls (PREREGISTER_day163d_fmp_checks.md).

These pin the definitions and the arithmetic the one look relies on, on made-up numbers only."""
import datetime as dt
import random

import pytest

import fmp_checks as F
import tradelist_replay as T


@pytest.mark.parametrize('title', [
    'TD Bank Group Reports Fourth Quarter and Fiscal 2026 Results',
    'ATCO REPORTS SECOND QUARTER 2026 EARNINGS',
    'Strathcona Resources Ltd. Reports Third Quarter 2026 Financial and Operating Results and Announces Quarterly D',
    'WESTSHORE TERMINALS FILES 2026 SECOND QUARTER REPORT AND ANNOUNCES 2026 THIRD QUARTER DIVIDEND',
])
def test_a_results_release_is_read_as_one(title):
    assert F.is_results([title])


@pytest.mark.parametrize('title', [
    'BCE Q3 2026 results to be announced November 5',
    'Spin Master Announces Date of Second Quarter 2026 Results',
    'ALTAGAS TO ISSUE SECOND QUARTER 2026 RESULTS',
    'OpenText to Report First Quarter Fiscal Year 2027 Financial Results on Thursday, November 5, 2026',
    'Notice of Third Quarter Results Conference Call',
    'Rockpoint Gas Storage Inc. Announces Results of Annual Meeting of Shareholders',
    'Keyera Increases Quarterly Dividend by 4.17% and Announces Third Quarter Distribution',
    'Lundin Gold Reports Q3 2026 Production of 153,736 Ounces of Gold',
    'Sunlife hosts third quarter 2026 earnings conference call',
])
def test_a_notice_or_another_release_is_not(title):
    assert not F.is_results([title])


def test_one_results_title_among_the_event_is_enough():
    assert F.is_results(['XYZ declares a dividend', 'XYZ Reports Q3 2026 Results'])
    assert not F.is_results([])


def _row(date, actual, estimate):
    return {'date': date, 'epsActual': actual, 'epsEstimated': estimate}


def test_the_report_must_be_dated_inside_the_session_window():
    # Monday 2026-11-02: the window runs from Friday 10-30 16:00
    rows = [_row('2026-10-30', 1.2, 1.0), _row('2026-07-30', 0.9, 1.0)]
    assert F.report_row(rows, '2026-11-02')['date'] == '2026-10-30'
    # Wednesday 11-04: the window starts Tuesday; a Monday report is the prior session's news
    assert F.report_row([_row('2026-11-02', 1.2, 1.0)], '2026-11-04') is None
    assert F.report_row([_row('2026-11-04', 1.2, 1.0)], '2026-11-04') is not None
    assert F.report_row([_row('2026-11-05', 1.2, 1.0)], '2026-11-04') is None


def test_a_report_without_an_actual_is_not_a_report():
    assert F.report_row([_row('2026-11-04', None, 1.0)], '2026-11-04') is None


def test_the_surprise_is_the_sign_of_actual_minus_estimate():
    assert F.surprise(_row('d', 1.2, 1.0)) == 1
    assert F.surprise(_row('d', 0.8, 1.0)) == -1
    assert F.surprise(_row('d', 1.0, 1.0)) is None
    assert F.surprise(_row('d', 1.0, None)) is None
    assert F.surprise(None) is None


def test_the_prior_close_is_the_last_one_before_the_session():
    rows = [{'date': '2026-11-03', 'close': 11.0}, {'date': '2026-11-02', 'close': 10.0},
            {'date': '2026-10-30', 'close': 9.0}]
    assert F.prev_close(rows, '2026-11-03') == 10.0
    assert F.prev_close(rows, '2026-10-30') is None


def _bars(*pairs):
    return [(dt.datetime.fromisoformat(f'2026-11-03T{t}:00').replace(tzinfo=F.N.ET), px) for t, px in pairs]


def test_the_premarket_move_needs_a_trade_after_the_release(monkeypatch):
    monkeypatch.setattr(F, 'premarket_bars', lambda s, d: _bars(('07:01', 10.2), ('08:31', 10.5)))
    monkeypatch.setattr(F, 'eod', lambda s: [{'date': '2026-11-02', 'close': 10.0}])
    release = dt.datetime(2026, 11, 3, 7, 0, tzinfo=F.N.ET)
    mv, why = F.premarket_move('X', '2026-11-03', release)
    assert why is None and mv == pytest.approx(5.0)
    late = dt.datetime(2026, 11, 3, 8, 45, tzinfo=F.N.ET)
    assert F.premarket_move('X', '2026-11-03', late) == (None, 'no pre-market trade after the release')
    monkeypatch.setattr(F, 'premarket_bars', lambda s, d: [])
    assert F.premarket_move('X', '2026-11-03', release) == (None, 'no pre-market trade')


def test_premarket_bars_keep_only_04_00_to_09_30(monkeypatch, tmp_path):
    monkeypatch.setattr(F, 'CACHE', tmp_path)
    rows = [{'date': '2026-11-03 03:59:00', 'close': 1.0}, {'date': '2026-11-03 04:00:00', 'close': 2.0},
            {'date': '2026-11-03 09:29:00', 'close': 3.0}, {'date': '2026-11-03 09:30:00', 'close': 4.0},
            {'date': '2026-11-02 08:00:00', 'close': 5.0}]
    monkeypatch.setattr(T, '_fmp', lambda path, **p: rows)
    got = F.premarket_bars('X', '2026-11-03')
    assert [px for _, px in got] == [2.0, 3.0]
    assert got[-1][0].time() == dt.time(9, 30)          # the 09:29 bar ends at 09:30


def test_groups_side_with_the_surprise_and_count_an_event_once():
    rows = [
        {'sample': 'replay', 'session': 's1', 'ticker': 'A', 'side': 'LONG', 'w': 1 / 3, 'results': True, 'surprise': 1},
        {'sample': 'replay', 'session': 's1', 'ticker': 'A', 'side': 'SHORT', 'w': 1 / 3, 'results': True, 'surprise': 1},
        {'sample': 'live', 'session': 's2', 'ticker': 'B', 'side': 'SHORT', 'w': 1.0, 'results': True, 'surprise': -1},
        {'sample': 'live', 'session': 's2', 'ticker': 'C', 'side': 'LONG', 'w': 1.0, 'results': True, 'surprise': None},
        {'sample': 'live', 'session': 's2', 'ticker': 'D', 'side': 'LONG', 'w': 1.0, 'premarket': 0.4},
        {'sample': 'live', 'session': 's2', 'ticker': 'E', 'side': 'LONG', 'w': 1.0, 'premarket': -0.4},
        {'sample': 'live', 'session': 's2', 'ticker': 'F', 'side': 'LONG', 'w': 1.0, 'premarket': 0},
    ]
    h1a, h1b, h2 = F.groups(rows)
    assert [r['agrees'] for r in h1a] == [1, 0, 1]
    assert [(r['session'], r['ticker']) for r in h1b] == [('s1', 'A'), ('s2', 'B')]
    assert [(r['ticker'], r['pre_agrees']) for r in h2] == [('D', 1), ('E', 0)]


def test_the_weighted_difference_matches_ols_when_weights_are_equal():
    rng = random.Random(3)
    xs = [(f's{i % 12}', rng.gauss(0.4 if i % 3 == 0 else 0.0, 1.0), int(i % 3 == 0)) for i in range(240)]
    b, se, t = F.wdiff([(s, v, g, 1.0) for s, v, g in xs])
    b0, se0, _ = T.clustered_diff(xs)
    assert b == pytest.approx(b0) and se == pytest.approx(se0)


def test_weights_count_a_replayed_event_once():
    # one event read three times (a third each) against one call read once: equal standing
    xs = [('s1', 1.0, 1, 1 / 3)] * 3 + [('s1', 0.0, 0, 1.0), ('s2', 1.0, 1, 1.0), ('s2', 0.0, 0, 1.0)]
    b, _, _ = F.wdiff(xs)
    assert b == pytest.approx(1.0)


def test_halves_split_each_sample_at_its_own_median():
    xs = [(d, 0.0, 0, 1.0, 'replay') for d in ('07-01', '07-02', '07-03', '07-04')]
    xs += [(d, 0.0, 0, 1.0, 'live') for d in ('11-01', '11-02')]
    early, late = F.halves_split(xs)
    assert early == {'07-01', '07-02', '11-01'} and late == {'07-03', '07-04', '11-02'}


def _test(est, se, *, halves=None, by=None, p=0.001):
    return {'estimate': est, 'se': se, 't': est / se, 'placebo_p': p, 'halves': halves or [est, est],
            'by_sample': by or {'live': est, 'replay': est}, 't_planted': 0.5 / se}


def test_underpowered_is_read_first():
    out, _ = F.verdicts({'H2_premarket_agrees': _test(0.9, 0.2)})
    assert out['H2_premarket_agrees'] == 'UNDERPOWERED'        # 0.50 / 0.20 = 2.5


def test_a_clear_result_proposes_or_reverses():
    out, rejected = F.verdicts({'H2_premarket_agrees': _test(0.6, 0.1),
                                'H1a_agrees_with_surprise': _test(-0.6, 0.1)})
    assert out == {'H2_premarket_agrees': 'PROPOSE', 'H1a_agrees_with_surprise': 'REVERSES'}
    assert set(rejected) == {'H2_premarket_agrees', 'H1a_agrees_with_surprise'}


def test_every_condition_is_needed():
    split = F.verdicts({'H2_premarket_agrees': _test(0.6, 0.1, halves=[0.9, -0.1])})[0]
    sample = F.verdicts({'H2_premarket_agrees': _test(0.6, 0.1, by={'live': -0.1, 'replay': 0.9})})[0]
    placebo = F.verdicts({'H2_premarket_agrees': _test(0.6, 0.1, p=0.2)})[0]
    weak = F.verdicts({'H2_premarket_agrees': _test(0.15, 0.1)})[0]
    assert {split['H2_premarket_agrees'], sample['H2_premarket_agrees'], placebo['H2_premarket_agrees'],
            weak['H2_premarket_agrees']} == {'NOT_SHOWN'}


def test_unreliable_rows_void_only_the_earnings_tests():
    out, _ = F.verdicts({'H1b_surprise_side': _test(0.6, 0.05), 'H2_premarket_agrees': _test(0.6, 0.1)},
                        h1_reliable=False)
    assert out == {'H1b_surprise_side': 'DATA_UNRELIABLE', 'H2_premarket_agrees': 'PROPOSE'}


def test_too_few_is_left_out_of_holm():
    out, _ = F.verdicts({'H1b_surprise_side': {'n': 3, 'status': 'TOO_FEW'},
                         'H2_premarket_agrees': _test(0.6, 0.1)})
    assert out == {'H1b_surprise_side': 'TOO_FEW', 'H2_premarket_agrees': 'PROPOSE'}


def test_the_rows_must_agree_on_the_sign_three_times_in_four():
    assert F.data_reliable({'agree': 8, 'differ': 1})            # too few to judge
    assert F.data_reliable({'agree': 15, 'differ': 5})
    assert not F.data_reliable({'agree': 14, 'differ': 6})


def test_a_diff_test_with_a_thin_group_is_too_few():
    xs = [(f's{i}', 0.1, int(i < 5), 1.0, 'live') for i in range(40)]
    assert F.diff_test(xs, random.Random(0), draws=10)['status'] == 'TOO_FEW'


def test_the_one_look_refuses_a_second(monkeypatch, tmp_path):
    out = tmp_path / 'done.json'
    out.write_text('{}')
    monkeypatch.setattr(F, 'OUT', out)
    with pytest.raises(SystemExit):
        F.run()
