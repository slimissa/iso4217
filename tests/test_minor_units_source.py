"""
Minor-unit provenance (2.0.0 C0, owner decision O3).

`source.verified_against` claimed "Central bank official websites for minor unit verification" with nothing in the
repository behind it; the claim is gone. A minor unit now answers to a source of its own:

  - active codes: SIX List One, pinned by tests/test_six_list_one_parity.py; no field is needed;
  - withdrawn and historical_non_iso codes: `minor_units_source`, the URL of the document that states the value, or null
    for not yet sourced. Sessions C source them with each legal-tender day. A source is never iso.org
    (tools/check_provenance.py).
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from tools import check_provenance as cp

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
WITHDRAWN = REGISTRY["currencies"]["withdrawn"]
HISTORICAL = REGISTRY["historical_non_iso"]


def test_every_withdrawn_and_historical_record_has_the_key():
    missing = [r["code"] for r in WITHDRAWN + HISTORICAL if "minor_units_source" not in r]
    assert missing == []


def test_active_records_have_no_such_field_because_list_one_states_them():
    assert [r["code"] for r in REGISTRY["currencies"]["active"] if "minor_units_source" in r] == []
    assert "minor_units_source" not in SCHEMA["definitions"]["activeCurrency"]["properties"]


@pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
def test_the_schema_requires_it_as_a_url_or_null(definition):
    d = SCHEMA["definitions"][definition]
    assert "minor_units_source" in d["required"]
    kinds = d["properties"]["minor_units_source"]["oneOf"]
    assert {"type": "null"} in kinds
    url = next(k for k in kinds if k.get("type") == "string")
    assert url["pattern"] == "^https?://"


def test_every_value_set_today_passes_the_provenance_rule():
    # Null everywhere when 2.0.0 C0 added the field; a value a session C sets must be a URL that is not iso.org.
    assert cp.adr_0018_findings(REGISTRY) == []


def _with(code: str, value, *, drop: bool = False) -> dict:
    doc = copy.deepcopy(REGISTRY)
    rec = next(r for r in doc["currencies"]["withdrawn"] + doc["historical_non_iso"] if r["code"] == code)
    if drop:
        del rec["minor_units_source"]
    else:
        rec["minor_units_source"] = value
    return doc


@pytest.mark.parametrize("code", ["DEM", "MCF"])
@pytest.mark.parametrize("value, fragment", [
    ("https://www.iso.org/iso-4217-currency-codes.html", "points at iso.org"),
    ("www.bundesbank.de/x.pdf", "is not a URL"),
    ("", "is not a URL"),
])
def test_a_bad_source_is_a_finding(code, value, fragment):
    found = [f for f in cp.adr_0018_findings(_with(code, value)) if "minor_units_source" in f]
    assert len(found) == 1 and fragment in found[0] and code in found[0], found


def test_a_missing_key_fails_the_schema():
    import jsonschema

    doc = _with("DEM", None, drop=True)
    errors = [e.message for e in jsonschema.Draft7Validator(SCHEMA).iter_errors(doc)]
    assert any("'minor_units_source' is a required property" in m for m in errors), errors


def test_an_issuer_url_is_accepted():
    found = [f for f in cp.adr_0018_findings(_with("DEM", "https://www.bundesbank.de/resource/blob/x.pdf"))
             if "minor_units_source" in f]
    assert found == []


def test_the_central_bank_claim_is_gone():
    assert not any("central bank" in s.lower() for s in REGISTRY["source"]["verified_against"])
