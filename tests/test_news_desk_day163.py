"""Day-163 (owner, 2026-12-16): "I trade based on the ones that are flagged and those are
the only ones that should be in the intelligent capital website … the top two pics morning
news desk pics are on the top of it. It's very confusing as to which ones I should trade."

Part 6 opens with the trade list, the research arm's flagged calls (day-160's bar) alone. In
the email the edition's verified reads and the calls below the flag are one line counting
them; the full report and the page print them under the list. The website export carries
the flagged calls alone. Display and export only: no call, ledger row, flag or order
changes, and a section from before renders and exports as it did."""
import datetime as dt
import json

import pytest

import dda_desk
import email_render
import news_desk as N
import news_edition
from report_store import Store
from test_news_edition_gmail import as_gmail_returns_it
from test_news_research_fallback import JWEL, NOW, call, edition, state

pytestmark = pytest.mark.day163
SESSION = '2026-11-27'
CALLS = [call('JWEL.TO', title=JWEL, at='09:27'),                        # its takeover closed: no trade
         call('RY.TO', conf='0.60', title='RBC completes acquisition of Yarra'),
         call('EFR.TO', conf='0.70', title='Energy Fuels signs an MoU'),
         call('GRGD.TO', side='SHORT', conf='0.60', title='Groupe Dynamite option exercise'),
         call('ENB.TO', side='SHORT', conf='0.55', title='Enbridge completes a debt exchange'),
         call('CAE.TO', conf='0.65', material='False', title='CAE announces a dividend')]
LISTED = [('LONG', 'EFR.TO', '0.70'), ('SHORT', 'GRGD.TO', '0.60'), ('LONG', 'RY.TO', '0.60')]


def verified(ticker, side='LONG'):
    """One of the edition's verified reads, as `news_edition.stage` writes it."""
    return {'session': SESSION, 'ticker': ticker, 'arm': 'full', 'side': side, 'confidence': 0.70,
            'material': True, 'reason': f'{ticker} verified reason.', 'evidence_quote': 'a quote',
            'invalidation': 'The terms are withdrawn.', 'first_at': f'{SESSION}T06:00:00-05:00',
            'answered_at': f'{SESSION}T09:32:10-05:00', 'title': f'{ticker} full-text release',
            'url': f'https://www.newsfilecorp.com/release/{ticker.lower()}'}


def sealed(status='PARTIAL', reads=('AG.TO',)):
    record = edition(status, featured=[verified(t) for t in reads])
    record.update(calls=[verified(t) for t in reads], answered=len(reads))
    return record


def make(tmp_path, record=None, calls=CALLS):
    return N.section(state(tmp_path, sealed() if record is None else record, calls=calls), NOW,
                     path=tmp_path / 'ledger.csv')


def listed(lines):
    return [line.split('|')[1].strip() for line in lines
            if line.startswith('| ') and ('LONG ' in line or 'SHORT ' in line)]


@pytest.mark.parametrize('status', ['PARTIAL', 'READY', 'UNAVAILABLE'])
def test_every_edition_carries_the_flagged_calls_in_the_emails_order(tmp_path, status):
    sec = make(tmp_path, sealed(status))
    assert sec['trade']['version'] == N.TRADE and sec['trade']['confidence'] == 0.60
    assert [(c['side'], c['ticker']) for c in sec['trade']['calls']] == [(s, t) for s, t, _ in LISTED]
    # the research arm's whole section rides beside it, the edition's own name included
    assert {c['ticker'] for c in sec['research']['calls']} == {c['ticker'] for c in CALLS}
    assert sec['featured'][0]['ticker'] == 'AG.TO'                  # the edition is unchanged


def test_the_email_is_the_trade_list_alone_and_its_check_reads_it(tmp_path):
    sec = make(tmp_path)
    out = N.lines(sec, concise=True)
    text = '\n'.join(out)
    assert out[1] == '## Part 6 — The News Desk' and out[2].startswith('**★ Trade list**')
    assert listed(out) == ['LONG EFR.TO', 'SHORT GRGD.TO', 'LONG RY.TO']
    # nothing else names a side: not the edition's verified read, not the calls below the flag
    for name in ('AG.TO', 'ENB.TO', 'CAE.TO', 'JWEL.TO'):
        assert name not in text
    assert out[-1] == ('Also on the full report, not the trade list: 1 full-text read (coverage PARTIAL), '
                       '1 call below the flag, 1 closed takeover (no trade), 1 routine release. '
                       f"News Desk receipt {sec['edition_id'][:12]}.")
    news_edition.verify_render(sec, text)
    html = email_render.html_from_text('# T\nstamp\n' + text)
    news_edition.verify_render(sec, html)
    news_edition.verify_render(sec, as_gmail_returns_it(html))     # Gmail links every ticker


BAR_163 = {'version': N.BAR, 'confidence': 0.6, 'forward_from': '2026-12-09',
           'record': {'since': '2026-10-02', 'clear': {'calls': 150, 'right': 89, 'mean': 0.637},
                      'below': {'calls': 169, 'right': 77, 'mean': -0.284},
                      'forward': {'sessions': 6, 'clear': {'calls': 23, 'right': 16, 'mean': 0.762},
                                  'below': {'calls': 30, 'right': 14, 'mean': -0.291}}}}


def test_the_email_is_one_table_and_two_short_lines(tmp_path, monkeypatch):
    """Day-163b (owner, 2026-12-16): "why is it not just one table that consolidates all?"
    The email's Part 6 is the table, the record in one short line and one line for the
    rest with the receipt; the long record paragraphs stay on the full report."""
    monkeypatch.setattr(N, 'bar_section', lambda path, before=None: BAR_163)
    sec = make(tmp_path)
    out = N.lines(sec, concise=True)
    table = [i for i, line in enumerate(out) if line.startswith('|')]
    assert [line for line in out[table[-1] + 1:] if line] == [
        "Flagged calls so far, 09:45 to the close against the market: 89 of 150 right, +0.64% a call "
        "(the desk's other calls -0.28%). Since Dec 9: 16 of 23 right. Not proven yet.",
        'Also on the full report, not the trade list: 1 full-text read (coverage PARTIAL), 1 call below the '
        f"flag, 1 closed takeover (no trade), 1 routine release. News Desk receipt {sec['edition_id'][:12]}."]
    assert not any(line.startswith('Record since') for line in out)
    news_edition.verify_render(sec, '\n'.join(out))
    # the full report keeps the whole record
    assert any(line.startswith('Record since 2026-10-02') for line in N.lines(sec))
    assert N.trade_record_line(dict(BAR_163, record=None)) is None


def test_long_text_is_cut_at_a_word_never_mid_word():
    assert N._clip('Energy Fuels Signs Memorandum of Understanding', 20) == 'Energy Fuels Signs…'
    assert N._clip('A | short', 20) == 'A / short'
    row = N._trade_row(call('EFR.TO', title='Energy Fuels Signs Memorandum of Understanding with German and '
                                            'Dutch Governments and European Industrial Companies'))
    assert '…' in row and 'Companie |' not in row


def test_the_check_refuses_an_email_that_is_not_the_list(tmp_path):
    sec = make(tmp_path)
    text = '\n'.join(N.lines(sec, concise=True))
    swapped = text.replace('LONG EFR.TO', 'LONG XXX.TO').replace('LONG RY.TO', 'LONG EFR.TO').replace(
        'LONG XXX.TO', 'LONG RY.TO')
    before = '\n'.join(news_edition.edition_lines(sec) + N.research_lines(sec['research']))
    for wrong in (swapped,                                          # out of order
                  text.replace('| SHORT GRGD.TO | 0.60 |', '| SHORT GRGD.TO | 0.65 |'),   # another confidence
                  '\n'.join(line for line in text.splitlines() if 'RY.TO' not in line),     # one missing
                  text.replace('News Desk receipt', 'Receipt'),     # no receipt
                  before):                                          # the layout from before
        with pytest.raises(ValueError, match='RENDER_MISMATCH'):
            news_edition.verify_render(sec, wrong)


def test_the_full_report_keeps_everything_under_the_list(tmp_path):
    out = N.lines(make(tmp_path))
    at = lambda prefix: next(i for i, line in enumerate(out) if line.startswith(prefix))
    assert at('**★ Trade list**') < at('| LONG EFR.TO') < at('**Also read today, not on the trade list:**') \
        < at('**LONG AG.TO**') < at('News Desk receipt') < at('| SHORT ENB.TO') < at('Routine releases')
    assert any(line.startswith('⚠ LONG JWEL.TO is no trade') for line in out)
    assert listed(out)[:3] == ['LONG EFR.TO', 'SHORT GRGD.TO', 'LONG RY.TO']
    assert listed(out)[3:] == ['SHORT ENB.TO', 'LONG JWEL.TO']     # below the flag, never twice


def test_an_empty_list_says_why(tmp_path, monkeypatch):
    quiet = make(tmp_path, calls=[call('ENB.TO', side='SHORT', conf='0.55')])
    assert 'No call cleared the flag today: nothing on the trade list.' in N.lines(quiet, concise=True)
    news_edition.verify_render(quiet, '\n'.join(N.lines(quiet, concise=True)))
    (tmp_path / 'u').mkdir()
    unread = N.section(state(tmp_path / 'u', sealed(), calls=None), NOW, path=tmp_path / 'ledger.csv')
    assert ("The desk's own read is unavailable today: this morning's releases were not read (the step did not "
            "run or failed). Nothing on the trade list.") in N.lines(unread, concise=True)

    def broken(*args, **kwargs):
        raise OSError('disk')
    monkeypatch.setattr(N, 'research_section', broken)
    failed = N.with_research(sealed(), tmp_path, NOW)
    assert failed['trade'] == {'version': N.TRADE, 'confidence': 0.60, 'error': 'OSError', 'calls': []}
    assert ("The desk's own calls could not be read today (OSError): nothing on the trade list."
            in N.lines(failed, concise=True))


def test_a_name_the_full_text_check_read_the_other_way_is_said(tmp_path):
    record = sealed(reads=('ENB.TO',))
    sec = make(tmp_path, record, calls=[call('ENB.TO', side='SHORT', conf='0.60')])
    out = N.lines(sec, concise=True)
    assert ('⚠ SHORT ENB.TO: the separate full-text check read it the other way (LONG), on the full report.'
            in out)
    news_edition.verify_render(sec, '\n'.join(out))


def test_an_unanswered_release_is_said(tmp_path):
    path = state(tmp_path, sealed(), calls=CALLS)
    staged = json.loads((path / N.STAGED).read_text())
    (path / N.STAGED).write_text(json.dumps(dict(staged, events=len(CALLS) + 1)))
    out = N.lines(N.section(path, NOW, path=tmp_path / 'ledger.csv'), concise=True)
    assert '⚠ The model left 1 release of 7 unanswered, so the list may be incomplete.' in out


def test_the_website_gets_the_flagged_calls_alone(tmp_path):
    sec = make(tmp_path)
    public = dda_desk.public_news(sec, SESSION)
    assert public['calls'] == []
    assert [r['ticker'] for r in public['verified_reads']] == ['AG.TO']
    assert [(r['side'], r['ticker'], r['flagged']) for r in public['research_calls']] == \
        [(s, t, True) for s, t, _ in LISTED]
    assert public['trade_list']['calls'] == ['LONG EFR.TO', 'SHORT GRGD.TO', 'LONG RY.TO']
    assert public['trade_list']['rule'] == 'material and own confidence >= 0.60'
    assert public['research_flag']['registration'] == 'PREREGISTER_day160_newsdesk_bar.md'
    assert public['status'] == 'PARTIAL' and public['edition_id'] == sec['edition_id']


def test_the_audit_reads_the_trade_export(tmp_path, monkeypatch):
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

    good = audit(dda_desk.public_news(sec, SESSION))
    assert good['report_matches_export'] is True
    assert good['trade_list'] == ['LONG EFR.TO', 'SHORT GRGD.TO', 'LONG RY.TO']
    old_shape = dda_desk.public_news({k: v for k, v in sec.items() if k != 'trade'}, SESSION)
    assert audit(old_shape)['report_matches_export'] is False      # the edition's calls as picks


def test_the_delivery_check_reads_the_published_list(tmp_path, monkeypatch):
    root = state(tmp_path, sealed(), calls=CALLS)
    sec = N.section(root, NOW, path=tmp_path / 'ledger.csv')
    Store(root).publish(SESSION, {'session': SESSION, 'intraday': {'news_desk': sec}})
    monkeypatch.setattr(news_edition, 'local_now', lambda: NOW)
    html = as_gmail_returns_it(email_render.html_from_text('# T\nstamp\n' + '\n'.join(N.lines(sec, concise=True))))
    received = tmp_path / 'received.html'
    received.write_text(html, encoding='utf-8')
    args = ['verify-delivery', '--state-dir', str(root), '--received-html', str(received), '--message-id', 'm1']
    assert news_edition.main(args) == 0
    saved = json.loads((root / 'news_editions' / f'{SESSION}.delivery.json').read_text())
    assert saved['edition_id'] == sec['edition_id'] and saved['status'] == 'VERIFIED'
    (root / 'news_editions' / f'{SESSION}.delivery.json').unlink()
    received.write_text('\n'.join(news_edition.edition_lines(sec)), encoding='utf-8')   # the edition's reads
    assert news_edition.main(args) == 6


def test_a_section_from_before_renders_and_exports_as_it_did(tmp_path, monkeypatch):
    monkeypatch.setattr(N, 'TRADE_LIST', False)
    before = make(tmp_path)
    assert 'trade' not in before and not N.is_trade(before)
    out = N.lines(before, concise=True)
    assert out == news_edition.edition_lines(before) + N.research_lines(before.get('research'))
    news_edition.verify_render(before, '\n'.join(out))
    public = dda_desk.public_news(before, SESSION)
    assert [r['ticker'] for r in public['calls']] == ['AG.TO']
    assert 'trade_list' not in public and 'verified_reads' not in public
    # with the switch on, the frozen section still renders and exports as it did
    monkeypatch.setattr(N, 'TRADE_LIST', True)
    assert N.lines(before, concise=True) == out
    assert dda_desk.public_news(before, SESSION) == public
