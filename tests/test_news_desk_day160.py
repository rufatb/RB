"""Day-160 (owner, 2026-12-08): a flag on the news desk's calls that clear one bar,
material and the model's own confidence of 0.60 or more, in the email, on the page
and in the DDA export, with its record frozen beside it and a forward test
(PREREGISTER_day160_newsdesk_bar.md). Display only: the order, the ledger and the
edition are unchanged, and a section from before renders and exports as it did."""
import csv
import datetime as dt

import dda_desk
import news_desk as N
from test_news_research_fallback import ET, JWEL, call, edition, state

NOW = dt.datetime(2026, 11, 27, 9, 46, 12, tzinfo=ET)
FIELDS = ('session', 'ticker', 'arm', 'side', 'confidence', 'material', 'title', 'w945')


def ledger(path, rows):
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in FIELDS})
    return path


def row(session, ticker, conf, material, w945, title='A release'):
    return {'session': session, 'ticker': ticker, 'arm': 'full', 'side': 'LONG', 'confidence': conf,
            'material': material, 'title': title, 'w945': w945}


def test_the_flag_is_material_and_own_confidence_of_0_60_or_more():
    assert N.clears_bar({'material': 'True', 'confidence': '0.60'})
    assert N.clears_bar({'material': True, 'confidence': 0.75})
    assert not N.clears_bar({'material': 'True', 'confidence': '0.59'})
    assert not N.clears_bar({'material': 'True', 'confidence': '0.55'})
    assert not N.clears_bar({'material': 'False', 'confidence': '0.70'})
    assert not N.clears_bar({'material': 'True', 'confidence': 'n/a'})
    # the frozen bar's own cut is the one applied
    assert not N.clears_bar({'material': 'True', 'confidence': '0.60'}, {'confidence': 0.65})


def test_the_record_splits_the_flagged_from_the_rest_and_the_first_from_the_others(tmp_path):
    rows = []
    for s in ('2026-12-01', '2026-12-02', '2026-12-03'):
        rows += [row(s, 'A.TO', '0.70', 'True', '0.10'), row(s, 'B.TO', '0.60', 'True', '1.00'),
                 row(s, 'C.TO', '0.55', 'True', '-0.50'), row(s, 'D.TO', '0.55', 'False', '-0.30'),
                 row(s, 'J.TO', '0.60', 'True', '5.00', title=JWEL)]     # a closed takeover: left out
    rows.append(row('2026-12-09', 'A.TO', '0.65', 'True', '0.40'))     # the forward test's session
    rows.append(row('2026-12-09', 'D.TO', '0.50', 'False', '-0.20'))
    rows.append(row('2026-12-10', 'A.TO', '0.65', 'True', '9.99'))     # on the day itself: not yet
    rec = N.bar_record(ledger(tmp_path / 'l.csv', rows), before='2026-12-10')
    assert rec['since'] == '2026-12-01'
    assert rec['clear'] == {'calls': 7, 'right': 7, 'mean': round((3 * 0.10 + 3 * 1.00 + 0.40) / 7, 3)}
    assert rec['below'] == {'calls': 7, 'right': 0, 'mean': round((3 * -0.50 + 3 * -0.30 - 0.20) / 7, 3)}
    assert rec['first'] == {'calls': 4, 'right': 4, 'mean': round((3 * 0.10 + 0.40) / 4, 3)}
    assert rec['others'] == {'calls': 3, 'right': 3, 'mean': 1.0}
    assert rec['sessions'] == 4
    assert rec['forward']['sessions'] == 1 and rec['forward']['clear']['calls'] == 1
    assert N.bar_record(tmp_path / 'none.csv') is None


def test_the_table_marks_every_flagged_call_and_never_a_closed_takeover(tmp_path):
    calls = [call('JWEL.TO', title=JWEL, at='09:27'), call('OGC.TO', conf='0.65'),
             call('ABC.TO', conf='0.55'), call('CAE.TO', conf='0.55', material='False')]
    sec = N.section(state(tmp_path, edition(), calls=calls), NOW, path=tmp_path / 'ledger.csv')
    research = sec['research']
    assert research['bar']['version'] == N.BAR and research['bar']['confidence'] == 0.60
    out = N.research_lines(research)
    assert '| # | Call | Own conf. | ★ Flag | Release | Why |' in out
    rows = {line.split('|')[2].strip(): line for line in out if line.startswith('| ') and 'LONG' in line}
    assert rows['LONG OGC.TO'].split('|')[4].strip() == '★'
    assert rows['LONG ABC.TO'].split('|')[4].strip() == ''
    assert rows['LONG JWEL.TO'].split('|')[4].strip() == ''          # no trade, never flagged
    assert ("★ Flagged (marked material, its own confidence 0.60 or more): LONG OGC.TO." in out)
    # the order is unchanged: material by confidence, the closed takeover last
    assert [line.split('|')[2].strip() for line in out if line.startswith('| ') and 'LONG' in line] == \
        ['LONG OGC.TO', 'LONG ABC.TO', 'LONG JWEL.TO']
    # no call clears it: said so
    quiet = dict(research, calls=[call('ABC.TO', conf='0.55')])
    assert "★ Flagged (marked material, its own confidence 0.60 or more): none today." in N.research_lines(quiet)


def test_the_record_line_prints_from_the_frozen_record(tmp_path):
    bar = {'version': N.BAR, 'confidence': 0.6, 'forward_from': '2026-12-09',
           'record': {'since': '2026-10-02', 'sessions': 39,
                      'clear': {'calls': 121, 'right': 69, 'mean': 0.6},
                      'below': {'calls': 135, 'right': 61, 'mean': -0.288},
                      'first': {'calls': 37, 'right': 20, 'mean': 0.219},
                      'others': {'calls': 84, 'right': 49, 'mean': 0.768},
                      'forward': {'sessions': 0, 'clear': {'calls': 0, 'right': 0, 'mean': None},
                                  'below': {'calls': 0, 'right': 0, 'mean': None}}}}
    out = N.bar_lines(bar, [call('OGC.TO', conf='0.65')])
    assert out[1].startswith('Record since 2026-10-02, 09:45 to the close against the market: the flagged '
                             'calls 69 of 121 right (+0.60% a call); the rest 61 of 135 right (-0.29% a call).')
    assert 'its first row 20 of 37 right (+0.22% a call), the others 49 of 84 right (+0.77% a call)' in out[1]
    assert 'forward test' not in out[1]                                 # no forward session yet
    bar['record']['forward'] = {'sessions': 3, 'clear': {'calls': 5, 'right': 3, 'mean': 0.4},
                                'below': {'calls': 6, 'right': 2, 'mean': -0.1}}
    assert 'From 2026-12-09 (the forward test): flagged 3 of 5 right (+0.40% a call)' in N.bar_lines(bar, [])[1]
    # a failed record still prints the mark's line
    assert len(N.bar_lines(dict(bar, record={'clear': 'bad'}), [])) == 1


def test_a_section_from_before_renders_and_exports_as_it_did(tmp_path):
    calls = [call('OGC.TO', conf='0.65'), call('CAE.TO', conf='0.55', material='False')]
    sec = N.section(state(tmp_path, edition(), calls=calls), NOW, path=tmp_path / 'ledger.csv')
    before = dict(sec, research={k: v for k, v in sec['research'].items() if k != 'bar'})
    out = N.research_lines(before['research'])
    assert '| # | Call | Own conf. | Release | Why |' in out and not any('★' in line for line in out)
    assert any(line.startswith('| 1 | LONG OGC.TO | 0.65 | Fri 07:00 A release |') for line in out)
    projection = dda_desk.public_news(before, '2026-11-27')
    assert 'research_flag' not in projection
    assert all('flagged' not in r for r in projection['research_calls'])


def test_the_export_carries_the_flag_and_its_record(tmp_path):
    calls = [call('JWEL.TO', title=JWEL, at='09:27'), call('OGC.TO', conf='0.65'),
             call('CAE.TO', conf='0.55', material='False')]
    sec = N.section(state(tmp_path, edition(), calls=calls), NOW, path=tmp_path / 'ledger.csv')
    projection = dda_desk.public_news(sec, '2026-11-27')
    flags = {r['ticker']: r['flagged'] for r in projection['research_calls']}
    assert flags == {'JWEL.TO': False, 'OGC.TO': True, 'CAE.TO': False}
    assert projection['research_flag']['rule'] == 'material and own confidence >= 0.60'
    assert projection['research_flag']['registration'] == 'PREREGISTER_day160_newsdesk_bar.md'
    assert projection['research_flag']['version'] == N.BAR
    # the edition's own verified calls are untouched
    assert projection['calls'] == []


def sessions(n, flagged, rest, start=dt.date(2026, 12, 9)):
    rows, d = [], start
    for i in range(n):
        while d.weekday() >= 5:
            d += dt.timedelta(days=1)
        s = d.isoformat()
        f = flagged(i) if callable(flagged) else flagged
        o = rest(i) if callable(rest) else rest
        rows += [row(s, 'F.TO', '0.65', 'True', f), row(s, 'R.TO', '0.55', 'True', o)]
        d += dt.timedelta(days=1)
    return rows


def test_the_verdict_follows_the_registration(tmp_path):
    p = tmp_path / 'l.csv'
    assert N.flag_verdict(ledger(p, sessions(19, '1.0', '0.0')))['status'] == 'PENDING'
    # the harm check reads the first 20 sessions
    harm = N.flag_verdict(ledger(p, sessions(20, lambda i: -1.0 - 0.1 * (i % 3), '0.0')))
    assert harm['status'] == 'HARM' and harm['look'] == 20
    # a clear, steady edge at 40 sessions passes every leg
    v = N.flag_verdict(ledger(p, sessions(40, lambda i: 0.9 + 0.2 * (i % 3), lambda i: -0.1 * (i % 2))))
    assert v['status'] == 'CONFIRMED' and v['look'] == 40 and not v['final']
    assert v['placebo_p'] < 0.01 and all(h > 0 for h in v['halves']) and v['flagged_mean'] > 0.13
    # 0.50 / se, never (mean + 0.50) / se
    import numpy as np
    d = np.array([0.9 + 0.2 * (i % 3) + 0.1 * (i % 2) for i in range(40)])
    assert abs(v['t_planted'] - round(0.5 / (d.std(ddof=1) / np.sqrt(40)), 2)) < 0.02
    # short of the bar at 40 runs on; at 80 it is not shown to sort the calls
    noisy = lambda i: (1.5 if i % 2 else -1.4) + 0.01 * i
    assert N.flag_verdict(ledger(p, sessions(40, noisy, '0.0')))['status'] in ('SHORT', 'UNDERPOWERED')
    late = N.flag_verdict(ledger(p, sessions(80, lambda i: 0.05 * ((-1) ** i), '0.0')))
    assert late['final'] and late['look'] == 80 and late['status'] == 'NOT_SHOWN'
    # a session from before the forward start is not counted
    early = sessions(30, '1.0', '0.0', start=dt.date(2026, 10, 1))
    assert N.flag_verdict(ledger(p, early))['sessions'] == 0
