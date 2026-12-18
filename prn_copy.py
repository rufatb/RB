"""PR Newswire's copy of a newswire.ca release this host is refused (day-165).

PREREGISTER_day165_unread_results.md, change 1; amendment 5 of
PREREGISTER_day155b_newsdesk_confidence.md.

newswire.ca has refused its release pages to this host since 11-04 (HTTP 403,
a bot challenge, never bypassed), and FMP's press feed holds copies only for
the names that also trade in New York. On 12-18 the trade list's one call,
LONG ENGH.TO, was read from its title alone: Enghouse's results said revenue
and net income fell, and the model never saw them.

PR Newswire (prnewswire.com) is Cision's US site; newswire.ca is its Canadian
one. It carries the same releases at the same minute and under the same slug,
its robots.txt names its news sitemap for crawlers and disallows none of the
pages read here, and its release pages answer an ordinary request.

What it asks, and nothing else on the site:
* the news sitemap's index and its pages, newest first, only until one reaches
  back past the oldest release sought (at most MAX_PAGES, a pause between
  pages); a page that fails ends the reading;
* one GET per matched release page.

Each request once, no retry, a short timeout, inside one run's time budget;
after BREAK_AFTER refusals (HTTP 403 or 429) the run stops asking. A copy found
is cached on disk beside the release bodies, keyed by the newswire.ca address,
so a later read that morning asks nothing.

A copy matches when its slug (the address's last segment less its numeric id)
is the release's and it was published within five minutes of it; its release
body (`newswire._BODY`, the same container as newswire.ca's) must hold at least
MIN_BODY characters. Several matches are tried in order, the same numeric id
first.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import threading
import time
from pathlib import Path

ENABLED = True                 # tests/conftest.py pins it off unless a test is marked day165
BASE = 'https://www.prnewswire.com'
SITEMAP_URL = BASE + '/sitemap-news.xml'
MAX_PAGES = 25
PAUSE = 0.3                    # seconds between sitemap pages
PAGE_TIMEOUT = 8
RELEASE_TIMEOUT = 8
WINDOW = dt.timedelta(minutes=5)
MIN_BODY = 300
BREAK_AFTER = 2                # refusals before a run stops asking
SOURCE = 'prnewswire'          # the ledger's `read_from` name
LABEL = 'Matched PR Newswire copy'

_PAGE = re.compile(r'<loc>\s*(https://www\.prnewswire\.com/sitemap-news\.xml\?page=\d+)\s*</loc>')
_COPY = re.compile(r'https://www\.prnewswire\.com/news-releases/([^/?#\s"<>]+)-(\d+)\.html')
_NEWSWIRE = re.compile(r'https://www\.newswire\.ca/news-releases/([^/?#\s"<>]+)-(\d+)\.html')
_CODE = re.compile(r'[A-Z][A-Z0-9_]*')


def slug(url):
    """(slug, numeric id) of a newswire.ca or PR Newswire release address, or None."""
    for pattern in (_NEWSWIRE, _COPY):
        m = pattern.fullmatch((url or '').strip())
        if m:
            return m.group(1).lower(), m.group(2)
    return None


def _stamp(value):
    try:
        at = dt.datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None
    return at if at.tzinfo else None


def _code(exc):
    text = str(exc)
    return text if isinstance(exc, ValueError) and _CODE.fullmatch(text) else type(exc).__name__


def _get(url, timeout):
    import requests
    import newswire
    r = requests.get(url, headers={'User-Agent': newswire.USER_AGENT}, timeout=timeout,
                     allow_redirects=False)
    if r.status_code != 200:
        raise ValueError(f'PRN_HTTP_{r.status_code}')
    if 'charset' not in (r.headers.get('content-type') or '').lower():
        r.encoding = 'utf-8'
    return r.text


def cache_path(url, cache):
    """Where PR Newswire's copy of the newswire.ca release `url` is kept."""
    return Path(cache) / ('prn-' + hashlib.sha1(url.encode()).hexdigest() + '.json')


def cached(url, cache):
    """(text, copy's address) when this release's copy was found before, else None."""
    path = cache_path(url, cache)
    try:
        saved = json.loads(path.read_text())
        text, copy = saved['text'], saved['url']
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return (text, copy) if isinstance(text, str) and len(text) >= MIN_BODY else None


class Lookup:
    """One run's reading of PR Newswire. The sitemap's pages are read only when a
    release is not cached, and shared by every release asked about; the edition
    prepares its names in parallel, so the reading holds a lock."""

    def __init__(self, *, fetch=None, budget=None, clock=time.monotonic, pause=PAUSE,
                 max_pages=MAX_PAGES):
        self._fetch = fetch or _get
        self._clock = clock
        self._deadline = None if budget is None else clock() + budget
        self._pause = pause
        self._max_pages = max_pages
        self._lock = threading.Lock()
        self._pages = None             # the index's page addresses, read once
        self._next = 0
        self._entries = []             # (slug, id, url, at)
        self._oldest = None
        self.refused = 0
        self.asked = {'index': 0, 'pages': 0, 'releases': 0}
        self.errors = {}               # where a request failed: its code (house rule 1)

    def _ask(self, url, timeout):
        if self.refused >= BREAK_AFTER:
            raise ValueError('PRN_STOPPED_ASKING')
        left = None if self._deadline is None else self._deadline - self._clock()
        if left is not None and left < 1:
            raise ValueError('PRN_BUDGET_SPENT')
        try:
            return self._fetch(url, timeout if left is None else min(timeout, left))
        except Exception as exc:
            code = _code(exc)
            if code in {'PRN_HTTP_403', 'PRN_HTTP_429'}:
                self.refused += 1
            self.errors[url] = code
            raise ValueError(code) from None

    def _reach(self, at):
        """Read sitemap pages, newest first, until one reaches back past `at`
        less the window, the pages run out, or a page fails."""
        if self._pages is None:
            self._pages = []
            self.asked['index'] += 1
            try:
                pages = list(dict.fromkeys(_PAGE.findall(self._ask(SITEMAP_URL, PAGE_TIMEOUT))))
            except ValueError:
                return
            if not pages:
                self.errors[SITEMAP_URL] = 'PRN_NO_SITEMAP_PAGES'
            self._pages = pages[:self._max_pages]
        import newswire
        while (self._oldest is None or self._oldest > at - WINDOW) and self._next < len(self._pages):
            if self._next and self._pause:
                time.sleep(self._pause)
            page = self._pages[self._next]
            self._next += 1
            self.asked['pages'] += 1
            try:
                entries = newswire.parse_sitemap(self._ask(page, PAGE_TIMEOUT))
            except ValueError:
                self._next = len(self._pages)          # a page that fails ends the reading
                return
            for url, when, _title, _tickers, _keywords in entries:
                key = slug(url)
                if key and when is not None and _COPY.fullmatch(url):
                    self._entries.append((key[0], key[1], url, when))
                    self._oldest = when if self._oldest is None else min(self._oldest, when)

    def matches(self, release):
        """PR Newswire's entries for this newswire.ca release, best first."""
        key = slug(release.get('url'))
        at = _stamp(release.get('published_at'))
        if not key or at is None or not _NEWSWIRE.fullmatch(release.get('url') or ''):
            raise ValueError('PRN_NOT_A_NEWSWIRE_RELEASE')
        with self._lock:
            self._reach(at)
            hits = [e for e in self._entries if e[0] == key[0] and abs(e[3] - at) <= WINDOW]
        return sorted(dict.fromkeys(hits), key=lambda e: (e[1] != key[1], abs(e[3] - at), e[2]))

    def text(self, release, cache, *, timeout=None):
        """(text, copy's address): PR Newswire's copy of this newswire.ca release,
        cached on disk, or ValueError naming why there is none. `timeout` caps each
        release page's request (the edition passes what its deadline leaves)."""
        if not ENABLED:
            raise ValueError('PRN_OFF')
        found = cached(release.get('url') or '', cache)
        if found:
            return found
        hits = self.matches(release)
        why = 'PRN_NO_COPY'
        import newswire
        for _slug, _id, url, _at in hits:
            self.asked['releases'] += 1
            try:
                page = self._ask(url, RELEASE_TIMEOUT if timeout is None else min(RELEASE_TIMEOUT, timeout))
            except ValueError as exc:
                why = str(exc)
                if why in {'PRN_STOPPED_ASKING', 'PRN_BUDGET_SPENT'}:
                    break
                continue
            m = newswire._BODY.search(page)
            text = newswire._text(m.group(1)) if m else ''
            if len(text) < MIN_BODY:
                why = 'PRN_BODY_TOO_SHORT' if m else 'PRN_NO_RELEASE_BODY'
                continue
            path = cache_path(release['url'], cache)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(f'{path.name}.{threading.get_ident()}.tmp')
            tmp.write_text(json.dumps({'release': release['url'], 'url': url, 'text': text},
                                      ensure_ascii=False))
            tmp.replace(path)
            return text, url
        raise ValueError(why)


_SHARED = {}
_SHARED_LOCK = threading.Lock()


def shared(budget):
    """One Lookup for this process (the edition's issuer text asks per release,
    from several threads): its budget runs from the first call."""
    with _SHARED_LOCK:
        if 'lookup' not in _SHARED:
            _SHARED['lookup'] = Lookup(budget=budget)
        return _SHARED['lookup']
