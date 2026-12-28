#!/usr/bin/env python3
"""Fetch one URL over HTTPS with a bounded retry policy (iso4217 2.0.2 M3, the owner's decision D1).

A run of 2026-12-27 ("Release v2.0.1", job "ISO 3166 snapshot matches its source") failed when raw.githubusercontent.com
answered 503 "Backend.max_conn reached" three times in four seconds; a re-run passed. The comparison of the vendored
ISO 3166 snapshot with its upstream tag stays on every push, so the fetch is made robust instead:

- retried: HTTP 429, every 5xx, timeouts and connection errors;
- not retried: 404 (FetchNotFound, at once: the tag does not exist) and every other 4xx (FetchUnreachable, at once);
- at most ATTEMPTS attempts (6), with exponential backoff (BASE_DELAY * 2**(n-1), capped at MAX_DELAY) and jitter
  (each delay times a factor in [0.5, 1.5)), a Retry-After header (seconds or an HTTP date) lengthening the wait;
- bounded by BUDGET seconds (120) over all attempts and waits: no attempt's timeout and no wait runs past it, and a
  Retry-After longer than what is left ends the retries;
- every failed attempt is logged with its status on stderr.

Every failure that is not a 404 ends in FetchUnreachable ("could not reach the source"); callers keep that apart from
"the content differs". The module only returns bytes: the jitter and the clock decide when to ask, never what is
written, so tools/vendor_iso3166.py stays a pure function of its inputs (its doc-facts claims forbid randomness and
clock reads in that file; they live here). The opener, sleep, clock, jitter and log are parameters so the tests drive
the policy with fakes and no network.
"""
from __future__ import annotations

import email.utils
import random
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Callable

ATTEMPTS = 6
BASE_DELAY = 2.0
MAX_DELAY = 30.0
BUDGET = 120.0
TIMEOUT = 20.0


class FetchNotFound(Exception):
    """The server answered 404: what was asked for does not exist. Never retried."""


class FetchUnreachable(Exception):
    """The source could not be reached: retries exhausted, budget spent, or a non-retryable answer."""


def retryable_status(code: int) -> bool:
    return code == 429 or 500 <= code <= 599


def retry_after_seconds(value: str | None, now: datetime | None = None) -> float | None:
    """Seconds a Retry-After header asks for: a number of seconds or an HTTP date; None when absent or unreadable."""
    if not value:
        return None
    value = value.strip()
    if value.isdigit():
        return float(value)
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return max(0.0, (when - (now or datetime.now(timezone.utc))).total_seconds())


def backoff(attempt: int, jitter: float, base: float = BASE_DELAY, cap: float = MAX_DELAY) -> float:
    """The wait after failed attempt `attempt` (1-based), with `jitter` in [0, 1)."""
    return min(cap, base * 2 ** (attempt - 1)) * (0.5 + jitter)


def fetch(
    url: str,
    *,
    user_agent: str,
    attempts: int = ATTEMPTS,
    timeout: float = TIMEOUT,
    budget: float = BUDGET,
    opener: Callable | None = None,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    jitter: Callable[[], float] = random.random,
    log: Callable[[str], None] | None = None,
) -> bytes:
    """Return the body of `url`, or raise FetchNotFound (404) or FetchUnreachable (everything else that failed)."""
    log = log or (lambda msg: print(msg, file=sys.stderr))
    start = clock()
    last = "no attempt made"
    for n in range(1, attempts + 1):
        left = budget - (clock() - start)
        if left <= 0:
            raise FetchUnreachable(f"could not fetch {url}: the {budget:.0f}s budget ran out after {n - 1} attempts; "
                                   f"last: {last}")
        retry_after = None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": user_agent})
            with (opener or urllib.request.urlopen)(req, timeout=min(timeout, left)) as resp:
                body = resp.read()
            if n > 1:
                log(f"  fetch attempt {n}/{attempts}: OK")
            return body
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise FetchNotFound(f"{url} returned 404") from exc
            last = f"HTTP {exc.code} {exc.reason}"
            if not retryable_status(exc.code):
                log(f"  fetch attempt {n}/{attempts}: {last}; not retried")
                raise FetchUnreachable(f"could not fetch {url}: {last} (not retried)") from exc
            retry_after = retry_after_seconds(exc.headers.get("Retry-After") if exc.headers else None)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = f"{type(exc).__name__}: {getattr(exc, 'reason', exc)}"
        if n == attempts:
            log(f"  fetch attempt {n}/{attempts}: {last}; no attempts left")
            break
        wait = backoff(n, jitter())
        if retry_after is not None:
            wait = max(wait, retry_after)
        left = budget - (clock() - start)
        if wait >= left:
            log(f"  fetch attempt {n}/{attempts}: {last}; the next wait ({wait:.1f}s) would pass the {budget:.0f}s budget")
            raise FetchUnreachable(f"could not fetch {url} within {budget:.0f}s after {n} attempts; last: {last}")
        log(f"  fetch attempt {n}/{attempts}: {last}; retrying in {wait:.1f}s"
            + (f" (Retry-After {retry_after:.0f}s)" if retry_after is not None else ""))
        sleep(wait)
    raise FetchUnreachable(f"could not fetch {url} after {attempts} attempts; last: {last}")
