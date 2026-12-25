"""2.0.0 R2 ("Nothing ships that says it is unchecked"): no note in any section ships a to-do.

tools/validate.py (validate_note_todos) fails on a note containing VERIFY, TODO, FIXME or TBD as a whole, case-sensitive
word (NOTE_HAS_TODO). Seven non_iso notes shipped "VERIFY ..." until R2; each field the to-do named was checked against
the project's or the issuer's own text, or the note says which tool wrote it and that no text was found.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402

REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
RAW = (ROOT / "iso4217.json").read_text(encoding="utf-8")


def _codes(data):
    return [e.code for e in validate.validate_note_todos(data)]


def _first(data, path):
    o = data
    for k in path:
        o = o[k]
    return o[0]


SECTIONS = [("currencies", "active"), ("currencies", "withdrawn"), ("historical_non_iso",),
            ("non_iso", "cryptocurrencies"), ("non_iso", "stablecoins")]


class TestTheRegistry:
    def test_no_note_has_a_todo(self):
        assert _codes(REGISTRY) == []
        assert not re.search(r"\b(VERIFY|TODO|FIXME|TBD)\b", RAW)

    def test_the_validator_runs_it(self):
        src = (ROOT / "tools" / "validate.py").read_text(encoding="utf-8")
        assert "result.errors.extend(validate_note_todos(registry))" in src


class TestBothWays:
    @pytest.mark.parametrize("path", SECTIONS, ids=lambda p: ".".join(p))
    @pytest.mark.parametrize("word", ["VERIFY", "TODO", "FIXME", "TBD"])
    def test_each_word_in_each_section_fails(self, path, word):
        data = copy.deepcopy(REGISTRY)
        rec = _first(data, path)
        rec["note"] = (rec.get("note") or "") + f" {word}: check this."
        assert _codes(data) == ["NOTE_HAS_TODO"]

    @pytest.mark.parametrize("text", ["verify the rate", "Todo list", "TBDX", "XTODO", "FIXMEs", "unverified",
                                      "VERIFYING"])
    def test_other_words_pass(self, text):
        data = copy.deepcopy(REGISTRY)
        rec = _first(data, ("non_iso", "cryptocurrencies"))
        rec["note"] = rec["note"] + " " + text
        assert _codes(data) == []


class TestTheSevenRecords:
    NON_ISO = {r["code"]: r for v in REGISTRY["non_iso"].values() for r in v}

    @pytest.mark.parametrize("code", ["XRP", "SOL", "BNB", "ADA", "DOGE", "FRAX", "TUSD"])
    def test_the_rank_says_which_tool_wrote_it(self, code):
        r = self.NON_ISO[code]
        assert (f"Market cap rank (2.0.0 R2): {r['market_cap_rank']} is the snapshot this record has carried since "
                "v1.4.0 (2026-09-14)") in r["note"]
        assert "tools/refresh_market_caps.py" in r["note"]

    @pytest.mark.parametrize("code,date,quote", [
        ("XRP", "2012-06-01", '"The XRP Ledger first launched in June 2012."'),
        ("SOL", "2020-03-16", '"the proper infrastructure to launch Mainnet Beta on March 16th"'),
        ("ADA", "2017-09-29", '"Cardano\'s genesis launched the Byron era on September 29, 2017"'),
        ("DOGE", "2013-12-06", '"On December 6th, 2013, Dogecoin was launched"')])
    def test_the_introduced_dates(self, code, date, quote):
        r = self.NON_ISO[code]
        assert r["introduced"] == date and f"Introduced (2.0.0 R2):" in r["note"] and quote in r["note"]
        if code == "XRP":
            assert "the day is not sourced" in r["note"]

    def test_bnb_minor_units_unsourced(self):
        r = self.NON_ISO["BNB"]
        assert r["minor_units"] == 18 and "minor_units keeps 18, unsourced" in r["note"]

    def test_tusd_entity_is_the_issuers_own_name(self):
        r = self.NON_ISO["TUSD"]
        assert r["entity"] == "TrueUSD"
        assert '"© 2026 TrueUSD. All rights reserved."' in r["note"]
        assert 'until 2.0.0 R2 entity was "Archblock (formerly TrustToken)"' in r["note"]
