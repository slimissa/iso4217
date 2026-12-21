"""
The v1.9.7 data corrections, held to their primary sources.

Each record moved to `withdrawn` is pinned to what its source states, quoted in SPEC.md of the v1.9.7 bundles:

  CUC  ISO 4217 amendment 178 (SIX, 4 February 2025): "The withdrawal process was completed within 180 days, ending on
       June 30, 2021". Resolución 177/2020 of the Banco Central de Cuba (Gaceta Oficial No. 73 Extraordinaria, 10 December
       2020), artículo TERCERO: "la tasa de cambio de veinticuatro (24) pesos cubanos por un (1) peso convertible".
       conversion_rate is "units of this currency per 1 unit of replacement" (schema.json; BGN 1.95583 per EUR), so 1/24.

  USS  ISO 4217 amendment 158 (SIX, 28 March 2014), "With immediate effect": "The US Dollar (Same day) is no longer in use
       and therefore will be removed from the ISO 4217 lists." A funds code of the US dollar, so one USS is one USD:
       conversion_rate 1.0, as for the withdrawn funds codes BEC, BEL, LUC, LUL, ESA and ESB (their currency's rate).

  ANG  Centrale Bank van Curaçao en Sint Maarten (caribbean-guilder.com/faq): "This means that you can make cash payments
       in NAf until June 30, 2025." "The exchange rate between the Netherlands-Antillean guilder and the Caribbean guilder
       is 1:1." Replaced by XCG.
  XCG  SIX List One (published 2026-09-17): Caribbean Guilder, XCG, 532, minor unit 2, for CURAÇAO and SINT MAARTEN (DUTCH
       PART). CBCS: "The Caribbean guilder is legal tender as of March 31, 2025"; "legally pegged to the U.S. dollar at a
       fixed exchange rate of US$1 = 1.79"; symbol Cg.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((PROJECT_ROOT / "iso4217.json").read_text(encoding="utf-8"))
ACTIVE = {c["code"]: c for c in REGISTRY["currencies"]["active"]}
WITHDRAWN = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"]}
LIST_THREE_PUBLISHED = "2026-01-01"


class TestCUC:
    def test_it_is_withdrawn_and_no_longer_active(self):
        assert "CUC" in WITHDRAWN and "CUC" not in ACTIVE

    def test_the_day_is_the_one_amendment_178_states(self):
        cuc = WITHDRAWN["CUC"]
        assert cuc["legal_tender_end"] == "2021-06-30"  # withdrawn_date until 2.0.0, which removed the alias
        assert cuc["code_lifetime"] == {"from": None, "to": "2021-06"}  # ISO's month (ADR 0006 amended, v2.0.0)

    def test_replaced_by_cup_at_the_rate_of_resolucion_177(self):
        cuc = WITHDRAWN["CUC"]
        assert cuc["replaced_by"] == "CUP"
        assert cuc["conversion_rate"] == pytest.approx(1 / 24, rel=1e-12), "CUC per CUP: 24 CUP for 1 CUC"
        assert cuc["conversion_rate"] * 24 == pytest.approx(1.0)

    def test_the_identity_fields_are_those_it_had_as_active(self):
        cuc = WITHDRAWN["CUC"]
        assert (cuc["numeric"], cuc["minor_units"], cuc["name"]) == ("931", 2, "Cuban Convertible Peso")

    def test_the_note_quotes_list_three_and_cites_both_sources(self):
        note = WITHDRAWN["CUC"]["note"]
        assert note.startswith(f"ISO List Three (SIX, published {LIST_THREE_PUBLISHED}): WthdrwlDt 2021-06.")
        assert "amendment 178 (SIX, 4 February 2025)" in note and "Resolución 177/2020" in note
        assert "veinticuatro (24) pesos cubanos por un (1) peso convertible" in note
        assert "still ISO-listed as active" not in note

    def test_the_source_is_the_resolution_not_the_unread_iso_page(self):
        url = WITHDRAWN["CUC"]["source_url"]
        assert url.endswith("/goc-2020-ex73.pdf") and "iso.org/obp" not in url


class TestUSS:
    def test_it_is_withdrawn_and_no_longer_active(self):
        assert "USS" in WITHDRAWN and "USS" not in ACTIVE

    def test_the_day_is_the_date_of_amendment_158_with_immediate_effect(self):
        uss = WITHDRAWN["USS"]
        # 2.0.0 C4 (owner decision A): USS was a funds code, never notes or coins, so legal_tender_end is null and
        # legal_tender_applicable false; amendment 158's date stays in the note as the day ISO removed the code.
        assert (uss["legal_tender_applicable"], uss["legal_tender_end"]) == (False, None)
        assert uss["legal_tender_end_source"].endswith("/dl_currency_iso_amendment_158.pdf")
        assert "Until 2.0.0 C4 legal_tender_end read 2014-03-28, the amendment's date: that is the day ISO removed" in uss["note"]
        assert uss["code_lifetime"] == {"from": None, "to": "2014-03"}  # ISO's month (ADR 0006 amended, v2.0.0)

    def test_replaced_by_usd_one_for_one_as_a_funds_code(self):
        uss = WITHDRAWN["USS"]
        assert (uss["replaced_by"], uss["conversion_rate"]) == ("USD", 1.0)
        # The rule the rate follows is ADR 0018's own ("a funds code of the same currency (USS to USD)"). The precedent
        # this test also named, BEC carrying BEF's euro rate, was withdrawn in 2.0.0 C5 (owner decision P1): BEC ended in
        # 1990, before the euro, so it has no euro successor and no rate.
        adr = (Path(__file__).resolve().parent.parent / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
        assert "where the code is a funds code of the same currency (USS to USD)" in adr
        assert (WITHDRAWN["BEC"]["replaced_by"], WITHDRAWN["BEC"]["conversion_rate"]) == (None, None)

    def test_the_identity_fields_are_those_it_had_as_active(self):
        uss = WITHDRAWN["USS"]
        assert (uss["numeric"], uss["minor_units"], uss["name"], uss["entity"]) == (
            "998", 2, "US Dollar (same day)", "United States")

    def test_the_note_quotes_list_three_and_amendment_158(self):
        note = WITHDRAWN["USS"]["note"]
        assert note.startswith(f"ISO List Three (SIX, published {LIST_THREE_PUBLISHED}): WthdrwlDt 2014-03.")
        assert "amendment 158 (SIX, 28 March 2014), with immediate effect" in note
        assert "is no longer in use and therefore will be removed from the ISO 4217 lists." in note
        assert "Not a separate currency." not in note and "Pegged 1:1" not in note

    def test_the_source_is_amendment_158(self):
        assert WITHDRAWN["USS"]["source_url"].endswith("/dl_currency_iso_amendment_158.pdf")

    def test_usn_is_untouched(self):
        assert ACTIVE["USN"]["numeric"] == "997" and "USN" not in WITHDRAWN


FAQ = "https://www.caribbean-guilder.com/faq"


class TestANG:
    def test_it_is_withdrawn_and_no_longer_active(self):
        assert "ANG" in WITHDRAWN and "ANG" not in ACTIVE

    def test_the_day_is_the_last_day_of_cash_payment_in_naf(self):
        ang = WITHDRAWN["ANG"]
        assert ang["legal_tender_end"] == "2025-06-30"  # withdrawn_date until 2.0.0, which removed the alias
        assert ang["code_lifetime"] == {"from": None, "to": "2025-03"}  # ISO's month (ADR 0006 amended, v2.0.0)

    def test_replaced_by_xcg_one_for_one(self):
        ang = WITHDRAWN["ANG"]
        assert (ang["replaced_by"], ang["conversion_rate"]) == ("XCG", 1.0)

    def test_the_identity_fields_are_those_it_had_as_active(self):
        ang = WITHDRAWN["ANG"]
        # The symbol stays the registry's (v1.9.7 changes no symbol); the CBCS says NAf was used.
        assert (ang["numeric"], ang["minor_units"], ang["name"], ang["symbol"], ang["entity"]) == (
            "532", 2, "Netherlands Antillean Guilder", "ƒ", "Curaçao and Sint Maarten")

    def test_the_note_quotes_list_three_and_the_cbcs_and_drops_the_stale_note(self):
        note = WITHDRAWN["ANG"]["note"]
        assert note.startswith(f"ISO List Three (SIX, published {LIST_THREE_PUBLISHED}): WthdrwlDt 2025-03")
        assert "This means that you can make cash payments in NAf until June 30, 2025." in note
        assert "The exchange rate between the Netherlands-Antillean guilder and the Caribbean guilder is 1:1." in note
        assert "not yet active" not in note

    def test_the_source_is_the_central_bank(self):
        assert WITHDRAWN["ANG"]["source_url"] == FAQ


class TestXCG:
    def test_it_is_active(self):
        assert "XCG" in ACTIVE and "XCG" not in WITHDRAWN

    def test_the_iso_fields_are_list_ones(self):
        x = ACTIVE["XCG"]
        assert (x["numeric"], x["minor_units"], x["name"], x["classification"]) == ("532", 2, "Caribbean Guilder", "circulating")

    def test_it_is_issued_for_curacao_and_sint_maarten_as_ang_was(self):
        x = ACTIVE["XCG"]
        assert x["countries"] == [{"code": "CW", "name": "Curaçao", "relationship": "issuing"},
                                  {"code": "SX", "name": "Sint Maarten", "relationship": "issuing"}]
        assert x["entity"] == WITHDRAWN["ANG"]["entity"]
        assert x["central_bank"] == "Centrale Bank van Curaçao en Sint Maarten"

    def test_the_peg_is_the_cbcs_statement(self):
        x = ACTIVE["XCG"]
        assert (x["pegged_to"], x["peg_type"], x["peg_rate"], x["peg_band_pct"], x["is_independent"]) == (
            "USD", "single", 1.79, 0.0, False)
        assert x["pegged_since"] == "2025-03-31", "the day XCG became legal tender; the source gives no earlier date"

    def test_symbol_and_numeric_reuse(self):
        x = ACTIVE["XCG"]
        assert x["symbol"] == "Cg"
        assert x["numeric_reused"] is True and WITHDRAWN["ANG"]["numeric"] == x["numeric"]

    def test_the_note_quotes_list_one_and_the_cbcs(self):
        note = ACTIVE["XCG"]["note"]
        assert note.startswith("ISO List One (SIX, published 2026-09-17): CURAÇAO and SINT MAARTEN (DUTCH PART)")
        assert "The Caribbean guilder is legal tender as of March 31, 2025" in note
        assert "fixed exchange rate of US$1 = 1.79." in note
        assert ACTIVE["XCG"]["source_url"] == FAQ


class TestReadmeCounts:
    """Every count the README states about the registry, held to iso4217.json (v1.9.7). tools/check_readme_drift.py reads
    only the summary sentence ("N active currencies ..."); the table rows, the schema sketch, the statistics table and the
    Parquet row count were unchecked, and a data patch must move them all."""

    README = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")

    def _expect(self, phrase: str):
        assert phrase in self.README, f"README.md does not say: {phrase!r}"

    def test_every_stated_count_matches_the_registry(self):
        a, w = len(ACTIVE), len(WITHDRAWN)
        cls = [c["classification"] for c in ACTIVE.values()]
        pegged = [c for c in ACTIVE.values() if c.get("pegged_to")]
        single = [c for c in pegged if c.get("peg_type") == "single"]
        for phrase in (
            f"| **Active ISO 4217 currencies** | {a} —",
            f"| **Withdrawn ISO 4217 currencies** | {w} —",
            f"active[]    {a} entries",
            f"withdrawn[] {w} entries",
            # v2.0.0 B (ADR 0003 Amendment 1): every classification present is counted, in the enum's order.
            f"| Active ISO currencies | {a} | " + ", ".join(
                f"{cls.count(v)} {v}" for v in ("circulating", "fund", "indexation", "settlement", "precious_metal",
                                                 "supranational_unit", "bond_market_unit", "testing", "no_currency")
                if cls.count(v)) + " |",
            f"| Withdrawn ISO currencies | {w} |",
            f"| Pegged active currencies | {len(pegged)} | {len(single)} single-anchor",
            # v2.0.0 (A3): the Parquet file carries historical_non_iso rows again.
            f"{a + w + len(REGISTRY['historical_non_iso'])} rows: {a} active, {w} withdrawn and "
            f"{len(REGISTRY['historical_non_iso'])} `historical_non_iso`.",
            f"is null for all {w} withdrawn entries.",
        ):
            self._expect(phrase)


def test_conversion_rate_has_one_direction_everywhere():
    # Revaluations store old units per new unit (SLL 1000 per SLE; BGN 1.95583 per EUR). A rate below 1 is legitimate only
    # where the old unit was worth more than the new one; CUC is the one such record v1.9.7 adds.
    assert WITHDRAWN["SLL"]["conversion_rate"] == 1000.0 and WITHDRAWN["BGN"]["conversion_rate"] == 1.95583


class TestTheSourceMetadata:
    """`source.verified_against` names SIX's lists once every v1.9.7 correction has landed (third v1.9.7 bundle, patch 04)."""

    SOURCE = REGISTRY["source"]

    def test_both_six_lists_are_named_with_their_publication_dates(self):
        named = self.SOURCE["verified_against"]
        assert "SIX ISO 4217 List One (published 2026-09-17)" in named
        assert f"SIX ISO 4217 List Three (published {LIST_THREE_PUBLISHED})" in named

    def test_last_verified_is_not_before_either_list(self):
        assert self.SOURCE["last_verified"] >= "2026-09-17" >= LIST_THREE_PUBLISHED

    def test_the_amendment_is_unchanged(self):
        # The lists are a verification source, not an amendment: amendment 180 is still the last one applied.
        assert self.SOURCE["last_amendment_applied"] == 180 and REGISTRY["meta"]["amendment"] == 180


class TestTheCuratedActiveSet:
    """tools/parse_source.py's ACTIVE_ISO_CODES follows the registry's active section (v1.9.7, patch 05)."""

    @staticmethod
    def _curated() -> set[str]:
        import ast
        tree = ast.parse((PROJECT_ROOT / "tools" / "parse_source.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "ACTIVE_ISO_CODES":
                return set(ast.literal_eval(node.value))
        raise AssertionError("ACTIVE_ISO_CODES not found")

    def test_cuc_is_not_in_it(self):
        assert "CUC" not in self._curated()

    def test_it_is_the_active_section(self):
        # USS was the one difference until it moved to `withdrawn` (v1.9.7, amendment 158); it was never in the curated set.
        assert "USS" not in self._curated()
        assert self._curated() == set(ACTIVE)
