"""
2.0.0 session C3: "Every number has a page."

One section per patch (patch 01, the Rust pin, is tests/test_ci_toolchain_pins.py):

  02  SKK and HRK: Article 1 of Council Regulations (EC) No 694/2008 and (EU) 2022/1208, read in the Official Journal
      (the maintainer's S4 and S5), quoted with the page; the rates equal the regulations'.
  03  LTL and BGN: the national texts for the last day. LTL's source becomes Law No XII-828, Article 26(1) (15 calendar
      days, legal-tender wording); BGN's note says that 31 January is the reading of "one month" (no counting rule).
      Neither day changes.
"""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
RECHECK = "2027-06-30"


def _records():
    return list(WITHDRAWN.values()) + list(HISTORICAL.values())


# --- 02: the Slovak and Croatian conversion regulations, read (owner decision P2) --------------------------------------

ARTICLE_1 = {
    # code: (OJ reference with page, Article 1's inserted line, the rate)
    "SKK": ("OJ L 195, 24.7.2008, p. 3", '"= 30,1260 Slovak korunas"', "30.1260"),
    "HRK": ("OJ L 187, 14.7.2022, p. 18", '"= 7,53450 Croatian kuna"', "7.53450"),
}


class TestTheTwoRegulationsRead:
    @pytest.mark.parametrize("code", sorted(ARTICLE_1))
    def test_the_note_quotes_article_1_with_its_page(self, code):
        oj, line, _ = ARTICLE_1[code]
        note = WITHDRAWN[code]["note"]
        assert f"({oj}), Article 1, inserts into Article 1 of Council Regulation (EC) No 2866/98" in note
        assert f"the line {line}" in note
        assert "not read" not in note

    @pytest.mark.parametrize("code", sorted(ARTICLE_1))
    def test_the_rate_equals_the_regulations(self, code):
        assert Decimal(repr(WITHDRAWN[code]["conversion_rate"])) == Decimal(ARTICLE_1[code][2])

    def test_no_note_in_the_registry_says_a_source_was_not_read(self):
        for r in _records():
            assert "was not read in this session" not in (r.get("note") or ""), r["code"]


# --- 03: national texts for the LTL and BGN last days (owner decision P3) -----------------------------------------------

LTL_LAW = "https://e-seimas.lrs.lt/rs/legalact/TAD/c0c22033d44011e39bf688e133d06adf"


class TestTheNationalTexts:
    def test_neither_day_changes(self):
        assert WITHDRAWN["LTL"]["legal_tender_end"] == "2015-01-15"
        assert WITHDRAWN["BGN"]["legal_tender_end"] == "2026-01-31"

    def test_ltl_is_sourced_to_article_26_and_keeps_the_ecb_as_second_quote(self):
        r = WITHDRAWN["LTL"]
        assert r["legal_tender_end_source"] == LTL_LAW
        note = r["note"]
        assert "Law No XII-828" in note and "Article 26(1)" in note
        assert "kaip teisėta ir privaloma priimti mokėjimo priemonė" in note  # legal tender, not just "payments"
        assert "15 kalendorinių dienų nuo euro įvedimo dienos" in note
        assert note.index("Article 26(1)") < note.index("Second quote: European Central Bank")
        assert "16/01/2015: Euro banknotes and coins become sole legal tender." in note

    def test_bgn_says_the_day_is_a_reading_of_one_month(self):
        note = WITHDRAWN["BGN"]["note"]
        assert "Article 24 gives a length, not a day" in note
        assert "counting the month as 1 to 31 January 2026 is the registry's reading" in note
        assert WITHDRAWN["BGN"]["legal_tender_end_source"] == "https://www.ecb.europa.eu/euro/changeover/bulgaria/html/index.en.html"
