#!/usr/bin/env python3
"""
tools/vendor_iso3166.py

Vendor ISO 3166's iso3166.json into tools/iso3166_snapshot.json, and prove it
stayed vendored.

The snapshot is a byte-for-byte copy of iso3166.json at a tagged ISO 3166
release. Its vendoring metadata (source_version, vendored_at, vendored_from,
review_by, refresh_cadence, notes) lives in the sibling
tools/iso3166_snapshot.meta.json, so the copy itself is never edited.

The sibling follows QLF Sentinel's client contract CC-2 (2.0.1): its "meta"
object carries source, source_version, vendored_at, refresh_cadence and
review_by. The top-level source, source_version and vendored_at stay, for the
tools and tests that read them there; build_vendored() writes both copies from
one dict, so they cannot drift. refresh_cadence is one of tools/cadence.py's
CADENCE_MONTHS (monthly, quarterly, yearly), and review_by is always
cadence.review_by(vendored_at, refresh_cadence), never set by hand. A meta file
with no refresh_cadence, or one outside that vocabulary, is an error (exit 2);
the first vendoring names one with --refresh-cadence.

Nothing here re-serialises the copy. No serialization setting (key order,
indentation, escaping, newline) can therefore differ between two runs, and no
clock, locale or machine detail enters the bytes that --check compares. The one
file this tool does serialise, the meta file, takes every setting from
serialize_meta() and nowhere else.

Modes:
    python3 tools/vendor_iso3166.py --version 1.6.9 --vendored-at YYYY-MM-DD [--refresh-cadence yearly] [--source PATH]
    python3 tools/vendor_iso3166.py --check [--source PATH]
    python3 tools/vendor_iso3166.py --check --offline
    python3 tools/vendor_iso3166.py --check-upstream [--upstream-url URL]

The source is the ISO 3166 tag vX.Y.Z (tags are immutable), fetched from GitHub
with tools/http_retry.py's policy (2.0.2): up to six attempts within about two minutes, retrying 429, 5xx, timeouts
and connection errors with backoff and jitter, a 404 fatal at once. --source reads a local iso3166.json instead.

--check first checks the stored snapshot_sha256 against the snapshot file, with no network, so a hand-edited
snapshot fails before the tag is fetched. --check --offline stops there: it proves the snapshot is the one the meta file
recorded, and says that it did not compare it with the tag (2.0.0 C0: a test needing DNS failed during an outage). Every
test and mutant control uses it; CI and the release gate run the full --check. Then it calls the same build_vendored() the write path calls. There is no
separate comparison logic: every branch the write path takes, including the one
that preserves hand-set metadata, runs on every invocation. It compares
  1. tools/iso3166_snapshot.json against the snapshot bytes build_vendored() produces
  2. meta.source_version against the source's own meta.version
and fails on either mismatch. The write path records snapshot_sha256, the SHA-256 of the snapshot bytes, in the meta file.

--check-upstream asks a different question: is the vendored release still the latest one? It runs
`git ls-remote --tags` against the ISO 3166 repository (or --upstream-url), takes the highest stable vX.Y.Z tag, and
compares it with source_version in the meta file. It reads no snapshot bytes and writes nothing. It is not a gate step:
it needs the network, and a new upstream tag that changes no data would block a release with nothing to re-vendor.

Two source schemas are known: schema_version "1.0.0" (ISO 3166 v1.6.7 to v1.13.x) and "1.1.0" (v1.14.0 and later). The
1.1.0 change is additive (withdrawn entries gain `alpha_4` and `reservation`, and the withdrawn list gains entries whose
alpha-2 is also active), so the shape checked here is the same for both; only the declared version differs. A further
schema needs an entry in SCHEMAS and a fixture in tests/test_vendor_iso3166.py; a test fails until both exist.

Exit codes:
    0  wrote the snapshot, --check matched (--check --offline: the snapshot_sha256 matched), or --check-upstream found the
       vendored release current
    1  --check found a mismatch (snapshot_sha256, snapshot bytes, or source_version), or --check-upstream found the
       vendored release behind the latest upstream tag (or not an upstream tag at all)
    2  usage or fatal error (unreadable file, invalid JSON, unknown source schema,
       no such tag, version mismatch on write, --check with no valid snapshot_sha256 in the meta file,
       a refresh_cadence missing or outside monthly/quarterly/yearly,
       --offline without --check or with --source,
       --check-upstream with no stable tags upstream or combined with another mode)
    3  could not run: the source could not be reached (retries or the two-minute budget exhausted, or an answer
       that is not retried, such as 403), or the upstream tag list could not be read after three attempts (or git is
       not installed)
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any, Callable

try:  # imported as tools.vendor_iso3166 (the tests) or run as a script from tools/
    from tools import http_retry
    from tools.cadence import CADENCE_MONTHS, review_by as cadence_review_by
except ImportError:  # pragma: no cover - script mode
    import http_retry  # type: ignore[no-redef]
    from cadence import CADENCE_MONTHS, review_by as cadence_review_by

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_REL = "tools/iso3166_snapshot.json"
META_REL = "tools/iso3166_snapshot.meta.json"
UPSTREAM_URL = "https://github.com/slimissa/iso3166.git"

EXIT_OK = 0
EXIT_MISMATCH = 1
EXIT_FATAL = 2
EXIT_CANNOT_RUN = 3

_sleep = time.sleep

DEFAULT_COMMENT = (
    "Vendoring metadata for tools/iso3166_snapshot.json. The snapshot itself stays "
    "byte-for-byte identical to ISO 3166's iso3166.json. Read by "
    "tools/check_snapshot_freshness.py, which looks for `meta.review_by` in this "
    "sibling file. The snapshot itself carries no `meta.review_by`; the vendoring "
    "metadata lives here so the byte-for-byte property is preserved."
)


class Fatal(Exception):
    exit_code = EXIT_FATAL


class CannotRun(Exception):
    exit_code = EXIT_CANNOT_RUN


class VersionMismatch(Exception):
    def __init__(self, expected: str, found: str) -> None:
        super().__init__(f"source meta.version is {found!r}, expected {expected!r}")
        self.expected, self.found = expected, found


# ---------------------------------------------------------------------------
# Source schemas
# ---------------------------------------------------------------------------

def _has_iso3166_shape(doc: Any, schema_version: str) -> bool:
    """The shape this repository reads, declared as `schema_version`: meta.version, countries.active (non-empty, each
    with an alpha_2) and countries.withdrawn (a list)."""
    if not isinstance(doc, dict):
        return False
    meta, countries = doc.get("meta"), doc.get("countries")
    if not isinstance(meta, dict) or not isinstance(meta.get("version"), str):
        return False
    if meta.get("schema_version") != schema_version:
        return False
    if not isinstance(countries, dict):
        return False
    active, withdrawn = countries.get("active"), countries.get("withdrawn")
    if not isinstance(active, list) or not active or not isinstance(withdrawn, list):
        return False
    return all(isinstance(c, dict) and isinstance(c.get("alpha_2"), str) for c in active)


def _is_iso3166_1_6_7_plus(doc: Any) -> bool:
    return _has_iso3166_shape(doc, "1.0.0")


def _is_iso3166_1_14_0_plus(doc: Any) -> bool:
    # Schema 1.1.0 (ISO 3166 v1.14.0): additive. Withdrawn entries carry alpha_4 and reservation, which this repository
    # does not read; GE, BQ, BY, PU and FX join the withdrawn list (GE, BQ and BY are also active, as AI and SK are).
    return _has_iso3166_shape(doc, "1.1.0")


SCHEMAS: dict[str, Callable[[Any], bool]] = {
    "iso3166-1.6.7+": _is_iso3166_1_6_7_plus,
    "iso3166-1.14.0+": _is_iso3166_1_14_0_plus,
}


def detect_schema(doc: Any) -> str:
    for name, matches in SCHEMAS.items():
        if matches(doc):
            return name
    raise Fatal("the source matches no known ISO 3166 schema (known: " + ", ".join(SCHEMAS) + ")")


# ---------------------------------------------------------------------------
# URLs and fetching
# ---------------------------------------------------------------------------

def raw_url(version: str) -> str:
    return f"https://raw.githubusercontent.com/slimissa/iso3166/v{version}/iso3166.json"


def blob_url(version: str) -> str:
    return f"https://github.com/slimissa/iso3166/blob/v{version}/iso3166.json"


def fetch_source(version: str, attempts: int = http_retry.ATTEMPTS, timeout: float = http_retry.TIMEOUT) -> bytes:
    """The tag's iso3166.json, fetched with tools/http_retry.py's policy (2.0.2 M3, the owner's decision D1).

    429, 5xx, timeouts and connection errors are retried with backoff, jitter and Retry-After, within about two
    minutes; a 404 is Fatal at once (no such tag, exit 2); every other failure is CannotRun (exit 3), never a mismatch.
    """
    url = raw_url(version)
    try:
        return http_retry.fetch(url, user_agent="iso4217-vendor-check", attempts=attempts, timeout=timeout,
                                sleep=lambda seconds: _sleep(seconds))
    except http_retry.FetchNotFound as exc:
        raise Fatal(f"no ISO 3166 tag v{version} ({url} returned 404)") from exc
    except http_retry.FetchUnreachable as exc:
        raise CannotRun(str(exc)) from exc


# ---------------------------------------------------------------------------
# Building
# ---------------------------------------------------------------------------

def merge_existing_meta(existing: dict[str, Any] | None, refresh_cadence: str | None = None) -> dict[str, Any]:
    """The preservation branch: carry hand-set vendoring metadata across a re-vendor.

    Preserved verbatim: $comment, source, meta.refresh_cadence, notes. review_by is not preserved: build_vendored()
    derives it from vendored_at and the cadence. `refresh_cadence` (--refresh-cadence) replaces the stored cadence.
    There is no default cadence (2.0.1): a missing one, or one outside CADENCE_MONTHS, raises Fatal.
    """
    preserved = copy.deepcopy(existing) if existing else {}
    meta = preserved.get("meta")
    cadence = refresh_cadence if refresh_cadence is not None else (meta.get("refresh_cadence") if isinstance(meta, dict) else None)
    if cadence is None:
        raise Fatal(f"{META_REL} has no meta.refresh_cadence; name one with --refresh-cadence "
                    f"({', '.join(CADENCE_MONTHS)})")
    if cadence not in CADENCE_MONTHS:
        raise Fatal(f"refresh_cadence {cadence!r} is not one of {', '.join(CADENCE_MONTHS)} (tools/cadence.py)")
    notes = preserved.get("notes")
    return {
        "$comment": preserved.get("$comment", DEFAULT_COMMENT),
        "source": preserved.get("source", "iso3166"),
        "refresh_cadence": cadence,
        "notes": notes if isinstance(notes, list) else [],
    }


def snapshot_sha256(data: bytes) -> str:
    """SHA-256 of the snapshot bytes, as recorded in the meta file."""
    return hashlib.sha256(data).hexdigest()


def build_vendored(
    source_bytes: bytes,
    version: str,
    existing_meta: dict[str, Any] | None,
    vendored_at: str | None,
    refresh_cadence: str | None = None,
) -> tuple[bytes, dict[str, Any]]:
    """Return (snapshot bytes, meta dict) for the ISO 3166 release `version`.

    The write path and --check both call this and nothing else to decide what the
    vendored files should contain. source, source_version and vendored_at are built
    once, in `identity`, and written both at the top level and in "meta" (CC-2).
    """
    try:
        doc = json.loads(source_bytes)
    except ValueError as exc:
        raise Fatal(f"the source is not valid JSON: {exc}") from exc
    detect_schema(doc)
    if doc["meta"]["version"] != version:
        raise VersionMismatch(version, doc["meta"]["version"])
    snapshot_bytes = source_bytes
    kept = merge_existing_meta(existing_meta, refresh_cadence)
    identity = {"source": kept["source"], "source_version": version, "vendored_at": vendored_at}
    cadence = kept["refresh_cadence"]
    final = {
        "$comment": kept["$comment"],
        **identity,
        "vendored_from": blob_url(version),
        "snapshot_sha256": snapshot_sha256(snapshot_bytes),
        "meta": {
            **identity,
            "refresh_cadence": cadence,
            "review_by": cadence_review_by(vendored_at, cadence) if vendored_at else None,
        },
        "notes": kept["notes"],
    }
    return snapshot_bytes, final


def serialize_meta(meta: dict[str, Any]) -> bytes:
    """Every setting that affects the meta file's bytes is named here and nowhere else."""
    return (json.dumps(meta, indent=2, ensure_ascii=False, sort_keys=False) + "\n").encode("utf-8")


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------

def summarize_diff(old: bytes, new: bytes) -> list[str]:
    lines = []
    if old == new:
        return ["no difference"]
    for i, (a, b) in enumerate(zip(old, new)):
        if a != b:
            lines.append(f"first differing byte at offset {i}")
            break
    else:
        lines.append(f"one file is a prefix of the other ({len(old)} vs {len(new)} bytes)")
    try:
        o, n = json.loads(old), json.loads(new)
    except ValueError:
        return lines
    if o == n:
        lines.append("the JSON content is equal; only whitespace or formatting differs")
        return lines
    changed: list[str] = []
    for kind in ("active", "withdrawn"):
        oa = {c.get("alpha_2"): c for c in o.get("countries", {}).get(kind, [])}
        na = {c.get("alpha_2"): c for c in n.get("countries", {}).get(kind, [])}
        for code in sorted(set(oa) | set(na)):
            if oa.get(code) != na.get(code):
                fields = sorted(f for f in set(oa.get(code, {})) | set(na.get(code, {}))
                                if oa.get(code, {}).get(f) != na.get(code, {}).get(f))
                changed.append(f"{kind}/{code}: {', '.join(fields) or 'entry added or removed'}")
    meta_fields = sorted(f for f in set(o.get("meta", {})) | set(n.get("meta", {}))
                         if o.get("meta", {}).get(f) != n.get("meta", {}).get(f))
    if changed:
        lines.append(f"{len(changed)} entr{'y' if len(changed) == 1 else 'ies'} differ: " + "; ".join(changed[:12]))
    if meta_fields:
        lines.append("snapshot meta fields differ: " + ", ".join(meta_fields))
    return lines


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise Fatal(f"cannot read {path}: {exc}") from exc
    except ValueError as exc:
        raise Fatal(f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise Fatal(f"{path} is not a JSON object")
    return data


def _source_bytes(args: argparse.Namespace, version: str) -> bytes:
    if args.source:
        try:
            return Path(args.source).read_bytes()
        except OSError as exc:
            raise Fatal(f"cannot read --source {args.source}: {exc}") from exc
    return fetch_source(version)


def _run_check(args: argparse.Namespace, root: Path) -> int:
    snapshot_path, meta_path = root / SNAPSHOT_REL, root / META_REL
    existing_meta = _read_json(meta_path)
    version = existing_meta.get("source_version")
    if not isinstance(version, str) or not version:
        raise Fatal(f"{META_REL} has no source_version")
    try:
        committed = snapshot_path.read_bytes()
    except OSError as exc:
        raise Fatal(f"cannot read {snapshot_path}: {exc}") from exc
    recorded = existing_meta.get("snapshot_sha256")
    if not isinstance(recorded, str) or not re.fullmatch(r"[0-9a-f]{64}", recorded):
        raise Fatal(f"{META_REL} has no valid snapshot_sha256; re-vendor with: "
                    f"python3 tools/vendor_iso3166.py --version {version} --vendored-at <date>")
    actual = snapshot_sha256(committed)
    if actual != recorded:
        print(f"  MISMATCH: {SNAPSHOT_REL} has SHA-256 {actual}, but {META_REL} snapshot_sha256 is {recorded}",
              file=sys.stderr)
        print(f"  Re-vendor with: python3 tools/vendor_iso3166.py --version {version}", file=sys.stderr)
        return EXIT_MISMATCH
    print(f"  snapshot_sha256 matches ({actual[:12]}...)")
    if args.offline:
        print(f"  offline: not compared with ISO 3166 v{version} (run --check online, or with --source, for that)")
        return EXIT_OK
    source_bytes = _source_bytes(args, version)
    try:
        snapshot_bytes, _meta = build_vendored(source_bytes, version, existing_meta, existing_meta.get("vendored_at"))
    except VersionMismatch as exc:
        print(f"  MISMATCH: {META_REL} source_version is {exc.expected}, "
              f"but the source's meta.version is {exc.found}", file=sys.stderr)
        return EXIT_MISMATCH
    print(f"  source_version {version} == source meta.version {version}")
    if committed != snapshot_bytes:
        print(f"  MISMATCH: {SNAPSHOT_REL} is not byte-identical to ISO 3166 v{version}", file=sys.stderr)
        for line in summarize_diff(committed, snapshot_bytes):
            print(f"    {line}", file=sys.stderr)
        print(f"  Re-vendor with: python3 tools/vendor_iso3166.py --version {version}", file=sys.stderr)
        return EXIT_MISMATCH
    print(f"  {SNAPSHOT_REL}: byte-identical to ISO 3166 v{version} ({len(committed)} bytes)")
    return EXIT_OK


def _run_write(args: argparse.Namespace, root: Path) -> int:
    snapshot_path, meta_path = root / SNAPSHOT_REL, root / META_REL
    version = args.version
    existing_meta = _read_json(meta_path) if meta_path.exists() else None
    old_snapshot = snapshot_path.read_bytes() if snapshot_path.exists() else None
    vendored_at = args.vendored_at
    try:
        date.fromisoformat(vendored_at)
    except ValueError as exc:
        raise Fatal(f"--vendored-at {vendored_at!r} is not an ISO date") from exc
    source_bytes = _source_bytes(args, version)
    try:
        snapshot_bytes, meta = build_vendored(source_bytes, version, existing_meta, vendored_at, args.refresh_cadence)
    except VersionMismatch as exc:
        raise Fatal(str(exc)) from exc
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    # Both files are written beside their targets first and then moved into place, so a failure leaves the old pair.
    tmp_snapshot, tmp_meta = snapshot_path.with_suffix(".json.tmp"), meta_path.with_suffix(".json.tmp")
    tmp_snapshot.write_bytes(snapshot_bytes)
    tmp_meta.write_bytes(serialize_meta(meta))
    tmp_snapshot.replace(snapshot_path)
    tmp_meta.replace(meta_path)
    print(f"  wrote {SNAPSHOT_REL} ({len(snapshot_bytes)} bytes, ISO 3166 v{version})")
    print(f"  wrote {META_REL}")
    if old_snapshot is not None:
        for line in summarize_diff(old_snapshot, snapshot_bytes):
            print(f"    {line}")
    m = meta["meta"]
    print(f"  meta.review_by {m['review_by']} = vendored_at {m['vendored_at']} + 1 {m['refresh_cadence']} period (tools/cadence.py)")
    return EXIT_OK


def _version_tuple(text: str) -> tuple[int, int, int] | None:
    found = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", text)
    return (int(found.group(1)), int(found.group(2)), int(found.group(3))) if found else None


def list_upstream_tags(url: str, attempts: int = 3, timeout: float = 30.0) -> list[tuple[int, int, int]]:
    """Stable vX.Y.Z tags at `url`, via `git ls-remote --tags`. Pre-release and non-version tags are ignored."""
    last = "no output"
    for attempt in range(attempts):
        try:
            done = subprocess.run(["git", "ls-remote", "--tags", url], capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            raise CannotRun("git is not installed; --check-upstream needs it") from exc
        except subprocess.TimeoutExpired:
            last = f"timed out after {timeout:g}s"
        else:
            if done.returncode == 0:
                tags = []
                for line in done.stdout.splitlines():
                    found = re.search(r"refs/tags/v(\d+)\.(\d+)\.(\d+)$", line)
                    if found:
                        tags.append((int(found.group(1)), int(found.group(2)), int(found.group(3))))
                return sorted(set(tags))
            last = (done.stderr.strip().splitlines() or ["git ls-remote failed"])[-1]
        if attempt < attempts - 1:
            _sleep(2 ** attempt)
    raise CannotRun(f"could not list the tags at {url} after {attempts} attempts: {last}")


def _run_check_upstream(args: argparse.Namespace, root: Path) -> int:
    meta = _read_json(root / META_REL)
    version = meta.get("source_version")
    vendored = _version_tuple(version) if isinstance(version, str) else None
    if vendored is None:
        raise Fatal(f"{META_REL} has no source_version of the form X.Y.Z")
    url = args.upstream_url or UPSTREAM_URL
    tags = list_upstream_tags(url)
    if not tags:
        raise Fatal(f"no stable vX.Y.Z tags found at {url}")
    latest = tags[-1]
    latest_text = "v" + ".".join(str(n) for n in latest)
    print(f"  vendored:        v{version}")
    print(f"  upstream latest: {latest_text} ({url})")
    if vendored not in tags:
        print(f"  MISMATCH: v{version} is not a tag at {url}", file=sys.stderr)
        return EXIT_MISMATCH
    if vendored < latest:
        print(f"  BEHIND: the vendored release v{version} is behind upstream {latest_text}", file=sys.stderr)
        print(f"  Re-vendor with: python3 tools/vendor_iso3166.py --version {latest_text[1:]} --vendored-at <date>", file=sys.stderr)
        return EXIT_MISMATCH
    print(f"  current: v{version} is the latest upstream release")
    return EXIT_OK


def main(argv: list[str] | None = None, root: Path | None = None) -> int:
    ap = argparse.ArgumentParser(description="Vendor and verify the ISO 3166 snapshot.")
    ap.add_argument("--check", action="store_true", help="verify the committed snapshot against its source")
    ap.add_argument("--version", help="ISO 3166 release to vendor, for example 1.6.9 (write mode)")
    ap.add_argument("--vendored-at", help="date to record, YYYY-MM-DD (required in write mode; the tool never reads the clock)")
    ap.add_argument("--refresh-cadence", choices=sorted(CADENCE_MONTHS),
                    help="write mode: set meta.refresh_cadence (required when the meta file has none)")
    ap.add_argument("--source", help="read iso3166.json from this path instead of fetching the tag")
    ap.add_argument("--offline", action="store_true",
                    help="with --check: check snapshot_sha256 against the meta file only, with no network")
    ap.add_argument("--check-upstream", action="store_true", help="compare source_version with the latest ISO 3166 tag upstream (network)")
    ap.add_argument("--upstream-url", help="git URL for --check-upstream (default: the ISO 3166 repository on GitHub)")
    ap.add_argument("--root", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    base = Path(args.root) if args.root else (root or PROJECT_ROOT)
    try:
        if args.check_upstream:
            if args.check or args.version or args.vendored_at or args.source or args.offline or args.refresh_cadence:
                raise Fatal("--check-upstream does not combine with --check, --version, --vendored-at, --source or --offline")
            return _run_check_upstream(args, base)
        if args.upstream_url:
            raise Fatal("--upstream-url is only meaningful with --check-upstream")
        if args.offline and not args.check:
            raise Fatal("--offline is only meaningful with --check")
        if args.offline and args.source:
            raise Fatal("--offline skips the source comparison; --source makes it local. Use one or the other")
        if args.check:
            if args.version or args.vendored_at or args.refresh_cadence:
                raise Fatal("--check reads the version from the meta file; --version, --vendored-at and --refresh-cadence "
                            "are write-mode flags")
            return _run_check(args, base)
        if not args.version:
            raise Fatal("write mode needs --version (or use --check)")
        if not args.vendored_at:
            raise Fatal("write mode needs --vendored-at: the tool never reads the clock")
        return _run_write(args, base)
    except (Fatal, CannotRun) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    sys.exit(main())
