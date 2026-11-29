"""
ISO 4217 List Three parity (v1.10.0, ADR 0018): the withdrawn section says what SIX's List Three says.

tests/fixtures/six_list_three_facts.json holds every List Three row (code, numeric, entity, WthdrwlDt as text) and the list's
publication date, derived from SIX's XML by `tools/six_facts.py --list three` (the XML is not committed). This test derives
`iso_withdrawn` and `iso_entries` from that fixture on its own, without tools/fill_iso_withdrawn.py, and requires:

  1. every withdrawn record whose code List Three lists carries exactly those two values;
  2. every withdrawn record whose code List Three does not list is a named, dated exception, and carries neither field;
  3. every List Three code is withdrawn, active (List Three records an old denomination or entity of a current code), or a
     named, dated exception.

An exception that is no longer needed, or has expired, fails, so the list shrinks as v1.10.0's later sessions land.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
FACTS = json.loads((ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))

ACTIVE = {c["code"]: c for c in REGISTRY["currencies"]["active"]}
WITHDRAWN = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"]}
ROWS: dict[str, list[dict]] = {}
for _row in FACTS["rows"]:
    ROWS.setdefault(_row["code"], []).append(_row)

TODAY = date.today().isoformat()
MOVES_IN_A2 = "moves in A2 per ADR 0018"

# code -> (kind, reason, expiry)
EXCEPTIONS = {
    # In `withdrawn`, absent from List Three: v1.10.0 session A2 moves them to `historical_non_iso` (ADR 0018).
    "ADF": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "MCF": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "SML": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "VAL": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "ARL": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "ARM": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "MKN": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "YUG": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "YUO": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "YUR": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    "MXN_OLD": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),
    # In List Three (945, WthdrwlDt 2005-10), absent from the registry: A2 adds it to `withdrawn` (ADR 0018).
    "AYM": ("not_in_registry", MOVES_IN_A2, "2027-03-31"),
}

# List Three codes that are active in the registry: List Three records an old denomination or an old entity of a code that
# is current (EUR for entities that later left it, IDR, MWK, PEN, RON, SDG, SZL, TRY). They get no withdrawn record.
ACTIVE_IN_LIST_THREE = {"EUR", "IDR", "MWK", "PEN", "RON", "SDG", "SZL", "TRY"}


def months(text: str) -> tuple[str, str]:
    """ADR 0018's reading of a WthdrwlDt, written independently of tools/fill_iso_withdrawn.py."""
    if re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", text):
        return text, text
    if m := re.fullmatch(r"(\d{4}-\d{2}) to (\d{4}-\d{2})", text):
        return m.group(1), m.group(2)
    if m := re.fullmatch(r"(\d{4})(?: to |-)(\d{4})", text):
        return f"{m.group(1)}-01", f"{m.group(2)}-12"
    raise AssertionError(f"List Three WthdrwlDt {text!r} has no reading in ADR 0018")


def expected(code: str) -> tuple[dict, list[dict]]:
    rows = ROWS[code]
    latest = max(rows, key=lambda r: months(r["text"])[1])
    start, end = months(latest["text"])
    iso = {"text": latest["text"], "from": start, "to": end, "list_published": FACTS["published"]}
    return iso, [{"entity": r["entity"], "numeric": r["numeric"], "text": r["text"]} for r in rows]


FILLED = sorted(set(WITHDRAWN) & set(ROWS))


class TestEveryWithdrawnRecord:
    @pytest.mark.parametrize("code", FILLED)
    def test_iso_withdrawn_is_list_threes(self, code):
        assert WITHDRAWN[code].get("iso_withdrawn") == expected(code)[0]

    @pytest.mark.parametrize("code", FILLED)
    def test_iso_entries_are_list_threes_rows_in_order(self, code):
        assert WITHDRAWN[code].get("iso_entries") == expected(code)[1]

    def test_every_withdrawn_code_is_in_list_three_or_an_exception(self):
        missing = set(WITHDRAWN) - set(ROWS)
        unexplained = sorted(c for c in missing if EXCEPTIONS.get(c, ("",))[0] != "not_in_list_three")
        assert not unexplained, f"withdrawn but not in List Three, with no exception: {unexplained}"

    @pytest.mark.parametrize("code", sorted(c for c, e in EXCEPTIONS.items() if e[0] == "not_in_list_three"))
    def test_a_code_list_three_does_not_list_carries_no_iso_claim(self, code):
        record = WITHDRAWN.get(code, {})
        assert "iso_withdrawn" not in record and "iso_entries" not in record


class TestEveryListThreeCode:
    def test_each_is_withdrawn_active_or_an_exception(self):
        unexplained = sorted(c for c in ROWS if c not in WITHDRAWN and c not in ACTIVE
                             and EXCEPTIONS.get(c, ("",))[0] != "not_in_registry")
        assert not unexplained, f"in List Three, absent from the registry, with no exception: {unexplained}"

    def test_the_active_ones_are_exactly_the_named_set(self):
        assert set(ROWS) & set(ACTIVE) == ACTIVE_IN_LIST_THREE

    @pytest.mark.parametrize("code", sorted(ACTIVE_IN_LIST_THREE))
    def test_an_active_code_has_no_withdrawn_record(self, code):
        assert code in ACTIVE and code not in WITHDRAWN


class TestTheExceptions:
    @pytest.mark.parametrize("code", sorted(EXCEPTIONS))
    def test_each_has_a_kind_a_reason_and_an_expiry_not_passed(self, code):
        kind, reason, expiry = EXCEPTIONS[code]
        assert kind in ("not_in_list_three", "not_in_registry") and reason
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", expiry) and TODAY <= expiry, f"{code}: the exception expired {expiry}"

    @pytest.mark.parametrize("code", sorted(EXCEPTIONS))
    def test_each_is_still_needed(self, code):
        kind = EXCEPTIONS[code][0]
        if kind == "not_in_list_three":
            assert code in WITHDRAWN and code not in ROWS, f"{code}: no longer a withdrawn code outside List Three"
        else:
            assert code in ROWS and code not in WITHDRAWN and code not in ACTIVE, f"{code}: no longer missing"


class TestTheFixture:
    def test_it_is_the_list_three_the_registry_names(self):
        assert FACTS["published"] == "2026-01-01"
        assert "SIX ISO 4217 List Three (published 2026-01-01)" in REGISTRY["source"]["verified_against"]

    def test_it_is_complete(self):
        assert FACTS["row_count"] == len(FACTS["rows"]) and FACTS["code_count"] == len(ROWS)
