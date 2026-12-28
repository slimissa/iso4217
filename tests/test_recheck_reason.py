"""2.0.0 R1, owner decision D1 (ADR 0018, amendment of 2026-12-24): recheck_date by what blocks the record.

A record with a recheck_date carries exactly one note passage "Recheck (2.0.0 R1): <category>[, <category>...]." naming
what blocks it; recheck_date is the earliest date of those categories (retry-source and mirror-only 2027-06-30,
two-readings and no-text-found 2028-06-30); a record with recheck_date null carries none. tools/validate.py
(validate_recheck_reason) checks it both ways. These tests use synthetic records; tests/test_r1_sources.py holds the
registry to it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402

ADR = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")


def _codes(note, recheck, historical=False):
    rec = {"code": "XXX", "recheck_date": recheck, "note": note}
    data = {"currencies": {"withdrawn": [] if historical else [rec]}, "historical_non_iso": [rec] if historical else []}
    return [e.code for e in validate.validate_recheck_reason(data)]


class TestTheCategories:
    def test_four_categories_two_dates(self):
        assert validate.RECHECK_CATEGORIES == {"retry-source": "2027-06-30", "mirror-only": "2027-06-30",
                                               "two-readings": "2028-06-30", "no-text-found": "2028-06-30"}

    @pytest.mark.parametrize("cat,date", sorted(validate.RECHECK_CATEGORIES.items()))
    def test_one_category_gives_its_date(self, cat, date):
        assert _codes(f"Some text. Recheck (2.0.0 R1): {cat}.", date) == []

    def test_several_take_the_earliest(self):
        assert _codes("Recheck (2.0.0 R1): two-readings, retry-source.", "2027-06-30") == []
        assert _codes("Recheck (2.0.0 R1): two-readings, no-text-found.", "2028-06-30") == []


class TestTheValidatorBothWays:
    def test_a_recheck_date_without_a_reason(self):
        assert _codes("No passage here.", "2028-06-30") == ["RECHECK_REASON_MISSING"]

    def test_a_reason_without_a_recheck_date(self):
        assert _codes("Recheck (2.0.0 R1): no-text-found.", None) == ["RECHECK_REASON_WITHOUT_DATE"]

    def test_no_reason_and_no_date_is_fine(self):
        assert _codes("Fully sourced.", None) == []

    def test_two_passages(self):
        assert _codes("Recheck (2.0.0 R1): no-text-found. Recheck (2.0.0 R2): no-text-found.",
                      "2028-06-30") == ["RECHECK_REASON_REPEATED"]

    def test_an_unknown_category(self):
        assert _codes("Recheck (2.0.0 R1): blocked-site.", "2027-06-30") == ["RECHECK_REASON_UNKNOWN"]

    def test_a_category_named_twice(self):
        assert _codes("Recheck (2.0.0 R1): no-text-found, no-text-found.", "2028-06-30") == ["RECHECK_REASON_UNKNOWN"]

    def test_the_wrong_date(self):
        assert _codes("Recheck (2.0.0 R1): no-text-found.", "2027-06-30") == ["RECHECK_REASON_DATE"]
        assert _codes("Recheck (2.0.0 R1): no-text-found, mirror-only.", "2028-06-30") == ["RECHECK_REASON_DATE"]

    @pytest.mark.parametrize("note", ["Recheck (2.0.0 R1) no-text-found.", "Recheck (R1): no-text-found.",
                                      "Recheck (2.0.0 R1): No-text-found.", "Recheck (2.0.0 R1): no-text-found"])
    def test_a_malformed_passage(self, note):
        assert _codes(note, "2028-06-30") == ["RECHECK_REASON_MALFORMED"]

    def test_historical_records_are_checked(self):
        assert _codes("No passage here.", "2028-06-30", historical=True) == ["RECHECK_REASON_MISSING"]


class TestAfterARetry:
    """2.0.3 D1 (owner decision D2): a passage tagged after 2.0.0 records a dated attempt; retry-source and mirror-only
    then wait until 2027-12-31, and the R1 table still holds every 2.0.0 passage."""

    def test_the_after_retry_table(self):
        assert validate.RECHECK_CATEGORIES_AFTER_RETRY == {"retry-source": "2027-12-31", "mirror-only": "2027-12-31",
                                                           "two-readings": "2028-06-30", "no-text-found": "2028-06-30"}

    @pytest.mark.parametrize("cat,date", sorted(validate.RECHECK_CATEGORIES_AFTER_RETRY.items()))
    def test_one_category_gives_its_date(self, cat, date):
        assert _codes(f"Some text. Recheck (2.0.3 D1): {cat}.", date) == []

    @pytest.mark.parametrize("cat", ["retry-source", "mirror-only"])
    def test_a_2_0_3_passage_with_the_r1_date(self, cat):
        assert _codes(f"Recheck (2.0.3 D1): {cat}.", "2027-06-30") == ["RECHECK_REASON_DATE"]

    @pytest.mark.parametrize("cat", ["retry-source", "mirror-only"])
    def test_a_2_0_0_passage_with_the_after_retry_date(self, cat):
        assert _codes(f"Recheck (2.0.0 R1): {cat}.", "2027-12-31") == ["RECHECK_REASON_DATE"]

    def test_several_take_the_earliest(self):
        assert _codes("Recheck (2.0.3 D1): retry-source, two-readings, no-text-found.", "2027-12-31") == []
        assert _codes("Recheck (2.0.3 D1): two-readings, no-text-found.", "2028-06-30") == []

    def test_the_tag_still_needs_a_session(self):
        assert _codes("Recheck (2.0.3): retry-source.", "2027-12-31") == ["RECHECK_REASON_MALFORMED"]

    def test_the_table_follows_the_tag(self):
        assert validate.recheck_table("2.0.0 R1") is validate.RECHECK_CATEGORIES
        assert validate.recheck_table("2.0.0 R2") is validate.RECHECK_CATEGORIES
        assert validate.recheck_table("2.0.3 D1") is validate.RECHECK_CATEGORIES_AFTER_RETRY


class TestTheAdr:
    def test_the_amendment_quotes_the_rule_it_amends(self):
        a = ADR.split("## Amendment (2026-12-24): `recheck_date` by what blocks the record", 1)[1]
        assert '"`recheck_date` says when to look again because\n**at least one source field of the record is still null**' in a
        for cat, date in validate.RECHECK_CATEGORIES.items():
            assert f"`{cat}`" in a and f"**{date}**" in a
        for kind in ("RECHECK_REASON_MISSING", "RECHECK_REASON_REPEATED", "RECHECK_REASON_WITHOUT_DATE",
                     "RECHECK_REASON_MALFORMED", "RECHECK_REASON_UNKNOWN", "RECHECK_REASON_DATE"):
            assert kind in a

    def test_the_recheck_after_retry_amendment(self):
        # 2.0.3 D1 (owner decision D2): the amendment quotes the point it amends and states both tables.
        a = ADR.split("## Amendment (2026-12-28): recheck after retry", 1)[1]
        assert "→ **2027-06-30**;\n`mirror-only`: the text was read only on a mirror" in a
        for cat, date in validate.RECHECK_CATEGORIES_AFTER_RETRY.items():
            assert f"`{cat}`" in a and f"**{date}**" in a
        assert "`recheck_table`" in a and "`RECHECK_CATEGORIES_AFTER_RETRY`" in a
        assert "Recheck (2.0.3 D1): ..." in a and "none is due that day any more" in a

    def test_adr_0005_wins_on_urls_in_notes(self):
        a = ADR.split("## Amendment (2026-12-24)", 1)[1]
        assert "ADR 0005 stands" in a
