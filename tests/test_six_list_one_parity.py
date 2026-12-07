"""
The registry's active section against SIX's ISO 4217 List One (v1.9.7; exact since v1.10.0 B).

v1.9.6 claimed amendment 180 while List One (published 2026-09-17) no longer listed CUC, USS or ANG and listed XCG. The
amendment monitor (tools/check_amendments.py) compares only the amendment number, so it said "up to date". This test compares
the codes: tests/fixtures/six_list_one_facts.json holds one row per List One code (written by tools/six_facts.py from SIX's
XML, which is not committed), and

  - the `active` codes are exactly List One's codes;
  - every active code has List One's numeric code, minor units (List One's "N.A." is null) and IsFund.

v1.9.7 allowed named, dated exceptions. Since v1.10.0 B (ADR 0018 decision 1: the fourteen X-codes are active) there are
none, and there is no way to add one: a code that is active and not in List One, or in List One and not active, fails here.
"""

from __future__ import annotations

import ast
import datetime as dt
import json
import re
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURE = PROJECT_ROOT / "tests" / "fixtures" / "six_list_one_facts.json"
FACTS = json.loads(FIXTURE.read_text(encoding="utf-8"))
REGISTRY = json.loads((PROJECT_ROOT / "iso4217.json").read_text(encoding="utf-8"))
ACTIVE = {c["code"]: c for c in REGISTRY["currencies"]["active"]}
LIST_ONE = {row["code"]: row for row in FACTS["codes"]}


class TestTheFixture:
    def test_it_is_list_one_with_a_publication_date(self):
        assert "List One" in FACTS["source"]
        dt.date.fromisoformat(FACTS["published"])

    def test_the_declared_count_is_the_row_count_and_codes_are_unique_and_sorted(self):
        codes = [row["code"] for row in FACTS["codes"]]
        assert FACTS["code_count"] == len(codes) == len(set(codes))
        assert codes == sorted(codes)

    def test_every_row_is_well_formed(self):
        for row in FACTS["codes"]:
            assert set(row) == {"code", "numeric", "minor_units", "is_fund", "name"}, row
            assert isinstance(row["is_fund"], bool), row
            assert isinstance(row["name"], str) and row["name"], row
            assert len(row["code"]) == 3 and row["code"].isupper(), row
            assert row["numeric"] is None or (len(row["numeric"]) == 3 and row["numeric"].isdigit()), row
            assert row["minor_units"] is None or isinstance(row["minor_units"], int), row


class TestActiveAgainstListOne:
    def test_the_active_codes_are_exactly_list_ones(self):
        only_active = sorted(set(ACTIVE) - set(LIST_ONE))
        only_list_one = sorted(set(LIST_ONE) - set(ACTIVE))
        assert not only_active and not only_list_one, (
            f"List One ({FACTS['published']}) and `active` differ: active only {only_active}, List One only {only_list_one}")

    def test_every_active_code_is_in_list_one(self):
        missing = sorted(c for c in ACTIVE if c not in LIST_ONE)
        assert not missing, f"active in iso4217.json but not in List One ({FACTS['published']}): {missing}"

    def test_every_list_one_code_is_active(self):
        missing = sorted(c for c in LIST_ONE if c not in ACTIVE)
        assert not missing, f"in List One ({FACTS['published']}) but not active in iso4217.json: {missing}"

    def test_there_are_178(self):
        assert len(ACTIVE) == len(LIST_ONE) == FACTS["code_count"] == 178

    @pytest.mark.parametrize("field", ["numeric", "minor_units"])
    def test_numeric_code_and_minor_units_agree(self, field):
        bad = {c: (ACTIVE[c].get(field), LIST_ONE[c][field]) for c in sorted(set(ACTIVE) & set(LIST_ONE))
               if ACTIVE[c].get(field) != LIST_ONE[c][field]}
        assert not bad, f"{field} differs from List One (registry, List One): {bad}"


class TestIsoNameIsListOnes:
    # v1.10.0 B (brief D4, D6): every active code's iso_name is List One's CcyNm, exactly, trailing spaces trimmed.
    def test_iso_name_equals_list_ones_ccynm_for_every_active_code(self):
        bad = {c: (ACTIVE[c].get("iso_name"), LIST_ONE[c]["name"]) for c in sorted(ACTIVE)
               if ACTIVE[c].get("iso_name") != LIST_ONE[c]["name"]}
        assert not bad, f"iso_name differs from List One's CcyNm (registry, List One): {bad}"

    def test_trailing_spaces_are_trimmed_and_nothing_else(self):
        # SIX writes "Comorian Franc " for KMF: the trailing space goes, the name stays.
        assert ACTIVE["KMF"]["iso_name"] == "Comorian Franc"
        assert all(n["name"] == n["name"].rstrip(" ") for n in LIST_ONE.values())


class TestFundsFollowListOnesIsFund:
    # v1.10.0 B (ADR 0003 Amendment 1): an active code is `fund` exactly when List One marks it IsFund="true".
    def test_fund_if_and_only_if_is_fund(self):
        bad = {c: (ACTIVE[c]["classification"], LIST_ONE[c]["is_fund"]) for c in sorted(set(ACTIVE) & set(LIST_ONE))
               if (ACTIVE[c]["classification"] == "fund") != LIST_ONE[c]["is_fund"]}
        assert not bad, f"classification 'fund' disagrees with List One's IsFund (registry, IsFund): {bad}"

    def test_list_one_marks_ten_funds(self):
        assert sorted(c for c, r in LIST_ONE.items() if r["is_fund"]) == [
            "BOV", "CHE", "CHW", "CLF", "COU", "MXV", "USN", "UYI", "UYW", "XAD"]


class TestNoExceptions:
    # v1.10.0 B (brief D6): the exception list and its 2027-03-31 expiry clause are gone. This file must not grow them back:
    # no module-level name that holds exceptions, no helper that excuses a code, no expiry date.
    SOURCE = Path(__file__).read_text(encoding="utf-8")

    def test_no_exception_list_or_excusing_helper(self):
        names = {node.targets[0].id for node in ast.parse(self.SOURCE).body
                 if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
        names |= {node.name for node in ast.parse(self.SOURCE).body if isinstance(node, ast.FunctionDef)}
        bad = sorted(n for n in names if "EXCEPT" in n.upper() or "EXCUS" in n.upper() or "DEFER" in n.upper()
                     or "BLOCK" in n.upper())
        assert not bad, f"the List One parity check takes no exceptions: {bad}"

    def test_no_expiry_date(self):
        # No date literal at all: an exception needs an expiry, and nothing else in this check needs a date.
        dates = [n.value for n in ast.walk(ast.parse(self.SOURCE)) if isinstance(n, ast.Constant)
                 and isinstance(n.value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", n.value)]
        assert not dates, f"the List One parity check takes no exceptions, so it needs no expiry date: {dates}"


class TestTheSourceMetadataClaimsNoMoreThanTheData:
    def test_verified_against_names_list_one_only_because_active_is_list_one(self):
        # v1.9.7: `source.verified_against` and `last_verified` say the data matches what they name. Since v1.10.0 B the
        # active set is exactly List One (above), so naming List One is a claim the data meets.
        named = [s for s in REGISTRY["source"]["verified_against"] if "List One" in s]
        assert named, "verified_against should name SIX's List One: the active set is exactly List One's"
        assert set(ACTIVE) == set(LIST_ONE)
