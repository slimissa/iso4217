"""The `x_codes` group of tests/cross_language_consistency.json (v1.10.0 B; ADR 0018 decision 1, ADR 0003 Amendment 1).

List One's X-codes are active ISO codes. The same vectors are read by the JavaScript (x_codes.test.js), Go
(x_codes_test.go) and Rust (`x_codes_fixture` in src/lib.rs) suites. This file runs the Python wrapper and the JavaScript
suite directly, and holds the fixture itself to iso4217.json, so a data change that is not carried into the fixture fails
here.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "wrappers" / "python"))

from iso4217 import CurrencyRegistry  # noqa: E402

FIXTURE = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))
GROUP = FIXTURE["x_codes"]
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
ACTIVE = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
SECTIONS = ("active", "withdrawn", "non_iso", "historical_non_iso")
REG = CurrencyRegistry(ROOT / "iso4217.json")


def python_fields(c) -> dict:
    return {
        "numeric": c.numeric, "name": c.name, "classification": c.classification, "minor_units": c.minor_units,
        "symbol": c.symbol, "central_bank": c.central_bank, "is_independent": c.is_independent,
        "country_count": len(c.countries), "iso_name": c.iso_name,
    }


class TestTheFixture:
    def test_it_covers_the_cases_the_brief_names(self):
        # XAU (a former commodity), XTS and XXX (added), and a currency without a symbol that formats (XAD).
        codes = {r["code"]: r for r in GROUP["records"]}
        assert set(codes) == {"XAU", "XTS", "XXX", "XAD"}
        assert all(r["section"] == "active" for r in GROUP["records"])
        assert codes["XAD"]["fields"]["symbol"] is None and codes["XAD"]["fields"]["minor_units"] == 2
        assert GROUP["format"] == [{"code": "XAD", "amount": 1000, "formatted": "XAD1,000.00"}]
        assert GROUP["unknown_minor_units"]["codes"] == ["XAU", "XTS", "XXX"]

    def test_the_vector_count_is_what_the_runners_count(self):
        assert GROUP["vector_count"] == len(GROUP["records"]) * (1 + len(SECTIONS) + len(GROUP["fields"])) + len(
            GROUP["format"]) + len(GROUP["unknown_minor_units"]["codes"])

    @pytest.mark.parametrize("rec", GROUP["records"], ids=lambda r: r["code"])
    def test_each_value_is_the_registrys(self, rec):
        s = ACTIVE[rec["code"]]
        want = {"numeric": s["numeric"], "name": s["name"], "classification": s["classification"],
                "minor_units": s["minor_units"], "symbol": s["symbol"], "central_bank": s["central_bank"],
                "is_independent": s["is_independent"], "country_count": len(s["countries"]),
                "iso_name": s["iso_name"]}
        assert rec["fields"] == want


class TestPythonWrapper:
    @pytest.mark.parametrize("rec", GROUP["records"], ids=lambda r: r["code"])
    def test_lookups(self, rec):
        assert REG.currency(rec["code"]) is REG.active(rec["code"]) is not None
        for section in SECTIONS:
            found = getattr(REG, section)(rec["code"]) is not None
            assert found == (section == rec["section"]), section

    @pytest.mark.parametrize("rec", GROUP["records"], ids=lambda r: r["code"])
    def test_fields(self, rec):
        got = python_fields(REG.currency(rec["code"]))
        assert list(got) == GROUP["fields"]
        assert got == rec["fields"]

    def test_format_without_a_symbol_prints_the_code(self):
        for v in GROUP["format"]:
            assert REG.currency(v["code"]).format(v["amount"]) == v["formatted"]

    def test_unknown_minor_units(self):
        u = GROUP["unknown_minor_units"]
        for code in u["codes"]:
            with pytest.raises(ValueError) as e:
                getattr(REG.currency(code), u["call"])(u["amount"])
            assert str(e.value) == u["message"].format(code=code)


class TestEveryRunner:
    def test_the_javascript_suite_runs_every_vector(self):
        node = shutil.which("node")
        assert node, "node is required: a contract that cannot run is not a contract (hygiene rule 7)"
        done = subprocess.run([node, "x_codes.test.js"], cwd=ROOT / "wrappers" / "javascript",
                              capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stdout + done.stderr
        assert f'X_CODES javascript vectors={GROUP["vector_count"]}' in done.stdout

    def test_go_suite_reads_the_group(self):
        text = (ROOT / "wrappers" / "go" / "x_codes_test.go").read_text(encoding="utf-8")
        assert '"x_codes"' in text and "X_CODES go vectors=" in text

    def test_rust_suite_reads_the_group(self):
        text = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "mod x_codes_fixture" in text and "X_CODES rust vectors=" in text

    def test_the_cross_language_script_runs_the_python_and_javascript_runners(self):
        script = (ROOT / "tools" / "check_cross_language.sh").read_text(encoding="utf-8")
        assert "tests/test_wrapper_x_codes.py" in script and "node x_codes.test.js" in script
