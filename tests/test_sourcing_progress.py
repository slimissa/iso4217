"""2.0.0 R1, owner decision D3 (2026-12-24): the README's sourcing progress.

(a) The counters are generated from iso4217.json by tools/sourcing_progress.py, between two markers in README.md, and
    tools/check_readme_drift.py (its "progress" check) fails when they are not the registry's.
(b) One row per session (C0 to C12, R1): codes, days sourced, rates sourced, owner decisions.
(c) The narrative paragraph moved word for word to docs/sourcing-log.md, linked from the README.
(d) No fact lost: every code the old paragraph named (as it stood at 2.0.0 C12, the base of R1) is in the log.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_readme_drift  # noqa: E402
import sourcing_progress  # noqa: E402

README = (ROOT / "README.md").read_text(encoding="utf-8")
LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
TOOL = ROOT / "tools" / "sourcing_progress.py"

# Every registry code the README's "Sourcing progress" paragraph named at 2.0.0 C12 (commit c5de0da), the paragraph
# that moved. 138 codes.
OLD_SECTION_CODES = [
    "ADP", "AFA", "ALK", "ANG", "AOK", "AON", "AOR", "ARA", "ARL", "ARM", "ARP", "ARY", "ATS", "AYM",
    "AZM", "BAD", "BEC", "BEF", "BEL", "BGJ", "BGK", "BGL", "BGN", "BOP", "BRB", "BRC", "BRE", "BRN",
    "BRR", "BUK", "BYB", "BYR", "CHC", "CSD", "CSJ", "CSK", "CUC", "CYP", "DDM", "DEM", "ECS", "ECV",
    "EEK", "ESA", "ESB", "ESP", "FIM", "FRF", "GEK", "GHC", "GHP", "GHS", "GNE", "GNF", "GNS", "GQE",
    "GRD", "GWE", "GWP", "HRD", "HRK", "IEP", "ILP", "ILR", "ISJ", "ITL", "LAJ", "LSM", "LTL", "LTT",
    "LUC", "LUF", "LUL", "LVL", "LVR", "MCF", "MGF", "MKN", "MLF", "MRO", "MTL", "MTP", "MVQ", "MXN_OLD",
    "MXP", "MZE", "MZM", "NIC", "NLG", "PEH", "PEI", "PES", "PLZ", "PTE", "RHD", "ROK", "ROL", "RON",
    "RUR", "SDD", "SIT", "SKK", "SLL", "SRG", "STD", "SUR", "TJR", "TMM", "TPE", "TRL", "UAK", "UGS",
    "UGW", "USS", "UYN", "UYP", "VEB", "VEF", "VNC", "XEU", "XFO", "XFU", "XRE", "YDD", "YUD", "YUM",
    "YUN", "YUR", "ZAL", "ZMK", "ZRN", "ZRZ", "ZWC", "ZWD", "ZWG", "ZWL", "ZWN", "ZWR",
]
SESSIONS = ["C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "R1", "R2", "D1"]  # 2.0.0 R2 adds its row; 2.0.3 D1 its


def _run(root, *args):
    return subprocess.run([sys.executable, "-I", str(TOOL), "--root", str(root), *args], capture_output=True, text=True,
                          timeout=60)


@pytest.fixture
def tree(tmp_path):
    shutil.copy(ROOT / "README.md", tmp_path / "README.md")
    shutil.copy(ROOT / "iso4217.json", tmp_path / "iso4217.json")
    return tmp_path


class TestTheGeneratedCounters:
    def test_the_readme_holds_the_registrys_counters(self):
        assert sourcing_progress.readme_block(README) == sourcing_progress.render(REGISTRY)
        assert _run(ROOT, "--check").returncode == 0

    def test_the_counts_are_the_registrys(self):
        c = sourcing_progress.counters(REGISTRY)
        recs = REGISTRY["currencies"]["withdrawn"] + REGISTRY["historical_non_iso"]
        assert c["day_w"] == sum(1 for r in REGISTRY["currencies"]["withdrawn"] if r["legal_tender_end"])
        assert c["rate_sourced"] == sum(1 for r in recs if r["conversion_rate_source"])
        assert c["all_sourced"] == sum(1 for r in recs if r["recheck_date"] is None)
        assert sum(c["recheck_dates"].values()) == c["records"] - c["all_sourced"]
        assert c["categories"]["no-text-found"] <= c["records"] - c["all_sourced"]

    def test_a_stale_count_is_drift(self, tree):
        text = (tree / "README.md").read_text(encoding="utf-8")
        stale = text.replace("| Minor unit sourced (`minor_units_source`) | 14 of the 135 |",
                             "| Minor unit sourced (`minor_units_source`) | 13 of the 135 |")
        assert stale != text
        (tree / "README.md").write_text(stale, encoding="utf-8")
        r = _run(tree, "--check")
        assert r.returncode == 1 and "DRIFT" in r.stdout
        assert check_readme_drift.check_progress(stale, set()) != []

    def test_write_puts_the_registrys_counters_back(self, tree):
        text = (tree / "README.md").read_text(encoding="utf-8")
        (tree / "README.md").write_text(text.replace("| 14 of the 135 |", "| 13 of the 135 |"), encoding="utf-8")
        assert _run(tree, "--write").returncode == 0
        assert (tree / "README.md").read_text(encoding="utf-8") == text
        assert _run(tree, "--check").returncode == 0

    def test_missing_markers_are_a_usage_error(self, tree):
        text = (tree / "README.md").read_text(encoding="utf-8")
        (tree / "README.md").write_text(text.replace(sourcing_progress.END, ""), encoding="utf-8")
        assert _run(tree, "--check").returncode == 2
        assert check_readme_drift.check_progress(text.replace(sourcing_progress.END, ""), set()) != []

    def test_the_drift_check_runs_it(self):
        assert check_readme_drift._CHECKS["progress"] is check_readme_drift.check_progress
        assert check_readme_drift.check_progress(README, set()) == []


class TestTheSessions:
    ROWS = {m.group(1): [x.strip() for x in m.group(2).split("|")]
            for m in re.finditer(r"^\| (C\d+|R\d+|D\d+) \|(.*)\|$", README, re.M)}  # 2.0.3 D1: + D rows

    def test_one_row_per_session(self):
        assert "| Session | Codes | Days sourced | Rates sourced | Owner decisions |" in README
        assert list(self.ROWS) == SESSIONS

    def test_the_days_and_rates_add_up_to_the_registrys(self):
        days = sum(int(re.match(r"\d+", r[1]).group()) for r in self.ROWS.values())
        rates = sum(int(re.match(r"\d+", r[2]).group()) for r in self.ROWS.values())
        c = sourcing_progress.counters(REGISTRY)
        # CUC's and ANG's days came before C1 (docs/sourcing-log.md).
        assert days + 2 == c["day_w"] + c["day_h"]
        assert rates == c["rate_sourced"]
        assert "CUC's and ANG's days came before C1" in README and "(CUC and ANG; since 2.0.0 C1" in LOG

    def test_r1s_row(self):
        assert self.ROWS["R1"][1:] == ["1", "1", "D1 to D3"]
        assert self.ROWS["D1"][1:] == ["1", "3", "D1 to D4"]  # 2.0.3 D1: its four owner decisions

    def test_r2s_row(self):
        assert self.ROWS["R2"][1:] == ["0", "0", "none"]


class TestTheLog:
    def test_the_readme_links_the_log(self):
        assert "[docs/sourcing-log.md](./docs/sourcing-log.md)" in README

    def test_the_paragraph_moved_word_for_word(self):
        para = [line for line in LOG.split("\n") if line.startswith("**Sourcing progress** (ADR 0018; one batch per session C)")]
        assert len(para) == 1 and len(para[0]) > 10000
        assert "**Sourcing progress** (ADR 0018; one batch per session C):" not in README

    @pytest.mark.parametrize("code", OLD_SECTION_CODES)
    def test_no_code_the_old_section_named_is_lost(self, code):
        assert re.search(r"\b" + re.escape(code) + r"\b", LOG), code
