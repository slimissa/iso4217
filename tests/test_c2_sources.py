"""
2.0.0 session C2: "Pinned, quoted, and said once."

One section per patch (patch 01, the toolchain pins, is tests/test_ci_toolchain_pins.py):

  02  recheck_date means "at least one source field of this record is still null" (owner decision P1, ADR 0018
      amendment of 2026-12-13), checked both ways on the data and by tools/validate.py.
  03  MCF: conversion_rate null (owner decision P2); 2866/98 has no line for Monaco and the 6.55957 was derived.
  04  IEP, ITL, LUF, BEF, GRD: the C1 quotes re-read in the documents (owner decision P3); no value changes, each note
      now names the page or section, and LUF quotes both Luxembourg statements.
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


# --- 03: MCF has no sourced conversion rate (owner decision P2) -------------------------------------------------------

class TestMonaco:
    MCF = HISTORICAL["MCF"]

    def test_the_rate_is_null(self):
        assert self.MCF["conversion_rate"] is None

    def test_the_note_no_longer_credits_2866_98_with_a_monaco_rate(self):
        note = self.MCF["note"]
        assert "per ECB Council Regulation" not in note
        assert "Article 1, has no line for Monaco" in note and "conversion_rate is null" in note

    def test_the_rest_of_the_record_is_unchanged(self):
        # P2 changes the rate and the note only; the day stays unsourced (C1) and the replacement stays EUR.
        assert (self.MCF["replaced_by"], self.MCF["legal_tender_end"], self.MCF["recheck_date"]) == ("EUR", None, RECHECK)
        assert self.MCF["minor_units"] == 2 and self.MCF["numeric"] == "250"

    def test_the_exports_carry_the_null(self):
        import csv
        with open(ROOT / "iso4217.csv", encoding="utf-8", newline="") as fh:
            row = next(r for r in csv.DictReader(fh) if r["code"] == "MCF")
        assert row["conversion_rate"] == ""

    def test_the_fixture_carries_the_null(self):
        fixture = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))
        rec = next(r for r in fixture["adr0018_fields"]["records"] if r["code"] == "MCF")
        assert rec["fields"]["conversion_rate"] is None


# --- 04: the C1 quotes, re-read in the documents themselves (owner decision P3) --------------------------------------

ECB_SPEECH = "https://www.ecb.europa.eu/press/key/date/2002/html/sp020228.en.html"
RECHECKED = {
    # code: (legal_tender_end kept, source kept, what the C2 passage must say)
    "IEP": ("2002-02-09",
            "https://centralbank.ie/docs/default-source/consumer-hub-library/the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2",
            ["section 1 of the bulletin (p. 89)", "(p. 108)", '"the day immediately following"',
             "9 February 2002 is the last day of legal tender, not the first day without."]),
    "ITL": ("2002-02-28", "https://www.bancaditalia.it/servizi-cittadino/servizi/cambio-banconote/cambio-lira-euro/",
            ['section "Quadro giuridico"', '"At midnight tonight, the 12 national currencies of the euro area will cease '
             'to be legal tender."']),
    "LUF": ("2002-02-28", "https://www.bcl.lu/en/publications/bulletins_bcl/Bull_2001_2/Bulletin_2001_2_chap_4.pdf",
            ["p. 130, section 4.1", "le franc luxembourgeois n'aura plus de cours légal", "keeps the central bank's day"]),
    "BEF": ("2002-02-28", ECB_SPEECH, ["the speech's third paragraph", "the ECB stays the source"]),
    "GRD": ("2002-02-28", ECB_SPEECH, ["the speech's third paragraph", "the ECB stays the source"]),
}


class TestTheC1QuotesRechecked:
    @pytest.mark.parametrize("code", sorted(RECHECKED))
    def test_no_value_changes(self, code):
        day, url, _ = RECHECKED[code]
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == (day, url)

    @pytest.mark.parametrize("code", sorted(RECHECKED))
    def test_the_note_names_where_the_quote_is(self, code):
        note = WITHDRAWN[code]["note"]
        assert note.startswith("Legal tender (2.0.0 C1): ")
        k = note.index("Checked against the document")
        assert k < note.index("Conversion rate (2.0.0 C1)")
        for phrase in RECHECKED[code][2]:
            assert phrase in note, (code, phrase)

    def test_luxembourgs_two_statements_are_both_quoted(self):
        note = WITHDRAWN["LUF"]["note"]
        assert "A partir du 1er mars, seuls les billets et pièces en euros auront cours légal" in note  # the BCL
        assert "A partir du 28 février 2002, le franc luxembourgeois n'aura plus de cours légal" in note  # the government

    def test_only_the_five_gained_a_c2_passage(self):
        with_passage = {c for c, r in WITHDRAWN.items() if "(2.0.0 C2)" in (r.get("note") or "")
                        and "Checked against the document" in r["note"]}
        assert with_passage == set(RECHECKED)
