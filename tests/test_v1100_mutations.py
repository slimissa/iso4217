"""
v1.10.0 mutation sweep, session A1 (the additive half of ADR 0018): each fix has at least one mutant, and every mutant is
killed by the guard named for it.

Items: a01 the ISO 3166 schema 1.1.0 detector, a02 the v1.14.1 re-vendor, a03 the schema's new optional fields, a04 the List
Three facts, a05 the iso_withdrawn fill, a06 the List Three parity test.

Kinds: "pytest" (a test file, optionally -k) and "shell" (a command run from the copy's root). The machinery is the v1.9.6
and v1.9.7 sweeps': the same project copy, edits in the copy only, an anchor that must match exactly once, and a control
run on the unbroken copy first.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

from test_gate_mutations import pristine, tree  # noqa: F401  (fixtures)

PY = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]


@dataclass(frozen=True)
class Mutant:
    id: str
    fix: str
    defect: str
    edits: tuple[tuple[str, str, str], ...]
    kind: str
    target: str
    expr: str = ""


def M(id, fix, defect, edits, target, expr="", kind="pytest"):
    return Mutant(id, fix, defect, tuple(edits), kind, target, expr)


VENDOR = "tools/vendor_iso3166.py"
VENDOR_T = "tests/test_vendor_iso3166.py"
META = "tools/iso3166_snapshot.meta.json"
AGG = "tools/export_aggregated.py"
AGG_T = "tests/test_export_aggregated.py"
REG = "iso4217.json"
SCHEMA = "schema.json"
SCHEMA_T = "tests/test_adr0018_schema.py"
SIXF = "tools/six_facts.py"
SIXF_T = "tests/test_six_facts.py"
FACTS3 = "tests/fixtures/six_list_three_facts.json"
FILL = "tools/fill_iso_withdrawn.py"
FILL_T = "tests/test_fill_iso_withdrawn.py"
PARITY3 = "tests/test_six_list_three_parity.py"
REL = "scripts/release.sh"

FRF_ISO = '"iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01"},\n        "iso_entries": [\n          {"entity": "ANDORRA", "numeric": "250"'
# Since A2 patch 04, ADF is in the top-level historical_non_iso list (4-space indent).
ADF_DATE = '    "name": "Andorran Franc",\n    "minor_units": 2,\n    "symbol": "F",\n    "entity": "France",\n    "synthetic": false,\n'
MONTH = '"pattern": "^\\\\d{4}-(0[1-9]|1[0-2])$",\n              "description": "First month'

MUTANTS = [
    # -- a01: the ISO 3166 schema 1.1.0 detector ------------------------------------------------------------------------
    M("A01-any-schema-version-accepted", "a01", "the detector no longer checks the declared schema_version",
      [(VENDOR, '    if meta.get("schema_version") != schema_version:\n        return False\n', "")],
      VENDOR_T, "exactly_one or unknown_schema"),
    M("A02-1.1.0-detector-dropped", "a01", "SCHEMAS lists only the 1.0.0 detector again",
      [(VENDOR, '    "iso3166-1.14.0+": _is_iso3166_1_14_0_plus,\n', "")],
      VENDOR_T, "every_known_schema or fixture"),
    M("A03-1.1.0-detector-checks-1.0.0", "a01", "the 1.1.0 detector is a copy of the 1.0.0 one",
      [(VENDOR, 'return _has_iso3166_shape(doc, "1.1.0")', 'return _has_iso3166_shape(doc, "1.0.0")')],
      VENDOR_T, "fixture or committed"),
    # -- a02: the ISO 3166 v1.14.1 re-vendor ------------------------------------------------------------------------------
    M("A04-meta-still-names-1.8.0", "a02", "the meta file names v1.8.0 while the snapshot is v1.14.1",
      [(META, '"source_version": "1.14.1",', '"source_version": "1.8.0",')],
      VENDOR_T, "committed_meta"),
    M("A05-docstring-says-two-again", "a02", "export_aggregated.py's docstring still says the withdrawn list reuses two codes",
      [(AGG, "reuses five live alpha-2 codes", "reuses two live alpha-2 codes")],
      AGG_T, "docstring"),
    M("A06-join-prefers-the-withdrawn-entry", "a02", "the region join resolves GE, BQ, BY (and AI, SK) to the withdrawn entity",
      [(AGG, "        entry = active_index.get(country)\n",
        "        entry = withdrawn_index.get(country) or active_index.get(country)\n")],
      AGG_T, "Vendored"),
    M("A07-region-export-not-regenerated", "a02", "currencies_by_region.parquet is the v1.8.0 build (XCD's subregion null)",
      [("currencies_by_region.parquet", "(binary: rewritten by _apply)", "XCD's Americas subregion set to null")],
      "python3 tools/export_aggregated.py --check", kind="shell"),
    # -- a03: the schema's new optional fields ---------------------------------------------------------------------------
    # A08 since A2: iso_withdrawn is required (schema 1.6.0); the mutant makes it optional again.
    M("A08-iso-withdrawn-optional-again", "a03", "iso_withdrawn is no longer required on withdrawn records",
      [(SCHEMA, '        "code_lifetime",\n        "iso_withdrawn",\n', '        "code_lifetime",\n')],
      SCHEMA_T, ""),
    M("A09-a-day-passes-as-a-month", "a03", "iso_withdrawn.from accepts a trailing day (pattern unanchored at the end)",
      [(SCHEMA, MONTH, MONTH.replace("$", "", 1))],
      SCHEMA_T, "IsoWithdrawn"),
    M("A10-legal-tender-end-without-source", "a03", "a legal_tender_end day validates with no source",
      [(SCHEMA, '      "then": {\n        "required": ["legal_tender_end_source"],\n        "properties": {"legal_tender_end_source": {"type": "string"}}\n      }',
        '      "then": {\n        "properties": {"legal_tender_end_source": {}}\n      }')],
      SCHEMA_T, "LegalTenderEnd"),
    M("A11-historical-record-may-claim-iso", "a03", "a historical_non_iso record accepts iso_withdrawn",
      # Anchored on the required list's last line since A2 lengthened it.
      [(SCHEMA, '                   "conversion_rate", "code_lifetime"],\n      "additionalProperties": false,',
        '                   "conversion_rate", "code_lifetime"],\n      "additionalProperties": true,')],
      SCHEMA_T, "HistoricalNonIso"),
    M("A12-schema-bumped-but-meta-not", "a03", "schema.json says 1.6.0 while iso4217.json's meta.schema_version says 1.5.0",
      [(REG, '    "schema_version": "1.6.0",', '    "schema_version": "1.5.0",')],
      "python3 tools/check_version_consistency.py", kind="shell"),
    # -- a04: the List Three facts ----------------------------------------------------------------------------------------
    M("A13-trailing-whitespace-kept", "a04", "List Three text is not trimmed (BURMA keeps its no-break space)",
      [(SIXF, "return None if value is None else value.rstrip()", "return value")],
      SIXF_T, "three"),
    M("A14-rows-sorted-by-code", "a04", "List Three rows are sorted by code instead of kept in the list's order",
      [(SIXF, '    return {\n        "description": "Facts derived from SIX\'s ISO 4217 List Three',
        '    rows.sort(key=lambda r: r["code"])\n    return {\n        "description": "Facts derived from SIX\'s ISO 4217 List Three')],
      SIXF_T, "three"),
    M("A15-fixture-edited-by-hand", "a04", "the committed List Three fixture is edited (FRF's FRANCE row)",
      [(FACTS3, '"entity": "FRANCE",\n      "text": "2002-03"', '"entity": "FRANCE",\n      "text": "2002-04"')],
      PARITY3, ""),
    # -- a05: the iso_withdrawn fill --------------------------------------------------------------------------------------
    M("A16-year-range-ends-in-january", "a05", "a year range's `to` is January of the last year, not December",
      [(FILL, 'start, end = f"{m.group(1)}-01", f"{m.group(2)}-12"', 'start, end = f"{m.group(1)}-01", f"{m.group(2)}-01"')],
      FILL_T, ""),
    M("A17-earliest-row-taken", "a05", "iso_withdrawn takes the earliest row, not the latest (FRF would read 1999-01)",
      [(FILL, "latest_to = max(span[1] for span, _ in parsed)", "latest_to = min(span[1] for span, _ in parsed)")],
      FILL_T, ""),
    M("A18-hand-edit-of-iso-withdrawn", "a05", "FRF's iso_withdrawn is edited by hand",
      [(REG, FRF_ISO, FRF_ISO.replace('"to": "2002-03"', '"to": "2002-04"'))],
      "python3 tools/fill_iso_withdrawn.py --check", kind="shell"),
    M("A19-missing-numeric-invented", "a05", "a List Three row without a numeric gets 000 instead of null",
      [(FILL, '"numeric": r["numeric"], "text": r["text"]}', '"numeric": r["numeric"] or "000", "text": r["text"]}')],
      FILL_T, ""),
    M("A20-gate-step-dropped", "a05", "release.sh no longer runs fill_iso_withdrawn.py --check",
      [(REL, '    run_gate_step "fill_iso_withdrawn.py --check"   python3 tools/fill_iso_withdrawn.py --check\n', "")],
      "python3 tools/check_audit_table.py", kind="shell"),
    # -- a06: the List Three parity test ----------------------------------------------------------------------------------
    M("A21-iso-claim-on-a-non-list-three-code", "a06", "ADF, which List Three does not list, carries an iso_withdrawn",
      [(REG, ADF_DATE, ADF_DATE.replace('"synthetic": false,\n',
        '"synthetic": false,\n    "iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01"},\n'))],
      PARITY3, ""),
    M("A22-aym-exception-dropped", "a06", "AYM is missing from the registry with no exception",
      [(PARITY3, '    "AYM": ("not_in_registry", MOVES_IN_A2, "2027-03-31"),\n', "")],
      PARITY3, ""),
    M("A23-exception-expired", "a06", "an exception's expiry has passed",
      # Since A2 the exception list shrinks to nothing; the mutant adds an expired one.
      [(PARITY3, '}\n\n# List Three codes that are active in the registry',
        '    "AYM": ("not_in_registry", MOVES_IN_A2, "2026-01-01"),\n}\n\n# List Three codes that are active in the registry')],
      PARITY3, ""),
    M("A24-active-set-grows", "a06", "the active-in-List-Three set names a code List Three does not list",
      [(PARITY3, 'ACTIVE_IN_LIST_THREE = {"EUR", "IDR", "MWK", "PEN", "RON", "SDG", "SZL", "TRY"}',
        'ACTIVE_IN_LIST_THREE = {"EUR", "IDR", "MWK", "PEN", "RON", "SDG", "SZL", "TRY", "USD"}')],
      PARITY3, ""),
    M("A25-a-stale-exception-kept", "a06", "an exception for a code that is in List Three (FRF) is added",
      [(PARITY3, 'EXCEPTIONS = {\n', 'EXCEPTIONS = {\n    "FRF": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),\n')],
      PARITY3, ""),
]

# A07 needs a binary file: put the v1.8.0 build of currencies_by_region.parquet back. It is built in _apply, not by an anchor.
A07_ID = "A07-region-export-not-regenerated"


def _apply(tree_root: Path, m: Mutant) -> None:
    if m.id == A07_ID:
        _put_back_the_v180_region_export(tree_root)
        return
    for rel, old, new in m.edits:
        path = tree_root / rel
        text = path.read_text(encoding="utf-8")
        n = text.count(old)
        assert n == 1, f"{m.id}: the anchor occurs {n} times in {rel} (must be exactly 1): {old[:80]!r}"
        assert old != new
        path.write_text(text.replace(old, new), encoding="utf-8")


def _put_back_the_v180_region_export(tree_root: Path) -> None:
    """Rewrite XCD's Americas row as the v1.8.0 snapshot gave it (subregion null: AI was 'Caribbean' there)."""
    import pyarrow.parquet as pq
    import pyarrow as pa
    path = tree_root / "currencies_by_region.parquet"
    table = pq.read_table(path)
    rows = table.to_pylist()
    hits = [r for r in rows if r["region"] == "Americas" and r["currency_code"] == "XCD"]
    assert len(hits) == 1 and hits[0]["subregion"] == "Latin America and the Caribbean"
    hits[0]["subregion"] = None
    pq.write_table(pa.Table.from_pylist(rows, schema=table.schema), path)


def _run(m: Mutant, root: Path) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("RH_RELEASE_SH", "RH_BUMP_PY")}
    if m.kind == "pytest":
        cmd = PY + [m.target] + (["-k", m.expr] if m.expr else [])
    else:
        cmd = m.target.split()
    if shutil.which(cmd[0]) is None and not Path(cmd[0]).exists():
        pytest.fail(f"{m.id}: {cmd[0]} is not installed (hygiene rule 7)")
    return subprocess.run(cmd, cwd=root, capture_output=True, text=True, env=env, timeout=900)


_controls: dict[tuple, int] = {}


@pytest.mark.parametrize("m", MUTANTS, ids=lambda m: m.id)
def test_every_mutant_is_killed(m: Mutant, pristine, tree):  # noqa: F811
    key = (m.kind, m.target, m.expr)
    if key not in _controls:
        control = _run(m, pristine)
        assert control.returncode == 0, f"{m.id}: the control is red:\n{(control.stdout + control.stderr)[-1500:]}"
        _controls[key] = 0
    _apply(tree, m)
    mutated = _run(m, tree)
    assert mutated.returncode != 0, f"{m.id}: SURVIVED. The guard passes with this defect: {m.defect}"
    if m.kind == "pytest":
        assert mutated.returncode == 1, f"{m.id}: pytest exited {mutated.returncode}:\n{(mutated.stdout + mutated.stderr)[-1200:]}"


def test_every_item_has_a_mutant_and_ids_are_unique():
    ids = [m.id for m in MUTANTS]
    assert len(ids) == len(set(ids))
    assert {m.fix for m in MUTANTS} == {f"a{n:02d}" for n in range(1, 7)}, "items a01 to a06 each need a mutant"


def test_every_target_file_exists():
    root = Path(__file__).resolve().parent.parent
    for m in MUTANTS:
        for rel, _old, _new in m.edits:
            assert (root / rel).is_file(), f"{m.id}: {rel} does not exist"
        if m.kind == "pytest":
            assert (root / m.target).is_file(), f"{m.id}: {m.target} does not exist"
