"""Day-158 (2026-12-04): Part 6 read UNAVAILABLE because the model's quote of
the morning's one release with issuer text left out the release's own
'(the "Assets")', twice, and the research arm lost National Bank's results
because the model answered that event's id twice."""
import json

import news_desk as N
import news_edition as edition
from test_news_edition import NOW, archives, chart, complete_press, complete_wire, stage

# The shape of Baytex's 06:00 release (a Newsfile release, FMP's copy).
TEXT = ('Calgary, Alberta--(Newsfile Corp. - December 4, 2026) - Baytex Energy Corp. (TSX: BTE) '
        '(NYSE: BTE) ("Baytex" or the "Company") announced that it has entered into a definitive '
        'agreement to sell its non-core Viking assets (the "Assets") for cash consideration of $253 '
        'million, before closing adjustments (the "Transaction"). The Assets had 10.5 mmboe of proved '
        'developed producing reserves(1) ($173 million NPV10 before tax).')
ELIDED = 'sell its non-core Viking assets for cash consideration of $253 million'
WORDS = 'sell its non-core Viking assets (the "Assets") for cash consideration of $253 million'


def test_a_quote_that_leaves_out_the_release_s_aside_prints_the_release_s_own_words():
    assert ELIDED not in TEXT
    assert edition.verbatim_span(ELIDED, TEXT) == WORDS
    assert WORDS in TEXT
    assert edition.verbatim_span('Viking assets for cash', TEXT) == 'Viking assets (the "Assets") for cash'


def test_an_exact_quote_is_unchanged_and_a_paraphrase_still_finds_nothing():
    exact = 'entered into a definitive agreement to sell its non-core Viking assets'
    assert edition.verbatim_span(exact, TEXT) == exact
    # the model's first answer on 12-04: "sale of its", not "sell its"
    assert edition.verbatim_span('sale of its non-core Viking assets for cash consideration of $253 million',
                                 TEXT) is None
    assert edition.verbatim_span('proved developed producing reserves had 10.5', TEXT) is None


def test_asides_the_quote_keeps_are_the_text_s_and_an_unclosed_bracket_is_text():
    assert (edition.verbatim_span('proved developed producing reserves ($173 million NPV10 before tax)', TEXT)
            == 'proved developed producing reserves(1) ($173 million NPV10 before tax)')
    assert edition.verbatim_span('“Baytex” or the “Company”) announced', TEXT) == '"Baytex" or the "Company") announced'
    assert edition.verbatim_span('issuer announced a change', 'The issuer (TSX: ABC announced a change.') is None


def reply(quote):
    return {'calls': [{'id': '2026-12-04:BTE.TO', 'ticker': 'BTE.TO', 'side': 'LONG', 'confidence': 0.65,
                       'material': True, 'reason': 'The sale strengthens the balance sheet.',
                       'evidence_quote': quote, 'invalidation': 'The price is read as too low.'}]}


def test_validate_takes_the_elided_quote_and_keeps_the_issuer_s_words():
    batch = [{'id': '2026-12-04:BTE.TO', 'ticker': 'BTE.TO',
              'releases': [{'at': '2026-12-04 06:00 ET', 'title': 'Baytex Announces Sale of Non-Core Viking Assets',
                            'text': TEXT}]}]
    valid = edition.validate(reply(ELIDED), batch)
    assert valid['2026-12-04:BTE.TO']['evidence_quote'] == WORDS
    assert edition.validate(reply('sale of its non-core Viking assets for cash consideration'), batch) == {}
    assert edition.validate(reply('Viking assets'), batch) == {}          # under 16 characters, as before


def test_the_edition_seals_ready_on_a_quote_that_skips_an_aside(tmp_path):
    paths = archives(tmp_path)
    complete_wire(tmp_path)
    complete_press(tmp_path)
    body = ('The issuer agreed to sell its legacy assets (the "Assets") for cash consideration of $253 million, '
            'before closing adjustments. ') * 4

    def ask(batch, **kwargs):
        return {'calls': [{'id': item['id'], 'ticker': item['ticker'], 'side': 'LONG', 'confidence': .65,
                           'material': True, 'reason': 'The sale brings cash.',
                           'evidence_quote': 'sell its legacy assets for cash consideration of $253 million',
                           'invalidation': 'The price is read as too low.'} for item in batch]}, N.MODEL
    result = stage(tmp_path, paths, ask=ask, fetch_body=lambda *a, **k: (body, 'Verified publisher'))
    assert result['status'] == 'READY'
    assert {row['evidence_quote'] for row in result['calls']} == {
        'sell its legacy assets (the "Assets") for cash consideration of $253 million'}
    assert all(row['evidence_quote'] in body for row in result['calls'])


class Twice:
    """Answers one event's id twice on the first `twice` asks, as on 12-04."""
    def __init__(self, twice=1, fail=False):
        self.asked, self.twice, self.fail = [], twice, fail
        self.chat = self.completions = self

    def create(self, **kw):
        items = json.loads(kw['messages'][1]['content'])['items']
        self.asked.append([i['ticker'] for i in items])
        if self.fail:
            raise RuntimeError('provider down')
        rows = [{'id': i['id'], 'ticker': i['ticker'], 'side': 'LONG', 'confidence': 0.6,
                 'material': True, 'reason': 'r'} for i in items]
        if len(self.asked) <= self.twice:
            rows.append(dict(rows[-1], confidence=0.7))           # NA.TO's id, answered twice

        class R:
            model = 'deepseek-v4-pro'
            choices = [type('C', (), {'finish_reason': 'stop',
                                      'message': type('M', (), {'content': json.dumps({'calls': rows})})})]
        return R


EVS = [{'id': f'2026-12-04:{t}', 'ticker': t,
        'releases': [{'published_at': '2026-12-04T05:30:00-05:00', 'title': f'{t} release',
                      'url': f'https://www.newswire.ca/{t}.html'}]} for t in ('IGM.TO', 'NA.TO')]


def test_an_event_answered_twice_is_asked_once_more_and_the_section_stays_ready():
    client = Twice()
    calls, problems, model = N.answer(EVS, 'full', {}, client=client)
    assert set(calls) == {'2026-12-04:IGM.TO', '2026-12-04:NA.TO'}
    assert client.asked == [['IGM.TO', 'NA.TO'], ['NA.TO']]
    assert problems == {'asked again: id answered twice': 2}
    assert N.unresolved(problems) == {}


def test_a_second_bad_answer_is_counted_and_never_asked_a_third_time():
    client = Twice(twice=2)
    calls, problems, _ = N.answer(EVS, 'full', {}, client=client)
    assert set(calls) == {'2026-12-04:IGM.TO'}
    assert client.asked == [['IGM.TO', 'NA.TO'], ['NA.TO']]
    assert N.unresolved(problems) == {'id answered twice': 2}


def test_a_failed_request_is_not_asked_again():
    client = Twice(fail=True)
    calls, problems, _ = N.answer(EVS, 'full', {}, client=client)
    assert calls == {} and client.asked == [['IGM.TO', 'NA.TO']]
    assert problems == {'request failed: RuntimeError': 2}


def test_the_research_section_reads_partial_only_for_what_a_second_ask_left(tmp_path):
    def staged(problems):
        (tmp_path / N.STAGED).write_text(json.dumps({
            'session': NOW.date().isoformat(), 'events': 2, 'excluded': {}, 'bodies_failed': {},
            'problems': {'full': problems, 'headline': {}},
            'calls': [{'ticker': 'IGM.TO', 'arm': 'full', 'side': 'LONG', 'confidence': 0.6, 'material': True,
                       'reason': 'r', 'first_at': '2026-11-26T05:30:00-05:00', 'title': 't', 'url': 'u'}]}))
        return N.research_section(tmp_path, NOW, path=tmp_path / 'none.csv')['status']
    assert staged({'asked again: id answered twice': 2}) == 'READY'
    assert staged({'asked again: id answered twice': 2, 'id answered twice': 2}) == 'PARTIAL'
