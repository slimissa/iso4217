"""tools/http_retry.py: the retry policy of the ISO 3166 source fetch (2.0.2 M3, the owner's decision D1).

Driven with a fake opener, sleep, clock and jitter: no network. tools/vendor_iso3166.py's own fetch tests cover the
mapping to its exit codes (404 -> 2, unreachable -> 3).
"""
from __future__ import annotations

import io
import sys
import urllib.error
from datetime import datetime, timezone
from email.message import Message
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools import http_retry as h  # noqa: E402
from tools import vendor_iso3166 as v  # noqa: E402

URL = "https://example.invalid/iso3166.json"


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _http(code, reason="x", retry_after=None):
    headers = Message()
    if retry_after is not None:
        headers["Retry-After"] = retry_after
    return urllib.error.HTTPError(URL, code, reason, headers, None)


class Fake:
    """An opener that plays a script of outcomes, and a clock that the fake sleep advances."""

    def __init__(self, *script):
        self.script, self.calls, self.sleeps, self.now, self.logs, self.timeouts = list(script), 0, [], 0.0, [], []

    def opener(self, req, timeout=None):
        self.calls += 1
        self.timeouts.append(timeout)
        step = self.script.pop(0) if self.script else self.script_last
        if isinstance(step, BaseException):
            raise step
        return _Resp(step)

    script_last = urllib.error.URLError("down")

    def sleep(self, s):
        self.sleeps.append(s)
        self.now += s

    def fetch(self, **kw):
        return h.fetch(URL, user_agent="t", opener=self.opener, sleep=self.sleep, clock=lambda: self.now,
                       jitter=lambda: 0.5, log=self.logs.append, **kw)


def test_503_then_success_passes_and_logs_each_attempt():
    f = Fake(_http(503, "Backend.max_conn reached"), b"payload")
    assert f.fetch() == b"payload"
    assert f.calls == 2 and f.sleeps == [2.0]
    assert f.logs == ["  fetch attempt 1/6: HTTP 503 Backend.max_conn reached; retrying in 2.0s",
                      "  fetch attempt 2/6: OK"]


def test_a_404_fails_at_once():
    f = Fake(_http(404, "Not Found"), b"never")
    with pytest.raises(h.FetchNotFound):
        f.fetch()
    assert f.calls == 1 and f.sleeps == []


@pytest.mark.parametrize("code", [400, 401, 403, 410, 451])
def test_other_4xx_are_unreachable_at_once(code):
    f = Fake(_http(code), b"never")
    with pytest.raises(h.FetchUnreachable, match="not retried"):
        f.fetch()
    assert f.calls == 1


@pytest.mark.parametrize("failure", [_http(500), _http(502), _http(503), _http(504), _http(429),
                                     urllib.error.URLError("refused"), TimeoutError("timed out"),
                                     ConnectionResetError("reset")])
def test_retryable_failures_are_retried(failure):
    f = Fake(failure, b"ok")
    assert f.fetch() == b"ok" and f.calls == 2


def test_all_5xx_end_unreachable_after_every_attempt_with_exponential_backoff():
    f = Fake(*[_http(503)] * 10)
    with pytest.raises(h.FetchUnreachable, match="after 6 attempts"):
        f.fetch()
    assert f.calls == h.ATTEMPTS == 6
    assert f.sleeps == [2.0, 4.0, 8.0, 16.0, 30.0]  # jitter 0.5 -> factor 1.0; capped at MAX_DELAY
    assert sum(f.sleeps) < h.BUDGET


def test_at_least_five_attempts_within_about_two_minutes():
    assert h.ATTEMPTS >= 5 and 100 <= h.BUDGET <= 150
    assert all(0.5 * min(h.MAX_DELAY, h.BASE_DELAY * 2 ** (n - 1)) <= h.backoff(n, j)
               < 1.5 * min(h.MAX_DELAY, h.BASE_DELAY * 2 ** (n - 1)) for n in range(1, 6) for j in (0.0, 0.999))
    worst = sum(h.backoff(n, 0.999) for n in range(1, h.ATTEMPTS))
    # The waits alone fit; with every attempt timing out they would not, and the budget is what bounds that case.
    assert worst < h.BUDGET < worst + h.ATTEMPTS * h.TIMEOUT


def test_retry_after_seconds_is_honoured():
    f = Fake(_http(429, "Too Many Requests", retry_after="7"), b"ok")
    assert f.fetch() == b"ok"
    assert f.sleeps == [7.0] and "(Retry-After 7s)" in f.logs[0]


def test_retry_after_as_an_http_date():
    now = datetime(2026, 12, 27, 12, 0, 0, tzinfo=timezone.utc)
    assert h.retry_after_seconds("Sun, 27 Dec 2026 12:00:09 GMT", now=now) == 9.0
    assert h.retry_after_seconds("Sun, 27 Dec 2026 11:00:00 GMT", now=now) == 0.0
    assert h.retry_after_seconds("soon") is None and h.retry_after_seconds(None) is None


def test_a_retry_after_past_the_budget_ends_the_retries():
    f = Fake(_http(503, retry_after="600"), b"never")
    with pytest.raises(h.FetchUnreachable, match="within 120s after 1 attempts"):
        f.fetch()
    assert f.calls == 1 and f.sleeps == []


def test_the_budget_bounds_attempt_timeouts_and_waits():
    f = Fake(*[_http(503)] * 10)
    with pytest.raises(h.FetchUnreachable):
        f.fetch(budget=20.0)
    assert f.now < 20.0 and f.sleeps == [2.0, 4.0, 8.0]  # the next wait (16s) would pass 20s
    assert f.timeouts[0] == 20.0 and f.timeouts[-1] == pytest.approx(20.0 - 14.0)


def test_vendor_iso3166_maps_the_policy_to_its_exit_codes(monkeypatch):
    calls = []

    def urlopen(req, timeout=None):
        calls.append(1)
        raise _http(503, "Backend.max_conn reached")

    monkeypatch.setattr(v.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(v, "_sleep", lambda s: None)
    with pytest.raises(v.CannotRun) as exc:
        v.fetch_source("1.15.10")
    assert exc.value.exit_code == v.EXIT_CANNOT_RUN == 3 and len(calls) == 6
    assert "HTTP 503 Backend.max_conn reached" in str(exc.value)

    calls.clear()
    monkeypatch.setattr(v.urllib.request, "urlopen", lambda req, timeout=None: (calls.append(1), (_ for _ in ()).throw(_http(404)))[1])
    with pytest.raises(v.Fatal) as exc:
        v.fetch_source("0.0.0")
    assert exc.value.exit_code == v.EXIT_FATAL == 2 and len(calls) == 1
    assert v.EXIT_CANNOT_RUN != v.EXIT_MISMATCH
