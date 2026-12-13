"""
2.0.0 session C1: "Every day the registry states, an issuer stated first."

Each value C1 sets names the document that states it; each value it removes had none. One section per patch:

  02  XFU: no minor unit and no symbol, per SIX ISO 4217 amendment 157 (its row: "ZZ05_UIC-Franc  UIC-Franc  ---  ---").
  03  XFO: the note says what List Three states, and nothing no primary source supports.
  04  CUC, USS, ANG: a minor-unit source (USS: amendment 158's row) or a deadline (CUC, ANG: S3 and S5 state none).

recheck_date (owner decision P4): null only when legal_tender_end and minor_units_source are both sourced.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}

SIX = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
A157 = SIX + "dl_currency_iso_amendment_157.pdf"
A158 = SIX + "dl_currency_iso_amendment_158.pdf"
RECHECK = "2027-06-30"
LIST_THREE = json.loads((ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))


# --- 02: XFU (owner decision P2 of 2026-12-08) ---------------------------------------------------------------------

class TestXfuHasNoMinorUnitOrSymbol:
    def test_minor_units_and_symbol_are_null(self):
        xfu = WITHDRAWN["XFU"]
        assert (xfu["minor_units"], xfu["symbol"]) == (None, None)

    def test_the_minor_unit_cites_amendment_157(self):
        assert WITHDRAWN["XFU"]["minor_units_source"] == A157

    def test_the_note_quotes_the_row(self):
        note = WITHDRAWN["XFU"]["note"]
        assert '"ZZ05_UIC-Franc  UIC-Franc  ---  ---"' in note
        assert 'gives the minor unit as "---" and states no symbol' in note

    def test_the_python_wrapper_refuses_a_conversion(self):
        import sys

        sys.path.insert(0, str(ROOT / "wrappers" / "python"))
        from iso4217 import CurrencyRegistry

        xfu = CurrencyRegistry(ROOT / "iso4217.json").currency("XFU")
        assert xfu.minor_units is None and xfu.symbol is None and xfu.numeric is None
        try:
            xfu.to_minor(1)
        except ValueError as e:
            assert str(e) == "XFU has no known minor unit"
        else:
            raise AssertionError("to_minor() of an amount in XFU must be refused")


# --- 03: XFO's note (owner decision P3 of 2026-12-08) ----------------------------------------------------------------

class TestXfoNoteIsListThrees:
    # C0 found the note described the railways' UIC-Franc (that is XFU) and dated the withdrawal 2003.
    REMOVED = (
        "Special settlement currency used by the BIS for international rail transport liabilities.",
        "Withdrawn from ISO 4217 in 2003.",
        "Withdrawn without a direct currency successor.",
    )

    def test_the_note_states_list_threes_row(self):
        (row,) = [r for r in LIST_THREE["rows"] if r["code"] == "XFO"]
        note = WITHDRAWN["XFO"]["note"]
        assert f'ISO List Three (SIX, published {LIST_THREE["published"]}) lists XFO once' in note
        assert f'entity "{row["entity"]}", name "{row["name"]}", no numeric code, WthdrwlDt {row["text"]}.' in note
        assert row["numeric"] is None

    def test_no_removed_sentence_is_back(self):
        note = WITHDRAWN["XFO"]["note"]
        assert [s for s in self.REMOVED if s in note] == []
        for word in ("rail", "BIS", "2003", "successor"):
            assert word not in note, word

    def test_what_the_registry_says_of_itself_stays(self):
        note = WITHDRAWN["XFO"]["note"]
        assert "conversion_rate is null (ADR 0018: no placeholder rates)" in note
        assert "Numeric 955 is not in List Three; unsourced; candidate question to the ISO 4217 Maintenance Agency." in note


# --- 04: CUC, USS, ANG (owner decision P4 of 2026-12-08) --------------------------------------------------------------

class TestMinorUnitSourcesOrDeadlines:
    def test_uss_cites_amendment_158_whose_row_states_the_minor_unit(self):
        uss = WITHDRAWN["USS"]
        assert (uss["minor_units"], uss["minor_units_source"], uss["recheck_date"]) == (2, A158, None)
        assert 'amendment 158\'s row reads "UNITED STATES  US Dollar (Same day)  USS  998  2", minor unit 2' in uss["note"]

    def test_cuc_and_ang_have_none_and_a_deadline(self):
        # S3 (the Gaceta, Resolución 177/2020) and S5 (the CBCS FAQ) state no subdivision of CUC or of ANG; S5's
        # "cents" are the Caribbean guilder's (XCG).
        for code in ("CUC", "ANG"):
            r = WITHDRAWN[code]
            assert (r["minor_units_source"], r["recheck_date"]) == (None, RECHECK), code
            assert r["legal_tender_end"] is not None, code  # their day stays sourced


def test_recheck_date_is_null_only_when_the_day_and_the_minor_unit_are_both_sourced():
    for r in list(WITHDRAWN.values()) + list(HISTORICAL.values()):
        sourced = r["legal_tender_end"] is not None and r["minor_units_source"] is not None
        assert (r["recheck_date"] is None) == sourced, r["code"]
        if not sourced:
            assert r["recheck_date"] == RECHECK, r["code"]
