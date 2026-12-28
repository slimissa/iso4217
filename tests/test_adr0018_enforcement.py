"""ADR 0018's enforcement table, v2.0.0 (A2 patch 11). Each rule fails on its own defect.

  No month-derived days          here: a day on the first or last of ISO's month needs an issuer source
  Source required, not iso.org   tools/check_provenance.py
  No ISO claim outside List 3    tools/check_provenance.py, tools/validate.py
  No placeholder rates           tests/test_conversion_rates.py
  Re-check existing values       tools/enrich_field.py --check (the v1.9.7 numeric_reused gap)
  Recheck dates                  tools/check_registry_freshness.py fails the day after a recheck_date
"""
from __future__ import annotations

import calendar
import copy
import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import check_provenance as cp  # noqa: E402

TEXT = (ROOT / "iso4217.json").read_text(encoding="utf-8")
REGISTRY = json.loads(TEXT)
WITHDRAWN = REGISTRY["currencies"]["withdrawn"]


def _month_edges(month: str) -> set[str]:
    y, m = map(int, month.split("-"))
    return {f"{month}-01", f"{month}-{calendar.monthrange(y, m)[1]:02d}"}


def month_derived(records: list[dict]) -> list[str]:
    """Codes whose legal_tender_end is the first or last day of an iso_withdrawn month with no issuer source."""
    out = []
    for r in records:
        day, iso = r.get("legal_tender_end"), r.get("iso_withdrawn")
        if day is None or not iso:
            continue
        edges = _month_edges(iso["from"]) | _month_edges(iso["to"])
        src = r.get("legal_tender_end_source") or ""
        if day in edges and (not src or "iso.org" in src):
            out.append(r["code"])
    return out


def test_no_day_is_derived_from_isos_month():
    assert month_derived(WITHDRAWN) == []


def test_a_month_derived_day_without_a_source_fails():
    frf = copy.deepcopy(next(r for r in WITHDRAWN if r["code"] == "FRF"))
    frf.update(legal_tender_end="2002-03-31", legal_tender_end_source=None)
    assert month_derived([frf]) == ["FRF"]
    frf.update(legal_tender_end_source="https://www.iso.org/obp/ui/")
    assert month_derived([frf]) == ["FRF"]


def test_cucs_day_is_on_the_month_edge_and_passes_because_its_issuer_states_it():
    cuc = next(r for r in WITHDRAWN if r["code"] == "CUC")
    assert cuc["legal_tender_end"] in _month_edges(cuc["iso_withdrawn"]["to"])
    assert month_derived([cuc]) == []


@pytest.mark.parametrize("change, expected", [
    ({"legal_tender_end": "2002-02-17", "legal_tender_end_source": None}, "has no legal_tender_end_source"),
    ({"legal_tender_end": "2002-02-17", "legal_tender_end_source": "https://www.iso.org/obp/ui/"}, "points at iso.org"),
])
def test_provenance_requires_an_issuer_source(change, expected):
    doc = copy.deepcopy(REGISTRY)
    doc["currencies"]["withdrawn"][0].update(change)
    assert any(expected in f for f in cp.adr_0018_findings(doc))


def test_provenance_refuses_iso_org_in_historical_non_iso():
    doc = copy.deepcopy(REGISTRY)
    doc["historical_non_iso"][0]["note"] += " See https://www.iso.org/obp/ui/."
    assert any("cites iso.org" in f for f in cp.adr_0018_findings(doc))


def test_the_real_registry_has_no_adr_0018_finding():
    assert cp.adr_0018_findings(REGISTRY) == []


def test_enrich_field_rechecks_a_value_already_set(tmp_path):
    # The v1.9.7 gap: XCG's numeric_reused set to false passed --check, which only inserted missing fields.
    old = '"code": "XCG",\n        "source_url": "https://www.caribbean-guilder.com/faq",\n        "numeric_reused": true,'
    assert TEXT.count(old) == 1
    reg = tmp_path / "iso4217.json"
    reg.write_text(TEXT.replace(old, old.replace("true", "false")), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "enrich_field.py"), "--field", "numeric_reused",
                        "--check", "--registry", str(reg)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 1 and "WRONG: XCG: numeric_reused is False, derives True" in r.stdout



def test_enrich_field_rechecks_code_lifetime_to(tmp_path):
    # v2.0.0 A3 (ADR 0006 Amendment 1): a hand edit of code_lifetime.to fails --check, not only a missing value.
    old = '        "code": "FRF",\n        "code_lifetime": {"from": null, "to": "2002-03"},'
    assert TEXT.count(old) == 1
    reg = tmp_path / "iso4217.json"
    reg.write_text(TEXT.replace(old, old.replace('"2002-03"', '"2002-04"')), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "enrich_field.py"), "--field", "code_lifetime",
                        "--check", "--registry", str(reg)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 1 and "WRONG: FRF: code_lifetime.to is '2002-04', iso_withdrawn.to is '2002-03'" in r.stdout

def _freshness(today: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_registry_freshness.py"), "--today", today,
                           "--threshold", "100000"], capture_output=True, text=True, timeout=60)


def test_recheck_dates_hold_until_the_deadline_and_fail_the_day_after():
    deadlines = {r["recheck_date"] for r in WITHDRAWN + REGISTRY["historical_non_iso"] if r.get("recheck_date")}
    # 2.0.0 R1 (decision D1): two deadlines, by what blocks each record; the earlier one fails first.
    # 2.0.3 D1 (decision D2): 2027-12-31 for the records re-checked after a dated attempt; each deadline holds
    # on its day and fails the day after, before any later one.
    assert deadlines == {"2027-12-31", "2028-06-30"}  # 2.0.3 D1: all eleven 2027-06-30 records re-checked
    first, *rest = sorted(deadlines)
    assert _freshness(first).returncode == 0
    for d in sorted(deadlines):
        after = (date.fromisoformat(d) + timedelta(days=1)).isoformat()
        late = _freshness(after)
        assert late.returncode == 1 and f"recheck_date {d} has passed" in late.stderr
        assert all(f"recheck_date {e} has passed" not in late.stderr for e in deadlines if e > d)


def test_adr_0018_states_the_corrected_facts():
    # v2.0.0 (A2 patch 12): facts corrected in the ADR, nothing else changed.
    adr = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
    assert "FRF under twelve entities" in adr and "FRF under ten entities" not in adr
    # 2.0.0 C6 (decision D1): line 46 corrected in place, its old wording quoted.
    assert 'CUC 2021-06-30 (as written on 2026-11-29: "SIX amendment 178, which states the day"; corrected' in adr
    frf = [r for r in json.loads((ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))["rows"]
           if r["code"] == "FRF"]
    assert len(frf) == 12


# --- v2.0.0 A3 (brief D3) -----------------------------------------------------------------------------------------

def test_code_lifetime_to_is_iso_withdrawn_to_for_every_withdrawn_record():
    # ADR 0006 Amendment 1 (owner decision O2): a code's lifetime is a fact of ISO's lists.
    wrong = [r["code"] for r in WITHDRAWN if r["code_lifetime"]["to"] != r["iso_withdrawn"]["to"]]
    assert wrong == []
    assert len(WITHDRAWN) == 129


HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}


@pytest.mark.parametrize("code, change, expected", [
    ("MCF", {"origin": None}, "no origin text and source"),
    ("MCF", {"origin": {"text": "Unicode CLDR currency code, not ISO 4217", "source": ""}}, "no origin text and source"),
    ("MCF", {"origin": {"text": "t", "source": "https://en.wikipedia.org/wiki/Mon%C3%A9gasque_franc"}},
     "is not Unicode CLDR at a release tag"),
    ("MCF", {"origin": {"text": "t", "source": "https://github.com/unicode-org/cldr/blob/main/common/bcp47/currency.xml"}},
     "is not Unicode CLDR at a release tag"),
    ("MCF", {"origin": {"text": "t", "source": "https://github.com/unicode-org/cldr/blob/release-49/common/bcp47/currency.xml",
                        "cldr": {"dates_source": "https://github.com/unicode-org/cldr/blob/main/common/x.xml"}}},
     "dates_source is not Unicode CLDR at a release tag"),
    ("MXN_OLD", {"iso_equivalent": "MXN"}, "is not a withdrawn ISO code"),
])
def test_provenance_requires_an_origin_for_every_historical_code(code, change, expected):
    doc = copy.deepcopy(REGISTRY)
    rec = next(r for r in doc["historical_non_iso"] if r["code"] == code)
    rec.update(change)
    findings = cp.adr_0018_findings(doc)
    assert any(expected in f and code in f for f in findings), findings


def test_mxn_old_is_the_exception_it_is_synthetic_and_links_mxp():
    m = HISTORICAL["MXN_OLD"]
    assert (m["synthetic"], m["iso_equivalent"]) == (True, "MXP")
    assert not cp.CLDR_SOURCE.match(m["origin"]["source"])  # ADR 0001, not CLDR, and still clean
    assert cp._origin_findings(m, REGISTRY) == []


def test_the_docs_state_the_a3_counts():
    # v2.0.0 A3: the README and ADR 0018 say 6 historical_non_iso codes and name the five removed; ADR 0006 is amended.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    adr = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
    adr6 = (ROOT / "docs" / "decisions" / "code-lifetime.md").read_text(encoding="utf-8")
    n = len(REGISTRY["historical_non_iso"])
    assert n == 6
    assert f"historical_non_iso[]    {n} entries" in readme
    assert f"({n} codes it never listed, MXN_OLD and five Unicode CLDR lists, are in `historical_non_iso`)" in readme
    assert "CLDR does not list ADF, SML, VAL, YUG or YUO" in adr
    assert f"`historical_non_iso` holds {n} after five removals" in adr
    assert "## Amendment 1 (v2.0.0): `to` is a fact of ISO's lists" in adr6


class TestVerifiedAgainstNamesOnlyWhatWasChecked:
    """ADR 0018 decision 5, brief D5 (v2.0.0 B). `verified_against` names a source only where the repository holds evidence
    that the data was checked against it: a script, a fixture or a report. SIX's List One and List Three have fixtures
    (tests/fixtures/six_list_*_facts.json) and parity tests. The SWIFT table and SIX's amendment summaries had neither:
    tools/update_from_iso.py can fetch them by hand, but nothing it fetched is kept (tools/sources/ is git-ignored), and
    tools/check_amendments.py reads only the latest amendment number. They are removed. "Central bank official websites
    for minor unit verification" had no evidence either; 2.0.0 C0 removes it (owner decision O3). Minor units now answer
    to List One (active) or to each record's minor_units_source (withdrawn, historical_non_iso)."""

    def test_the_list_is_exactly_what_remains(self):
        assert REGISTRY["source"]["verified_against"] == [
            "SIX ISO 4217 List One (published 2026-09-17)",
            "SIX ISO 4217 List Three (published 2026-01-01)",
        ]

    def test_the_unverified_sources_are_gone(self):
        named = " | ".join(REGISTRY["source"]["verified_against"])
        assert "SWIFT" not in named and "amendment summar" not in named.lower()
        assert "central bank" not in named.lower()

    def test_each_six_list_named_has_its_fixture(self):
        for which in ("one", "three"):
            facts = json.loads((ROOT / "tests" / "fixtures" / f"six_list_{which}_facts.json").read_text(encoding="utf-8"))
            assert f"SIX ISO 4217 List {which.title()} (published {facts['published']})" in REGISTRY["source"]["verified_against"]


def test_the_docs_state_the_b_counts():
    # v2.0.0 B: the README's counts and the decisions it rests on.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for line in ("currencies  active[]    178 entries",
                 "| **Active ISO 4217 currencies** | 178 — every code SIX's List One lists, the 14 X-codes included (v2.0.0) |",
                 "| `precious_metal` | XAU, XAG, XPT, XPD (List One \"N.A.\" minor units, no country). | 4 |",
                 "| Special purpose | 1 | CNH, the offshore renminbi",
                 "313 rows: 178 active, 129 withdrawn and 6 `historical_non_iso`.",
                 "3. **Runs a 34-check gate:**"):  # 2.0.2 M3: + the release manifest
        assert line in readme, line
    adr3 = (ROOT / "docs" / "decisions" / "classification-enum.md").read_text(encoding="utf-8")
    assert "## Amendment 1 (v2.0.0): List One's X-codes" in adr3 and "Amendment 1 (v2.0.0, List One's X-codes) Accepted 2026-12-25 by the owner" in adr3  # 2.0.0 R3
    schema = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
    for d in ("activeCurrency", "withdrawnCurrency"):
        assert "common English name" in schema["definitions"][d]["properties"]["name"]["description"]
        assert "iso_name" in schema["definitions"][d]["required"]
