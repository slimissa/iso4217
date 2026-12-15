"""
2.0.0 session C3: "Every number has a page."

One section per patch (patch 01, the Rust pin, is tests/test_ci_toolchain_pins.py):

  02  SKK and HRK: Article 1 of Council Regulations (EC) No 694/2008 and (EU) 2022/1208, read in the Official Journal
      (the maintainer's S4 and S5), quoted with the page; the rates equal the regulations'.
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
