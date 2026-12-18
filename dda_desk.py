#!/usr/bin/env python3
"""Canonical DDA research publication and automatic bounded GitHub hooks.

Existing scheduled commands invoke this module. No brokerage actions or sends.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from dda_protocol import (ET, VERSION, RESEARCH_PROMPT, CHALLENGE_PROMPT, assemble, digest,
                          freeze, public_url, research_payload, stamp, validate_research,
                          validate_challenge, words)

ROOT = Path(__file__).resolve().parent
DEFAULT_BUDGET = 480
RESEARCH_LIMIT = 240
VERIFICATION_LIMIT = 18
CHALLENGE_LIMIT = 180
FINALIZE_RESERVE = 10


def enabled():
    return os.getenv('RB_DDA_ENABLED', '1') == '1'


def read(path):
    if not path.is_file():
        return None
    if path.stat().st_size > 4_000_000:
        raise ValueError('DDA_ARTIFACT_TOO_LARGE')
    value = json.loads(path.read_text(encoding='utf-8'))
    return value if isinstance(value, dict) else None


def first_write(path, data):
    """Publish complete bytes before making the first-write link visible."""
    encoded = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix='.dda-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(handle, 'w', encoding='utf-8') as out:
            out.write(encoded)
            out.flush()
            os.fsync(out.fileno())
        try:
            os.link(temporary, path)
            return True
        except FileExistsError:
            return False
    finally:
        Path(temporary).unlink(missing_ok=True)


def capture(root, now):
    import yaml
    from factor_inputs import build_from_state
    import factor_pool_policy
    staged = build_from_state(root, yaml.safe_load((ROOT/'config.yaml').read_text()), now)
    fmp_receipt = read(root/'fmp_context.json') or {}
    fmp_clock = stamp(fmp_receipt.get('prepared_at'))
    if not fmp_clock or fmp_clock > now or fmp_clock.date() != now.date():
        for candidate in staged.get('candidates', []):
            candidate.pop('fmp', None)
        staged.pop('fmp_events', None)
    else:
        for candidate in staged.get('candidates', []):
            context = candidate.get('fmp') or {}
            if context.get('last_report') == now.date().isoformat():
                context.pop('eps_surprise_pct', None)  # Unknown intraday disclosure time.
    # Use the complete staged pool, not the <=16-name council table. Preserve
    # available issuer summaries which the original desk headline strips out.
    import newswire
    import press_feed
    archived = newswire.read() + press_feed.read()
    by_ticker = {c['ticker']: c for c in staged.get('candidates', [])}
    from factor_news import classify_headline
    for row in archived:
        at = stamp(row.get('published_at'))
        if not at or at > now or now-at > dt.timedelta(hours=72):
            continue
        for ticker in row.get('tickers') or []:
            if ticker not in by_ticker:
                continue
            url = public_url(row.get('url'))
            title = words(row.get('title'), 500)
            if not url or not title:
                continue
            heads = by_ticker[ticker].setdefault('headlines', [])
            metadata = classify_headline(title, url, ticker)
            summary = words(row.get('summary') or row.get('lead'), 1600)
            item = {'title': title, 'source_url': url, 'published_at': at.isoformat(),
                    'evidence_metadata': metadata, 'summary': summary}
            existing = next((h for h in heads if h.get('source_url') == url), None)
            if existing is not None:
                existing['summary'] = summary
            else:
                heads.append(item)
    from dda_source_text import enrich
    source_text = enrich(staged, root, now)
    # A provider response received later cannot be backdated to request start.
    now = dt.datetime.now(ET)
    # The actual prepared universe may be broader than the legacy roster. An
    # incomplete roster remains explicit rather than shrinking the denominator.
    status = read(root/'factor_pool_status.json') or {}
    declaration = staged.get('research_universe') or status.get('research_universe') or {}
    master = read(root/'tsx_universe.json') or {}
    requested = [c.get('ticker') for c in master.get('candidates', []) if isinstance(c, dict)]
    if not requested:
        requested = list(factor_pool_policy.TICKERS)
    requested = sorted({t for t in requested if isinstance(t, str) and t.endswith('.TO')} | set(by_ticker))
    snapshot = freeze(staged, now, requested=requested)
    snapshot['source_text'] = source_text
    unmatched = sum(r['status'] != 'EXPANDED' for r in source_text['receipts'])
    if unmatched:
        snapshot['gaps'].append(f'Longer issuer text not obtained for {unmatched} source checks; archived excerpts retained.')
    snapshot['upstream_coverage'] = {k: status.get(k) for k in ('requested', 'eligible', 'status')}
    snapshot['universe_mode'] = words(declaration.get('mode'), 80)
    snapshot['evidence_digest'] = digest({k: v for k, v in snapshot.items() if k != 'evidence_digest'})
    return snapshot


def _provider_routes(root):
    from prepare_deepseek import load_private_key, load_private_model
    import council
    import jev_opportunities as J
    load_private_key(root)
    load_private_model(root)
    J.load_private_key(root)  # Same OpenRouter key; never include it in payloads.
    def deepseek(prompt, payload, budget):
        from openai import OpenAI
        client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY', ''), base_url='https://api.deepseek.com',
                        timeout=min(85, budget), max_retries=0)
        result = client.chat.completions.create(model=os.getenv('DEEPSEEK_MODEL', 'deepseek-v4-pro'),
            messages=[{'role': 'system', 'content': prompt}, {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}],
            response_format={'type': 'json_object'}, max_tokens=20000,
            extra_body={'thinking': {'type': 'enabled'}, 'reasoning_effort': 'high'})
        if result.choices[0].finish_reason != 'stop':
            raise ValueError('DDA_RESEARCH_TRUNCATED')
        deepseek.last = {'actual_model': result.model, 'reasoning': 'high', 'output_budget': 20000,
                         'usage': result.usage.model_dump() if result.usage else {}}
        return json.loads(result.choices[0].message.content)
    def claude(prompt, payload, budget):
        import research
        key = os.environ.get('OPENROUTER_API_KEY', '')
        if not key:
            raise ValueError('DDA_NO_OPENROUTER_CREDENTIAL')
        post = research.http_post('https://openrouter.ai/api/v1/chat/completions',
                                  {'Authorization': 'Bearer ' + key}, min(75, budget))
        result = post({'model': council.OPENROUTER_CLAUDE, 'max_tokens': 14000,
            'reasoning': {'effort': 'high', 'exclude': True},
            'provider': {'require_parameters': True}, 'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': prompt},
                         {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}]})
        if result['choices'][0].get('finish_reason') != 'stop':
            raise ValueError('DDA_CHALLENGE_TRUNCATED')
        claude.last = {'actual_model': result.get('model'), 'reasoning': 'high', 'output_budget': 14000,
                       'usage': result.get('usage') or {}}
        return research._json_from(result['choices'][0]['message']['content'])
    return [(os.getenv('DEEPSEEK_MODEL', 'deepseek-v4-pro'), deepseek), (council.OPENROUTER_CLAUDE, claude)]


def routes(root, seconds):
    """Isolate network calls so socket activity cannot extend a pass deadline.

    subprocess.run kills and reaps its worker on timeout. Neither provider
    retries, and a timed-out pass is never silently reissued.
    """
    def bounded(index):
        def ask(prompt, payload, budget):
            ask.last = {}
            code = 'DDA_RESEARCH_TIMEOUT' if index == 0 else 'DDA_CHALLENGE_TIMEOUT'
            try:
                result = subprocess.run(
                    [sys.executable, str(Path(__file__).resolve()), '--provider-worker', str(index),
                     '--state-dir', str(Path(root).resolve())],
                    cwd=ROOT, input=json.dumps({'prompt': prompt, 'payload': payload, 'budget': budget}),
                    capture_output=True, text=True, encoding='utf-8', timeout=budget, check=False)
            except subprocess.TimeoutExpired:
                raise ValueError(code) from None
            # Never expose a provider traceback, request headers or stderr.
            if result.returncode or len(result.stdout) > 4_000_000:
                raise ValueError('DDA_PROVIDER_WORKER_FAILED')
            try:
                envelope = json.loads(result.stdout)
                if envelope.get('code'):
                    raise ValueError(envelope['code'])
                ask.last = envelope['metadata']
                return envelope['result']
            except (KeyError, TypeError, json.JSONDecodeError):
                raise ValueError('DDA_PROVIDER_WORKER_RESPONSE_INVALID') from None
        return ask
    return [(name, bounded(i)) for i, (name, _) in enumerate(_provider_routes(root))]


def provider_worker(root, index):
    """Private subprocess protocol: bounded input, sanitized failures, no sends."""
    try:
        raw = sys.stdin.read(4_000_001)
        if len(raw) > 4_000_000:
            raise ValueError('DDA_PROVIDER_INPUT_TOO_LARGE')
        request = json.loads(raw)
        _, ask = _provider_routes(root)[index]
        result = ask(request['prompt'], request['payload'], request['budget'])
        envelope = {'result': result, 'metadata': getattr(ask, 'last', {})}
    except Exception as exc:
        code = str(exc) if isinstance(exc, ValueError) else ''
        envelope = {'code': code if re.fullmatch(r'DDA_[A-Z0-9_]{1,80}', code) else 'DDA_PROVIDER_FAILURE'}
    print(json.dumps(envelope, ensure_ascii=False, allow_nan=False))
    return 0


def stage(root, *, now=None, clock=None, capture_fn=None, askers=None, verify_fn=None,
          budget=DEFAULT_BUDGET, monotonic=None):
    root = Path(root)
    clock = clock or (lambda: dt.datetime.now(ET))
    now = stamp(now or clock())
    if not now or now.time().replace(tzinfo=None) >= dt.time(9, 28):
        raise ValueError('DDA_INSUFFICIENT_PREOPEN_WINDOW')
    final_path = ROOT/'data'/'reviews'/'dda'/(now.date().isoformat()+'.decision.json')
    previous = read(final_path)
    if previous:
        return previous
    runtime = root/'dda'/now.date().isoformat()
    if not first_write(runtime/'research.claim.json', {'started_at': now.isoformat(), 'policy': VERSION}):
        raise ValueError('DDA_RESEARCH_ALREADY_STARTED')
    timer = monotonic or time.monotonic
    effective_budget = min(max(15, budget), DEFAULT_BUDGET,
                           (now.replace(hour=9, minute=29, second=0, microsecond=0)-now).total_seconds())
    deadline = timer() + effective_budget
    snapshot = (capture_fn or capture)(root, now)
    first_write(runtime/'input.json', snapshot)
    route_log, errors, verification = [], [], []
    baseline = None
    remaining = lambda: max(0, deadline-timer())
    research = {'assessments': [], 'cases': []}
    challenge = {'reviews': [], 'ranked_choices': [], 'comparisons': []}
    active_pass, label, name = 'research', 'Full-universe research', None
    started, pass_start, allowance = stamp(clock()), timer(), 0
    try:
        askers = askers or routes(root, effective_budget)
        name, ask = askers[0]
        # Reserve the entire challenge window before starting the screen. The
        # 150-name, high-reasoning response took 182 s on 2026-11-12; the old
        # whole-workflow budget was only 180 s, leaving no review at all.
        allowance = min(RESEARCH_LIMIT, remaining()-VERIFICATION_LIMIT-CHALLENGE_LIMIT-FINALIZE_RESERVE)
        if allowance < 10:
            raise ValueError('DDA_RESEARCH_BUDGET_EXHAUSTED')
        started, pass_start = stamp(clock()), timer()
        result = ask(RESEARCH_PROMPT, research_payload(snapshot), allowance)
        if timer()-pass_start > allowance:
            raise ValueError('DDA_RESEARCH_TIMEOUT')
        research = validate_research(result, snapshot)
        route_log.append({'pass': 'Full-universe research', 'model': name, 'started_at': started.isoformat(),
                          'completed_at': stamp(clock()).isoformat(), 'status': 'complete', 'assessed': len(research['assessments']),
                          'budget_seconds': round(allowance, 3), 'elapsed_seconds': round(timer()-pass_start, 3),
                          **getattr(ask, 'last', {})})
        if research['cases']:
            from dda_verification import verify
            active_pass, label, name = 'verification', 'FMP earnings verification', 'Financial Modeling Prep'
            started, pass_start = stamp(clock()), timer()
            allowance = min(VERIFICATION_LIMIT, remaining()-CHALLENGE_LIMIT-FINALIZE_RESERVE)
            if allowance <= 0:
                raise ValueError('DDA_VERIFICATION_BUDGET_EXHAUSTED')
            verification = (verify_fn or verify)(research['cases'], root, started, seconds=allowance)
            route_log.append({'pass': 'FMP earnings verification', 'model': 'Financial Modeling Prep',
                              'started_at': started.isoformat(), 'completed_at': stamp(clock()).isoformat(),
                              'budget_seconds': round(allowance, 3), 'elapsed_seconds': round(timer()-pass_start, 3),
                              'status': 'complete' if all(v['status'] != 'UNAVAILABLE' for v in verification) else 'partial'})
            # The original council is a labelled comparison, never a privileged
            # winner or a fact. It may not have completed when DDA is challenged.
            try:
                snap = council_snapshot(root, stamp(clock()))
                baseline = snap
            except Exception:
                baseline = None
            active_pass, label = 'challenge', 'Challenge and alternatives comparison'
            name, ask = askers[-1]
            started, pass_start = stamp(clock()), timer()
            allowance = min(CHALLENGE_LIMIT, remaining()-FINALIZE_RESERVE)
            if allowance < 10:
                raise ValueError('DDA_CHALLENGE_BUDGET_EXHAUSTED')
            raw = ask(CHALLENGE_PROMPT, {'cases': research['cases'], 'facts': snapshot['facts'],
                      'verification_context': verification, 'original_council': baseline,
                      'execution_context': snapshot['execution_context'],
                      'all_assessments': research['assessments'],
                      'session': snapshot['session'], 'captured_at': snapshot['captured_at']}, allowance)
            if timer()-pass_start > allowance:
                raise ValueError('DDA_CHALLENGE_TIMEOUT')
            challenge = validate_challenge(raw, research, snapshot)
            route_log.append({'pass': 'Challenge and alternatives comparison', 'model': name,
                              'started_at': started.isoformat(), 'completed_at': stamp(clock()).isoformat(), 'status': 'complete',
                              'budget_seconds': round(allowance, 3), 'elapsed_seconds': round(timer()-pass_start, 3),
                              **getattr(ask, 'last', {})})
    except Exception as exc:
        code = str(exc) if isinstance(exc, ValueError) else ''
        code = code if re.fullmatch(r'DDA_[A-Z0-9_]{1,80}', code) else 'PROVIDER_OR_VALIDATION_FAILURE'
        errors.append({'pass': active_pass, 'error': type(exc).__name__, 'model': name, 'code': code})
        route_log.append({'pass': label, 'model': name, 'started_at': started.isoformat(),
                          'completed_at': stamp(clock()).isoformat(), 'status': 'failed', 'code': code,
                          'budget_seconds': round(max(0, allowance), 3), 'elapsed_seconds': round(timer()-pass_start, 3)})
    decision = assemble(snapshot, research, challenge, clock(), route_log, errors=errors)
    decision['runtime_budget'] = {'version': 1, 'total_seconds': effective_budget,
                                  'research_limit_seconds': RESEARCH_LIMIT, 'verification_limit_seconds': VERIFICATION_LIMIT,
                                  'challenge_reserved_seconds': CHALLENGE_LIMIT, 'finalize_reserved_seconds': FINALIZE_RESERVE}
    decision['verification_context'] = verification
    decision['source_text'] = snapshot.get('source_text')
    decision['original_council'] = baseline
    decision['comparison_note'] = 'Original council was not yet available at the challenge cutoff.' if baseline is None else 'Original council supplied as a comparison, not a vote weight.'
    decision['source_revision'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    decision['id'] = digest({k: v for k, v in decision.items() if k != 'id'})[:24]
    first_write(final_path, decision)
    first_write(runtime/'decision.json', decision)
    return read(final_path)


def council_snapshot(root, now):
    import council
    snap = council.load(root, now)
    if not snap or snap.get('session') != now.date().isoformat() or snap.get('status') not in {'READY', 'NO_CONSENSUS', 'NO_POSITIONS'}:
        return None
    original = council.top_two(snap)
    return {'rule_version': original.get('rule_version'), 'reason': words(original.get('reason')),
            'picks': [{k: p.get(k) for k in ('ticker', 'side', 'reason', 'invalid_at', 'confidence', 'agreement')}
                      for p in original.get('picks', [])]}


def load(root, now):
    data = read(Path(root)/'dda'/now.date().isoformat()/'decision.json')
    if not data or data.get('session') != now.date().isoformat() or data.get('policy') != VERSION:
        return None
    ended = stamp(data.get('completed_at'))
    return data if ended and ended <= now else None


def publish(path, *, runner=subprocess.run, budget=8):
    lock = ROOT/'.rb-state'/'dda-publication.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        lock.mkdir()
    except FileExistsError:
        return {'status': 'NOT_PUBLISHED', 'reason': 'PUBLICATION_BUSY'}
    try:
        return _publish(path, runner=runner, budget=budget)
    finally:
        lock.rmdir()


def _publish(path, *, runner, budget):
    """Only a new dated record, never code, a force-push or a shared-index sweep."""
    relative = Path(path).resolve().relative_to(ROOT.resolve()).as_posix()
    record_pattern = r'data/reviews/dda/\d{4}-\d{2}-\d{2}\.(decision|opening|open-check|report|news-addendum)\.json'
    if not re.fullmatch(record_pattern, relative) or not Path(path).is_file():
        raise ValueError('DDA_PUBLICATION_PATH_REJECTED')
    until = time.monotonic() + budget
    def git(*args):
        left = until-time.monotonic()
        if left <= .1:
            raise TimeoutError('DDA_PUBLICATION_BUDGET')
        return runner(['git', *args], cwd=ROOT, capture_output=True, text=True, timeout=left, check=False)
    try:
        # Never push unreviewed code or unrelated local commits.
        ahead = git('diff', '--name-only', 'origin/main...HEAD')
        if ahead.returncode or any(not re.fullmatch(record_pattern, p)
                                   for p in ahead.stdout.splitlines() if p.strip()):
            return {'status': 'NOT_PUBLISHED', 'reason': 'NON_DDA_COMMITS_AHEAD'}
        # --only commits exactly this new presentation record while preserving
        # unrelated staged work. No automatic merge into a running morning.
        committed = git('cat-file', '-e', 'HEAD:'+relative).returncode == 0
        if not committed:
            if git('add', '--', relative).returncode:
                return {'status': 'NOT_PUBLISHED', 'reason': 'GIT_STAGE_FAILED'}
            if git('commit', '--only', '-m', 'record: DDA presentation '+Path(path).name, '--', relative).returncode:
                return {'status': 'NOT_PUBLISHED', 'reason': 'GIT_COMMIT_FAILED'}
        result = git('push', 'origin', 'HEAD:main')
        return {'status': 'PUBLISHED' if result.returncode == 0 else 'NOT_PUBLISHED',
                'reason': None if result.returncode == 0 else 'GIT_PUSH_FAILED_NO_FORCE'}
    except (subprocess.TimeoutExpired, TimeoutError):
        return {'status': 'NOT_PUBLISHED', 'reason': 'GIT_BUDGET_EXHAUSTED'}



def public_news(news, session):
    operational = bool(news.get('edition_version'))
    rows = news.get('featured') if operational else news.get('calls')
    fields = ('session', 'ticker', 'side', 'arm', 'material', 'confidence', 'invalid_at', 'reason',
              'title', 'url', 'first_at', 'asked_at', 'answered_at', 'model', 'prompt_version',
              'evidence_quote', 'invalidation')
    projection = {
        'status': news.get('status') if isinstance(rows, list) else 'UNAVAILABLE',
        'prompt_version': words(news.get('prompt_version'), 160),
        'calls': [{k: row.get(k) for k in fields} for row in rows[:2 if operational else 1000]
                  if isinstance(row, dict) and row.get('session') == session and row.get('arm') == 'full']
        if isinstance(rows, list) else [],
    }
    if operational:
        projection.update({field: news.get(field) for field in (
            'edition_id', 'edition_version', 'edition', 'parent_edition_id', 'sealed_at',
            'window_start', 'window_end', 'candidates', 'answered', 'reason',
        )})
        import news_desk
        research = (news.get('research') or {}).get('calls')
        # day-163 (owner, 2026-12-16: "those are the only ones that should be in the intelligent
        # capital website"): a section carrying the trade list exports its flagged calls alone as
        # the research calls, in the email's order, and no edition call; the edition's verified
        # reads travel as `verified_reads`, which the website is not asked to show. A section
        # from before exports as it did.
        trade = news.get('trade') if news_desk.is_trade(news) else None
        if trade:
            research = trade.get('calls') if isinstance(trade.get('calls'), list) else []
            projection['verified_reads'], projection['calls'] = projection['calls'], []
        if isinstance(research, list):
            research_fields = ('session', 'ticker', 'side', 'arm', 'material', 'confidence',
                               'reason', 'title', 'url', 'first_at', 'asked_at')
            # day-160 (owner, 2026-12-08): a section carrying the desk's flag marks each call that
            # clears it (`flagged`) and exports the rule with its frozen record (`research_flag`);
            # one from before exports as it did.
            bar = (news.get('research') or {}).get('bar')
            bar = bar if isinstance(bar, dict) and bar.get('version') == news_desk.BAR else None
            projection['research_calls'] = [
                dict({field: row.get(field) for field in research_fields},
                     **({'flagged': news_desk.clears_bar(row, bar)
                         and not news_desk.deal_closed(row.get('title'))} if bar else {}))
                for row in research[:100]
                if isinstance(row, dict) and row.get('session') == session and row.get('arm') == 'full'
            ]
            if bar:
                projection['research_flag'] = {
                    'version': bar['version'], 'rule': 'material and own confidence >= %.2f' % float(bar['confidence']),
                    'forward_from': bar.get('forward_from'), 'record': bar.get('record'),
                    'registration': 'PREREGISTER_day160_newsdesk_bar.md'}
        if trade:
            projection['trade_list'] = {
                'version': trade['version'],
                'rule': 'material and own confidence >= %.2f' % float(trade.get('confidence', news_desk.BAR_CONFIDENCE)),
                'calls': ['%s %s' % (row['side'], row['ticker']) for row in projection.get('research_calls', [])],
                'error': trade.get('error'),
                'note': 'The flagged calls alone: research_calls carries exactly these, and calls is empty.'}
            # day-163e (owner, 2026-12-17): the pair the email marks, as Catalyst highlights it in
            # gold, frozen with the report; a section from before exports as it did
            if news_desk.is_top2(trade):
                top2 = trade['top2']
                projection['trade_list']['top2_by_confidence'] = {
                    'version': top2['version'],
                    'rule': ('with %d or more flagged calls, the two highest own confidences; equal '
                             'confidences in alphabetical ticker order' % news_desk.TOP2_MIN),
                    'calls': ['%s %s' % (c['side'], c['ticker']) for c in top2.get('calls') or []],
                    'flagged': top2.get('flagged'),
                    'tie': top2.get('tie'),
                    'note': 'Display only and not proven: the pair has not beaten the whole list on any test.'}
            # day-165 (owner, 2026-12-18): flagged calls held off the list, a results release
            # the model read without any figure; not in research_calls. A section from before
            # exports as it did.
            if news_desk.is_held(trade):
                held = trade['held']
                projection['trade_list']['held'] = {
                    'version': held['version'], 'rule': held.get('rule'),
                    'calls': ['%s %s' % (c['side'], c['ticker']) for c in held.get('calls') or []],
                    'note': 'Flagged but held off the trade list: not to be shown as calls.'}
    return projection


def bridge(root, stage_name, now=None):
    """Capture existing runtime stages for the platform."""
    now = stamp(now or dt.datetime.now(ET))
    if stage_name == 'opening' and now.time().replace(tzinfo=None) >= dt.time(9, 30):
        raise ValueError('DDA_OPENING_EXPORT_TOO_LATE')
    data = {'schema_version': 1, 'session': now.date().isoformat(), 'exported_at': now.isoformat()}
    if stage_name == 'opening':
        import council
        snap = council.load(root, now)
        if snap.get('session') == data['session'] and snap.get('status') in {'READY', 'NO_CONSENSUS', 'NO_POSITIONS'}:
            original = council.top_two(snap)
            data['opening'] = {'decided_at': snap.get('finished_at') or snap.get('asked_at'),
                'council_status': snap['status'], 'section': {
                'rule_version': original.get('rule_version'), 'reason': original.get('reason'),
                'picks': [{k: p.get(k) for k in ('ticker', 'side', 'reason', 'invalid_at', 'confidence', 'agreement', 'council_vote')}
                          for p in original.get('picks', [])]}}
    elif stage_name == 'open-check':
        plan = read(Path(root)/'flash'/'open_plan.json') or {}
        at = stamp(plan.get('prepared_at'))
        if not at or at > now or plan.get('session') != data['session'] or at.time().replace(tzinfo=None) < dt.time(9, 31):
            raise ValueError('DDA_OPEN_CHECK_CLOCK_REQUIRED')
        fields = ('ticker', 'side', 'verdict', 'price', 'at', 'atr_pct', 'reach', 'open_days', 'decision', 'decision_why')
        data['open_check'] = {'session': plan['session'], 'prepared_at': at.isoformat(),
                              'rows': [{k: row.get(k) for k in fields} for row in plan.get('rows', [])[:20]]}
    elif stage_name == 'news-addendum':
        from news_edition import edition_path
        original = read(edition_path(root, data['session'])) or {}
        late = read(edition_path(root, data['session'], late=True)) or {}
        sealed = stamp(late.get('sealed_at'))
        if (not sealed or sealed > now or late.get('session') != data['session']
                or late.get('status') != 'LATE' or late.get('parent_edition_id') != original.get('edition_id')):
            raise ValueError('DDA_NEWS_ADDENDUM_NOT_AVAILABLE')
        data['news_addendum'] = public_news(late, data['session'])
    elif stage_name == 'report':
        report = read(Path(root)/'latest'/'report.json') or {}
        if report.get('session') != data['session'] or now.time().replace(tzinfo=None) < dt.time(9, 46):
            raise ValueError('DDA_REPORT_CLOCK_REQUIRED')
        data['report'] = {k: report.get(k) for k in ('session', 'generated_at')}
        original = ((report.get('intraday') or {}).get('top_two') or {})
        data['report']['intraday'] = {'top_two': {'rule_version': original.get('rule_version'),
            'reason': words(original.get('reason')), 'picks': [{k: p.get(k) for k in ('ticker', 'side', 'reason', 'invalid_at', 'confidence', 'agreement')}
                for p in original.get('picks', [])]}}
        # Part 6 belongs to the same frozen report as the email. Publish its
        # public inputs now, rather than waiting for the later CSV record push.
        news = (report.get('intraday') or {}).get('news_desk')
        if isinstance(news, dict):
            data['report']['intraday']['news_desk'] = public_news(news, data['session'])
    expected = {'opening': 'opening', 'open-check': 'open_check', 'report': 'report',
                'news-addendum': 'news_addendum'}[stage_name]
    if not data.get(expected):
        raise ValueError('DDA_STAGE_NOT_AVAILABLE')
    path = ROOT/'data'/'reviews'/'dda'/(data['session']+'.'+stage_name+'.json')
    first_write(path, data)
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, default=Path(os.getenv('RB_STATE_DIR', '.rb-state')))
    parser.add_argument('--stage', action='store_true')
    parser.add_argument('--export', choices=('opening', 'open-check', 'report', 'news-addendum'))
    parser.add_argument('--publish', action='store_true')
    parser.add_argument('--budget', type=int, default=DEFAULT_BUDGET)
    parser.add_argument('--provider-worker', type=int, choices=(0, 1), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.provider_worker is not None:
        return provider_worker(args.state_dir, args.provider_worker)
    if not enabled():
        return 0
    try:
        if args.export:
            path = bridge(args.state_dir, args.export)
        else:
            result = stage(args.state_dir, budget=args.budget)
            path = ROOT/'data'/'reviews'/'dda'/(result['session']+'.decision.json')
        result = publish(path) if args.publish else {'status': 'RECORDED', 'path': str(path.relative_to(ROOT))}
        print(json.dumps(result))
        return 0 if result['status'] in {'RECORDED', 'PUBLISHED'} else 2
    except Exception as exc:
        print(json.dumps({'status': 'UNAVAILABLE', 'error': type(exc).__name__,
                          'code': str(exc)[:100] if isinstance(exc, ValueError) and str(exc).startswith('DDA_') else 'DDA_STAGE_FAILED'}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
