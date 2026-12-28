"""2.0.0 R3 ("sign what is proven, list what is open"): the owner's decisions and the release's paperwork.

t01 the owner's decisions of 2026-12-25 on the Proposed ADRs, t02 ADR 0010's six rows checked against SIX's List One,
t03 the CHANGELOG's 2.0.0 section, t04 the 2.0.0 release claims. Each class is the guard its mutants in
tests/test_v200_mutations.py are run against. The tests hold before the release (heading "Unreleased", VERSION 1.9.7)
and on the release commit (heading dated, VERSION 2.0.0), so the release gate runs them too.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_release_claims as crc  # noqa: E402

D = ROOT / "docs" / "decisions"
ADR = {name: (D / f"{name}.md").read_text(encoding="utf-8") for name in (
    "classification-enum", "code-lifetime", "parquet-schema", "withdrawal-dates", "wrapper-lookup-contract",
    "wrapper-numeric-contract", "verification-doc-history", "rules-numbering", "country-currency-taxonomy")}
ACCEPTED = "Accepted 2026-12-25 by the owner"
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
# 2.0.1 M1: these tests run in every later release gate too, so they compare versions instead of naming 2.0.0 alone.
V = tuple(int(x) for x in VERSION.split("."))
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
PAST = REGISTRY["currencies"]["withdrawn"] + REGISTRY["historical_non_iso"]


def status_lines(text):
    return [l for l in text.splitlines() if l.startswith("**Status:**")]


# --- 01: the owner's decisions ----------------------------------------------------------------------------------------

class TestOwnerDecisions:
    @pytest.mark.parametrize("name, count", [
        ("classification-enum", 2), ("code-lifetime", 1), ("parquet-schema", 2), ("withdrawal-dates", 1),
        ("wrapper-lookup-contract", 3), ("wrapper-numeric-contract", 1), ("verification-doc-history", 1),
        ("country-currency-taxonomy", 1)])
    def test_the_decided_status_lines(self, name, count):
        decided = [l for l in status_lines(ADR[name]) if ACCEPTED in l]
        assert len(decided) == count, name
        assert not any("Proposed" in l.split(ACCEPTED)[0] for l in decided)

    def test_each_names_its_evidence(self):
        for name, text in ADR.items():
            for line in status_lines(text):
                if ACCEPTED in line and not line.startswith("**Status:** Accepted; Amendment 1"):
                    assert "Evidence:" in line, (name, line[:80])

    def test_only_adr_0016_stays_proposed(self):
        proposed = sorted(p.name for p in D.glob("*.md") for l in status_lines(p.read_text(encoding="utf-8"))
                          if "Proposed" in l and ACCEPTED not in l)
        assert proposed == ["rules-numbering.md"]
        assert "**2026-12-25:** the owner kept it Proposed at the 2.0.0 release." in ADR["rules-numbering"]

    def test_the_owed_runs_are_answered_with_the_owners_lines(self):
        assert ("- **Answered 2026-12-25:** the owner ran `tools/check_cross_language.sh` on his tree at 71d932c: "
                "\"OK: all 4 wrapper suites passed\".") in ADR["wrapper-lookup-contract"]
        assert ("\"OK: 39 verification doc(s) clean, 2 grandfathered: docs/v1.5.0-verification.md, "
                "docs/v1.5.4-verification.md\"") in ADR["verification-doc-history"]

    def test_adr_0013s_owed_items_are_deferred_and_kept(self):
        t = ADR["wrapper-numeric-contract"]
        owed = t.split("## Verification still owed\n\n### Deferred (not blocking acceptance)\n\n", 1)[1]
        for item in ("Council Regulation 1103/97 Art. 5", "No thousands separator", "Zero sign (v1.9.4)",
                     "Decimal-string input", "Go on arm64 not run", "Scale table"):
            assert item in owed, item


# --- 02: ADR 0010's six rows ------------------------------------------------------------------------------------------

L1 = "ISO 4217 List One, Pblshd 2026-09-17"


class TestAdr0010:
    T = ADR["country-currency-taxonomy"]

    def row(self, prefix):
        return next(l for l in self.T.splitlines() if l.startswith(prefix))

    @pytest.mark.parametrize("prefix, entry", [
        ("| 1 | AS ", 'CtryNm "AMERICAN SAMOA", CcyNm "US Dollar", Ccy USD, CcyNbr 840'),
        ("| 2 | AX ", 'CtryNm "ÅLAND ISLANDS", CcyNm "Euro", Ccy EUR, CcyNbr 978'),
        ("| 3 | TF ", 'CtryNm "FRENCH SOUTHERN TERRITORIES (THE)", CcyNm "Euro", Ccy EUR, CcyNbr 978'),
        ("| 4 | UM ", 'CtryNm "UNITED STATES MINOR OUTLYING ISLANDS (THE)", CcyNm "US Dollar", Ccy USD, CcyNbr 840'),
        ("| 5 | GS ", 'CtryNm "SOUTH GEORGIA AND THE SOUTH SANDWICH ISLANDS", CcyNm "No universal currency", no Ccy, no CcyNbr'),
        ("| 22 | XK ", "no CcyNtry names Kosovo"),
    ])
    def test_each_row_quotes_list_one_and_is_confirmed(self, prefix, entry):
        r = self.row(prefix)
        assert f"{L1}: {entry}" in r
        assert "| [Confirmed]" in r and "[Likely]" not in r and "[Guess]" not in r
        assert "OBP" not in r and "secondary mirrors" not in r.lower()

    def test_gs_says_what_list_one_does_not_confirm(self):
        assert "| [Confirmed] for List One's entry; GBP as the de facto currency rests on no list |" in self.row("| 5 | GS ")

    def test_the_owed_item_is_answered_and_cuc_is_kept(self):
        assert "OBP page not read this session" not in self.T
        assert '- **Answered 2026-12-25 (the six rows):**' in self.T and '`<ISO_4217 Pblshd="2026-09-17">`' in self.T
        assert "- **Open question, answered in v1.9.7:** whether CUC" in self.T

    def test_the_registry_carries_each_outcome(self):
        act = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
        rel = lambda cur, cc: [c["relationship"] for c in act[cur]["countries"] if c["code"] == cc]
        assert rel("USD", "AS") == rel("USD", "UM") == rel("EUR", "AX") == rel("EUR", "TF") == ["territory"]
        assert rel("GBP", "GS") == ["territory"] and rel("FKP", "GS") == [] and rel("EUR", "XK") == ["adopting"]


# --- 03: the CHANGELOG ------------------------------------------------------------------------------------------------

def section():
    m = re.search(r"^## \[2\.0\.0\] — (Unreleased|\d{4}-\d{2}-\d{2})$", CHANGELOG, re.M)
    assert m, "no 2.0.0 heading"
    return m, CHANGELOG[m.start():CHANGELOG.index("\n## [1.9.7]", m.start())]


class TestChangelog:
    def test_the_heading_is_unreleased_until_release_sh_dates_it(self):
        m, _ = section()
        # 2.0.1 M1: sections above 2.0.0 are later versions, staged ("— Unreleased") or released (RELEASE_PATTERN.md,
        # "The `[Unreleased]` rule"); before 2.0.0 was released, nothing dated sat above it.
        for h in re.findall(r"^## \[([\d.]+)\] — (.+)$", CHANGELOG[:m.start()], re.M):
            assert tuple(int(x) for x in h[0].split(".")) > (2, 0, 0), h
            assert h[1] == "Unreleased" or V > (2, 0, 0), h
        assert (m.group(1) == "Unreleased") == (V < (2, 0, 0))

    def test_the_headings(self):
        _, s = section()
        heads = re.findall(r"^### (.+)$", s, re.M)
        assert heads == ["Breaking changes", "What consumers read", "Added", "Changed", "Fixed", "Removed",
                         "Known open items"]

    def test_the_consumers_counts_are_the_registrys(self):
        _, s = section()
        act, wd, hist = (REGISTRY["currencies"]["active"], REGISTRY["currencies"]["withdrawn"],
                         REGISTRY["historical_non_iso"])
        # 2.0.3 D1: the 2.0.0 section is released history; its day and rate-source counts are 2.0.0's, frozen here
        # (35 days, 61 sourced rates), since 2.0.3 D1 sourced MLF's day and GWP's, MLF's and ECS's rates.
        lte = 35
        assert sum(1 for r in PAST if r["legal_tender_end"]) >= lte
        assert (f"`all_active()` has {len(act)} entries, `all_withdrawn()` {len(wd)} and the new `historical_non_iso` "
                f"list {len(hist)};\nevery export has {len(act) + len(wd) + len(hist)} rows.") in s
        assert f"`legal_tender_end` has a day on {lte} of the {len(PAST)} withdrawn and historical records" in s
        rates = sum(1 for r in PAST if r["conversion_rate"] is not None)
        src = 61  # 2.0.0's count (above)
        assert sum(1 for r in PAST if r["conversion_rate"] is not None and r["conversion_rate_source"]) >= src
        assert f"{rates} carry a `conversion_rate`, {src} of them with the" in s

    def test_the_symbols_that_were_codes_are_null(self):
        _, s = section()
        m = re.search(r"\*\*`symbol` is null where 1\.9\.7 gave the code itself\*\* \((\d+) records\): ([A-Z, \n]+)\.", s)
        codes = [c.strip() for c in m.group(2).replace("\n", " ").split(",")]
        assert len(codes) == int(m.group(1)) == 53
        every = {r["code"]: r for r in REGISTRY["currencies"]["active"] + PAST}
        every |= {r["code"]: r for g in REGISTRY["non_iso"].values() for r in g}
        assert all(every[c]["symbol"] is None for c in codes)

    def test_known_open_items_are_the_registrys(self):
        _, s = section()
        known = s.split("### Known open items", 1)[1]
        # 2.0.3 D1: the section is 2.0.0's released history; its recheck counts are 2.0.0's, frozen here, since 2.0.3 D1
        # re-dated the eleven records due 2027-06-30 (tests/test_d1_sources.py).
        dates = Counter({"2027-06-30": 11, "2028-06-30": 115})
        cats = Counter({"retry-source": 7, "mirror-only": 5, "two-readings": 7, "no-text-found": 126})
        assert (f"is set on {sum(dates.values())} records: {dates['2027-06-30']} on 2027-06-30 and "
                f"{dates['2028-06-30']} on 2028-06-30.") in known
        for cat, date in (("retry-source", "2027"), ("mirror-only", "2027"), ("two-readings", "2028"),
                          ("no-text-found", "2028")):
            assert re.search(rf"{cat}\s+{cats[cat]} \({date}-06-30\)", known), cat
        for item in ("**ADR 0016**", "**XRP's `introduced`**", "**GS and XK**", "**The Dependabot branch**"):
            assert item in known, item


# --- 04: the release claims -------------------------------------------------------------------------------------------

WRITTEN = {"VERSION", "wrappers/python/setup.py", "wrappers/javascript/package.json", "wrappers/rust/Cargo.toml"}


def written_by_release_sh(claim):
    c = claim.get("contains", "")
    return claim["file"] in WRITTEN or c in ('"version": "2.0.0"', "registry-2.0.0", "## [2.0.0] — 20")


class TestClaims:
    CLAIMS = json.loads((ROOT / "tools" / "release_claims.json").read_text(encoding="utf-8"))["2.0.0"]

    def test_the_strings_release_sh_writes(self):
        assert sum(map(written_by_release_sh, self.CLAIMS)) == 7

    def test_the_data_claims_hold_now(self):
        for claim in self.CLAIMS:
            if not written_by_release_sh(claim):
                assert crc.check_claim(claim)[0], claim

    def test_the_version_claims_hold_only_after_the_release(self):
        held = {c["file"] + " " + c.get("contains", ""): crc.check_claim(c)[0] for c in self.CLAIMS if written_by_release_sh(c)}
        if V == (2, 0, 0):
            assert all(held.values()), held
        elif V < (2, 0, 0):
            assert not any(held.values()), held
        else:  # 2.0.1 M1: a later release rewrote the version strings; only 2.0.0's dated heading stays
            assert held == {k: k == "CHANGELOG.md ## [2.0.0] — 20" for k in held}, held
