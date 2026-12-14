"""ADR 0018, v2.0.0 (A2 patch 06): no placeholder conversion rates.

A rate of 1.0 stays only where a source states it or where the code is a funds code of the same currency; every other 1.0
became null, with a note saying no source states a rate. Units: this currency per 1 unit of the replacement (unchanged).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
RECORDS = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"] + REGISTRY["historical_non_iso"]}

# code -> why its 1.0 stays
ONE_FOR_ONE = {
    "USS": "a funds code of the US dollar (ADR 0018's own example)",
    "ANG": "CBCS: 'The exchange rate between the Netherlands-Antillean guilder and the Caribbean guilder is 1:1.'",
    "CHC": "WIR Franc (for electronic) to WIR Franc (CHW, a List One funds code): a funds code of the same currency",
}
NULLED = {"BRN", "YUM", "AOK", "CSK", "CSJ", "GNE", "GWE", "GNS", "ECV", "ZWL", "ZWC", "BUK", "DDM", "TPE", "VNC", "CSD",
          "MTP", "MVQ", "MZE", "RHD", "SUR", "ZAL", "ALK", "ISJ", "LSM", "XEU", "XFO", "XFU", "XRE"}
# A2 also nulled YUG and YUO; A3 removed both records (owner decision O3, no source for their existence).
# Null from the start, not a former placeholder: v2.0.0 (A3) adds AYM with List Three's facts only (owner decision O1).
NULL_FROM_THE_START = {"AYM"}
# Null because the record it pointed to was removed in A3: YUR's successor, YUO.
NULL_TARGET_REMOVED = {"YUR"}
# Null because the rate was derived, not stated (2.0.0 C2, owner decision P2): MCF's 6.55957 was the French franc's rate
# applied at par; Council Regulation (EC) No 2866/98 has no line for Monaco.
NULL_DERIVED = {"MCF"}


def test_only_the_justified_rates_of_one_remain():
    assert {c for c, r in RECORDS.items() if r["conversion_rate"] == 1.0} == set(ONE_FOR_ONE)


def test_the_nulls_are_exactly_the_former_placeholders():
    assert {c for c, r in RECORDS.items() if r["conversion_rate"] is None} == NULLED | NULL_FROM_THE_START | NULL_TARGET_REMOVED | NULL_DERIVED


@pytest.mark.parametrize("code", sorted(NULLED | NULL_FROM_THE_START | NULL_TARGET_REMOVED | NULL_DERIVED))
def test_each_null_says_why(code):
    assert "conversion_rate is null" in RECORDS[code]["note"]


@pytest.mark.parametrize("code", ["ZWL", "TPE"])
def test_the_two_known_placeholders_say_no_official_rate(code):
    note = RECORDS[code]["note"]
    assert "No official rate" in note and "placeholder indicating" not in note


def test_funds_codes_of_the_same_currency_keep_their_currencys_rate():
    # The precedent ADR 0018 cites: BEC/BEL, LUC/LUL and ESA/ESB carry their currency's rate, not 1.0.
    for fund, currency in (("BEC", "BEF"), ("BEL", "BEF"), ("LUC", "LUF"), ("LUL", "LUF")):
        assert RECORDS[fund]["conversion_rate"] == RECORDS[currency]["conversion_rate"], fund


def test_every_other_rate_is_positive():
    assert all(r["conversion_rate"] > 0 for r in RECORDS.values() if r["conversion_rate"] is not None)
