"""Day-159 (2026-12-07): Part 6 read PARTIAL with the morning's most material
release unanswered. Asked about OpenText's US$800 million sale, the model quoted
the release twice leaving words out: once marking it with '...', once skipping
the comma-set ', a Vista Equity Partners Management LLC portfolio company,'.
Both answers were refused as not verbatim."""
import news_desk as N
import news_edition as edition
from test_news_edition import archives, complete_press, complete_wire, stage

# FMP's copy of OpenText's 07:00 release, as the edition read it on 12-07.
TEXT = ('WATERLOO, ON, Dec. 7, 2026 /PRNewswire/ -- Open Text Corporation (NASDAQ: OTEX), (TSX: OTEX), '
        'a global leader in trusted context and connected data for enterprise AI, today announced that it '
        'has reached a definitive agreement to divest its non-core Cybersecurity SMB/C (Small and '
        'Medium-Sized Business and Consumer) business to Securonix, Inc., a Vista Equity Partners Management '
        'LLC portfolio company, for US$800 million, before taxes, fees and other adjustments. Under the '
        'agreement, on closing OpenText will receive US$400 million in cash and an approximate US$400 '
        'million promissory note issued by Securonix or its affiliate.')
MARKED = ('divest its non-core Cybersecurity SMB/C ... business to Securonix, Inc., a Vista Equity Partners '
          'Management LLC portfolio company, for US$800 million')
UNMARKED = ('divest its non-core Cybersecurity SMB/C (Small and Medium-Sized Business and Consumer) business '
            'to Securonix, Inc. for US$800 million')
WORDS = ('divest its non-core Cybersecurity SMB/C (Small and Medium-Sized Business and Consumer) business to '
         'Securonix, Inc., a Vista Equity Partners Management LLC portfolio company, for US$800 million')


def test_a_marked_ellipsis_prints_the_release_s_own_words():
    assert MARKED not in TEXT and WORDS in TEXT
    assert edition.verbatim_span(MARKED, TEXT) == WORDS
    assert edition.verbatim_span(MARKED.replace('...', '…'), TEXT) == WORDS
    assert edition.verbatim_span(MARKED.replace('...', '[...]'), TEXT) == WORDS
    assert edition.verbatim_span(MARKED.replace('...', '. . .'), TEXT) == WORDS


def test_an_aside_set_off_by_commas_and_left_out_unmarked_prints_the_release_s_own_words():
    assert UNMARKED not in TEXT
    assert edition.verbatim_span(UNMARKED, TEXT) == WORDS
    # the quote may keep the comma that opens the aside
    assert edition.verbatim_span(UNMARKED.replace('Inc. for', 'Inc., for'), TEXT) == WORDS
    # with the text's parenthetical skipped as well (day-158)
    assert (edition.verbatim_span('agreement to divest its non-core Cybersecurity SMB/C business to Securonix, '
                                  'Inc. for US$800 million', TEXT)
            == 'agreement to divest its non-core Cybersecurity SMB/C (Small and Medium-Sized Business and '
               'Consumer) business to Securonix, Inc., a Vista Equity Partners Management LLC portfolio '
               'company, for US$800 million')


def test_an_ellipsis_at_either_end_only_trims_the_quote():
    assert edition.verbatim_span('... divest its non-core Cybersecurity SMB/C', TEXT) == \
        'divest its non-core Cybersecurity SMB/C'
    assert edition.verbatim_span('OpenText will receive US$400 million in cash…', TEXT) == \
        'OpenText will receive US$400 million in cash'
    assert edition.verbatim_span(UNMARKED + '...', TEXT) == WORDS


def test_words_left_out_anywhere_else_still_find_nothing():
    # a word dropped that no comma or dash sets off: a misreading, not an aside
    assert edition.verbatim_span('OpenText will receive US$400 million cash', TEXT) is None
    # a word added
    assert edition.verbatim_span('OpenText will not receive US$400 million in cash', TEXT) is None
    # a paraphrase, as on 12-04
    assert edition.verbatim_span('agreed to sell its non-core Cybersecurity SMB/C business to Securonix', TEXT) is None
    # an elision longer than ASIDE_CHARS, pieces of fewer than three words, or out of order
    assert edition.verbatim_span('divest its non-core ... for US$800 million', TEXT) is None
    assert edition.verbatim_span('SMB/C … US$800 million in cash', TEXT) is None
    assert edition.verbatim_span('for US$800 million ... divest its non-core Cybersecurity', TEXT) is None
    # three marked gaps
    assert edition.verbatim_span('it has reached ... to divest its ... SMB/C (Small and ... Business and '
                                 'Consumer)', TEXT) is None
    # an unmarked stretch set off by commas but across a sentence's end is no aside
    text = 'Sales rose 9% in the quarter, the company said. Margins widened, and the outlook was raised.'
    assert edition.verbatim_span('Sales rose 9% in the quarter and the outlook was raised', text) is None


def test_a_dash_sets_off_an_aside_and_a_word_s_own_hyphen_does_not():
    for dash in ('—', '–', '-'):
        text = f'The company sold the unit {dash} its oldest business {dash} for $90 million in cash on Monday.'
        assert (edition.verbatim_span('The company sold the unit for $90 million in cash', text)
                == f'The company sold the unit {dash} its oldest business {dash} for $90 million in cash')
    text = 'Revenue was up in Canada-wide sales, and profit rose on the year.'
    assert edition.verbatim_span('Revenue was up in Canada and profit rose', text) is None


def reply(quote):
    return {'calls': [{'id': '2026-12-07:OTEX.TO', 'ticker': 'OTEX.TO', 'side': 'LONG', 'confidence': 0.65,
                       'material': True, 'reason': 'The sale brings cash and focus.',
                       'evidence_quote': quote, 'invalidation': 'The price is read as too low.'}]}


def test_validate_takes_both_of_the_12_07_answers_and_keeps_the_issuer_s_words():
    batch = [{'id': '2026-12-07:OTEX.TO', 'ticker': 'OTEX.TO',
              'releases': [{'at': '2026-12-07 07:00 ET',
                            'title': 'OpenText to Divest Non-Core Cybersecurity SMB/C Business for US$800 Million',
                            'text': TEXT}]}]
    for quote in (MARKED, UNMARKED):
        assert len(quote) <= 180
        assert edition.validate(reply(quote), batch)['2026-12-07:OTEX.TO']['evidence_quote'] == WORDS
    assert edition.validate(reply('OpenText will receive US$400 million cash'), batch) == {}


def test_the_edition_seals_ready_on_a_quote_with_an_ellipsis(tmp_path):
    paths = archives(tmp_path)
    complete_wire(tmp_path)
    complete_press(tmp_path)
    body = ('The issuer agreed to sell its legacy unit (Small and Medium-Sized Business and Consumer) to Acme, '
            'Inc., a portfolio company of Example Partners, for cash consideration of $253 million. ') * 4

    def ask(batch, **kwargs):
        return {'calls': [{'id': item['id'], 'ticker': item['ticker'], 'side': 'LONG', 'confidence': .65,
                           'material': True, 'reason': 'The sale brings cash.',
                           'evidence_quote': 'sell its legacy unit ... to Acme, Inc., a portfolio company of '
                                             'Example Partners, for cash consideration of $253 million',
                           'invalidation': 'The price is read as too low.'} for item in batch]}, N.MODEL
    result = stage(tmp_path, paths, ask=ask, fetch_body=lambda *a, **k: (body, 'Verified publisher'))
    assert result['status'] == 'READY'
    assert {row['evidence_quote'] for row in result['calls']} == {
        'sell its legacy unit (Small and Medium-Sized Business and Consumer) to Acme, Inc., a portfolio '
        'company of Example Partners, for cash consideration of $253 million'}
    assert all(row['evidence_quote'] in body for row in result['calls'])
