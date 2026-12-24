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
    # 2.0.0 C6 (owner decision D2): renamings, the same currency under a new code (ISO 4217 amendments 139 and 133).
    "GHP": "renamed GHS at the Bank of Ghana's request (amendment 139)",
    "ZWN": "never adopted; the redenominated dollar kept ZWD (amendment 133)",
    # 2.0.0 C7: a renaming (Lei 8.024, art. 1 § 2; Resolução 1.689, art. 1).
    "BRN": "\"O cruzeiro corresponde a um cruzado novo.\" (Lei 8.024)",
    # 2.0.0 C10 (owner decision P1): replacements at 1, the BCRG's "Histoire de la monnaie Guinéenne", printed p. 29.
    "GNS": "\"Une parité interne égale : 1 GNF contre 1 Syli\" (BCRG)",
    "GNE": "\"Une parité interne égale : 1 GNF contre 1 Syli\" (BCRG)",
    # 2.0.0 C12: a renaming, a change in the English name of the currency only (Malta, Act No. XIII of 1983, s. 5(2)).
    "MTP": "\"shall have effect only as a change in the English name of the said currency\" (Act No. XIII of 1983)",
    # 2.0.0 R1 (P3): a replacement at 1 (Council Regulation (EC) No 1103/97, Article 2(1)).
    "XEU": "\"at a rate of one euro to one ECU\" (Council Regulation (EC) No 1103/97)",
}
# 2.0.0 C6: ZWL left NULLED: ISO 4217 amendment 177 names its successor, ZWG, and the factor 2498.7242
# (test_zwl_has_the_factor_six_states_not_the_placeholder).
# 2.0.0 C7: BRN left NULLED (a renaming, ONE_FOR_ONE).
# 2.0.0 C10: GNE and GNS left NULLED (ONE_FOR_ONE, sourced).
# 2.0.0 C12: MTP left NULLED (a renaming, ONE_FOR_ONE); ISJ left NULLED (100, Lög nr. 35/1979, 2. gr.).
# 2.0.0 R1: XEU left NULLED (1, Council Regulation (EC) No 1103/97; ONE_FOR_ONE).
NULLED = {"YUM", "AOK", "CSK", "CSJ", "GWE", "ECV", "ZWC", "BUK", "DDM", "TPE", "VNC", "CSD",
          "MVQ", "MZE", "RHD", "SUR", "ZAL", "ALK", "LSM", "XFO", "XFU", "XRE"}
# A2 also nulled YUG and YUO; A3 removed both records (owner decision O3, no source for their existence).
# Null from the start, not a former placeholder: v2.0.0 (A3) adds AYM with List Three's facts only (owner decision O1).
NULL_FROM_THE_START = {"AYM"}
# Null because the record it pointed to was removed in A3: YUR's successor, YUO.
NULL_TARGET_REMOVED = {"YUR"}
# Null because the rate was derived, not stated (2.0.0 C2, owner decision P2): MCF's 6.55957 was the French franc's rate
# applied at par; Council Regulation (EC) No 2866/98 has no line for Monaco.
NULL_DERIVED = {"MCF"}
# Null because the code had no successor when it ended (2.0.0 C5, owner decision P1): ISO withdrew these funds codes in
# 1990 (BEC, BEL, LUC, LUL), 1978 to 1981 (ESA) and 1994 (ESB), before the euro; their EUR rates were the euro rates of
# BEF, LUF and ESP, and no text read names another successor or rate.
NULL_NO_SUCCESSOR = {"BEC", "BEL", "LUC", "LUL", "ESA", "ESB"}
# Null because the former successor does not fit (2.0.0 C7): ARP ended in 1985-07, before ARY's "1989 to 1990"; the
# inti replaced one sol, and List Three's months point at PES, not PEH. 2.0.0 C9 (owner decision P2) withdrew PEH's:
# PES and PEH share one story, replaced_by PEI and an unsourced 1000.
NULL_NO_FIT = {"ARY"}


def test_only_the_justified_rates_of_one_remain():
    assert {c for c, r in RECORDS.items() if r["conversion_rate"] == 1.0} == set(ONE_FOR_ONE)


def test_the_nulls_are_exactly_the_former_placeholders():
    assert {c for c, r in RECORDS.items() if r["conversion_rate"] is None} == NULLED | NULL_FROM_THE_START | NULL_TARGET_REMOVED | NULL_DERIVED | NULL_NO_SUCCESSOR | NULL_NO_FIT


@pytest.mark.parametrize("code", sorted(NULLED | NULL_FROM_THE_START | NULL_TARGET_REMOVED | NULL_DERIVED | NULL_NO_SUCCESSOR | NULL_NO_FIT))
def test_each_null_says_why(code):
    assert "conversion_rate is null" in RECORDS[code]["note"]


def test_zwl_has_the_factor_six_states_not_the_placeholder():
    # 2.0.0 C6: the former 1.0 placeholder; amendment 177's "1:2498.7242 (ZWG:ZWL)", unsourced (no Reserve Bank text).
    zwl = RECORDS["ZWL"]
    assert (zwl["replaced_by"], zwl["conversion_rate"], zwl["conversion_rate_source"]) == ("ZWG", 2498.7242, None)
    assert '"1:2498.7242 (ZWG:ZWL)"' in zwl["note"] and "placeholder indicating" not in zwl["note"]


@pytest.mark.parametrize("code", ["TPE"])  # ZWL: 2.0.0 C6, the test above
def test_the_two_known_placeholders_say_no_official_rate(code):
    note = RECORDS[code]["note"]
    assert "No official rate" in note and "placeholder indicating" not in note


def test_funds_codes_withdrawn_before_the_euro_have_no_euro_successor():
    # Until 2.0.0 C5 BEC/BEL, LUC/LUL and ESA/ESB carried replaced_by EUR and their currency's euro rate. ISO withdrew them
    # in 1990, 1978 to 1981 and 1994, before the euro existed (owner decision P1, 2.0.0 C5): a successor must exist on the
    # day the code ended, and no text read names one, so both are null.
    for fund, currency in (("BEC", "BEF"), ("BEL", "BEF"), ("LUC", "LUF"), ("LUL", "LUF"), ("ESA", "ESP"), ("ESB", "ESP")):
        assert (RECORDS[fund]["replaced_by"], RECORDS[fund]["conversion_rate"]) == (None, None), fund
        assert RECORDS[currency]["replaced_by"] == "EUR", currency
        assert RECORDS[fund]["iso_withdrawn"]["to"] < "1999-01", fund


def test_every_other_rate_is_positive():
    assert all(r["conversion_rate"] > 0 for r in RECORDS.values() if r["conversion_rate"] is not None)
