"""Day-165 (owner, 2026-12-18, "yes build"): on 12-18 the trade list's one call, LONG
ENGH.TO 0.60, was Enghouse's results read from the title alone: newswire.ca refuses the
release page here and FMP holds no copy. The model said it had no figures; the release
said revenue and net income fell.

1. The news desk reads PR Newswire's copy of a release newswire.ca refuses
   (`prn_copy`): same slug, within five minutes, at least 300 characters.
2. A flagged call on a results release read without any figure is held off the trade
   list: the 09:31 list, the 09:48 list, the Top 2 pair and the website export. It is
   named below the list without a confidence, and stays in the ledger.

PREREGISTER_day165_unread_results.md."""
import datetime as dt
import json

import pytest

import council_flash
import dda_desk
import email_render
import news_desk as N
import news_edition
import prn_copy
import test_news_desk_wire as W
from test_news_desk_day163 import SESSION, make
from test_news_edition_gmail import as_gmail_returns_it
from test_news_research_fallback import call

pytestmark = [pytest.mark.day165, pytest.mark.day163, pytest.mark.day163c, pytest.mark.day163e]

ET = N.ET
ENGH_TITLE = 'Enghouse Releases Fourth Quarter and Year-End Results'
NW = ('https://www.newswire.ca/news-releases/'
      'enghouse-releases-fourth-quarter-and-year-end-results-849530061.html')
COPY = ('https://www.prnewswire.com/news-releases/'
        'enghouse-releases-fourth-quarter-and-year-end-results-302971247.html')
BODY = ('MARKHAM, ON, Dec. 17, 2026 /PRNewswire/ -- Enghouse Systems Limited (TSX: ENGH) announces its '
        'fourth quarter and year-end results. Revenue was $112.6 million as compared to $124.5 million '
        'in the fourth quarter last year. Net income was $18.5 million compared to $21.1 million. '
        'All figures are denominated in Canadian dollars unless otherwise indicated.')
RELEASE = {'url': NW, 'title': ENGH_TITLE, 'published_at': '2026-12-17T17:00:00-05:00'}


def index(n):
    return ''.join(f'<sitemap><loc>https://www.prnewswire.com/sitemap-news.xml?page={i}</loc></sitemap>'
                   for i in range(1, n + 1))


def page(*entries):
    return '<urlset>' + ''.join(
        f'<url><loc>{url}</loc><news:news><news:publication_date>{at}</news:publication_date>'
        f'<news:title>T</news:title></news:news></url>' for url, at in entries) + '</urlset>'


def release_page(text):
    return f'<html><body><section class="release-body container ">{text}</section></body></html>'


def other(n, at):
    return (f'https://www.prnewswire.com/news-releases/something-else-{n}-30297{n:04d}.html', at)


class Site:
    """PR Newswire as the Lookup sees it: index, pages, release pages; every request kept."""

    def __init__(self, pages, releases=None, refuse=()):
        self.pages = pages
        self.releases = releases or {COPY: release_page(BODY)}
        self.refuse = set(refuse)
        self.asked = []

    def __call__(self, url, timeout):
        self.asked.append(url)
        if url in self.refuse:
            raise ValueError('PRN_HTTP_403')
        if url == prn_copy.SITEMAP_URL:
            return index(len(self.pages))
        for i, body in enumerate(self.pages, 1):
            if url == f'https://www.prnewswire.com/sitemap-news.xml?page={i}':
                return body
        if url in self.releases:
            return self.releases[url]
        raise ValueError('PRN_HTTP_404')


def three_pages():
    return [page(other(1, '2026-12-17T20:10:00-05:00'), other(2, '2026-12-17T18:30:00-05:00')),
            page(other(3, '2026-12-17T18:00:00-05:00'), (COPY, '2026-12-17T17:00:00-05:00'),
                 other(4, '2026-12-17T16:40:00-05:00')),
            page(other(5, '2026-12-17T15:00:00-05:00'))]


# ── 1. PR Newswire's copy ───────────────────────────────────────────────────

def test_a_release_address_gives_its_slug_and_number_on_both_sites():
    assert prn_copy.slug(NW) == ('enghouse-releases-fourth-quarter-and-year-end-results', '849530061')
    assert prn_copy.slug(COPY) == ('enghouse-releases-fourth-quarter-and-year-end-results', '302971247')
    assert prn_copy.slug('https://www.prnewswire.com/search/news/?q=enghouse') is None
    assert prn_copy.slug('https://example.com/news-releases/x-1.html') is None


def test_the_copy_is_found_by_slug_and_minute_and_kept(tmp_path):
    site = Site(three_pages())
    text, url = prn_copy.Lookup(fetch=site, pause=0).text(RELEASE, tmp_path)
    assert url == COPY and 'Revenue was $112.6 million' in text
    # the index, the pages only back past 16:55, then the one release page: page 3 never asked
    assert site.asked == [prn_copy.SITEMAP_URL, 'https://www.prnewswire.com/sitemap-news.xml?page=1',
                          'https://www.prnewswire.com/sitemap-news.xml?page=2', COPY]
    # a later read that morning asks nothing
    again = Site(three_pages())
    assert prn_copy.Lookup(fetch=again, pause=0).text(RELEASE, tmp_path) == (text, COPY)
    assert again.asked == []


def test_the_same_number_goes_first_and_a_short_body_is_passed_over(tmp_path):
    same_number = 'https://www.prnewswire.com/news-releases/enghouse-releases-fourth-quarter-and-year-end-results-849530061.html'
    site = Site([page((COPY, '2026-12-17T17:01:00-05:00'), (same_number, '2026-12-17T17:03:00-05:00'),
                      other(9, '2026-12-17T16:00:00-05:00'))],
                releases={same_number: release_page('Too short.'), COPY: release_page(BODY)})
    text, url = prn_copy.Lookup(fetch=site, pause=0).text(RELEASE, tmp_path)
    assert url == COPY and site.asked[-2:] == [same_number, COPY]


def test_a_copy_six_minutes_away_is_another_release(tmp_path):
    site = Site([page((COPY, '2026-12-17T17:06:00-05:00'), other(9, '2026-12-17T16:00:00-05:00'))])
    with pytest.raises(ValueError, match='PRN_NO_COPY'):
        prn_copy.Lookup(fetch=site, pause=0).text(RELEASE, tmp_path)
    assert COPY not in site.asked


def test_refusals_stop_the_asking(tmp_path):
    site = Site(three_pages(), refuse={prn_copy.SITEMAP_URL})
    lookup = prn_copy.Lookup(fetch=site, pause=0)
    with pytest.raises(ValueError, match='PRN_NO_COPY'):
        lookup.text(RELEASE, tmp_path)
    assert lookup.errors == {prn_copy.SITEMAP_URL: 'PRN_HTTP_403'}
    # a refused release page, twice, and the run asks nothing more
    site = Site(three_pages(), refuse={COPY})
    lookup = prn_copy.Lookup(fetch=site, pause=0)
    for _ in range(2):
        with pytest.raises(ValueError):
            lookup.text(RELEASE, tmp_path)
    assert lookup.refused == prn_copy.BREAK_AFTER
    asked = len(site.asked)
    with pytest.raises(ValueError, match='PRN_STOPPED_ASKING'):
        lookup.text(dict(RELEASE), tmp_path)
    assert len(site.asked) == asked


def test_a_failed_page_ends_the_reading_and_the_budget_ends_the_asking(tmp_path):
    site = Site(three_pages(), refuse={'https://www.prnewswire.com/sitemap-news.xml?page=2'})
    lookup = prn_copy.Lookup(fetch=site, pause=0)         # page 2 refused: the reading ends
    with pytest.raises(ValueError, match='PRN_NO_COPY'):
        lookup.text(RELEASE, tmp_path)
    assert site.asked[-1].endswith('page=2') and 'page=3' not in ' '.join(site.asked)
    ticks = iter([0, 100])                                # created at 0; the first request at 100
    lookup = prn_copy.Lookup(fetch=Site(three_pages()), budget=60, clock=lambda: next(ticks), pause=0)
    with pytest.raises(ValueError, match='PRN_NO_COPY'):
        lookup.text(RELEASE, tmp_path)
    assert lookup.errors == {} and lookup.asked['index'] == 1


def test_off_asks_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(prn_copy, 'ENABLED', False)
    site = Site(three_pages())
    with pytest.raises(ValueError, match='PRN_OFF'):
        prn_copy.Lookup(fetch=site, pause=0).text(RELEASE, tmp_path)
    assert site.asked == []


class Seen(W.Client):
    """The fake model, keeping every item it was sent."""

    def __init__(self):
        super().__init__()
        self.items = []

    def create(self, **kw):
        self.items += json.loads(kw['messages'][1]['content'])['items']
        return super().create(**kw)


def enghouse_wire(tmp_path):
    return W.wire(tmp_path, [{'published_at': '2026-11-25T17:00:00-05:00', 'tickers': ['ENGH.TO'],
                              'title': ENGH_TITLE, 'source': 'newswire.ca sitemap', 'url': NW}])


def refused(monkeypatch):
    def no_body(*a, **k):
        raise ValueError('HTTP_403')

    def no_fmp(*a, **k):
        raise ValueError('FMP_TEXT_UNMATCHED')
    monkeypatch.setattr(N, 'body', no_body)
    monkeypatch.setattr(N, 'fmp_copy', no_fmp)


def lookup_for(release_at):
    pages = [page(other(1, '2026-11-25T20:00:00-05:00'), (COPY, release_at),
                  other(2, '2026-11-25T16:00:00-05:00'))]
    return prn_copy.Lookup(fetch=Site(pages), pause=0)


def test_the_full_read_sends_the_copy_and_records_where_its_text_came_from(tmp_path, monkeypatch):
    refused(monkeypatch)
    client = Seen()
    out = N.stage(tmp_path, W.NOW, chart=W.chart, archive=enghouse_wire(tmp_path), client=client,
                  collect=False, path=tmp_path / 'news_calls.csv',
                  prn=lookup_for('2026-11-25T17:00:00-05:00'))
    full = [i for i in client.items if 'text' in i['releases'][0]]
    assert 'Revenue was $112.6 million' in full[0]['releases'][0]['text']
    assert out['bodies_from_prnewswire'] == 1 and out['bodies_failed'] == {'ValueError': 1}
    rows = {r['arm']: r for r in N.read(tmp_path / 'news_calls.csv')}
    assert (rows['full']['read_from'], rows['full']['figures']) == ('prnewswire', 'yes')
    assert (rows['headline']['read_from'], rows['headline']['figures']) == ('title', 'no')


def test_with_no_text_the_row_says_title_and_no_figure(tmp_path, monkeypatch):
    refused(monkeypatch)
    out = N.stage(tmp_path, W.NOW, chart=W.chart, archive=enghouse_wire(tmp_path), client=Seen(),
                  collect=False, path=tmp_path / 'news_calls.csv',
                  prn=lookup_for('2026-11-25T17:30:00-05:00'))          # 30 minutes off: no copy
    assert out['bodies_from_prnewswire'] == 0 and out['prnewswire_failed'] == {'PRN_NO_COPY': 1}
    full = [r for r in N.read(tmp_path / 'news_calls.csv') if r['arm'] == 'full'][0]
    assert (full['read_from'], full['figures']) == ('title', 'no')
    assert N.FIELDS[-2:] == ('read_from', 'figures')


def test_a_figure_is_an_amount_a_percentage_or_a_word_of_direction():
    def said(title, text=''):
        e = {'releases': [{'url': 'u', 'title': title}]}
        return N.figures(e, {'u': text})
    assert said(ENGH_TITLE) == 'no'
    assert said('Hemlo Mining Reports Q3 2026 Results and Conference Call') == 'no'
    assert said(ENGH_TITLE, BODY) == 'yes'
    for title in ('X Reports Record Third Quarter Revenue', 'Revenue up 12%', 'EPS of $0.35',
                  'Net income of 18.5 million', 'Earnings per share fell', 'Q3 results beat guidance'):
        assert said(title) == 'yes', title
    # the HEADLINE arm reads titles only, whatever text exists
    assert N.figures({'releases': [{'url': 'u', 'title': ENGH_TITLE}]}, {'u': BODY}, 'headline') == 'no'


# ── 2. held off the trade list ──────────────────────────────────────────────

def engh(figures='no', read_from='title', conf='0.60', title=ENGH_TITLE):
    return dict(call('ENGH.TO', conf=conf, title=title), figures=figures, read_from=read_from)


CALLS = [call('EFR.TO', conf='0.70', title='Energy Fuels signs an MoU'), engh(),
         call('RY.TO', conf='0.60', title='RBC completes acquisition of Yarra')]


def test_a_results_release_read_without_a_figure_is_held_off_the_list(tmp_path):
    sec = make(tmp_path, calls=CALLS)
    trade = sec['trade']
    assert [(c['side'], c['ticker']) for c in trade['calls']] == [('LONG', 'EFR.TO'), ('LONG', 'RY.TO')]
    assert N.is_held(trade) and [c['ticker'] for c in trade['held']['calls']] == ['ENGH.TO']
    out = N.lines(sec, concise=True)
    line = ('⚠ Held off the trade list: LONG ENGH.TO, a results release the model read from its title '
            'alone, with no figure. Its side is a guess; it stays in the record and is scored.')
    assert line in out
    text = '\n'.join(out)
    assert 'ENGH.TO |' not in text and text.count('ENGH.TO') == 1
    assert out[-1].startswith('Also on the full report, not the trade list: 1 full-text read (coverage PARTIAL). ')
    news_edition.verify_render(sec, text)
    html = email_render.html_from_text('# T\nstamp\n' + text)
    news_edition.verify_render(sec, html)
    news_edition.verify_render(sec, as_gmail_returns_it(html))
    # the full report prints it with its confidence, under the list and apart from it
    full = N.lines(sec)
    at = full.index('Held off the trade list (a results release the model read without any figure):')
    assert full[at + 4].startswith('| LONG ENGH.TO | 0.60 |')


def test_only_a_results_release_read_without_a_figure_is_held():
    assert N.held_off(engh())
    assert not N.held_off(engh(figures='yes', read_from='prnewswire'))
    assert not N.held_off(engh(figures=''))                       # a row from before
    assert not N.held_off(engh(title='Enghouse announces a normal course issuer bid'))
    assert not N.held_off(engh(title='Enghouse to Release Fourth Quarter Results on December 17'))


def test_the_pair_is_drawn_without_the_held_call(tmp_path):
    trade = make(tmp_path, calls=CALLS)['trade']
    assert trade['top2'] == {'version': N.TOP2, 'flagged': 2, 'calls': [], 'tie': None}


def test_when_every_flagged_call_is_held_the_list_says_nothing_is_on_it(tmp_path):
    sec = make(tmp_path, calls=[engh(), call('CAE.TO', conf='0.55', title='CAE announces a dividend')])
    out = N.lines(sec, concise=True)
    assert 'Nothing on the trade list today.' in out
    assert not any(line.startswith('No call cleared the flag') for line in out)
    assert any(line.startswith('⚠ Held off the trade list: LONG ENGH.TO') for line in out)
    news_edition.verify_render(sec, '\n'.join(out))


def test_the_website_export_carries_the_held_call_apart(tmp_path):
    public = dda_desk.public_news(make(tmp_path, calls=CALLS), SESSION)
    assert [(r['side'], r['ticker']) for r in public['research_calls']] == [('LONG', 'EFR.TO'), ('LONG', 'RY.TO')]
    held = public['trade_list']['held']
    assert held['calls'] == ['LONG ENGH.TO'] and held['version'] == N.HELD
    assert public['trade_list']['calls'] == ['LONG EFR.TO', 'LONG RY.TO']


def preopen(ticker, figures, title, conf='0.65'):
    return {'session': SESSION, 'ticker': ticker, 'arm': N.PREOPEN_ARM, 'side': 'LONG',
            'confidence': conf, 'material': 'True', 'reason': 'r', 'releases': '1',
            'first_at': f'{SESSION}T07:00:00-05:00', 'title': title, 'url': 'u',
            'asked_at': f'{SESSION}T09:20:40-05:00', 'figures': figures, 'read_from': 'title'}


def test_the_0931_list_holds_it_too(tmp_path):
    path = tmp_path / 'news_calls.csv'
    N._write([preopen('ENGH.TO', 'no', ENGH_TITLE), preopen('MDA.TO', 'no', 'MDA signs a contract')], path)
    assert [c['ticker'] for c in N.early_list(SESSION, path)] == ['MDA.TO']
    held = N.early_held(SESSION, path)
    assert [(c['side'], c['ticker']) for c in held] == [('LONG', 'ENGH.TO')]
    lines = council_flash.early_lines(N.early_list(SESSION, path), held)
    assert any(line.startswith('⚠ Held off the trade list: LONG ENGH.TO') for line in lines)
    # nothing else flagged: the list says there is nothing to enter, then why
    assert council_flash.early_lines([], held)[2:] == [
        "Nothing to enter at the open from the news desk's 09:20 read.", N.held_line(held)]


def test_the_0948_line_names_a_0931_name_held_at_0932():
    early = [{'side': 'LONG', 'ticker': 'ENGH.TO'}, {'side': 'LONG', 'ticker': 'MDA.TO'}]
    line = N.early_line(early, [{'side': 'LONG', 'ticker': 'MDA.TO'}], held={'ENGH.TO'})
    assert 'Held off at 09:32 (a results release read without any figure): ENGH.TO.' in line
    assert 'Not flagged at 09:32' not in line


def test_with_the_gate_off_the_list_is_as_it_was(tmp_path, monkeypatch):
    monkeypatch.setattr(N, 'UNREAD_GATE', False)
    trade = make(tmp_path, calls=CALLS)['trade']
    assert 'held' not in trade and [c['ticker'] for c in trade['calls']] == ['EFR.TO', 'ENGH.TO', 'RY.TO']


def test_a_section_from_before_renders_as_it_did(tmp_path, monkeypatch):
    sec = make(tmp_path, calls=[call('EFR.TO', conf='0.70', title='Energy Fuels signs an MoU'),
                                call('ENGH.TO', conf='0.60', title=ENGH_TITLE)])      # no `figures`
    assert sec['trade']['held']['calls'] == []
    before = dict(sec, trade={k: v for k, v in sec['trade'].items() if k != 'held'})
    assert N.lines(sec, concise=True) == N.lines(before, concise=True)
    assert N.lines(sec) == N.lines(before)
    assert 'held' not in dda_desk.public_news(before, SESSION)['trade_list']


# ── the edition ─────────────────────────────────────────────────────────────

def test_the_edition_reads_the_copy_when_newswire_refuses(tmp_path, monkeypatch):
    def no_fmp(*a, **k):
        raise ValueError('FMP_TEXT_UNMATCHED')

    def refused_body(*a, **k):
        raise ValueError('PUBLISHER_HTTP_403')
    monkeypatch.setattr(news_edition, 'fmp_issuer_text', no_fmp)
    monkeypatch.setattr(news_edition.desk, 'body', refused_body)
    lookup = prn_copy.Lookup(fetch=Site(three_pages()), pause=0)
    monkeypatch.setattr(prn_copy, 'shared', lambda budget: lookup)
    text, source = news_edition.issuer_text(RELEASE, 'ENGH.TO', tmp_path, timeout=5)
    assert source == 'Matched PR Newswire copy' and 'Revenue was $112.6 million' in text
    monkeypatch.setattr(prn_copy, 'ENABLED', False)
    with pytest.raises(ValueError, match='PUBLISHER_HTTP_403'):
        news_edition.issuer_text(dict(RELEASE, url=NW.replace('849530061', '849530062')), 'ENGH.TO',
                                 tmp_path, timeout=5)


def test_a_body_newswire_does_serve_is_read(tmp_path, monkeypatch):
    """`issuer_text` never imported `safe_detail`: a served body raised NameError and the
    release was set aside as 'issuer body unavailable'."""
    def no_fmp(*a, **k):
        raise ValueError('FMP_TEXT_UNMATCHED')
    monkeypatch.setattr(news_edition, 'fmp_issuer_text', no_fmp)
    monkeypatch.setattr(news_edition.desk, 'body', lambda *a, **k: BODY)
    assert news_edition.issuer_text(RELEASE, 'ENGH.TO', tmp_path, timeout=5) == (BODY, 'Publisher body')
