#!/usr/bin/env python3
"""
tools/check_release_claims.py

Read tools/release_claims.json and verify every claim for a given
version against the current repository state.

It runs in the release gate, against the tree about to be tagged, and in CI (version-and-hygiene.yml, on Windows with
core.autocrlf) for the version in VERSION.

A released version's claims are a release-time snapshot (v1.10.0). Once tag v<VERSION> exists and HEAD is not that tag's
commit, the version's claims are checked against the tagged tree, in a temporary `git worktree` of the tag, not against
HEAD: later work may legitimately change a file a released claim pins (v1.10.0's A1 changed six of v1.9.7's), and that is
not a failure of the release. With no such tag (an unreleased version: the release gate runs before the tag exists) or with
HEAD at the tag, the working tree is checked, as before. `--head` forces the working tree. The "doc-facts" list is always
checked against the working tree: it must hold for every tree. The output names the tree checked.

Each claim is one of:

  {"file": "path"}                     — path must exist
  {"file": "path", "contains": "text"} — path must exist and include text
  {"file": "path", "absent": "text"}   — path must exist and must not include text

`contains` and `absent` may be combined in one claim. Any other key is an error: a misspelled key
must not silently weaken a claim. A missing path fails every claim shape.

The manifest holds one list of claims per released version, checked only for the version named on the
command line, and a "doc-facts" list checked on every run. Put a claim in "doc-facts" when it must stay
true for every release (an absence claim, a structural marker); put it in a version entry when it
describes that release.

Usage:
    python3 tools/check_release_claims.py 1.7.3
    python3 tools/check_release_claims.py 1.7.3 --list
    python3 tools/check_release_claims.py 1.7.3 --json
    python3 tools/check_release_claims.py --audit

Exit codes:
    0  all claims verified
    1  at least one claim failed
    2  fatal (manifest missing, version not in manifest, malformed entry)
       A claim that is malformed or has an unknown key FAILS (exit 1); it is not fatal.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = PROJECT_ROOT / "tools" / "release_claims.json"
ALLOWED_KEYS = {"file", "contains", "absent"}
DOC_FACTS_KEY = "doc-facts"


class FatalError(SystemExit):
    def __init__(self, message: str, code: int = 2) -> None:
        print(f"error: {message}", file=sys.stderr)
        super().__init__(code)


def load_manifest() -> dict:
    if not MANIFEST.exists():
        raise FatalError(f"manifest not found: {MANIFEST}")
    try:
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise FatalError(f"{MANIFEST}: invalid JSON: {exc}") from exc


def _git(*args: str) -> str | None:
    """git's stdout in PROJECT_ROOT, or None if git is missing or the command fails."""
    try:
        r = subprocess.run(["git", "-C", str(PROJECT_ROOT), *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def released_commit(version: str) -> str | None:
    """The commit of tag v<version> when it exists and HEAD is not that commit; else None (check the working tree)."""
    tagged = _git("rev-parse", "--verify", "--quiet", f"refs/tags/v{version}^{{commit}}")
    if not tagged:
        return None
    head = _git("rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    return None if tagged == head else tagged


@contextlib.contextmanager
def tagged_tree(commit: str):
    """A temporary, detached worktree of `commit`, removed afterwards. A worktree, not `git show`, so the files are
    checked out as the platform checks them out (core.autocrlf on the Windows CI job)."""
    parent = Path(tempfile.mkdtemp(prefix="release-claims-"))
    path = parent / "tree"
    if _git("worktree", "add", "--detach", "--quiet", str(path), commit) is None:
        shutil.rmtree(parent, ignore_errors=True)
        raise FatalError(f"cannot check out {commit[:12]} into a temporary worktree")
    try:
        yield path
    finally:
        _git("worktree", "remove", "--force", str(path))
        shutil.rmtree(parent, ignore_errors=True)
        _git("worktree", "prune")


def check_claim(claim: dict, root: Path | None = None) -> tuple[bool, str]:
    root = PROJECT_ROOT if root is None else root
    if "file" not in claim:
        return False, "claim has no 'file' key"
    unknown = sorted(set(claim) - ALLOWED_KEYS)
    if unknown:
        return False, (f"{claim['file']}: unknown claim key(s) {unknown}; "
                       f"allowed: contains, absent")
    path = root / claim["file"]
    if not path.exists():
        # A claim cannot be verified against a missing file. An absent-only claim on a
        # missing file must not pass: renaming the file would silence every absence claim on it.
        return False, f"missing file: {claim['file']}"
    if "contains" not in claim and "absent" not in claim:
        # An existence claim never reads the file: Parquet and other binary artifacts are legitimate subjects.
        return True, f"{claim['file']} exists"
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return False, (f"{claim['file']} is not UTF-8 text; a contains/absent claim cannot be checked against it")
    except OSError as exc:
        return False, f"{claim['file']} cannot be read: {exc}"
    notes = []
    if "contains" in claim:
        needle = claim["contains"]
        if needle not in text:
            return False, f"{claim['file']} does not contain {needle!r}"
        notes.append(f"contains {needle!r}")
    if "absent" in claim:
        needle = claim["absent"]
        if needle in text:
            return False, f"{claim['file']} contains {needle!r}, which must be absent"
        notes.append(f"does not contain {needle!r}")
    if not notes:
        return True, f"{claim['file']} exists"
    return True, f"{claim['file']} " + " and ".join(notes)


def run_audit() -> int:
    """
    Iterate every manifest entry and check its claims against the
    current tree.

    Version-string claims (VERSION contains 'X.Y.Z') will fail for
    entries whose version has already been superseded. That is
    expected; the audit reports per-entry pass counts so a
    maintainer can see which entries are current.

    Exit code is 0 if every claim in every entry passes; 1 if any
    fail. Diagnostic tool — not a gate.
    """
    manifest = load_manifest()
    versions = sorted(k for k in manifest if not k.startswith("_"))

    if not versions:
        print("error: manifest has no version entries", file=sys.stderr)
        return 2

    print("=" * 60)
    print("  release claims — audit")
    print("=" * 60)

    overall_fail = 0
    for version in versions:
        claims = manifest[version]
        fails = 0
        for claim in claims:
            ok, _ = check_claim(claim)
            if not ok:
                fails += 1
        status = "OK" if fails == 0 else f"{fails} fail"
        print(f"  {version}: {len(claims) - fails}/{len(claims)} pass  [{status}]")
        overall_fail += fails

    print("=" * 60)
    if overall_fail:
        print(f"  {overall_fail} claim(s) failing across {len(versions)} entries")
    else:
        print("  all claims pass")
    print("=" * 60)

    return 1 if overall_fail else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="check_release_claims")
    p.add_argument(
        "version", nargs="?", default=None,
        help="Version to check. Required unless --audit is used.",
    )
    p.add_argument(
        "--list", action="store_true",
        help="Print claims without checking (requires version).",
    )
    p.add_argument(
        "--json", action="store_true",
        help="Machine-readable output (requires version).",
    )
    p.add_argument(
        "--audit", action="store_true",
        help="Check every manifest entry against the current tree.",
    )
    p.add_argument(
        "--head", action="store_true",
        help="Check the working tree even if tag v<version> exists (default: a released version is checked at its tag).",
    )
    args = p.parse_args(argv)

    # --audit takes precedence; version is ignored.
    if args.audit:
        return run_audit()

    if args.version is None:
        raise FatalError("version argument is required (or use --audit)")

    manifest = load_manifest()
    claims = manifest.get(args.version)
    if claims is None:
        raise FatalError(
            f"no claims for version {args.version} in {MANIFEST.name}. "
            f"Every release must have a manifest entry."
        )
    if not isinstance(claims, list):
        raise FatalError(f"claims for {args.version} is not a list")

    results = []
    doc_facts = manifest.get(DOC_FACTS_KEY, [])
    if not isinstance(doc_facts, list):
        raise FatalError(f"{DOC_FACTS_KEY!r} is not a list")
    commit = None if args.head else released_commit(args.version)
    checked = f"tag v{args.version} ({commit[:12]})" if commit else "the working tree"

    def run(section: str, items: list, root: Path | None) -> None:
        prefix = "" if section == args.version else f"[{section}] "
        for claim in items:
            if not isinstance(claim, dict):
                results.append((False, f"{prefix}not an object: {claim!r}"))
                continue
            ok, detail = check_claim(claim, root)
            results.append((ok, prefix + detail))

    if commit:
        with tagged_tree(commit) as root:
            run(args.version, claims, root)
    else:
        run(args.version, claims, None)
    run(DOC_FACTS_KEY, doc_facts, None)

    if args.json:
        print(json.dumps({
            "version": args.version,
            "checked": checked,
            "total": len(results),
            "passed": sum(1 for ok, _ in results if ok),
            "failed": sum(1 for ok, _ in results if not ok),
            "results": [{"ok": ok, "detail": d} for ok, d in results],
        }, indent=2))
    elif args.list:
        for _, detail in results:
            print(detail)
    else:
        rule = "=" * 60
        print(rule)
        print(f"  release claims — v{args.version}")
        print(f"  checked against {checked}; doc-facts against the working tree")
        print(rule)
        for ok, detail in results:
            marker = "OK  " if ok else "FAIL"
            print(f"  [{marker}] {detail}")
        print(rule)
        failed = [d for ok, d in results if not ok]
        if failed:
            print(f"  {len(failed)} claim(s) failed")
        else:
            print(f"  all {len(results)} claim(s) verified")

    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except FatalError as exc:
        sys.exit(exc.code)
