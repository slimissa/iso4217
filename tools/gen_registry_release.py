#!/usr/bin/env python3
"""
tools/gen_registry_release.py

Emit registry_release.json: one machine-readable manifest of a release. A
consumer who wants to verify a release reads this file and hashes the files
it lists, instead of discovering them by hand. It is QLF Sentinel's client
contract CC-1: Sentinel recomputes every listed hash at the tag.

Ported in iso4217 2.0.2 (M3) from slimissa/iso3166 tag v1.15.10 (39241a9),
tools/gen_registry_release.py, cross-checked against slimissa/iso10383 tag
v1.1.9 (857cc31), which satisfied CC-1 first. Where the two differ this port
follows iso3166 (format_version, released_at and its stamp, the schema check,
the snapshot pin); the 2.0.2 M3 bundle's SPEC.md records the differences.
What changed for iso4217: the file list (FILES, the owner's decision D2), the
counts (the registry's own sections), the source (SIX's List One, read from
tests/fixtures/six_list_one_facts.json), the vendor (tools/iso3166_snapshot.json,
read from its meta file, D3), the gate count (run_gate_step lines), and no
test counts (this README has no Tests table).

Fields (registry_release.schema.json is the contract):

    registry         "iso4217"
    version          VERSION
    format_version   iso4217.json meta.format_version, else "1.0.0"
    schema_version   the version in schema.json's $id (.../vX.Y.Z/schema.json)
    released         iso4217.json meta.updated: the DATA update date.
                     release.sh sets it to the release day at the bump, so
                     the manifest is a pure function of the tree and --check
                     stays deterministic (a "today" read here would drift at
                     midnight)
    released_at      the TAG date. null in the tagged tree. release.sh stamps
                     it (--stamp-released-at) in the verification-doc
                     commit, after the tag. Write mode keeps a stamped value
                     only when the committed manifest is for the version being
                     written; a manifest for another version (the previous
                     release's stamp) gives null, so the next tagged tree
                     cannot inherit it (iso3166 v1.15.0: there, every tagged tree
                     from v1.12.8 to v1.14.5 carried the previous tag's date).
                     --check ignores the value (it must be null or a valid
                     date); --check --release, a gate step of release.sh,
                     requires null
    commit           null, by design: the file ships in the release commit
                     and cannot contain that commit's SHA
    tag              "v<version>"
    tag_object       null, same reason
    distribution     "source-only"
    source           {name, snapshot, sha256}: the source and published date of
                     SIX's List One, from tests/fixtures/six_list_one_facts.json;
                     sha256 null (the XML is not committed)
    files            the 19 artifacts of FILES: path, layer, bytes, sha256
    counts           the registry's sections as iso4217.json has them (active,
                     withdrawn, historical_non_iso, non_iso by group), gate
                     steps (scripts/release.sh run_gate_step lines), claims
                     (tools/release_claims.json)
    vendors          the vendored ISO 3166 snapshot: name, version, review_by,
                     source, sha256, read from tools/iso3166_snapshot.meta.json

Checks (write and --check):
    snapshot pin     each vendored snapshot's sibling .meta.json carries a
                     top-level snapshot_sha256 equal to the sha256 of the
                     snapshot's bytes; a missing or different value is DRIFT
                     (exit 1), naming both hashes, and nothing is written
    schema           --check validates the committed registry_release.json
                     against registry_release.schema.json (draft 2020-12,
                     with format checking) before any other check; an
                     invalid file is SCHEMA (exit 1), one line per error

Usage:
    python3 tools/gen_registry_release.py                       # write
    python3 tools/gen_registry_release.py --check --version X.Y.Z
    python3 tools/gen_registry_release.py --check --release --version X.Y.Z
    python3 tools/gen_registry_release.py --stamp-released-at YYYY-MM-DD

--check regenerates in memory and compares byte for byte with the committed
file, and prints the unified diff when they differ. --version X.Y.Z must equal VERSION. --release (with --check) also
requires released_at to be null: the tree about to be tagged carries no
stamp.

Exit codes:
    0  written / the committed file matches.
    1  the committed file differs from the tree, fails the schema, or a
       vendored snapshot differs from its meta's snapshot_sha256.
    2  usage error or a missing or unreadable input.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_NAME = "registry_release.json"

# Every artifact a consumer can download from the tag (the owner's decision D2), in one place: the tests and the
# release harness read this tuple. (path, layer). The layers are this registry's own (docs/LAYERS.md): raw = written by
# hand, never by a tool (iso4217.json, and schema.json, its contract); curated = regenerated from raw by a deterministic
# tool (the exports and the wrapper copies); aggregated = a query over curated. ISO 3166 v1.15.10 uses the same three
# words the other way round for its JSON and its exports, and adds bundled for the wrapper copies; this port keeps the
# meaning docs/LAYERS.md gives them here.
FILES: tuple[tuple[str, str], ...] = (
    ("iso4217.json", "raw"),
    ("schema.json", "raw"),
    ("iso4217.sql", "curated"),
    ("iso4217.postgresql.sql", "curated"),
    ("iso4217.mysql.sql", "curated"),
    ("iso4217.sqlite.sql", "curated"),
    ("iso4217.csv", "curated"),
    ("iso4217.excel.csv", "curated"),
    ("iso4217.european.csv", "curated"),
    ("iso4217.tsv", "curated"),
    ("iso4217.parquet", "curated"),
    ("iso4217.countries.parquet", "curated"),
    ("currencies_by_region.parquet", "aggregated"),
    ("pegs_summary.parquet", "aggregated"),
    ("coverage_timeline.parquet", "aggregated"),
    ("wrappers/python/iso4217.json", "curated"),
    ("wrappers/javascript/iso4217.json", "curated"),
    ("wrappers/go/iso4217.json", "curated"),
    ("wrappers/rust/iso4217.json", "curated"),
)
VENDORS = (("iso3166", "tools/iso3166_snapshot.json"),)
SCHEMA_NAME = "registry_release.schema.json"
LIST_ONE_FACTS = "tests/fixtures/six_list_one_facts.json"


class InputError(Exception):
    pass


def valid_date(value: Any) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def committed_manifest(path: Path) -> dict[str, Any] | None:
    """The committed manifest, or None when absent or not a JSON object."""
    if not path.is_file():
        return None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return doc if isinstance(doc, dict) else None


def _read(root: Path, rel: str) -> bytes:
    p = root / rel
    if not p.is_file():
        raise InputError(f"{rel}: not found")
    return p.read_bytes()


def _json(root: Path, rel: str) -> Any:
    try:
        return json.loads(_read(root, rel).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(f"{rel}: invalid JSON: {exc}") from exc


def gate_count(release_sh: str) -> int:
    """The gate steps of scripts/release.sh: its indented `run_gate_step "..."` lines."""
    return len(re.findall(r'^[ \t]+run_gate_step[ \t]+"', release_sh, re.M))


def _meta_path(rel: str) -> str:
    return rel[:-len(".json")] + ".meta.json"


def snapshot_pin_problems(root: Path) -> list[str]:
    """Each vendored snapshot against its meta's snapshot_sha256."""
    out = []
    for _name, rel in VENDORS:
        meta_rel = _meta_path(rel)
        meta = _json(root, meta_rel)
        actual = hashlib.sha256(_read(root, rel)).hexdigest()
        pinned = meta.get("snapshot_sha256") if isinstance(meta, dict) else None
        if pinned is None:
            out.append(f"{meta_rel}: snapshot_sha256 is missing; {rel} hashes to {actual}")
        elif pinned != actual:
            out.append(f"{meta_rel}: snapshot_sha256 is {pinned}, but {rel} hashes to {actual}")
    return out


def schema_problems(root: Path, doc: Any) -> list[str]:
    """registry_release.json against registry_release.schema.json."""
    try:
        import jsonschema
    except ImportError as exc:
        raise InputError("jsonschema is not installed (pip install -r requirements-ci.txt)") from exc
    schema = _json(root, SCHEMA_NAME)
    validator = jsonschema.Draft202012Validator(
        schema, format_checker=jsonschema.FormatChecker())
    out = []
    for err in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in err.absolute_path) or "(top level)"
        out.append(f"{where}: {err.message}")
    return out


def build(root: Path, version: str) -> dict[str, Any]:
    reg = _json(root, "iso4217.json")
    meta = reg.get("meta", {})
    schema = _json(root, "schema.json")
    m = re.search(r"/v(\d+\.\d+\.\d+)/schema\.json$", str(schema.get("$id", "")))
    if not m:
        raise InputError("schema.json: $id does not end in /vX.Y.Z/schema.json")
    list_one = _json(root, LIST_ONE_FACTS)
    claims = _json(root, "tools/release_claims.json").get(version)
    if claims is None:
        raise InputError(f"tools/release_claims.json: no claims for {version}")

    files = []
    for rel, layer in FILES:
        data = _read(root, rel)
        files.append({"path": rel, "layer": layer, "bytes": len(data),
                      "sha256": hashlib.sha256(data).hexdigest()})

    # D3: every vendor value is read from the snapshot's meta file; snapshot_pin_problems() has already proven its
    # snapshot_sha256 equals the snapshot's bytes.
    vendors = []
    for name, rel in VENDORS:
        vm = _json(root, _meta_path(rel))
        vendors.append({
            "name": name,
            "version": vm.get("source_version"),
            "review_by": (vm.get("meta") or {}).get("review_by"),
            "source": vm.get("source"),
            "path": rel,
            "sha256": vm.get("snapshot_sha256"),
        })

    return {
        "registry": "iso4217",
        "version": version,
        "format_version": meta.get("format_version", "1.0.0"),
        "schema_version": m.group(1),
        "released": meta.get("updated"),
        "released_at": None,
        "commit": None,
        "tag": f"v{version}",
        "tag_object": None,
        "distribution": "source-only",
        "source": {
            "name": list_one.get("source"),
            "snapshot": list_one.get("published"),
            "sha256": None,
        },
        "files": files,
        "counts": {
            "active": len(reg["currencies"]["active"]),
            "withdrawn": len(reg["currencies"]["withdrawn"]),
            "historical_non_iso": len(reg["historical_non_iso"]),
            "non_iso": {group: len(rows) for group, rows in reg["non_iso"].items()},
            "gates": gate_count(_read(root, "scripts/release.sh").decode("utf-8")),
            "claims": len(claims),
        },
        "vendors": vendors,
    }


def render(doc: dict[str, Any]) -> str:
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Emit or check registry_release.json.")
    ap.add_argument("--check", action="store_true",
                    help="Compare an in-memory regeneration with the committed file.")
    ap.add_argument("--stamp-released-at", metavar="YYYY-MM-DD",
                    help="Set released_at (the tag date) in the committed file. "
                         "Used by release.sh after the tag.")
    ap.add_argument("--release", action="store_true",
                    help="With --check: released_at must be null (the tree about to be "
                         "tagged). Used by release.sh's gate.")
    ap.add_argument("--version", metavar="X.Y.Z",
                    help="The version the manifest is for; must equal VERSION.")
    ap.add_argument("--root", type=Path, default=PROJECT_ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    root = args.root.resolve()
    out = root / OUT_NAME
    if args.release and not args.check:
        print("error: --release needs --check", file=sys.stderr)
        return 2

    if args.stamp_released_at is not None:
        if args.check:
            print("error: --stamp-released-at and --check are separate modes",
                  file=sys.stderr)
            return 2
        if not valid_date(args.stamp_released_at):
            print(f"error: {args.stamp_released_at!r} is not a YYYY-MM-DD date",
                  file=sys.stderr)
            return 2
        doc = committed_manifest(out)
        if doc is None or "released_at" not in doc:
            print(f"error: {OUT_NAME}: not found or has no released_at; "
                  "run tools/gen_registry_release.py", file=sys.stderr)
            return 2
        doc["released_at"] = args.stamp_released_at
        out.write_text(render(doc), encoding="utf-8")
        print(f"stamped released_at {args.stamp_released_at}")
        return 0

    try:
        version = _read(root, "VERSION").decode("utf-8").strip()
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            raise InputError(f"VERSION: {version!r} is not x.y.z")
        if args.version is not None and args.version != version:
            print(f"error: --version {args.version} but VERSION is {version}",
                  file=sys.stderr)
            return 2
        if args.check:
            committed = committed_manifest(out)
            if committed is None:
                print(f"error: {OUT_NAME}: not found or not JSON; "
                      "run tools/gen_registry_release.py", file=sys.stderr)
                return 2
            bad = schema_problems(root, committed)
            if bad:
                for line in bad:
                    print(f"SCHEMA: {OUT_NAME}: {line}", file=sys.stderr)
                return 1
        pins = snapshot_pin_problems(root)
        if pins:
            for line in pins:
                print(f"DRIFT: {line}", file=sys.stderr)
            return 1
        doc = build(root, version)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    # released_at is the one field that is not a function of the tree: it is
    # stamped after the tag. --check ignores its value but requires it to be
    # null or a real date, and null with --release. Write mode keeps it only
    # for the same version: a stamp belongs to the release it was made for.
    previous = committed_manifest(out)
    stamped = previous.get("released_at") if previous else None
    if stamped is not None and not valid_date(stamped):
        if args.check:
            print(f"DRIFT: {OUT_NAME}: released_at {stamped!r} is not null or a "
                  "YYYY-MM-DD date", file=sys.stderr)
            return 1
        stamped = None
    if args.check and args.release and stamped is not None:
        print(f"DRIFT: {OUT_NAME}: released_at is {stamped!r}; the tree a release "
              "tags carries null (the stamp goes in the verification-doc commit); "
              "the regeneration writes null once VERSION names the new release", file=sys.stderr)
        return 1
    if not args.check and (previous or {}).get("version") != version:
        stamped = None
    doc["released_at"] = stamped
    text = render(doc)

    if args.check:
        if not out.is_file():
            print(f"error: {OUT_NAME}: not found; run tools/gen_registry_release.py",
                  file=sys.stderr)
            return 2
        committed_text = out.read_text(encoding="utf-8")
        if committed_text != text:
            print(f"DRIFT: {OUT_NAME} does not match the tree; "
                  "run tools/gen_registry_release.py", file=sys.stderr)
            # 2.0.2: the diff itself, committed -> regenerated, so the failing key is named.
            sys.stderr.writelines(difflib.unified_diff(
                committed_text.splitlines(keepends=True), text.splitlines(keepends=True),
                f"{OUT_NAME} (committed)", f"{OUT_NAME} (the tree)", n=2))
            return 1
        print(f"OK: {OUT_NAME} matches the tree ({version})")
        return 0

    out.write_text(text, encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
