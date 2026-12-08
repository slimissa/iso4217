"""
XAD's provenance (2.0.0 C0, owner decision D6; B's finding F4).

B rebuilt XAD from List One alone and dropped the note that named the amendment adding it. SIX ISO 4217 amendment 179
(02 May 2025, effective 12 May 2025) is the primary source: it adds XAD to List One and List Two as a fund currency
code of the Arab Monetary Fund, numeric 396, minor unit 2. The values stay as List One gives them; the amendment
agrees, and it is the record's source_url.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
XAD = next(r for r in REGISTRY["currencies"]["active"] if r["code"] == "XAD")
A179 = ("https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
        "dl-currency-iso-amendment-179.pdf")


def test_source_url_is_the_amendment():
    assert XAD["source_url"] == A179


def test_the_note_names_the_amendment_and_its_dates():
    note = XAD["note"]
    assert "amendment 179, dated 02 May 2025" in note
    assert "effective 12 May 2025" in note
    assert "fund currency code of the Arab Monetary Fund" in note
    assert '"Arab Monetary Fund  Arab Accounting Dinar  XAD  396  2"' in note


def test_the_values_are_list_ones_and_the_amendment_agrees():
    assert (XAD["numeric"], XAD["minor_units"], XAD["classification"], XAD["entity"]) == (
        "396", 2, "fund", "Arab Monetary Fund")
    one = json.loads((ROOT / "tests" / "fixtures" / "six_list_one_facts.json").read_text(encoding="utf-8"))
    rows = [r for r in one["codes"] if r["code"] == "XAD"]
    assert rows and all((r["numeric"], r["minor_units"], r["is_fund"]) == ("396", 2, True) for r in rows)
