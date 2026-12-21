"""
The 2.0.0 docs (session C0; owner decisions O1, O2, O3 of 2026-12-07).

  - ADR 0018 carries a dated amendment of decision 3: withdrawn_date is removed in 2.0.0, the release that introduces
    legal_tender_end, and the release is 2.0.0. The text approved on 2026-11-29 is kept and marked as planned.
  - Contributors are asked for the sources the repository checks (B's finding F3): no SWIFT table, no SIX amendment
    summary page, no "central bank official website" as a verification source.
  - The README states the 2.0.0 export shape: SQL 17 columns, CSV and Parquet 21, nine ADR 0018 columns.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ADR18 = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    start = text.index(heading)
    nxt = text.find("\n## ", start + len(heading))
    return text[start:] if nxt == -1 else text[start:nxt]


class TestAdr0018Amendment:
    HEADING = "## Amendment (2026-12-07): decision 3, and the release number"

    def test_it_exists_once(self):
        assert ADR18.count(self.HEADING) == 1

    def test_it_records_both_owner_decisions_and_the_migration(self):
        body = _section(ADR18, self.HEADING)
        assert "**The release is 2.0.0, not 1.10.0 (O1).**" in body
        assert "**`withdrawn_date` is removed in 2.0.0 (O2),**" in body
        assert "Read `legal_tender_end`" in body
        assert "CUC 2021-06-30, USS 2014-03-28, ANG 2025-06-30" in body

    def test_the_approved_text_is_kept_and_marked(self):
        assert "through the v1.10.x line, and is removed in v2.0.0. (As planned at the time. Amended 2026-12-07" in ADR18
        assert "removed in v2.0.0. (As decided on 2026-11-29. Amended 2026-12-07" in ADR18
        assert "Target release: v1.10.0 (minor; changes the schema), as planned at the time" in ADR18

    def test_every_remaining_v1_10_mention_is_marked_as_the_plan(self):
        for line in ADR18.splitlines():
            if "v1.10" in line:
                assert re.search(r"planned|as decided on 2026-11-29|reasoned on 2026-11-29|to ship as 2\.0\.0|"
                                 r"then labelled|Amended 2026-12-07|amends ADR 0018 decision 3|^above \(\"stays as an alias|"
                                 r"as its alias through a v1\.10\.x line", line), line


@pytest.mark.parametrize("path", ["CONTRIBUTING.md", ".github/ISSUE_TEMPLATE/currency_update.md"])
def test_contributors_are_asked_for_what_the_repository_checks(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    assert "SWIFT" not in text
    assert "amendment summary" not in text.lower()
    assert "Central bank official website" not in text
    assert "List One" in text and "List Three" in text and "iso.org" in text


def test_provenance_names_no_unchecked_cross_check():
    head = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8").split("## 2.", 1)[0]
    rows = {line.split("|")[1].strip(): line for line in head.splitlines() if line.startswith("| ") and "---" not in line}
    assert "tests/test_six_list_one_parity.py" in rows["Active ISO 4217 alphabetic codes"]
    assert "tests/test_six_list_three_parity.py" in rows["Withdrawn ISO 4217 codes"]
    assert "numeric_source" in rows["Numeric codes"]


def test_the_readme_states_the_2_0_0_export_shape():
    assert "one `currencies` table with twenty columns" in README  # 2.0.0 C3, C4, C6: + conversion_rate_source, legal_tender_applicable, succession
    assert "then ADR 0018's nine (" in README
    assert "Twenty-four columns: SQL's seven" in README
    assert "flat Parquet, 24 columns" in README
    assert "`withdrawn_date`, `code_lifetime_to`" not in README
