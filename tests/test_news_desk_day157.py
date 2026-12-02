"""Day-157 (2026-12-02): the news desk read UNAVAILABLE again, and its research
calls missed the morning's biggest releases.

* Scotiabank's and BMO's results and TELUS's sale were archived from the RSS
  feeds with no symbol (their openings name none), and the sitemap's tags
  reached only releases the sitemap alone held. Amendment 2's rule is "its
  opening when read, else the first of the issuer's tags": the collector now
  fills such a row from the tags (`newswire.fill_tickers`).
* The edition took FMP's text only at newswire.ca's own address, and FMP's
  copies sit on PR Newswire, so BMO's, Enbridge's, TELUS's and CGI's releases
  were set aside as 'issuer body unavailable' while FMP held their text. FMP's
  copy now also matches by the same title within five minutes
  (`news_edition.fmp_issuer_text`), and PR Newswire is an allowed publisher.
* The FULL arm (and the 09:20 pre-open arm) read FMP's copy when newswire.ca
  refuses the body (amendment 3 of PREREGISTER_day155b), else the title only.
"""
import datetime as dt
import json

import pytest

import news_desk
import news_edition as E
import newswire as N
from test_newswire_rss import SM_INDEX, feed, item, refusing_list, sm_entry, sm_page
from test_news_desk import Client, EQ, S, archive, daily, rel

ET = N.ET


# ── the collector: a feed's release with no symbol takes the issuer's tags ──

BANK = item('bank-results-777', 'Wed, 02 Dec 2026 10:30:00 +0000', 'Big Bank reports fourth quarter results',
            "Big Bank's audited annual statements and MD&amp;A are available at www.bigbank.com")
HALT = item('ciro-halt-888', 'Wed, 02 Dec 2026 10:40:00 +0000',
            'Canadian Investment Regulatory Organization Trading Halt - FOO', 'Trading is halted')


def sitemap_with(entries):
    one = sm_page(*entries)
    index = SM_INDEX.replace('<sitemap><loc>https://www.newswire.ca/sitemap-news.xml?page=2</loc></sitemap>', '')
    return {'/sitemap-news.xml': index, '/sitemap-news.xml?page=1': one}


def test_a_feeds_release_with_no_symbol_takes_the_issuers_tags(tmp_path):
    feeds = {N.RSS_MAIN: feed(BANK, HALT)}
    feeds.update(sitemap_with([
        sm_entry('bank-results-777', '2026-12-02T05:30:00-05:00', 'Big Bank reports fourth quarter results',
                 'Toronto:BNK,NYSE:BNK'),
        sm_entry('ciro-halt-888', '2026-12-02T05:40:00-05:00',
                 'Canadian Investment Regulatory Organization Trading Halt - FOO', 'Toronto:FOO')]))
    now = dt.datetime(2026, 12, 2, 9, 31, tzinfo=ET)
    out = N.collect(dt.date(2026, 12, 1), root=tmp_path / 'wire', fetch=refusing_list(feeds), pause=0,
                    now=now, state_dir=tmp_path)
    rows = {r['url'].rsplit('/', 1)[1]: r for r in N.read(tmp_path / 'wire')}
    bank = rows['bank-results-777.html']
    assert bank['source'] == N.RSS_SOURCE                  # the feed's row is kept, with its opening
    assert bank['summary'].startswith("Big Bank's audited")
    assert bank['tickers'] == ['BNK.TO'] and bank['tickers_from'] == 'tag'
    assert bank['tickers_filled_at'] == now.isoformat(timespec='seconds')
    assert rows['ciro-halt-888.html']['tickers'] == []      # the regulator's notice still takes none
    assert out['tickers_filled'] == 1 and out['sitemap']['tickers_filled'] == 1
    # the desk now finds it
    assert list(news_desk.candidates(dt.date(2026, 12, 2), archive=tmp_path / 'wire')) == ['BNK.TO']


def test_a_symbol_the_opening_named_is_never_replaced(tmp_path):
    root = tmp_path / 'wire'
    root.mkdir()
    named = {'url': 'https://www.newswire.ca/news-releases/acme-1.html', 'title': 'ACME', 'tickers': ['ACM.TO'],
             'published_at': '2026-12-02T06:00:00-05:00', 'tickers_from': 'opening'}
    bare = {'url': 'https://www.newswire.ca/news-releases/bank-2.html', 'title': 'Bank', 'tickers': [],
            'published_at': '2026-12-02T06:00:00-05:00', 'tickers_from': 'opening'}
    (root / '2026-12-02.jsonl').write_text(json.dumps(named) + '\n' + json.dumps(bare) + '\n')
    fill = {named['url']: {'tickers': ['ZZZ.TO'], 'stock_tickers': 'Toronto:ZZZ'},
            bare['url']: {'tickers': ['BNK.TO'], 'stock_tickers': 'Toronto:BNK'}}
    assert N.fill_tickers(fill, root) == 1
    got = {r['url']: r for r in N.read(root)}
    assert got[named['url']] == named                       # untouched, byte for byte as a dict
    assert got[bare['url']]['tickers'] == ['BNK.TO']
    assert not list(root.glob('*.tmp'))
    assert N.fill_tickers({}, root) == 0


# ── the edition: FMP's copy of the same release, by address or by title ────

RELEASE = {'published_at': '2026-12-02T06:00:00-05:00', 'tickers': ['BMO.TO'],
           'url': 'https://www.newswire.ca/news-releases/bmo-results-111.html',
           'title': 'BMO Financial Group Reports Fourth Quarter and Fiscal 2026 Results'}
TEXT = 'Bank of Montreal (TSX: BMO) (NYSE: BMO) reported net income of $2,520 million. ' * 6


def fmp_rows(**over):
    row = {'symbol': 'BMO', 'publishedDate': '2026-12-02 06:00:00', 'title': RELEASE['title'],
           'url': 'https://www.prnewswire.com/news-releases/bmo-results-302.html', 'text': TEXT}
    row.update(over)
    return lambda path, **kw: [row]


@pytest.fixture
def fmp_key(monkeypatch):
    import fmp_client
    monkeypatch.setattr(fmp_client, 'load_key', lambda root=None: 'k')


def test_fmp_text_matches_the_same_title_within_five_minutes(tmp_path, fmp_key):
    text, src = E.fmp_issuer_text(RELEASE, 'BMO.TO', tmp_path, timeout=1, get=fmp_rows())
    assert src == 'Matched FMP issuer text (same title)' and text.startswith('Bank of Montreal')
    same_url = fmp_rows(url=RELEASE['url'], title='another title')
    assert E.fmp_issuer_text(RELEASE, 'BMO.TO', tmp_path, timeout=1, get=same_url)[1] == 'Matched FMP issuer text'


@pytest.mark.parametrize('over', [
    {'title': 'BMO Appoints Jay Forbes to Board of Directors'},   # another release
    {'publishedDate': '2026-12-02 06:06:00'},                      # outside five minutes
    {'text': 'too short'},                                         # under 300 characters
])
def test_fmp_text_is_refused_when_it_is_not_the_same_release(tmp_path, fmp_key, over):
    with pytest.raises(ValueError, match='FMP_TEXT_UNMATCHED'):
        E.fmp_issuer_text(RELEASE, 'BMO.TO', tmp_path, timeout=1, get=fmp_rows(**over))


def test_issuer_text_takes_fmps_copy_before_asking_newswire(tmp_path, fmp_key, monkeypatch):
    import requests

    def refuse(*a, **k):
        raise AssertionError('newswire.ca asked although FMP held the text')
    monkeypatch.setattr(requests, 'get', refuse)
    text, src = E.issuer_text(RELEASE, 'BMO.TO', tmp_path, timeout=1, get=fmp_rows())
    assert src == 'Matched FMP issuer text (same title)'


def test_a_pr_newswire_copy_can_stand_as_a_candidate(tmp_path):
    assert {'prnewswire.com', 'www.prnewswire.com'} <= E.PUBLISHERS
    press = tmp_path / 'press'
    press.mkdir()
    row = {'published_at': '2026-12-02T06:45:00-05:00', 'tickers': ['T.TO'], 'source': 'fmp press',
           'title': "TELUS announces agreement to sell TELUS Health's Retirement and Benefits Solutions business",
           'url': 'https://www.prnewswire.com/news-releases/telus-sale-302.html', 'summary': 'x'}
    (press / '2026-12-02.jsonl').write_text(json.dumps(row) + '\n')
    start, end = N.window(dt.date(2026, 12, 2))
    groups = E.releases(tmp_path, start, end, archive=tmp_path / 'nowire', press_archive=press)
    assert [r['url'] for r in groups['T.TO']] == [row['url']]


# ── the desk's FULL and pre-open arms read FMP's copy when the body is refused ──

def refused_stage(tmp_path, monkeypatch, copy):
    root = archive(tmp_path, [rel('2026-10-02T07:00:00-04:00', ['AAA.TO'], 'Big deal',
                                  url='https://www.newswire.ca/aaa.html')])

    def refuse(url, session=None):
        raise ValueError('PUBLISHER_HTTP_403')
    monkeypatch.setattr(N, '_get', refuse)
    monkeypatch.setattr(news_desk, 'fmp_copy', copy)
    client = Client()
    out = news_desk.stage(tmp_path, dt.datetime(2026, 10, 2, 9, 32, tzinfo=ET),
                          chart=lambda t: (EQ, daily(last=S - dt.timedelta(days=1))), archive=root,
                          client=client, collect=False, path=tmp_path / 'calls.csv')
    return out, client


def test_the_full_arm_reads_fmps_copy_when_newswire_refuses(tmp_path, monkeypatch):
    out, client = refused_stage(tmp_path, monkeypatch, lambda r, t, s, get=None: 'AAA agrees to a deal.')
    full, head = client.seen
    assert full[0]['releases'][0]['text'] == 'AAA agrees to a deal.'
    assert 'text' not in head[0]['releases'][0]           # the headline arm is unchanged
    assert out['bodies_failed'] == {'ValueError': 1} and out['bodies_from_fmp'] == 1


def test_without_fmps_copy_the_item_goes_with_its_title_as_before(tmp_path, monkeypatch):
    def none(r, t, s, get=None):
        raise ValueError('FMP_TEXT_UNMATCHED')
    out, client = refused_stage(tmp_path, monkeypatch, none)
    assert client.seen[0][0]['releases'][0]['text'] == ''
    assert out['bodies_from_fmp'] == 0 and out['calls']          # still asked and recorded


def test_the_preopen_arm_reads_fmps_copy_too(tmp_path, monkeypatch):
    root = archive(tmp_path, [rel('2026-10-02T07:00:00-04:00', ['AAA.TO'], 'Big deal',
                                  url='https://www.newswire.ca/aaa.html')])

    def refuse(url, session=None):
        raise ValueError('PUBLISHER_HTTP_403')
    monkeypatch.setattr(N, '_get', refuse)
    monkeypatch.setattr(news_desk, 'fmp_copy', lambda r, t, s, get=None: 'AAA agrees to a deal.')
    client = Client()
    now = dt.datetime(2026, 10, 2, 9, 20, tzinfo=ET)
    out = news_desk.stage_preopen(tmp_path, now, chart=lambda t: (EQ, daily(last=S - dt.timedelta(days=1))),
                                  archive=root, client=client, collect=False, path=tmp_path / 'calls.csv',
                                  clock=lambda: now)
    assert client.seen[0][0]['releases'][0]['text'] == 'AAA agrees to a deal.'
    assert out['bodies_from_fmp'] == 1
