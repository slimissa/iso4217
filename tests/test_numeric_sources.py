"""
Withdrawn numerics that List Three does not give (2.0.0 C0, owner decision O4).

List Three lists XFO (ZZ01_Gold-Franc), XRE (ZZ02_RINET Funds Code) and XFU (ZZ05_UIC-Franc) with no CcyNbr, yet the
registry carried 955, 957 and 956. Each now says where its numeric comes from, in `numeric_source`:

  - XFU: SIX ISO 4217 amendment 157 (7 November 2013) withdraws the UIC-Franc "with immediate effect"; its row reads
    "ZZ05_UIC-Franc  UIC-Franc  ---  ---". The numeric is null and numeric_source cites the amendment.
  - XFO, XRE: no source settles them. They keep 955 and 957 with numeric_source null, and each note says the value is
    unsourced and a candidate question to the ISO 4217 Maintenance Agency.

numeric_reused is derived by tools/enrich_field.py, never by hand: XBB (956) is no longer reused; XBA (955) and XBC (957)
are while XFO and XRE hold those numbers.
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
TEXT = (ROOT / "iso4217.json").read_text(encoding="utf-8")
REGISTRY = json.loads(TEXT)
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
THREE = json.loads((ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
ACTIVE = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
A157 = ("https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
        "dl_currency_iso_amendment_157.pdf")


def _list_three_numerics(code: str) -> set:
    return {row["numeric"] for row in THREE["rows"] if row["code"] == code}


def test_numeric_source_is_on_exactly_the_records_list_three_gives_no_numeric():
    without = sorted(c for c in WITHDRAWN if _list_three_numerics(c) == {None})
    assert without == ["XFO", "XFU", "XRE"]
    assert sorted(c for c, r in WITHDRAWN.items() if "numeric_source" in r) == without


def test_every_other_withdrawn_numeric_is_one_list_three_gives():
    for code, rec in WITHDRAWN.items():
        if "numeric_source" in rec:
            continue
        assert rec["numeric"] in _list_three_numerics(code), code


def test_xfu_has_no_numeric_per_amendment_157():
    xfu = WITHDRAWN["XFU"]
    assert xfu["numeric"] is None
    assert xfu["numeric_source"] == A157
    assert '"ZZ05_UIC-Franc  UIC-Franc  ---  ---"' in xfu["note"]
    assert "amendment 157 (7 November 2013)" in xfu["note"]


@pytest.mark.parametrize("code, numeric", [("XFO", "955"), ("XRE", "957")])
def test_xfo_and_xre_keep_their_numeric_marked_unsourced(code, numeric):
    rec = WITHDRAWN[code]
    assert rec["numeric"] == numeric and rec["numeric_source"] is None
    assert rec["note"].endswith(f"Numeric {numeric} is not in List Three; unsourced; candidate question to the ISO 4217 "
                                "Maintenance Agency.")


def test_numeric_reused_follows_the_numerics_withdrawn_records_hold():
    assert {c: ACTIVE[c]["numeric_reused"] for c in ("XBA", "XBB", "XBC", "XBD")} == {
        "XBA": True, "XBB": False, "XBC": True, "XBD": False}
    r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "enrich_field.py"), "--field", "numeric_reused",
                        "--check"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr


def _errors(doc):
    return [e.message for e in jsonschema.Draft7Validator(SCHEMA).iter_errors(doc)]


def test_the_schema_requires_a_source_for_a_null_numeric():
    doc = copy.deepcopy(REGISTRY)
    xfu = next(r for r in doc["currencies"]["withdrawn"] if r["code"] == "XFU")
    del xfu["numeric_source"]
    assert any("'numeric_source' is a required property" in m for m in _errors(doc))
    xfu["numeric_source"] = None
    assert _errors(doc), "a null numeric with a null numeric_source must not validate"


def test_the_schema_accepts_the_registry():
    assert _errors(REGISTRY) == []


def test_the_write_path_corrects_a_value_already_set(tmp_path):
    # Until 2.0.0 C0 enrich_field.py only inserted a missing field: it said "NO CHANGES" while --check said WRONG.
    i = TEXT.index('        "code": "XBB",\n')
    j = TEXT.index('"numeric_reused": false,', i)
    reg = tmp_path / "iso4217.json"
    reg.write_text(TEXT[:j] + '"numeric_reused": true,' + TEXT[j + len('"numeric_reused": false,'):], encoding="utf-8")
    tool = [sys.executable, "-I", str(ROOT / "tools" / "enrich_field.py"), "--field", "numeric_reused",
            "--registry", str(reg)]
    assert subprocess.run(tool + ["--check"], capture_output=True, text=True, timeout=60).returncode == 1
    done = subprocess.run(tool, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0 and "Corrected: 1 value(s) already set: XBB" in done.stdout, done.stdout
    assert reg.read_text(encoding="utf-8") == TEXT
