"""
2.0.0 session C2: "Pinned, quoted, and said once."

One section per patch (patch 01, the toolchain pins, is tests/test_ci_toolchain_pins.py):

  02  recheck_date means "at least one source field of this record is still null" (owner decision P1, ADR 0018
      amendment of 2026-12-13), checked both ways on the data and by tools/validate.py.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
RECHECK = "2027-06-30"

sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402


def _records():
    return list(WITHDRAWN.values()) + list(HISTORICAL.values())


# --- 02: recheck_date covers every unsourced field (owner decision P1) -------------------------------------------------

class TestTheRecheckRule:
    def test_every_record_with_a_recheck_date_has_a_null_source_field(self):
        for r in _records():
            if r["recheck_date"] is not None:
                assert any(r[k] is None for k in validate.source_fields(r)), r["code"]

    def test_every_record_whose_source_fields_are_all_set_has_no_recheck_date(self):
        for r in _records():
            if all(r[k] is not None for k in validate.source_fields(r)):
                assert r["recheck_date"] is None, r["code"]

    def test_every_recheck_date_is_the_batches_deadline(self):
        assert {r["recheck_date"] for r in _records()} - {None} == {RECHECK}

    def test_the_source_fields_are_the_three_kinds(self):
        seen = set()
        for r in _records():
            seen |= set(validate.source_fields(r))
        assert seen == {"legal_tender_end_source", "minor_units_source", "numeric_source"}

    def test_a_null_numeric_source_alone_keeps_a_recheck_date(self):
        # XFO and XRE: numeric kept, unsourced (C0, O4); their day is null too.
        for code in ("XFO", "XRE"):
            r = WITHDRAWN[code]
            assert r["numeric_source"] is None and r["recheck_date"] == RECHECK, code

    def test_the_validator_passes_the_registry(self):
        assert validate.validate_recheck_date(REGISTRY) == []


class TestTheValidatorBothWays:
    def _with(self, code, **changes):
        data = copy.deepcopy(REGISTRY)
        rec = next(r for r in data["currencies"]["withdrawn"] if r["code"] == code)
        rec.update(changes)
        return [e.code for e in validate.validate_recheck_date(data)]

    def test_a_recheck_date_with_every_source_set_is_refused(self):
        assert self._with("USS", recheck_date=RECHECK) == ["RECHECK_WITHOUT_NULL_SOURCE"]

    def test_a_null_source_with_no_recheck_date_is_refused(self):
        assert self._with("CUC", recheck_date=None) == ["NULL_SOURCE_WITHOUT_RECHECK"]

    def test_a_null_numeric_source_counts(self):
        # XFU: day null, so make it fully sourced except the numeric source.
        codes = self._with("XFU", legal_tender_end="2013-11-30", legal_tender_end_source="https://example.org/a",
                           numeric_source=None, recheck_date=None)
        assert codes == ["NULL_SOURCE_WITHOUT_RECHECK"]

    def test_historical_records_are_checked(self):
        data = copy.deepcopy(REGISTRY)
        data["historical_non_iso"][0]["recheck_date"] = None
        assert [e.code for e in validate.validate_recheck_date(data)] == ["NULL_SOURCE_WITHOUT_RECHECK"]

    @pytest.mark.parametrize("code", ["IEP", "NLG", "USS"])
    def test_the_three_fully_sourced_records(self, code):
        r = WITHDRAWN[code]
        assert all(r[k] is not None for k in validate.source_fields(r)) and r["recheck_date"] is None
