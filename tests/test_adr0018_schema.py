"""ADR 0018 (Accepted 2026-11-29), additive half (v2.0.0 session A1): schema 1.5.0 adds the withdrawn record's new fields
as optional, and defines the empty `historical_non_iso` section. A2 (v2.0.0): nullable withdrawn_date and
conversion_rate, and `historical_non_iso` at the top level. 2.0.0 C0: withdrawn_date is removed (owner decision O2, ADR 0018
decision 3 as amended); a record that still carries it is refused.

Every new field is checked both ways: a well-formed value validates, and each malformed one is refused. tools/validate.py
runs jsonschema's Draft7Validator without a format checker, so every date here also carries a pattern.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
VALIDATOR = jsonschema.Draft7Validator(SCHEMA)  # as tools/validate.py builds it
WITHDRAWN_PROPS = SCHEMA["definitions"]["withdrawnCurrency"]["properties"]
NEW_FIELDS = ("iso_withdrawn", "iso_entries", "legal_tender_applicable", "legal_tender_end", "legal_tender_end_source", "recheck_date")
OLD_FIELDS = ("conversion_rate", "code_lifetime")


def _with_record(**fields) -> dict:
    """The real registry with the withdrawn record ADP carrying `fields`.

    2.0.0 C1: by code. It took the list's first record, which is ATS (the docstring said ADP); once C1 sourced ATS's day,
    "a day with no source field" kept ATS's source and was no longer refused. ADP has no legal-tender day.
    """
    doc = copy.deepcopy(REGISTRY)
    next(r for r in doc["currencies"]["withdrawn"] if r["code"] == "ADP").update(fields)
    return doc


def _errors(doc: dict) -> list[str]:
    return [e.message for e in VALIDATOR.iter_errors(doc)]


GOOD_ISO = {"text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01"}
GOOD_ENTRIES = [{"entity": "ANDORRA", "numeric": "020", "text": "2003-07"}]


class TestTheSchemaVersion:
    def test_the_bump_is_minor_and_every_site_follows(self):
        # 1.5.0 in A1 (fields added as optional); 1.6.0 in A2 (nullable alias and rate, required fields); 1.7.0 in A3
        # (nullable minor_units and replaced_by, month-precision code_lifetime.to); 1.8.0 in B (nullable symbol, the
        # X-codes in active, iso_name); 2.0.0 in C0, with the release (minor_units_source required; withdrawn_date
        # removed, which is breaking).
        assert SCHEMA["$id"].endswith("/v2.0.0/schema.json")
        assert REGISTRY["meta"]["schema_version"] == "2.0.0"

    def test_the_registry_still_validates(self):
        assert _errors(REGISTRY) == []


class TestTheNewFieldsAreRequired:
    # Optional in A1 (schema 1.5.0); required in A2 (schema 1.6.0), once every withdrawn record has them.
    @pytest.mark.parametrize("field", NEW_FIELDS)
    def test_each_is_defined_and_required(self, field):
        assert field in WITHDRAWN_PROPS
        assert field in SCHEMA["definitions"]["withdrawnCurrency"]["required"]

    @pytest.mark.parametrize("field", NEW_FIELDS)
    def test_a_record_without_it_is_refused(self, field):
        doc = copy.deepcopy(REGISTRY)
        del doc["currencies"]["withdrawn"][0][field]
        assert _errors(doc)

    @pytest.mark.parametrize("field", OLD_FIELDS)
    def test_the_old_fields_are_untouched_and_still_required(self, field):
        assert field in SCHEMA["definitions"]["withdrawnCurrency"]["required"]

    # A1 pinned the old definitions unchanged; A2 (v2.0.0) made withdrawn_date and conversion_rate nullable, as ADR
    # 0018 says; 2.0.0 C0 removes withdrawn_date (below).
    @pytest.mark.parametrize("field, value", [("conversion_rate", None), ("conversion_rate", 6.55957)])
    def test_conversion_rate_can_take_a_value_or_null(self, field, value):
        assert _errors(_with_record(**{field: value})) == []

    @pytest.mark.parametrize("field, value", [("conversion_rate", 0), ("conversion_rate", -1.0),
                                              ("conversion_rate", "1.0")])
    def test_a_null_is_not_a_licence_for_anything_else(self, field, value):
        assert _errors(_with_record(**{field: value}))


class TestWithdrawnDateIsRemoved:
    """2.0.0 C0 (owner decision O2): the deprecated alias of legal_tender_end is gone, in one breaking release."""

    @pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
    def test_it_is_no_property_and_not_required(self, definition):
        d = SCHEMA["definitions"][definition]
        assert "withdrawn_date" not in d["properties"] and "withdrawn_date" not in d["required"]
        assert d.get("additionalProperties") is False

    @pytest.mark.parametrize("value", [None, "2002-02-28"])
    def test_a_withdrawn_record_still_carrying_it_is_refused(self, value):
        assert any("withdrawn_date" in m for m in _errors(_with_record(withdrawn_date=value)))

    def test_a_historical_record_still_carrying_it_is_refused(self):
        doc = copy.deepcopy(REGISTRY)
        doc["historical_non_iso"][0]["withdrawn_date"] = None
        assert any("withdrawn_date" in m for m in _errors(doc))

    def test_no_record_carries_it(self):
        recs = REGISTRY["currencies"]["withdrawn"] + REGISTRY["historical_non_iso"]
        assert [r["code"] for r in recs if "withdrawn_date" in r] == []


class TestIsoWithdrawn:
    @pytest.mark.parametrize("value", [
        GOOD_ISO,
        {"text": "1989 to 1990", "from": "1989-01", "to": "1990-12", "list_published": "2026-01-01"},
        {"text": "1990-07 to 1990-09", "from": "1990-07", "to": "1990-09", "list_published": "2026-01-01"},
    ])
    def test_well_formed_values_validate(self, value):
        assert _errors(_with_record(iso_withdrawn=value)) == []

    @pytest.mark.parametrize("bad", [
        {**GOOD_ISO, "from": "2002-3"},
        {**GOOD_ISO, "to": "2002-13"},
        {**GOOD_ISO, "to": "2002-03-31"},  # a month, never a day
        {**GOOD_ISO, "from": "2002-03-01"},
        {**GOOD_ISO, "list_published": "2026-01"},
        {**GOOD_ISO, "text": ""},
        {k: v for k, v in GOOD_ISO.items() if k != "list_published"},
        {**GOOD_ISO, "source": "https://www.iso.org/"},
    ])
    def test_malformed_values_are_refused(self, bad):
        assert _errors(_with_record(iso_withdrawn=bad))


class TestIsoEntries:
    def test_a_one_entry_list_validates(self):
        assert _errors(_with_record(iso_entries=GOOD_ENTRIES)) == []

    def test_a_row_without_a_numeric_validates_with_null(self):
        # List Three gives no CcyNbr for XFO, XFU and XRE.
        assert _errors(_with_record(iso_entries=[{"entity": "ZZ09_Gold-Franc", "numeric": None, "text": "2006-10"}])) == []

    @pytest.mark.parametrize("bad", [
        [],
        [{"entity": "ANDORRA", "numeric": "20", "text": "2003-07"}],
        [{"entity": "ANDORRA", "text": "2003-07"}],
        [{"entity": "ANDORRA", "numeric": "020", "text": "2003-07", "from": "2003-07"}],
    ])
    def test_malformed_lists_are_refused(self, bad):
        assert _errors(_with_record(iso_entries=bad))


class TestLegalTenderEnd:
    def test_null_with_a_recheck_date_validates(self):
        assert _errors(_with_record(legal_tender_end=None, legal_tender_end_source=None, recheck_date="2027-06-30")) == []

    def test_a_day_with_its_source_validates(self):
        assert _errors(_with_record(legal_tender_end="2003-06-30",
                                    legal_tender_end_source="https://example.org/gazette.pdf")) == []

    @pytest.mark.parametrize("fields", [
        {"legal_tender_end": "2003-06-30"},                                    # a day with no source field
        {"legal_tender_end": "2003-06-30", "legal_tender_end_source": None},  # a day with a null source
        {"legal_tender_end": "2003-06"},                                       # a month is not a day
        {"legal_tender_end": "2003-02-30x", "legal_tender_end_source": "https://example.org/"},
        {"recheck_date": "2027"},
    ])
    def test_malformed_values_are_refused(self, fields):
        assert _errors(_with_record(**fields))


class TestHistoricalNonIso:
    GOOD = {"code": "MXN_OLD", "numeric": None, "name": "Mexican Peso (old)", "minor_units": 2,
            "minor_units_source": None, "symbol": "$",
            "entity": "Mexico", "synthetic": True, "iso_equivalent": "MXP",
            "origin": {"text": "synthetic identifier (ADR 0001)", "source": "https://example.org/adr-0001"},
            "legal_tender_applicable": True, "succession": None,  # 2.0.0 C6: required
            "legal_tender_end": None, "legal_tender_end_source": None, "recheck_date": "2027-06-30",
            "replaced_by": "MXN", "conversion_rate": 1000, "conversion_rate_source": None,  # 2.0.0 C3: required
            "code_lifetime": {"from": None, "to": "1993-01-01"}}

    def _doc(self, *records):
        doc = copy.deepcopy(REGISTRY)
        doc["historical_non_iso"] = list(records)
        return doc

    def test_the_section_is_defined_at_the_top_level(self):
        # A2 (v2.0.0): top level, beside non_iso, outside `currencies` (which holds ISO's lists).
        assert "historical_non_iso" in SCHEMA["properties"]
        assert "historical_non_iso" not in SCHEMA["properties"]["currencies"]["properties"]

    def test_origin_may_be_null_when_no_source_exists(self):
        assert _errors(self._doc({**self.GOOD, "origin": None, "synthetic": False, "iso_equivalent": None})) == []

    def test_a_well_formed_record_validates(self):
        assert _errors(self._doc(self.GOOD)) == []

    @pytest.mark.parametrize("change", [
        {"iso_withdrawn": GOOD_ISO},            # no ISO claim outside List Three
        {"origin": {"text": "synthetic"}},          # an origin without a source
        {"origin": {"text": "x", "source": "ftp://example.org/"}},
        {"legal_tender_end": "1992-12-31", "legal_tender_end_source": None},
        {"source_url": "https://www.iso.org/obp/ui/#iso:code:4217:MXN"},
        {"iso_equivalent": "MXPX"},
    ])
    def test_malformed_records_are_refused(self, change):
        assert _errors(self._doc({**self.GOOD, **change}))
