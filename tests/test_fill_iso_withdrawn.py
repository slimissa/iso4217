"""tools/fill_iso_withdrawn.py (v2.0.0, ADR 0018): List Three facts -> each withdrawn record's iso_withdrawn and iso_entries.

The parsing rules, the latest-row rule, the byte-for-byte --check, and the committed data the tool wrote.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import fill_iso_withdrawn as f  # noqa: E402

TOOL = ROOT / "tools" / "fill_iso_withdrawn.py"
REGISTRY_TEXT = (ROOT / "iso4217.json").read_text(encoding="utf-8")
REGISTRY = json.loads(REGISTRY_TEXT)
FACTS = json.loads((ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))
WITHDRAWN = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"]}
# The 11 codes List Three does not list moved to the top-level historical_non_iso list in v2.0.0 (A2, ADR 0018).
NOT_IN_LIST_THREE: set[str] = set()
# v2.0.0 A3 (owner decision O3): ADF, SML, VAL, YUG and YUO were removed, no source for their existence.
HISTORICAL = {"MCF", "ARL", "ARM", "MKN", "YUR", "MXN_OLD"}


def run(*args) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(TOOL), *map(str, args)], capture_output=True, text=True, timeout=60)


class TestParsing:
    @pytest.mark.parametrize("text, expected", [
        ("2002-03", ("2002-03", "2002-03")),
        ("1990-07 to 1990-09", ("1990-07", "1990-09")),
        ("1989 to 1990", ("1989-01", "1990-12")),
        ("1978 to 1981", ("1978-01", "1981-12")),
        ("1989-1990", ("1989-01", "1990-12")),
    ])
    def test_each_form_list_three_uses(self, text, expected):
        assert f.parse_withdrawn(text) == expected

    @pytest.mark.parametrize("text", ["2002", "2002-3", "2002-13", "2002-03-31", "03/2002", "1990 to 1989",
                                      "1990-09 to 1990-07", "2002-03 ", "about 1990"])
    def test_any_other_form_is_refused(self, text):
        with pytest.raises(f.Fatal):
            f.parse_withdrawn(text)


class TestDerive:
    FACTS = {"published": "2026-01-01", "rows": [
        {"code": "AAA", "numeric": "001", "entity": "ONE", "text": "1999-01"},
        {"code": "AAA", "numeric": "001", "entity": "TWO", "text": "2002-03"},
        {"code": "AAA", "numeric": "001", "entity": "THREE", "text": "2001-06"},
        {"code": "BBB", "numeric": None, "entity": "ZZ", "text": "1989 to 1990"},
    ]}

    def test_the_latest_row_by_to_wins_and_every_row_is_kept_in_order(self):
        d = f.derive(self.FACTS)
        assert d["AAA"]["iso_withdrawn"] == {"text": "2002-03", "from": "2002-03", "to": "2002-03",
                                             "list_published": "2026-01-01"}
        assert [e["entity"] for e in d["AAA"]["iso_entries"]] == ["ONE", "TWO", "THREE"]

    def test_a_single_row_gives_a_one_entry_list_and_a_null_numeric_stays_null(self):
        d = f.derive(self.FACTS)
        assert d["BBB"]["iso_entries"] == [{"entity": "ZZ", "numeric": None, "text": "1989 to 1990"}]
        assert (d["BBB"]["iso_withdrawn"]["from"], d["BBB"]["iso_withdrawn"]["to"]) == ("1989-01", "1990-12")

    def test_an_ambiguous_latest_row_is_refused(self):
        facts = {"published": "2026-01-01", "rows": [
            {"code": "CCC", "numeric": "002", "entity": "A", "text": "1990-12"},
            {"code": "CCC", "numeric": "002", "entity": "B", "text": "1989 to 1990"}]}
        with pytest.raises(f.Fatal, match="ambiguous"):
            f.derive(facts)


class TestTheCommittedData:
    def test_check_passes(self):
        r = run("--check")
        assert r.returncode == 0, r.stdout + r.stderr

    def test_every_list_three_code_in_withdrawn_is_filled_and_no_other(self):
        listed = {r["code"] for r in FACTS["rows"]}
        filled = {c for c, rec in WITHDRAWN.items() if "iso_withdrawn" in rec}
        assert filled == set(WITHDRAWN) & listed
        assert set(WITHDRAWN) - filled == NOT_IN_LIST_THREE
        assert {h["code"] for h in REGISTRY["historical_non_iso"]} == HISTORICAL
        assert all(("iso_entries" in rec) == ("iso_withdrawn" in rec) for rec in WITHDRAWN.values())

    def test_frf_keeps_all_twelve_entries_in_list_three_order(self):
        entries = WITHDRAWN["FRF"]["iso_entries"]
        assert len(entries) == 12 and entries[0]["entity"] == "ANDORRA" and entries[-1]["entity"] == "SAINT-BARTHÉLEMY"
        assert WITHDRAWN["FRF"]["iso_withdrawn"]["text"] == "2002-03"

    @pytest.mark.parametrize("code, text, start, end", [
        ("DDM", "1990-07 to 1990-09", "1990-07", "1990-09"),
        ("VNC", "1989-1990", "1989-01", "1990-12"),
        ("RHD", "1978 to 1981", "1978-01", "1981-12"),
        ("CSJ", "1989 to 1990", "1989-01", "1990-12"),
    ])
    def test_ranges_are_parsed_per_adr_0018(self, code, text, start, end):
        iso = WITHDRAWN[code]["iso_withdrawn"]
        assert (iso["text"], iso["from"], iso["to"], iso["list_published"]) == (text, start, end, "2026-01-01")

    def test_the_fill_never_sets_a_day(self):
        # The fill writes ISO's month beside the other fields and never a day: A1 changed none of them. Since A3 (ADR 0006
        # amended) the fill also writes code_lifetime.to, and it is ISO's month too. 2.0.0 C1: FRF's day comes from the
        # French decrees (17 February 2002), not from List Three's 2002-03, and ADP's is still null.
        frf, adp = WITHDRAWN["FRF"], WITHDRAWN["ADP"]
        assert (frf["legal_tender_end"], frf["code_lifetime"]["to"], frf["conversion_rate"]) == (
            "2002-02-17", "2002-03", 6.55957)
        assert frf["legal_tender_end_source"].startswith("https://www.legifrance.gouv.fr/")
        assert (adp["legal_tender_end"], adp["code_lifetime"]["to"]) == (None, "2003-07")

    def test_the_fields_sit_right_after_recheck_date_in_the_files_style(self):
        # 2.0.0: after recheck_date, the line withdrawn_date (removed) used to follow; a null recheck_date (CUC, USS,
        # ANG) is an anchor too.
        # 2.0.0 R1 (decision D1): ADP's recheck_date is 2028-06-30 (no-text-found).
        assert ('        "recheck_date": "2028-06-30",\n        "iso_withdrawn": {"text": "2002-03", "from": "2002-03", '
                '"to": "2002-03", "list_published": "2026-01-01"},\n        "iso_entries": [\n'
                '          {"entity": "ANDORRA", "numeric": "250", "text": "2002-03"},\n') in REGISTRY_TEXT


class TestCheckFails:
    def _copy(self, tmp_path, text=REGISTRY_TEXT, facts=FACTS):
        reg, fx = tmp_path / "iso4217.json", tmp_path / "facts.json"
        reg.write_text(text, encoding="utf-8")
        fx.write_text(json.dumps(facts), encoding="utf-8")
        return reg, fx

    def test_on_a_hand_edit(self, tmp_path):
        bad = REGISTRY_TEXT.replace('"iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-03"',
                                    '"iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-04"', 1)
        reg, fx = self._copy(tmp_path, text=bad)
        assert run("--check", "--registry", reg, "--facts", fx).returncode == 1

    def test_on_a_changed_fixture(self, tmp_path):
        facts = json.loads(json.dumps(FACTS))
        facts["rows"][0]["text"] = "2003-02"
        reg, fx = self._copy(tmp_path, facts=facts)
        assert run("--check", "--registry", reg, "--facts", fx).returncode == 1

    def test_a_refill_is_byte_identical_and_only_adds_lines(self, tmp_path):
        stripped = f._OLD_FIELDS.sub("", REGISTRY_TEXT)
        reg, fx = self._copy(tmp_path, text=stripped)
        assert run("--registry", reg, "--facts", fx).returncode == 0
        assert reg.read_text(encoding="utf-8") == REGISTRY_TEXT
        assert set(stripped.splitlines()) <= set(REGISTRY_TEXT.splitlines())


HISTORICAL_RECORDS = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
# Every List Three text that is not a single month, and the month its range ends on (ADR 0018's parsing rules).
RANGE_TEXT_ENDS = {
    "1989 to 1990": "1990-12", "1978 to 1981": "1981-12", "1990-07 to 1990-09": "1990-09", "1989-1990": "1990-12"}


class TestCodeLifetime:
    """ADR 0006 as amended in v2.0.0 (owner decision O2): the fill writes code_lifetime.to; `from` is never touched."""

    def test_withdrawn_to_is_iso_withdrawn_to(self):
        for code, rec in WITHDRAWN.items():
            assert rec["code_lifetime"] == {"from": None, "to": rec["iso_withdrawn"]["to"]}, code

    def test_every_range_text_ends_on_its_last_month(self):
        ranges = {c: r for c, r in WITHDRAWN.items() if len(r["iso_withdrawn"]["text"]) != 7}
        assert len(ranges) == 16
        for code, rec in ranges.items():
            assert rec["code_lifetime"]["to"] == RANGE_TEXT_ENDS[rec["iso_withdrawn"]["text"]], code

    def test_historical_to_is_cldrs_or_null(self):
        for code, rec in HISTORICAL_RECORDS.items():
            cldr = (rec["origin"] or {}).get("cldr")
            assert rec["code_lifetime"]["to"] == (cldr["to"] if cldr else None), code
        assert HISTORICAL_RECORDS["MXN_OLD"]["code_lifetime"] == {"from": None, "to": None}
        assert HISTORICAL_RECORDS["MCF"]["code_lifetime"] == {"from": None, "to": "2002-02-17"}

    def test_check_fails_on_a_hand_edit_of_to(self, tmp_path):
        bad = REGISTRY_TEXT.replace('        "code": "FRF",\n        "code_lifetime": {"from": null, "to": "2002-03"},',
                                    '        "code": "FRF",\n        "code_lifetime": {"from": null, "to": "2002-04"},', 1)
        assert bad != REGISTRY_TEXT
        reg, fx = TestCheckFails()._copy(tmp_path, text=bad)
        assert run("--check", "--registry", reg, "--facts", fx).returncode == 1

    def test_check_fails_on_a_hand_edit_of_a_historical_to(self, tmp_path):
        bad = REGISTRY_TEXT.replace('    "code": "MCF",\n    "code_lifetime": {"from": null, "to": "2002-02-17"},',
                                    '    "code": "MCF",\n    "code_lifetime": {"from": null, "to": "1999-01-01"},', 1)
        assert bad != REGISTRY_TEXT
        reg, fx = TestCheckFails()._copy(tmp_path, text=bad)
        assert run("--check", "--registry", reg, "--facts", fx).returncode == 1

    def test_from_is_never_touched(self, tmp_path):
        text = REGISTRY_TEXT.replace('        "code": "FRF",\n        "code_lifetime": {"from": null,',
                                     '        "code": "FRF",\n        "code_lifetime": {"from": "1960-01-01",', 1)
        reg, fx = TestCheckFails()._copy(tmp_path, text=text)
        assert run("--registry", reg, "--facts", fx).returncode == 0
        assert '"code": "FRF",\n        "code_lifetime": {"from": "1960-01-01", "to": "2002-03"},' in reg.read_text(
            encoding="utf-8")
