"""Day-163c: the trade list's out-of-sample replay (PREREGISTER_day163c_tradelist.md).

These pin the arithmetic the one look relies on, on made-up numbers only."""
import random

import pytest

import tradelist_replay as T


def _px(open_, p945, noon, close):
    return {'open': open_, 'p945': p945, 'noon': noon, 'close': close}


def test_outcomes_are_signed_and_net_of_the_market():
    stock = _px(10.0, 10.0, 10.2, 10.4)        # +4% from 09:45, +2% to noon
    market = _px(100.0, 100.0, 100.0, 101.0)   # +1% from 09:45
    long_ = T.outcomes('LONG', stock, market)
    short = T.outcomes('SHORT', stock, market)
    assert long_['w945'] == pytest.approx(3.0)
    assert long_['w945_raw'] == pytest.approx(4.0)
    assert short['w945'] == pytest.approx(-3.0)
    assert long_['w_noon'] == pytest.approx(2.0)
    assert long_['w_open'] == pytest.approx(0.0)
    # 12:00 -> close: stock +1.96%, market +1%
    assert long_['w_pm'] == pytest.approx((10.4 / 10.2 - 1) * 100 - 1.0, abs=1e-3)


def test_a_missing_bar_drops_only_the_measures_that_need_it():
    stock = _px(None, 10.0, 10.2, 10.4)
    out = T.outcomes('LONG', stock, _px(100.0, 100.0, 100.0, 100.0))
    assert 'w_open' not in out and 'w_day' not in out
    assert 'w945' in out and 'w_pm' in out


def test_the_clustered_difference_is_the_difference_of_means():
    rng = random.Random(1)
    xs = [(f's{i % 9}', rng.gauss(0.5 if g else 0.0, 1.0), g) for i in range(200) for g in (i % 3 == 0,)]
    b, se, t = T.clustered_diff([(s, v, int(g)) for s, v, g in xs])
    one = [v for _, v, g in xs if g]
    zero = [v for _, v, g in xs if not g]
    assert b == pytest.approx(sum(one) / len(one) - sum(zero) / len(zero))
    assert se > 0 and t == pytest.approx(b / se)


def _rows(effect, sessions=60, seed=0):
    rng = random.Random(seed)
    out = []
    for s in range(sessions):
        for k in range(6):
            flag = k < 3
            out.append({'session': f'2026-07-{s:03d}', 'flag': flag,
                        'w945': rng.gauss(effect if flag else 0.0, 1.0)})
    return out


def test_h0_holds_on_a_planted_flag_and_not_on_a_reversed_one():
    held = T.h0(_rows(1.0), 'A1', random.Random(T.SEED))
    assert held['status'] == 'HELD'
    assert held['t_planted'] >= 3
    gone = T.h0(_rows(-0.5), 'A1', random.Random(T.SEED))
    assert gone['status'] == 'NOT_HELD'


def test_h0_says_underpowered_when_a_planted_half_percent_cannot_show():
    few = T.h0(_rows(1.0, sessions=4), 'A1', random.Random(T.SEED))
    assert few['status'] == 'UNDERPOWERED'


def test_holm_and_the_live_sign_decide_a_proposal():
    def test(est, t, plant=5.0):
        return {'estimate': est, 't': t, 'placebo_p': 0.001, 'halves': [est, est], 't_planted': plant}
    tests = {'H1_confirmed': test(0.6, 4.0), 'H2_open_entry': test(0.2, 1.0),
             'H3_tsx_only': test(-0.6, -4.0), 'H4_afternoon': test(-0.3, -3.5, plant=2.0)}
    better = {'H1_confirmed': 1, 'H2_open_entry': 1, 'H3_tsx_only': 1, 'H4_afternoon': -1}
    live = {'H1_confirmed': 1, 'H2_open_entry': 1, 'H3_tsx_only': -1, 'H4_afternoon': -1}
    v, rejected = T.verdicts(tests, live, better)
    assert v['H1_confirmed'] == 'PROPOSE'
    assert v['H2_open_entry'] == 'NOT_SHOWN'
    assert v['H3_tsx_only'] == 'REVERSES'          # significant, but the other way
    assert v['H4_afternoon'] == 'UNDERPOWERED'     # a planted effect below t = 3
    live['H1_confirmed'] = -1                      # the live record disagrees
    assert T.verdicts(tests, live, better)[0]['H1_confirmed'] == 'NOT_SHOWN'


def test_the_majority_needs_two_asks_flagging_the_same_side():
    c = lambda side, conf, mat=True: {'side': side, 'confidence': conf, 'material': mat}
    assert T.majority({'calls': {'A1': c('LONG', .6), 'A2': c('LONG', .65), 'A3': c('SHORT', .7)}}) == 'LONG'
    assert T.majority({'calls': {'A1': c('LONG', .6), 'A2': c('SHORT', .65), 'A3': c('LONG', .55)}}) is None
    assert T.majority({'calls': {'A1': c('LONG', .6), 'A2': None, 'A3': c('LONG', .6, False)}}) is None


def test_the_one_look_refuses_a_second(tmp_path, monkeypatch):
    out = tmp_path / 'done.json'
    out.write_text('{}')
    monkeypatch.setattr(T, 'OUT', out)
    with pytest.raises(SystemExit, match='one look was taken'):
        T.run()


def test_asking_refuses_once_the_answers_are_pinned(tmp_path, monkeypatch):
    pinned = tmp_path / 'calls.json'
    pinned.write_text('{}')
    monkeypatch.setattr(T, 'CALLS', pinned)
    with pytest.raises(SystemExit, match='pinned already'):
        T.ask()


def _ledger(tmp_path, sessions, stretch, seed=0):
    """A pre-open ledger whose flagged calls gain `stretch` from the open to 09:45."""
    import csv
    import news_desk as N
    rng = random.Random(seed)
    path = tmp_path / 'news_calls.csv'
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=N.FIELDS)
        w.writeheader()
        for i in range(sessions):
            day = (T.dt.date(2026, 12, 17) + T.dt.timedelta(days=i)).isoformat()
            for k in range(4):
                w945 = rng.gauss(0.2, 1.0)
                w.writerow({'session': day, 'ticker': f'X{k}.TO', 'arm': 'preopen', 'side': 'LONG',
                            'confidence': '0.65', 'material': 'True', 'title': 'Results',
                            'w945': round(w945, 4), 'w_day': round(w945 + rng.gauss(stretch, 0.3), 4)})
            w.writerow({'session': day, 'ticker': 'R.TO', 'arm': 'preopen', 'side': 'LONG',
                        'confidence': '0.55', 'material': 'False', 'title': 'Dividend',
                        'w945': 5.0, 'w_day': -5.0})          # not flagged: never counted
    return path


def test_the_forward_open_entry_waits_for_sixty_sessions(tmp_path):
    assert T.forward(_ledger(tmp_path, 59, 0.5))['status'] == 'PENDING'


def test_the_forward_open_entry_reads_a_planted_stretch(tmp_path):
    got = T.forward(_ledger(tmp_path, 60, 0.5))
    assert got['status'] == 'OPEN_BETTER' and got['look'] == 60 and got['calls'] == 240
    assert got['mean'] == pytest.approx(0.5, abs=0.06)
    gone = T.forward(_ledger(tmp_path, 60, 0.0, seed=1))
    assert gone['status'] in ('SHORT', 'UNDERPOWERED')
