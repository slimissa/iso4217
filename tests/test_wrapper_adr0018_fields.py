"""The `adr0018_fields` group of tests/cross_language_consistency.json (v2.0.0; ADR 0018, ADR 0015 Amendment 2).

The same vectors are read by the JavaScript (adr0018_fields.test.js), Go (adr0018_fields_test.go) and Rust
(`adr0018_fields_fixture` in src/lib.rs) suites. This file runs the Python wrapper and the JavaScript suite directly, and
holds the fixture itself to iso4217.json, so a data change that is not carried into the fixture fails here.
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
GROUP = FIXTURE["adr0018_fields"]
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
SECTIONS = ("active", "withdrawn", "non_iso", "historical_non_iso")
REG = CurrencyRegistry(ROOT / "iso4217.json")


def python_fields(c) -> dict:
    iso, life, origin = c.iso_withdrawn or {}, c.code_lifetime or {}, c.origin or {}
    return {
        "minor_units": c.minor_units, "replaced_by": c.replaced_by,
        "conversion_rate": None if c.conversion_rate is None else float(c.conversion_rate),
        "legal_tender_end": c.legal_tender_end,
        "legal_tender_end_source": c.legal_tender_end_source, "recheck_date": c.recheck_date,
        "iso_withdrawn_text": iso.get("text"), "iso_withdrawn_to": iso.get("to"), "code_lifetime_to": life.get("to"),
        "synthetic": c.synthetic, "iso_equivalent": c.iso_equivalent,
        "origin_text": origin.get("text"), "origin_source": origin.get("source"),
        "iso_name": c.iso_name,  # v2.0.0 B: List Three's name for a withdrawn code; None for historical_non_iso
        "numeric": c.numeric,  # 2.0.0 C1: None for XFU (SIX amendment 157), owner decision of 2026-12-08
        "conversion_rate_source": c.conversion_rate_source,  # 2.0.0 C3
        "legal_tender_applicable": c.legal_tender_applicable,  # 2.0.0 C4
        "succession": c.succession,  # 2.0.0 C6
    }


class TestTheFixture:
    def test_it_covers_the_cases_adr_0018_names(self):
        codes = {r["code"]: r for r in GROUP["records"]}
        assert {"CUC", "AYM", "ZWL", "MXN_OLD", "MCF"} <= set(codes)
        f = {c: r["fields"] for c, r in codes.items()}
        assert f["AYM"]["minor_units"] is None and f["AYM"]["replaced_by"] is None  # O1
        # 2.0.0 C6: ZWL's former placeholder is SIX's factor to ZWG (amendment 177), not 1.0 and not a day.
        assert f["ZWL"]["conversion_rate"] == 2498.7242 and f["ZWL"]["replaced_by"] == "ZWG"
        assert f["ZWL"]["legal_tender_end"] is None
        assert f["MXN_OLD"]["synthetic"] is True and codes["MXN_OLD"]["section"] == "historical_non_iso"
        assert f["MCF"]["origin_text"] == "Unicode CLDR currency code, not ISO 4217"
        # 2.0.0 C1 (owner decision of 2026-12-08): XFU's numeric is null in all four wrappers, pinned here.
        assert "numeric" in GROUP["fields"] and f["XFU"]["numeric"] is None and f["CUC"]["numeric"] == "931"

    def test_the_vector_count_is_what_the_runners_count(self):
        assert GROUP["vector_count"] == len(GROUP["records"]) * (len(GROUP["fields"]) + 5) + len(
            GROUP["unknown_minor_units"]["calls"])

    @pytest.mark.parametrize("rec", GROUP["records"], ids=lambda r: r["code"])
    def test_each_value_is_the_registrys(self, rec):
        source = {r["code"]: r for r in (REGISTRY["currencies"]["withdrawn"] if rec["section"] == "withdrawn"
                                         else REGISTRY["historical_non_iso"])}[rec["code"]]
        iso, life, origin = source.get("iso_withdrawn") or {}, source.get("code_lifetime") or {}, source.get("origin") or {}
        want = {
            "minor_units": source["minor_units"], "replaced_by": source.get("replaced_by"),
            "conversion_rate": None if source.get("conversion_rate") is None else float(source["conversion_rate"]),
            "legal_tender_end": source.get("legal_tender_end"),
            "legal_tender_end_source": source.get("legal_tender_end_source"),
            "recheck_date": source.get("recheck_date"), "iso_withdrawn_text": iso.get("text"),
            "iso_withdrawn_to": iso.get("to"), "code_lifetime_to": life.get("to"), "synthetic": source.get("synthetic"),
            "iso_equivalent": source.get("iso_equivalent"), "origin_text": origin.get("text"),
            "origin_source": origin.get("source"), "iso_name": source.get("iso_name"),
            "numeric": source["numeric"],
            "conversion_rate_source": source.get("conversion_rate_source"),
            "legal_tender_applicable": source.get("legal_tender_applicable"),
            "succession": source.get("succession"),
        }
        assert rec["fields"] == want


class TestPythonWrapper:
    @pytest.mark.parametrize("rec", GROUP["records"], ids=lambda r: r["code"])
    def test_lookups(self, rec):
        assert REG.currency(rec["code"]) is not None, "currency() must still find a code that left withdrawn"
        for section in SECTIONS:
            found = getattr(REG, section)(rec["code"]) is not None
            assert found == (section == rec["section"]), section

    @pytest.mark.parametrize("rec", GROUP["records"], ids=lambda r: r["code"])
    def test_fields(self, rec):
        got = python_fields(REG.currency(rec["code"]))
        assert list(got) == GROUP["fields"]
        assert got == rec["fields"]

    def test_unknown_minor_units(self):
        u = GROUP["unknown_minor_units"]
        c = REG.currency(u["code"])
        for call in u["calls"]:
            with pytest.raises(ValueError) as e:
                getattr(c, call)(u["amount"])
            assert str(e.value) == u["message"], call


class TestEveryRunner:
    def test_the_javascript_suite_runs_every_vector(self):
        node = shutil.which("node")
        assert node, "node is required: a contract that cannot run is not a contract (hygiene rule 7)"
        done = subprocess.run([node, "adr0018_fields.test.js"], cwd=ROOT / "wrappers" / "javascript",
                              capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stdout + done.stderr
        assert f'ADR0018_FIELDS javascript vectors={GROUP["vector_count"]}' in done.stdout

    def test_go_suite_reads_the_group(self):
        text = (ROOT / "wrappers" / "go" / "adr0018_fields_test.go").read_text(encoding="utf-8")
        assert '"adr0018_fields"' in text and "ADR0018_FIELDS go vectors=" in text

    def test_rust_suite_reads_the_group(self):
        text = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "mod adr0018_fields_fixture" in text and "ADR0018_FIELDS rust vectors=" in text

    def test_the_cross_language_script_runs_the_python_and_javascript_runners(self):
        script = (ROOT / "tools" / "check_cross_language.sh").read_text(encoding="utf-8")
        assert "tests/test_wrapper_adr0018_fields.py" in script and "node adr0018_fields.test.js" in script


class TestWithdrawnDateIsGone:
    """2.0.0 C0 (owner decision O2): the deprecated alias of legal_tender_end leaves all four wrappers, the CLI and the
    fixture in the release that introduces legal_tender_end. Consumers read legal_tender_end."""

    ACCESSORS = {
        "wrappers/python/iso4217.py": "def withdrawn_date",
        "wrappers/javascript/index.js": "get withdrawnDate",
        "wrappers/javascript/index.d.ts": "withdrawnDate",
        "wrappers/go/iso4217.go": "WithdrawnDate",
        "wrappers/rust/src/lib.rs": "pub withdrawn_date",
        "wrappers/python/iso4217_cli.py": '"withdrawn_date",',
    }

    @pytest.mark.parametrize("path", sorted(ACCESSORS))
    def test_no_wrapper_defines_it(self, path):
        assert self.ACCESSORS[path] not in (ROOT / path).read_text(encoding="utf-8")

    def test_the_python_currency_has_no_such_attribute(self):
        cuc = CurrencyRegistry().currency("CUC")
        assert not hasattr(cuc, "withdrawn_date")
        assert cuc.legal_tender_end == "2021-06-30"

    def test_the_fixture_has_no_such_vector(self):
        assert "withdrawn_date" not in GROUP["fields"]
        assert all("withdrawn_date" not in r["fields"] for r in GROUP["records"])


class TestAWithdrawnCodeWithoutASymbol:
    """2.0.0 C10 (owner decision P3): the `withdrawn_format` group. A withdrawn code whose symbol is null formats with
    its code in the symbol's place (README). The JavaScript, Go and Rust suites read the same group."""
    WF = FIXTURE["withdrawn_format"]
    WITHDRAWN = {r["code"]: r for r in json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))["currencies"]["withdrawn"]}

    def test_the_fixture_is_the_registrys(self):
        # 2.0.0 C11 (P1): LVR and ROL joined PLZ and GEK.
        assert [v["code"] for v in self.WF["format"]] == ["PLZ", "GEK", "LVR", "ROL"]
        for v in self.WF["format"]:
            r = self.WITHDRAWN[v["code"]]
            assert r["symbol"] is None and r["minor_units"] is not None

    @pytest.mark.parametrize("v", FIXTURE["withdrawn_format"]["format"], ids=lambda v: v["code"])
    def test_python_formats_with_the_code(self, v):
        c = REG.withdrawn(v["code"])
        assert c is not None and c.symbol is None
        assert c.format(v["amount"]) == v["formatted"]

    def test_every_other_runner_reads_the_group(self):
        js = (ROOT / "wrappers" / "javascript" / "test.js").read_text(encoding="utf-8")
        go = (ROOT / "wrappers" / "go" / "withdrawn_format_test.go").read_text(encoding="utf-8")
        rs = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "vectors.withdrawn_format.format" in js
        assert '`json:"withdrawn_format"`' in go and "func TestWithdrawnFormatFixture" in go
        assert "mod withdrawn_format_fixture" in rs and '.get("withdrawn_format")' in rs


class TestActiveNonIsoFormatFixture:
    """2.0.0 R1 (owner decision D2): the `active_non_iso_format` group. An active or non_iso code whose symbol is null
    formats with its code in the symbol's place, as a withdrawn one does. The JavaScript, Go and Rust suites read the
    same group."""
    G = FIXTURE["active_non_iso_format"]
    DATA = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
    ACTIVE = {r["code"]: r for r in DATA["currencies"]["active"]}
    NON_ISO = {r["code"]: r for cat in DATA["non_iso"].values() for r in cat}

    def test_the_fixture_is_the_registrys(self):
        assert [(v["section"], v["code"]) for v in self.G["format"]] == [
            ("active", "BOV"), ("active", "CLF"), ("active", "VED"), ("active", "USN"), ("non_iso", "TUSD")]
        for v in self.G["format"]:
            r = (self.ACTIVE if v["section"] == "active" else self.NON_ISO)[v["code"]]
            assert r["symbol"] is None and r["minor_units"] is not None

    @pytest.mark.parametrize("v", FIXTURE["active_non_iso_format"]["format"], ids=lambda v: v["code"])
    def test_python_formats_with_the_code(self, v):
        c = REG.active(v["code"]) if v["section"] == "active" else REG.non_iso(v["code"])
        assert c is not None and c.symbol is None
        assert c.format(v["amount"]) == v["formatted"]

    def test_every_other_runner_reads_the_group(self):
        js = (ROOT / "wrappers" / "javascript" / "test.js").read_text(encoding="utf-8")
        go = (ROOT / "wrappers" / "go" / "active_non_iso_format_test.go").read_text(encoding="utf-8")
        rs = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "vectors.active_non_iso_format.format" in js
        assert '`json:"active_non_iso_format"`' in go and "func TestActiveNonIsoFormatFixture" in go
        assert "mod active_non_iso_format_fixture" in rs and '.get("active_non_iso_format")' in rs
