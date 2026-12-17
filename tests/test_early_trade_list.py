"""Day-163c (owner, 2026-12-16): "Buy at the open instead of ~09:50 … will we have enough
data and everything prepared beforehand to send the 9:48 complete email and update early to
enter at 9:31".

Only the news desk's 09:20 read exists before the open, so its flagged calls (the trade
list's rule) go first in the 09:31 email, each with where it opened, and the 09:48 email
says in one line how its later 09:32 list compares. Display only: no call, ledger row, flag
or test changes; with either switch off, or for a section from before, every email reads as
it did."""
import csv
import datetime as dt
import json
from zoneinfo import ZoneInfo

import pytest

import council_flash as F
import email_render
import news_desk as N
import news_edition
from test_news_desk_day163 import listed, make
from test_news_edition_gmail import as_gmail_returns_it
from test_news_research_fallback import JWEL

pytestmark = [pytest.mark.day163c, pytest.mark.day163, pytest.mark.day150]
ET = ZoneInfo('America/New_York')
SESSION = '2026-11-27'
OPEN = dt.datetime(2026, 11, 27, 9, 31, 5, tzinfo=ET)


def pre(ticker, side='LONG', conf='0.60', material='True', title='A release', session=SESSION):
    """One row of the 09:20 read (arm `preopen`), as `news_desk.stage_preopen` writes it."""
    return {'session': session, 'ticker': ticker, 'arm': N.PREOPEN_ARM, 'side': side,
            'confidence': conf, 'material': material, 'reason': f'{ticker} early reason.',
            'releases': '1', 'first_at': f'{session}T07:00:00-05:00', 'title': title,
            'url': f'https://www.newswire.ca/news-releases/{ticker.lower()}.html',
            'model': N.MODEL, 'prompt_version': N.PREOPEN_VERSION,
            'asked_at': f'{session}T09:20:41-05:00', 'tickers_from': 'opening'}


EARLY = [pre('GRGD.TO', side='SHORT', title='Groupe Dynamite option exercise'),
         pre('EFR.TO', conf='0.70', title='Energy Fuels signs an MoU'),
         pre('ATD.TO', title='Couche-Tard reports its quarter'),
         pre('CAE.TO', conf='0.65', material='False', title='CAE announces a dividend'),   # routine
         pre('ENB.TO', side='SHORT', conf='0.55', title='Enbridge debt exchange'),          # below the flag
         pre('JWEL.TO', title=JWEL),                                                        # takeover closed
         pre('OLD.TO', session='2026-11-26')]                                               # another day


def ledger(path, rows=EARLY):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=N.FIELDS, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return path


def test_the_0920_reads_flagged_calls_in_the_emails_order(tmp_path):
    got = N.early_list(SESSION, ledger(tmp_path / 'calls.csv'))
    assert [(c['side'], c['ticker'], c['confidence']) for c in got] == [
        ('LONG', 'EFR.TO', 0.70), ('LONG', 'ATD.TO', 0.60), ('SHORT', 'GRGD.TO', 0.60)]
    assert N.early_list('2026-11-28', tmp_path / 'calls.csv') is None       # no read that day
    assert N.early_list(SESSION, tmp_path / 'missing.csv') is None           # never raises
    nothing = N.early_list(SESSION, ledger(tmp_path / 'quiet.csv', [pre('CAE.TO', material='False')]))
    assert nothing == []                                                     # it ran, nothing cleared


def test_the_0948_email_says_how_the_later_list_compares_and_still_verifies(tmp_path):
    ledger(tmp_path / 'ledger.csv')
    sec = make(tmp_path)
    assert sec['trade']['early']['version'] == N.EARLY
    out = N.lines(sec, concise=True)
    text = '\n'.join(out)
    # the table is the 09:32 list, unchanged; the line names tickers only, never a confidence
    assert listed(out) == ['LONG EFR.TO', 'SHORT GRGD.TO', 'LONG RY.TO']
    line = ("The 09:31 email's list (the 09:20 read, for an entry at the open): LONG EFR.TO, "
            "LONG ATD.TO, SHORT GRGD.TO. Flagged again at 09:32: EFR.TO, GRGD.TO. Not flagged at "
            "09:32: ATD.TO. New at 09:32, too late for the open: RY.TO.")
    assert line in out
    news_edition.verify_render(sec, text)
    html = email_render.html_from_text('# T\nstamp\n' + text)
    news_edition.verify_render(sec, html)
    news_edition.verify_render(sec, as_gmail_returns_it(html))
    assert line in '\n'.join(N.lines(sec, concise=False))           # the full report says it too


def test_a_side_the_later_read_turned_and_an_empty_early_list_are_said():
    calls = [{'side': 'SHORT', 'ticker': 'EFR.TO'}]
    early = [{'side': 'LONG', 'ticker': 'EFR.TO'}]
    assert 'Read the other way at 09:32: EFR.TO.' in N.early_line(early, calls)
    assert N.early_line([], calls) == ('The 09:31 email had no trade list: no call cleared the flag in '
                                       'the 09:20 read.')


def test_with_the_switch_off_or_from_before_part_6_reads_as_it_did(tmp_path, monkeypatch):
    ledger(tmp_path / 'ledger.csv')
    with_early = make(tmp_path)
    monkeypatch.setattr(N, 'EARLY_TRADE', False)
    off = make(tmp_path)
    assert 'early' not in off['trade']
    before = dict(with_early, trade={k: v for k, v in with_early['trade'].items() if k != 'early'})
    assert N.lines(before, concise=True) == N.lines(off, concise=True)
    assert N.lines(before, concise=False) == N.lines(off, concise=False)


def quote_book(prices):
    stamp = OPEN.replace(second=0).timestamp()

    def quote(symbol):
        p = prices.get(symbol)
        if p is None:
            raise ValueError('NO_QUOTE')
        return {'price': p[1], 'open': p[0], 'previousClose': p[2], 'timestamp': stamp}
    return quote


BOOK = {'EFR.TO': (14.4, 14.5, 14.0), 'ATD.TO': (70.0, 69.5, 70.0), 'GRGD.TO': (30.0, 29.7, 30.3)}


def test_the_0931_email_leads_with_the_0920_list(tmp_path, monkeypatch):
    monkeypatch.setattr(N, 'LEDGER', ledger(tmp_path / 'calls.csv'))
    status, info = F.prepare_open(tmp_path, OPEN, quote=quote_book(BOOK))
    assert status == 'READY'                 # no council and no release read: the list alone sends it
    assert info['subject'] == ('RB Open Check — 2026-11-27 — ★ LONG EFR.TO, LONG ATD.TO, SHORT GRGD.TO · '
                               'no pick today')
    text = open(info['text_path'], encoding='utf-8').read()
    lines = text.splitlines()
    head = lines.index("## ★ Trade list for an entry now · the news desk's 09:20 read")
    assert head < min(i for i, l in enumerate(lines) if l.startswith('## ') and '★' not in l)
    rows = [l for l in lines if l.startswith('| LONG ') or l.startswith('| SHORT ')]
    assert [r.split('|')[1].strip() for r in rows] == ['LONG EFR.TO', 'LONG ATD.TO', 'SHORT GRGD.TO']
    assert rows[0].split('|')[2].strip() == '0.70'
    assert '+2.86%' in rows[0] and '+3.57%' in rows[0]          # EFR opened and stands its way
    assert '+0.99%' in rows[2]                                   # GRGD, a SHORT, opened lower: its way
    assert F.EARLY_NOTE in text
    html = open(info['html_path'], encoding='utf-8').read()
    assert 'EFR.TO' in html and '★' in html


def test_before_the_open_it_waits_and_with_the_switch_off_it_is_as_before(tmp_path, monkeypatch):
    monkeypatch.setattr(N, 'LEDGER', ledger(tmp_path / 'calls.csv'))
    assert F.prepare_open(tmp_path, OPEN.replace(minute=25), quote=quote_book(BOOK))[0] == 'WAITING'
    monkeypatch.setattr(F, 'EARLY_TRADE', False)
    assert F.prepare_open(tmp_path, OPEN, quote=quote_book(BOOK))[0] == 'NOTHING'


def test_a_read_that_did_not_run_or_flagged_nothing_is_said(tmp_path):
    pick = {'ticker': 'SHOP.TO', 'side': 'LONG', 'verdict': 'STILL VALID', 'price': 200.0, 'at': '09:31'}
    for early, words in ((None, "The news desk's 09:20 read did not run today"),
                         ([], "No call cleared the flag in the news desk's 09:20 read")):
        subj, text, html = F.compose_open_decision(None, [dict(pick)], OPEN, early=early)
        assert words in text and '★' not in subj
    subj, text, html = F.compose_open_decision(None, [dict(pick)], OPEN, early=False)
    assert '★' not in text                                   # the switch off: the email as it was


def test_a_release_read_on_a_listed_name_is_not_shown_twice():
    read = lambda tk: {'ticker': tk, 'side': 'LONG', 'price': 10.0, 'at': '09:31', 'open_for_read': 1.0,
                       'now_for_read': 1.2, 'now_days': 0.3}
    early = [{'side': 'LONG', 'ticker': 'EFR.TO', 'confidence': 0.7, 'title': 'An MoU', 'price': 7.6,
              'at': '09:31', 'open_for_read': 3.2, 'now_for_read': 1.5, 'now_days': 0.2}]
    subj, text, html = F.compose_open_decision(None, [], OPEN, reads=[read('EFR.TO'), read('AG.TO')],
                                               early=early)
    assert subj.endswith('★ LONG EFR.TO · no pick today · 1 release read at the open')
    reads = text.split('## The overnight releases at the open')[1]
    assert 'AG.TO' in reads and 'EFR.TO' not in reads.split('No verdict')[0]
    assert 'Names on the trade list above are not repeated here.' in reads


def test_before_the_0920_read_it_waits_rather_than_call_the_morning_empty(tmp_path, monkeypatch):
    """The session asks at about 09:00, right after the 09:00 email: with no pick and no
    release read, the 09:20 read has not run yet, so it must wait, not stop."""
    path = tmp_path / 'calls.csv'
    monkeypatch.setattr(N, 'LEDGER', ledger(path, [pre('OLD.TO', session='2026-11-26')]))
    early_morning = OPEN.replace(hour=9, minute=1)
    assert F.prepare_open(tmp_path, early_morning, quote=quote_book(BOOK))[0] == 'WAITING'
    assert F.prepare_open(tmp_path, OPEN, quote=quote_book(BOOK))[0] == 'NOTHING'   # it never ran
    ledger(path)                                                    # the 09:20 read lands
    assert F.prepare_open(tmp_path, OPEN, quote=quote_book(BOOK))[0] == 'READY'
    monkeypatch.setattr(F, 'EARLY_TRADE', False)                    # off: the day as it was
    assert F.prepare_open(tmp_path, early_morning, quote=quote_book(BOOK))[0] == 'NOTHING'
