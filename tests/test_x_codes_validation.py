"""validate.py and schema.json on List One's X-codes (v1.10.0 B, ADR 0018 decision 1, ADR 0003 Amendment 1).

An X-code may have no country and a null minor unit, central bank and independence flag, because List One states none of
them. A currency of a country (circulating, indexation, settlement) may not: the schema's if/then and validate.py's
NULL_ON_A_CURRENCY both refuse it. Each case runs the tool as a subprocess on an edited copy of the registry.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TEXT = (ROOT / "iso4217.json").read_text(encoding="utf-8")


def _validate(tmp_path: Path, data: dict, *flags: str) -> subprocess.CompletedProcess:
    reg = tmp_path / "iso4217.json"
    reg.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    shutil.copy(ROOT / "schema.json", tmp_path / "schema.json")
    return subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "validate.py"), "--registry", str(reg), *flags],
                          capture_output=True, text=True, timeout=120)


def _with(code: str, **fields) -> dict:
    data = json.loads(TEXT)
    rec = next(c for c in data["currencies"]["active"] if c["code"] == code)
    rec.update(fields)
    return data


def test_the_committed_x_codes_validate(tmp_path):
    r = _validate(tmp_path, json.loads(TEXT))
    assert r.returncode == 0, r.stdout[-2000:]


def test_an_x_code_may_leave_all_four_unstated():
    xau = next(c for c in json.loads(TEXT)["currencies"]["active"] if c["code"] == "XAU")
    assert (xau["countries"], xau["minor_units"], xau["central_bank"], xau["is_independent"]) == ([], None, None, None)


@pytest.mark.parametrize("field", ["minor_units", "central_bank", "is_independent"])
def test_a_currency_with_a_null_is_refused_by_validate_py(tmp_path, field):
    r = _validate(tmp_path, _with("USD", **{field: None}), "--no-schema")
    assert r.returncode != 0
    assert "NULL_ON_A_CURRENCY" in r.stdout and f"USD is 'circulating' but its {field} is null" in r.stdout


@pytest.mark.parametrize("field", ["minor_units", "central_bank", "is_independent"])
def test_a_currency_with_a_null_is_refused_by_the_schema(tmp_path, field):
    r = _validate(tmp_path, _with("USD", **{field: None}))
    assert r.returncode != 0 and "schema" in r.stdout.lower()


def test_a_currency_with_no_country_is_refused(tmp_path):
    r = _validate(tmp_path, _with("USD", countries=[]), "--no-schema")
    assert r.returncode != 0 and "USD" in r.stdout


def test_an_x_code_classified_as_a_currency_loses_its_exemption(tmp_path):
    r = _validate(tmp_path, _with("XAU", classification="circulating"), "--no-schema")
    assert r.returncode != 0 and "NULL_ON_A_CURRENCY" in r.stdout
