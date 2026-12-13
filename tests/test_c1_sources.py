"""
2.0.0 session C1: "Every day the registry states, an issuer stated first."

Each value C1 sets names the document that states it; each value it removes had none. One section per patch:

  02  XFU: no minor unit and no symbol, per SIX ISO 4217 amendment 157 (its row: "ZZ05_UIC-Franc  UIC-Franc  ---  ---").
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
