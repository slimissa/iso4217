"""
ISO 4217 List Three parity (v2.0.0, ADR 0018): the withdrawn section says what SIX's List Three says.

tests/fixtures/six_list_three_facts.json holds every List Three row (code, numeric, entity, WthdrwlDt as text) and the list's
publication date, derived from SIX's XML by `tools/six_facts.py --list three` (the XML is not committed). This test derives
`iso_withdrawn` and `iso_entries` from that fixture on its own, without tools/fill_iso_withdrawn.py, and requires:

  1. every withdrawn record whose code List Three lists carries exactly those two values;
  2. no withdrawn record's code is outside List Three: since v2.0.0 (A2) those codes are in the top-level
     historical_non_iso list, which makes no ISO claim;
  3. every List Three code is withdrawn, active (List Three records an old denomination or entity of a current code), or a
     named, dated exception.

An exception that is no longer needed, or has expired, fails, so the list shrinks as v2.0.0's later sessions land.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pytest
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)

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
    # The 11 codes in `withdrawn` that List Three does not list (ADF, MCF, SML, VAL, ARL, ARM, MKN, YUG, YUO, YUR, MXN_OLD)
    # moved to `historical_non_iso` in v2.0.0 (A2), as ADR 0018 says; their exceptions went with them.
    # AYM (945, WthdrwlDt 2005-10) joined `withdrawn` in v2.0.0 (A3, owner decision O1); its exception is gone.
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

    @pytest.mark.parametrize("code", FILLED)
    def test_iso_name_is_the_latest_rows_name(self, code):
        # v2.0.0 B (brief D4): the CcyNm of the code's latest List Three row, written independently of
        # tools/fill_iso_name.py. Every latest row of a code gives the same name (else the tool refuses to pick).
        latest_to = max(months(r["text"])[1] for r in ROWS[code])
        names = {r["name"] for r in ROWS[code] if months(r["text"])[1] == latest_to}
        assert len(names) == 1, (code, names)
        assert WITHDRAWN[code]["iso_name"] == names.pop()

    def test_every_withdrawn_code_is_in_list_three_or_an_exception(self):
        missing = set(WITHDRAWN) - set(ROWS)
        unexplained = sorted(c for c in missing if EXCEPTIONS.get(c, ("",))[0] != "not_in_list_three")
        assert not unexplained, f"withdrawn but not in List Three, with no exception: {unexplained}"

    def test_no_withdrawn_code_is_outside_list_three(self):
        # Since v2.0.0 (A2) the exception list has no "not_in_list_three" entry: every such code moved out.
        assert set(WITHDRAWN) <= set(ROWS)


HISTORICAL = {h["code"]: h for h in REGISTRY.get("historical_non_iso", [])}


class TestHistoricalNonIso:
    """ADR 0018: the codes ISO never listed live in the top-level historical_non_iso list and make no ISO claim."""

    def test_they_are_the_codes_list_three_does_not_list_that_have_a_source(self):
        # A2 moved 11 codes here; A3 (owner decision O3) removed the five Unicode CLDR does not list either.
        assert set(HISTORICAL) == {"MCF", "ARL", "ARM", "MKN", "YUR", "MXN_OLD"}
        assert not {"ADF", "SML", "VAL", "YUG", "YUO"} & (set(HISTORICAL) | set(WITHDRAWN) | set(ACTIVE))

    @pytest.mark.parametrize("code", sorted(HISTORICAL))
    def test_each_is_absent_from_list_three_and_from_withdrawn(self, code):
        assert code not in ROWS and code not in WITHDRAWN and code not in ACTIVE

    def test_mxn_old_is_the_synthetic_one_and_names_mxp(self):
        mxn = HISTORICAL["MXN_OLD"]
        assert (mxn["synthetic"], mxn["iso_equivalent"]) == (True, "MXP")
        assert mxn["origin"]["source"].endswith("/docs/decisions/withdrawn-codes.md")
        assert "MXP" in ROWS  # what it stands for is in List Three

    def test_the_others_cite_unicode_cldr_at_a_release_tag(self):
        # Owner decision O3: a code CLDR lists cites CLDR at a pinned release tag, never a branch; the rest were removed.
        for code, h in HISTORICAL.items():
            if code == "MXN_OLD":
                continue
            o = h["origin"]
            assert o["text"] == "Unicode CLDR currency code, not ISO 4217", code
            assert re.fullmatch(r"https://github\.com/unicode-org/cldr/blob/release-49/common/bcp47/currency\.xml#L\d+",
                                o["source"]), code
            assert re.fullmatch(r"https://github\.com/unicode-org/cldr/blob/release-49/common/supplemental/"
                                r"supplementalData\.xml#L\d+", o["cldr"]["dates_source"]), code
            assert h["synthetic"] is False and h["iso_equivalent"] is None, code

    @pytest.mark.parametrize("code", sorted(HISTORICAL))
    def test_no_day_without_an_issuer_source(self, code):
        rec = HISTORICAL[code]
        assert (rec["legal_tender_end"], rec["legal_tender_end_source"], rec["recheck_date"]) == (
            None, None, recheck(code))  # 2.0.0 R1 (D1)
        assert "withdrawn_date" not in rec  # removed in 2.0.0

    @pytest.mark.parametrize("code", sorted(HISTORICAL))
    def test_each_carries_no_iso_claim(self, code):
        rec = HISTORICAL[code]
        assert not {"iso_withdrawn", "iso_entries", "source_url"} & set(rec)
        assert "iso.org" not in json.dumps(rec)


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
    # Since A3 the list is empty. The checks loop instead of parametrizing, so an empty list is a pass, not a skip, and
    # any exception added later is still held to them.
    def test_each_has_a_kind_a_reason_and_an_expiry_not_passed(self):
        for code, (kind, reason, expiry) in EXCEPTIONS.items():
            assert kind in ("not_in_list_three", "not_in_registry") and reason, code
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", expiry) and TODAY <= expiry, f"{code}: the exception expired {expiry}"

    def test_each_is_still_needed(self):
        for code, (kind, _, _) in EXCEPTIONS.items():
            if kind == "not_in_list_three":
                assert code in WITHDRAWN and code not in ROWS, f"{code}: no longer a withdrawn code outside List Three"
            else:
                assert code in ROWS and code not in WITHDRAWN and code not in ACTIVE, f"{code}: no longer missing"

    def test_there_are_none_left(self):
        assert EXCEPTIONS == {}, "every List Three code is withdrawn or active since v2.0.0 (A3)"


class TestAYM:
    """Owner decision O1: AYM carries List Three's facts only, and null where List Three gives nothing."""

    def test_it_has_list_threes_facts(self):
        aym = WITHDRAWN["AYM"]
        assert (aym["numeric"], aym["name"], aym["iso_withdrawn"]["text"]) == ("945", "Azerbaijan Manat", "2005-10")
        assert aym["iso_entries"] == [{"entity": "AZERBAIJAN", "numeric": "945", "text": "2005-10"}]

    def test_what_list_three_does_not_give_is_null(self):
        aym = WITHDRAWN["AYM"]
        for field in ("minor_units", "replaced_by", "conversion_rate", "legal_tender_end", "legal_tender_end_source"):
            assert aym[field] is None, field
        assert aym["recheck_date"] == "2028-06-30"  # 2.0.0 R1 (D1): no-text-found
        assert "no minor unit and no replacement" in aym["note"]


class TestTheFixture:
    def test_it_is_the_list_three_the_registry_names(self):
        assert FACTS["published"] == "2026-01-01"
        assert "SIX ISO 4217 List Three (published 2026-01-01)" in REGISTRY["source"]["verified_against"]

    def test_it_is_complete(self):
        assert FACTS["row_count"] == len(FACTS["rows"]) and FACTS["code_count"] == len(ROWS)
