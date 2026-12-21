"""v2.0.0 (ADR 0018), patch 02: the tools that walk the registry's sections know the top-level historical_non_iso list.

Before any record moves there, a registry that carries one must validate, and each rule only historical_non_iso has must
fail on its own. tools/enrich_field.py leaves the section alone (its fields are ISO derivations), and tools/sync_wrappers.py
copies the file whole.
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import validate as v  # noqa: E402
from tools import enrich_field as ef  # noqa: E402

REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))

RECORD = {"code": "ZZQ", "numeric": None, "name": "Test Historical Unit", "minor_units": 2, "minor_units_source": None, "symbol": "Z",
          "entity": "Nowhere", "synthetic": False, "iso_equivalent": None,
          "origin": {"text": "a test record", "source": "https://example.org/zzq"},
          "legal_tender_applicable": True, "succession": None,  # 2.0.0 C6: required
          "legal_tender_end": None, "legal_tender_end_source": None, "recheck_date": "2027-06-30",
          "replaced_by": "EUR", "conversion_rate": None, "conversion_rate_source": None,  # 2.0.0 C3: required
          "code_lifetime": {"from": None, "to": None}, "note": "test"}


def _with(*records) -> dict:
    doc = copy.deepcopy(REGISTRY)
    doc["historical_non_iso"] = [copy.deepcopy(r) for r in records]
    return doc


def _codes(doc: dict) -> set[str]:
    errs = v.validate_historical_non_iso(doc.get("historical_non_iso", [])) + v.validate_cross_references(doc)
    errs += v.validate_against_schema(doc, SCHEMA)
    return {e.code for e in errs if e.severity == "error"}


def test_a_well_formed_record_validates():
    assert _codes(_with(RECORD)) == set()


@pytest.mark.parametrize("change, error", [
    ({"iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01"}},
     "HISTORICAL_ISO_CLAIM"),
    ({"note": "see https://www.iso.org/obp/ui/"}, "HISTORICAL_ISO_URL"),
    ({"synthetic": True}, "SYNTHETIC_WITHOUT_EQUIVALENT"),
    ({"iso_equivalent": "MXP"}, "SYNTHETIC_WITHOUT_EQUIVALENT"),
])
def test_each_rule_fails_on_its_own(change, error):
    assert error in _codes(_with({**RECORD, **change}))


def test_a_duplicate_code_fails():
    assert "DUPLICATE_HISTORICAL_CODE" in _codes(_with(RECORD, RECORD))


@pytest.mark.parametrize("code", ["USD", "FRF", "BTC"])
def test_a_code_in_another_section_fails(code):
    assert "HISTORICAL_OVERLAPS_SECTION" in _codes(_with({**RECORD, "code": code}))


def test_a_withdrawn_record_may_be_replaced_by_a_historical_code():
    doc = _with(RECORD, *REGISTRY.get("historical_non_iso", []))
    doc["currencies"]["withdrawn"][0]["replaced_by"] = "ZZQ"
    warn = {e.code for e in v.validate_cross_references(doc)}
    assert "REPLACEMENT_NOT_FOUND" not in warn


@pytest.mark.parametrize("field", sorted(ef.FIELDS))
def test_enrich_field_leaves_the_section_alone(tmp_path, field):
    # Every enrichment is an ISO derivation (classification, numeric reuse, an iso.org source_url, code_lifetime):
    # none applies to a code ISO never listed. A registry with a historical record must check clean in every mode.
    # Since A2 patch 04 the real registry carries the section (6 records since A3, none with a source_url or
    # classification), so a mode that walked it would have something to insert and its --check would fail.
    reg = ROOT / "iso4217.json"
    assert len(json.loads(reg.read_text(encoding="utf-8"))["historical_non_iso"]) == 6
    assert ef.main(["--field", field, "--check", "--registry", str(reg), "--quiet"]) == 0


def test_sync_wrappers_copies_the_file_whole(tmp_path):
    r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "sync_wrappers.py"), "--check"], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    src = (ROOT / "tools" / "sync_wrappers.py").read_text(encoding="utf-8")
    assert '"withdrawn"' not in src  # it copies bytes; it never walks sections


def test_the_validate_cli_counts_the_section():
    stats = v.validate_statistics(_with(RECORD))[1]
    assert stats["historical_non_iso_count"] == 1


def test_update_from_iso_indexes_the_section():
    from tools import update_from_iso as ufi
    index = ufi.build_code_index(_with(RECORD))
    assert index["ZZQ"]["category"] == "historical_non_iso"
