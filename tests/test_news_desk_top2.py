"""Day-163e (owner, 2026-12-17): "make sure our system and email align with those top 2
clearly and will show downstream in banriq". The website (Catalyst) marks in gold the two
highest own confidences on the trade list whenever three or more calls are flagged, equal
confidences in alphabetical ticker order. The email's list was in that order already; it
now marks the two rows, names the pair and the tie that chose the second, and the website
export carries the pair. Display and export only: no call, ledger row, flag or order
changes, and a section from before renders and exports as it did."""
import json

import pytest

import dda_desk
import email_render
import news_desk as N
import news_edition
import report_page
from report_store import Store
from test_news_desk_day163 import SESSION, make
from test_news_edition_gmail import as_gmail_returns_it
from test_news_research_fallback import NOW, call

pytestmark = [pytest.mark.day163, pytest.mark.day163e]


def c(ticker, conf, side='LONG'):
    return {'ticker': ticker, 'side': side, 'confidence': conf}


def names(top2):
    return [(x['side'], x['ticker']) for x in top2['calls']]


def test_the_pair_is_the_two_highest_confidences_and_a_tie_goes_alphabetically():
    # the owner's 12-16 example: EFR.TO, then ATD.TO ahead of GRGD.TO and RY.TO at 0.60
    top2 = N.top_two([c('RY.TO', 0.6), c('EFR.TO', 0.7), c('GRGD.TO', 0.6, 'SHORT'), c('ATD.TO', 0.6)])
    assert names(top2) == [('LONG', 'EFR.TO'), ('LONG', 'ATD.TO')]
    assert top2['tie'] == {'confidence': 0.6, 'tickers': ['ATD.TO', 'GRGD.TO', 'RY.TO']}
    assert top2['flagged'] == 4 and top2['version'] == N.TOP2


def test_the_17_december_list_pairs_mda_and_chartwell():
    top2 = N.top_two([c('MDA.TO', 0.65), c('CSH-UN.TO', 0.6, 'SHORT'), c('GIB-A.TO', 0.6), c('OGC.TO', 0.6)])
    assert names(top2) == [('LONG', 'MDA.TO'), ('SHORT', 'CSH-UN.TO')]
    assert top2['tie']['tickers'] == ['CSH-UN.TO', 'GIB-A.TO', 'OGC.TO']


def test_no_tie_is_named_when_the_confidences_alone_decide_the_pair():
    top2 = N.top_two([c('A.TO', 0.75), c('B.TO', 0.7), c('C.TO', 0.65), c('D.TO', 0.6)])
    assert names(top2) == [('LONG', 'A.TO'), ('LONG', 'B.TO')] and top2['tie'] is None
    # a tie wholly inside the pair chose nothing
    top2 = N.top_two([c('B.TO', 0.7), c('A.TO', 0.7), c('C.TO', 0.6)])
    assert names(top2) == [('LONG', 'A.TO'), ('LONG', 'B.TO')] and top2['tie'] is None
    # a three-way tie at the top chose both
    top2 = N.top_two([c('C.TO', 0.7), c('B.TO', 0.7), c('A.TO', 0.7)])
    assert names(top2) == [('LONG', 'A.TO'), ('LONG', 'B.TO')]
    assert top2['tie'] == {'confidence': 0.7, 'tickers': ['A.TO', 'B.TO', 'C.TO']}


def test_fewer_than_three_flagged_calls_make_no_pair_as_on_catalyst():
    assert N.top_two([c('A.TO', 0.7), c('B.TO', 0.6)]) == {'version': N.TOP2, 'flagged': 2, 'calls': [], 'tie': None}
    assert N.top_two([])['calls'] == []


def test_the_pair_is_frozen_with_the_list_and_is_its_first_two_rows(tmp_path):
    trade = make(tmp_path)['trade']
    assert N.is_top2(trade)
    assert names(trade['top2']) == [(x['side'], x['ticker']) for x in trade['calls'][:2]]
    assert names(trade['top2']) == [('LONG', 'EFR.TO'), ('SHORT', 'GRGD.TO')]
    assert trade['top2']['tie'] == {'confidence': 0.6, 'tickers': ['GRGD.TO', 'RY.TO']}


def test_the_email_marks_the_pair_and_its_check_still_reads_the_list(tmp_path):
    sec = make(tmp_path)
    out = N.lines(sec, concise=True)
    text = '\n'.join(out)
    assert out[3] == ('**Top 2 by confidence** (the gold pair on Catalyst): LONG EFR.TO and SHORT GRGD.TO. '
                      'Own confidence 0.60 is shared by GRGD.TO and RY.TO; the tie goes alphabetically. '
                      "Not proven: neither our July–September replay nor Catalyst's 22-session backtest "
                      'shows the pair beating the whole list.')
    rows = [line.split('|')[1].strip() for line in out
            if line.startswith('| ') and ('LONG ' in line or 'SHORT ' in line)]
    assert rows == ['TOP 2 · LONG EFR.TO', 'TOP 2 · SHORT GRGD.TO', 'LONG RY.TO']
    news_edition.verify_render(sec, text)
    html = email_render.html_from_text('# T\nstamp\n' + text)
    assert ('<span style="color:#a8780c;font-weight:700">TOP 2</span> · <strong>LONG EFR.TO</strong>'
            in html)
    assert html.count('>TOP 2</span>') == 2
    assert '<strong>Top 2 by confidence</strong> (the gold pair on Catalyst)' in html
    news_edition.verify_render(sec, html)
    news_edition.verify_render(sec, as_gmail_returns_it(html))     # Gmail links every ticker


def test_the_full_report_and_the_page_mark_the_same_two(tmp_path):
    sec = make(tmp_path)
    full = N.lines(sec)
    assert any(line.startswith('**Top 2 by confidence**') for line in full)
    # only the list's two rows; the calls below the flag are never marked
    assert [line.split('|')[1].strip() for line in full if line.startswith('| TOP 2 · ')] == \
        ['TOP 2 · LONG EFR.TO', 'TOP 2 · SHORT GRGD.TO']
    page = report_page._extra_sections({'news_desk': sec})
    assert page.count('>TOP 2</span>') == 2 and '<strong>LONG EFR.TO</strong>' in page


def test_fewer_than_three_flagged_calls_say_so_and_mark_nothing(tmp_path):
    calls = [call('EFR.TO', conf='0.70', title='Energy Fuels signs an MoU'),
             call('RY.TO', conf='0.60', title='RBC completes acquisition of Yarra'),
             call('ENB.TO', side='SHORT', conf='0.55', title='Enbridge completes a debt exchange')]
    sec = make(tmp_path, calls=calls)
    out = N.lines(sec, concise=True)
    assert 'Fewer than 3 flagged calls today (2), so no Top 2 pair, as on Catalyst.' in out
    assert not any('TOP 2 · ' in line for line in out)
    news_edition.verify_render(sec, '\n'.join(out))
    assert dda_desk.public_news(sec, SESSION)['trade_list']['top2_by_confidence']['calls'] == []


def test_the_website_export_carries_the_pair(tmp_path):
    sec = make(tmp_path)
    public = dda_desk.public_news(sec, SESSION)
    top2 = public['trade_list']['top2_by_confidence']
    assert top2['calls'] == ['LONG EFR.TO', 'SHORT GRGD.TO'] and top2['flagged'] == 3
    assert top2['tie'] == {'confidence': 0.6, 'tickers': ['GRGD.TO', 'RY.TO']}
    assert top2['version'] == N.TOP2 and 'alphabetical' in top2['rule']
    # the research calls are unchanged: the flagged calls alone, in the list's order
    assert [(r['side'], r['ticker']) for r in public['research_calls']] == \
        [('LONG', 'EFR.TO'), ('SHORT', 'GRGD.TO'), ('LONG', 'RY.TO')]
    assert all(set(r) == {'session', 'ticker', 'side', 'arm', 'material', 'confidence', 'reason', 'title',
                          'url', 'first_at', 'asked_at', 'flagged'} for r in public['research_calls'])


def test_the_audit_names_the_pair_and_checks_the_export_carries_it(tmp_path, monkeypatch):
    root, repo = tmp_path / 'state', tmp_path / 'repo'
    root.mkdir()
    sec = make(root)
    Store(root).publish(SESSION, {'session': SESSION, 'intraday': {'news_desk': sec}})
    monkeypatch.setattr(dda_desk, 'ROOT', repo)
    export = repo / 'data' / 'reviews' / 'dda' / f'{SESSION}.report.json'
    export.parent.mkdir(parents=True)

    def audit(public):
        export.write_text(json.dumps({'report': {'intraday': {'news_desk': public}}}))
        return news_edition.audit(root, now=NOW)

    public = dda_desk.public_news(sec, SESSION)
    good = audit(public)
    assert good['report_matches_export'] is True and good['top2'] == ['LONG EFR.TO', 'SHORT GRGD.TO']
    public['trade_list'].pop('top2_by_confidence')
    assert audit(public)['report_matches_export'] is False          # the website would not see the pair


def test_switched_off_nothing_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(N, 'TOP2_SHOW', False)
    sec = make(tmp_path)
    assert 'top2' not in sec['trade']
    out = N.lines(sec, concise=True)
    assert not any('Top 2 by confidence' in line or 'TOP 2 · ' in line for line in out)
    assert 'top2_by_confidence' not in dda_desk.public_news(sec, SESSION)['trade_list']


def test_a_section_from_before_renders_and_exports_as_it_did(tmp_path, monkeypatch):
    sec = make(tmp_path)
    before = dict(sec, trade={k: v for k, v in sec['trade'].items() if k != 'top2'})
    monkeypatch.setattr(N, 'TOP2_SHOW', False)
    out, public = N.lines(before, concise=True), dda_desk.public_news(before, SESSION)
    monkeypatch.setattr(N, 'TOP2_SHOW', True)
    assert N.lines(before, concise=True) == out
    assert dda_desk.public_news(before, SESSION) == public
    assert not any('TOP 2 · ' in line for line in out)


def test_the_email_and_the_desk_share_one_mark():
    assert email_render.TOP2_MARK == N.TOP2_MARK
