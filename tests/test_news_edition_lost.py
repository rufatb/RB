"""Day-159b (2026-12-08): Part 6 asked about two releases and lost CP.TO's answer
after its retry. Re-asked five times later, every answer validated, and the
edition had kept neither the reply nor the check that refused it (12-07's OTEX.TO
went the same way). The edition now records, for each id still without a valid
answer, every attempt and the first check that refused it. Validation, the
edition's labels and the export's calls are unchanged."""
import dda_desk
import news_desk as N
import news_edition as edition
from test_news_edition import NOW, archives, complete_press, complete_wire, stage

# FMP's copy of CPKC's 16:45 release, as the edition read it on 12-08 (its opening).
TEXT = ('CALGARY, AB, Dec. 7, 2026 /PRNewswire/ -- Canadian Pacific Kansas City (TSX: CP) (NYSE: CP) '
        '(CPKC) today said that it has reached 25 new tentative collective bargaining agreements with '
        'various unions in the United States. Tentative five-year agreements have been reached with the '
        'Brotherhood of Maintenance of Way Employes (BMWED), the Brotherhood of Railroad Signalmen (BRS) '
        'and the International Association of Machinists and Aerospace Workers (IAMAW).')
QUOTE = 'reached 25 new tentative collective bargaining agreements with various unions in the United States'
TITLE = 'CPKC reaches 25 tentative collective bargaining agreements in the U.S.'


def item(ticker='CP.TO'):
    return {'id': f'2026-12-08:{ticker}', 'ticker': ticker,
            'releases': [{'at': '2026-12-07 16:45 ET', 'title': TITLE, 'text': TEXT}]}


def good(it, **over):
    row = {'id': it['id'], 'ticker': it['ticker'], 'side': 'LONG', 'confidence': 0.6, 'material': True,
           'reason': 'Labour risk falls.', 'evidence_quote': QUOTE,
           'invalidation': 'The agreements are not ratified.'}
    row.update(over)
    return row


def test_each_refusal_is_named_by_the_first_check_that_failed():
    cases = [({'side': 'NEUTRAL'}, 'invalid side'),
             ({'confidence': 0.45}, 'confidence outside 0.5-1'),
             ({'ticker': 'CP'}, 'ticker does not match'),
             ({'material': 'true'}, 'material is not true or false'),
             ({'reason': ''}, 'no reason'),
             ({'invalidation': ' '}, 'no invalidation'),
             ({'evidence_quote': 'CPKC'}, 'quote length outside 16-180'),
             ({'evidence_quote': QUOTE + '. ' + TEXT[:120]}, 'quote length outside 16-180'),
             ({'evidence_quote': TITLE}, 'quote not in the issuer text'),
             ({'evidence_quote': 'reached 25 new tentative agreements with various unions'},
              'quote not in the issuer text')]
    for over, why in cases:
        it = item()
        reply = {'calls': [good(it, **over)]}
        assert edition.validate(reply, [it]) == {}, over          # the refusal itself is unchanged
        assert edition.rejections(reply, [it], {})[it['id']]['why'] == why, over
    # the model's own side, confidence and quote are kept beside the reason
    it = item()
    lost = edition.rejections({'calls': [good(it, evidence_quote=TITLE)]}, [it], {})[it['id']]
    assert lost == {'why': 'quote not in the issuer text', 'side': 'LONG', 'confidence': 0.6, 'quote': TITLE}


def test_a_reply_that_leaves_the_id_out_or_answers_it_twice_is_named_and_a_valid_answer_never_is():
    cp, stn = item(), item('STN.TO')
    reply = {'calls': [good(stn)]}
    valid = edition.validate(reply, [cp, stn])
    assert set(valid) == {stn['id']}
    assert edition.rejections(reply, [cp, stn], valid) == {cp['id']: {'why': 'not answered'}}
    twice = {'calls': [good(cp), good(cp, confidence=0.7)]}
    assert edition.rejections(twice, [cp], edition.validate(twice, [cp]))[cp['id']]['why'] == 'answered twice'
    assert edition.rejections({'answer': []}, [cp], {}) == {cp['id']: {'why': 'no calls list'}}
    fine = {'calls': [good(cp)]}
    assert edition.rejections(fine, [cp], edition.validate(fine, [cp])) == {}


def events():
    rows = {t: {'published_at': '2026-12-07T16:45:00-05:00', 'title': TITLE, 'url': f'https://x.test/{t}'}
            for t in ('CP.TO', 'STN.TO')}
    evs = [{'id': f'2026-12-08:{t}', 'ticker': t, 'releases': [rows[t]]} for t in sorted(rows)]
    return evs, {row['url']: TEXT for row in rows.values()}


def test_answer_keeps_every_attempt_of_an_id_still_lost_and_none_of_one_answered_on_its_retry():
    evs, texts = events()
    asked = []

    def ask(batch, **kwargs):
        asked.append([b['id'] for b in batch])
        if len(asked) == 1:            # the batch: CP refused for its confidence, STN answered
            return {'calls': [good(batch[0], confidence=0.45), good(batch[1])]}, N.MODEL
        return {'calls': [good(batch[0], evidence_quote=TITLE)]}, N.MODEL   # the retry, alone

    calls, receipt, lost = edition.answer(evs, texts, ask=ask, remaining=lambda: 100, clock=lambda: NOW)
    assert asked == [['2026-12-08:CP.TO', '2026-12-08:STN.TO'], ['2026-12-08:CP.TO']]
    assert set(calls) == {'2026-12-08:STN.TO'} and receipt == {'valid_responses': 1}
    assert lost == {'2026-12-08:CP.TO': [
        {'attempt': 1, 'why': 'confidence outside 0.5-1', 'side': 'LONG', 'confidence': 0.45, 'quote': QUOTE},
        {'attempt': 2, 'why': 'quote not in the issuer text', 'side': 'LONG', 'confidence': 0.6, 'quote': TITLE}]}

    # answered on its retry: nothing is kept
    asked.clear()

    def retry_works(batch, **kwargs):
        asked.append(1)
        return {'calls': [good(b, confidence=0.45 if len(asked) == 1 else 0.6) for b in batch]}, N.MODEL

    calls, receipt, lost = edition.answer(evs, texts, ask=retry_works, remaining=lambda: 100, clock=lambda: NOW)
    assert set(calls) == {'2026-12-08:CP.TO', '2026-12-08:STN.TO'} and lost == {}

    # a failed request and an answer from another model are named too
    def failing(batch, **kwargs):
        raise RuntimeError('down')

    calls, receipt, lost = edition.answer(evs[:1], texts, ask=failing, remaining=lambda: 100, clock=lambda: NOW)
    assert calls == {} and receipt == {'RuntimeError': 2, 'valid_responses': 0}
    assert lost == {'2026-12-08:CP.TO': [{'attempt': 1, 'why': 'request failed: RuntimeError'},
                                         {'attempt': 2, 'why': 'request failed: RuntimeError'}]}
    other = lambda batch, **kwargs: ({'calls': [good(b) for b in batch]}, 'deepseek-flash')
    _, _, lost = edition.answer(evs[:1], texts, ask=other, remaining=lambda: 100, clock=lambda: NOW)
    assert lost['2026-12-08:CP.TO'][0] == {'attempt': 1, 'why': 'answered by another model (deepseek-flash)'}


def test_the_sealed_edition_records_the_lost_id_and_its_labels_and_export_are_unchanged(tmp_path):
    paths = archives(tmp_path)
    complete_wire(tmp_path)
    complete_press(tmp_path)

    def ask(batch, **kwargs):
        rows = [{'id': b['id'], 'ticker': b['ticker'], 'side': 'LONG', 'material': True,
                 'confidence': 0.4 if b['ticker'] == 'CU.TO' else 0.65, 'reason': 'Financing terms changed.',
                 'evidence_quote': 'a material change to committed financing terms',
                 'invalidation': 'The new terms are withdrawn.'} for b in batch]
        return {'calls': rows}, N.MODEL

    result = stage(tmp_path, paths, ask=ask)
    assert result['status'] == 'PARTIAL' and result['reason'] == 'incomplete DeepSeek responses'
    assert [row['ticker'] for row in result['featured']] == ['MX.TO']
    assert result['problems'] == {'valid_responses': 1}
    assert result['lost'] == {f'{NOW.date()}:CU.TO': [
        {'attempt': 1, 'why': 'confidence outside 0.5-1', 'side': 'LONG', 'confidence': 0.4,
         'quote': 'a material change to committed financing terms'},
        {'attempt': 2, 'why': 'confidence outside 0.5-1', 'side': 'LONG', 'confidence': 0.4,
         'quote': 'a material change to committed financing terms'}]}
    assert edition.stage_summary(result)['lost'] == {
        f'{NOW.date()}:CU.TO': ['confidence outside 0.5-1', 'confidence outside 0.5-1']}
    public = dda_desk.public_news(result, NOW.date().isoformat())
    assert 'lost' not in public and [row['ticker'] for row in public['calls']] == ['MX.TO']
    assert 'lost' not in '\n'.join(edition.edition_lines(result))


def test_an_edition_from_before_summarizes_as_it_did():
    before = {'edition_id': 'e', 'status': 'PARTIAL', 'candidates': 19, 'answered': 5,
              'reason': 'issuer body unavailable, incomplete DeepSeek responses', 'problems': {'valid_responses': 5}}
    assert edition.stage_summary(before) == {key: before[key] for key in
                                             ('edition_id', 'status', 'candidates', 'answered', 'reason')}
    assert 'lost' not in edition.stage_summary({**before, 'lost': {}})
