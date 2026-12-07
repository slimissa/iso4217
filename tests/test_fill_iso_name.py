"""tools/fill_iso_name.py (v1.10.0 B, brief D4): iso_name is ISO's name, written by the tool, never by hand."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "fill_iso_name.py"
sys.path.insert(0, str(ROOT / "tools"))

import fill_iso_name  # noqa: E402

TEXT = (ROOT / "iso4217.json").read_text(encoding="utf-8")
REGISTRY = json.loads(TEXT)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True, timeout=60)


class TestTheCommittedRegistry:
    def test_check_passes(self):
        r = run("--check")
        assert r.returncode == 0, r.stdout + r.stderr
        assert "List One (178 codes)" in r.stdout and "List Three (137 codes)" in r.stdout

    def test_every_active_and_withdrawn_record_has_one(self):
        for section in ("active", "withdrawn"):
            assert all(isinstance(r.get("iso_name"), str) and r["iso_name"] for r in REGISTRY["currencies"][section])

    def test_no_non_iso_or_historical_record_has_one(self):
        assert not [r["code"] for v in REGISTRY["non_iso"].values() for r in v if "iso_name" in r]
        assert not [r["code"] for r in REGISTRY["historical_non_iso"] if "iso_name" in r]

    def test_it_sits_right_after_name(self):
        assert TEXT.count('"iso_name": ') == len(REGISTRY["currencies"]["active"]) + len(REGISTRY["currencies"]["withdrawn"])
        assert '        "name": "Japanese Yen",\n        "iso_name": "Yen",\n' in TEXT

    def test_name_keeps_the_registrys_values(self):
        active = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
        withdrawn = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
        assert (active["JPY"]["name"], active["JPY"]["iso_name"]) == ("Japanese Yen", "Yen")
        assert (withdrawn["DEM"]["name"], withdrawn["DEM"]["iso_name"]) == ("German Mark", "Deutsche Mark")


class TestCheck:
    def test_a_hand_edit_fails_and_writing_restores_it(self, tmp_path):
        old = '        "name": "Japanese Yen",\n        "iso_name": "Yen",\n'
        reg = tmp_path / "iso4217.json"
        reg.write_text(TEXT.replace(old, old.replace('"Yen"', '"Japanese Yen"')), encoding="utf-8")
        r = run("--check", "--registry", str(reg))
        assert r.returncode == 1 and "is not what List One and List Three give" in r.stdout
        assert run("--registry", str(reg)).returncode == 0
        assert reg.read_text(encoding="utf-8") == TEXT

    def test_a_missing_iso_name_fails_and_writing_adds_it(self, tmp_path):
        old = '        "iso_name": "Deutsche Mark",\n'
        assert TEXT.count(old) == 1
        reg = tmp_path / "iso4217.json"
        reg.write_text(TEXT.replace(old, ""), encoding="utf-8")
        assert run("--check", "--registry", str(reg)).returncode == 1
        assert run("--registry", str(reg)).returncode == 0
        assert reg.read_text(encoding="utf-8") == TEXT


class TestNothingIsPicked:
    def test_a_withdrawn_code_whose_latest_rows_disagree_is_fatal(self):
        facts = {"rows": [{"code": "ABC", "text": "2001-01", "name": "Abc"},
                          {"code": "ABC", "text": "2001-01", "name": "Abc Dollar"}]}
        with pytest.raises(fill_iso_name.Fatal, match="not picked"):
            fill_iso_name.names_three(facts)

    def test_only_the_latest_row_names_a_withdrawn_code(self):
        facts = {"rows": [{"code": "HRK", "text": "1994-05", "name": "Croatian Kuna"},
                          {"code": "HRK", "text": "2023-01", "name": "Kuna"}]}
        assert fill_iso_name.names_three(facts) == {"HRK": "Kuna"}

    def test_a_fixture_row_without_a_name_is_fatal(self):
        with pytest.raises(fill_iso_name.Fatal, match="no name"):
            fill_iso_name.names_one({"codes": [{"code": "USD"}]})

    def test_an_active_code_list_one_does_not_list_is_fatal(self, tmp_path):
        one = {r["code"]: r["iso_name"] for r in REGISTRY["currencies"]["active"] if r["code"] != "USD"}
        three = {r["code"]: r["iso_name"] for r in REGISTRY["currencies"]["withdrawn"]}
        with pytest.raises(fill_iso_name.Fatal, match="active USD: List One does not list it"):
            fill_iso_name.fill(TEXT, one, three)
