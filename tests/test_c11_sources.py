"""2.0.0 session C11: "pin to what will still exist". Part 0 (the CI pin and apply.sh), Part 1 (P1: LVR and ROL symbols)
and legal-tender batch C11 (central and south-eastern Europe). Each value C11 sets, keeps or removes, held to the text
that states it (SPEC.md of the C11 patch set lists the documents and URLs).

  01  O1-O3: both Rust steps pin dtolnay/rust-toolchain d915a31 (`master`) with `toolchain: 1.100.1`; the manual check.
  02  O4: CONTRIBUTING's apply.sh template applies every patch in a scratch worktree before the real tree.
  03  P1: LVR and ROL symbols are null (an ISO code written by an issuer is a code, not a sign); format prints the code.
  04  Batch C11: no day; a dated "Legal tender (2.0.0 C11):" passage on each of the 13 records, two readings held.
  05  Batch C11: HRD and MKN rates sourced, both replacements; DDM's two ratios quoted, its rate null; others unchanged.
  06  The batch notes open with List Three's facts (CLDR's for YUR and MKN); the unsourced openings are quoted.
  07  The README records C11.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)

ROOT = Path(__file__).resolve().parent.parent
SOURCING_LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")  # 2.0.0 R1 (D3): the README's narrative, moved
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {c["code"]: c for c in REGISTRY["historical_non_iso"]}
ACTIVE = {c["code"]: c for c in REGISTRY["currencies"]["active"]}
ALL = {**WITHDRAWN, **HISTORICAL}
FIXTURE = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))
WORKFLOW = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
CONTRIBUTING = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
RECHECK = "2027-06-30"

NEW_SHA = "d915a31d3cb64096b97269d1c7dd6373c82e7d31"
OLD_SHA = "686976e191b89faba57d3206551f0f330d8cb249"
NN_682 = "https://narodne-novine.nn.hr/clanci/sluzbeni/1994_05_37_682.html"
NBRM93 = "https://www.nbrm.mk/WBStorage/Files/annual_report_1993.pdf"
BATCH = ["ROK", "BGJ", "BGK", "CSJ", "CSK", "DDM", "HRD", "BAD", "YUD", "YUN", "YUR", "MKN", "ALK"]


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


# --- 01: O1 to O3, the rust-toolchain pin ---------------------------------------------------------------------------------

class TestTheRustToolchainPin:
    def test_both_steps_pin_the_master_head(self):
        assert WORKFLOW.count(f"uses: dtolnay/rust-toolchain@{NEW_SHA} # master\n") == 2
        assert OLD_SHA not in WORKFLOW and "rust-toolchain@" + NEW_SHA + " # stable" not in WORKFLOW

    def test_both_steps_keep_the_exact_toolchain(self):
        steps = WORKFLOW.split("dtolnay/rust-toolchain@")[1:]
        assert len(steps) == 2
        for step in steps:
            body = step.split("\n      - ", 1)[0]
            assert re.findall(r"^\s+toolchain:\s*(\S+)", body, re.M) == ["1.100.1"]

    def test_the_manual_check_and_go(self):
        s = section(CONTRIBUTING, "## Toolchain pins")
        assert "gh api repos/dtolnay/rust-toolchain/branches/master --jq .commit.sha" in s
        assert f"gh api repos/dtolnay/rust-toolchain/compare/{OLD_SHA}...stable" in s
        assert "first printed d915a31d3cb64096b97269d1c7dd6373c82e7d31, the second e3de266d830a87de7ef0d2a8fd0427848d6e58f1" in s
        assert "so actions/setup-go cannot fall back to an\nolder patch release" in s
        assert "applies to a minor-only\nspec" in s


# --- 02: O4, the apply.sh template ---------------------------------------------------------------------------------------

class TestTheApplyTemplate:
    S = section(CONTRIBUTING, "## Applying a patch bundle")

    def test_it_is_a_complete_script(self):
        script = self.S.split("```bash\n", 1)[1].split("```", 1)[0]
        assert script.startswith("#!/usr/bin/env bash\n") and "set -euo pipefail\n" in script

    def test_it_checks_in_a_scratch_worktree_first(self):
        script = self.S.split("```bash\n", 1)[1].split("```", 1)[0]
        assert 'git worktree add -q --detach "$tmp" HEAD' in script
        assert "trap cleanup EXIT" in script and 'git worktree remove --force "$tmp"' in script
        first, second = script.index('apply_all "$tmp"'), script.index("apply_all . ")
        assert first < second
        assert 'die "pass 1 failed; this work tree and its branch were not changed"' in script

    def test_it_refuses_a_dirty_tree_or_the_wrong_tree(self):
        script = self.S.split("```bash\n", 1)[1].split("```", 1)[0]
        assert '[ -z "$(git status --porcelain)" ] || die' in script
        assert '[ "$have" != "$want" ]' in script and '"$HERE/trees.txt"' in script

    def test_it_never_pushes_tags_or_sets_an_identity(self):
        script = self.S.split("```bash\n", 1)[1].split("```", 1)[0]
        code = "\n".join(line for line in script.splitlines() if not line.lstrip().startswith("#"))
        for word in ("git push", "git tag", "--author", "-c user.", "--global"):
            assert word not in code, word
        # it reads the identity (git config user.name >/dev/null) but never sets one
        assert not re.search(r"git config\s+user\.\w+\s+[^>\s]", code)


# --- 03: P1, LVR and ROL -------------------------------------------------------------------------------------------------

P1 = {"LVR": ('"were calculated in lats starting June 28, 1993, according to the rate 1 LVL = 200 LVR"', "Ls"),
      "ROL": ('"Symbol: RON (prev: ROL, 1 RON = 10,000 ROL)"', "lei")}


class TestP1TheCodesWereCodes:
    @pytest.mark.parametrize("code", sorted(P1))
    def test_null_with_the_quote_and_the_reason(self, code):
        r = WITHDRAWN[code]
        quote, sign = P1[code]
        assert r["symbol"] is None and quote in r["note"]
        assert f'Symbol (2.0.0 C11, P1): until 2.0.0 C11 symbol was "{code}", the code itself' in r["note"]
        assert "an ISO code written by an issuer is a code, not a sign, so symbol is null" in r["note"]
        assert f'the sign "{sign}"' in r["note"]

    def test_the_successors_signs_are_what_the_notes_say(self):
        assert WITHDRAWN["LVL"]["symbol"] == "Ls" and ACTIVE["RON"]["symbol"] == "lei"

    def test_sit_keeps_and_hrd_stays_null(self):
        assert WITHDRAWN["SIT"]["symbol"] == "SIT" and WITHDRAWN["HRD"]["symbol"] is None
        assert sorted(c for c, r in ALL.items() if r["symbol"] == c) == ["SIT"]

    def test_format_prints_the_code(self):
        got = {v["code"]: v for v in FIXTURE["withdrawn_format"]["format"]}
        assert got["LVR"] == {"code": "LVR", "amount": 1000.5, "formatted": "LVR1,000.50"}
        assert got["ROL"] == {"code": "ROL", "amount": 10000, "formatted": "ROL10,000.00"}


# --- 04: batch C11, legal tender -----------------------------------------------------------------------------------------

READINGS = {
    "DDM": ("both readings (1990-06-30, 1991-06-30)", '"mit Wirkung vom 1. Juli 1991 außer Kurs gesetzt. Die Münzen '
            'verlieren damit ihre Gültigkeit."'),
    "HRD": ("both readings (1994-06-04, 1994-06-05)", '"do 5. lipnja 1994. godine"'),
    "MKN": ("both readings (1993-11-29, 1993-11-30)", '"ceased to be a legal tender on November 30, 1993"'),
}


class TestLegalTender:
    @pytest.mark.parametrize("code", BATCH)
    def test_no_day_and_a_dated_passage(self, code):
        r = ALL[code]
        assert r["legal_tender_end"] is None and r["legal_tender_end_source"] is None
        assert r["legal_tender_applicable"] is True and r["recheck_date"] == recheck(r["code"])
        assert r["note"].count("Legal tender (2.0.0 C11):") == 1
        assert "legal_tender_end is null" in r["note"].split("Legal tender (2.0.0 C11):", 1)[1]

    @pytest.mark.parametrize("code", sorted(READINGS))
    def test_two_readings_held(self, code):
        held, quote = READINGS[code]
        assert held in ALL[code]["note"] and quote in ALL[code]["note"]

    def test_the_first_days_are_not_last_days(self):
        assert '"The first banknotes of KM were issued on 22 June 1998"' in WITHDRAWN["BAD"]["note"]
        assert "That is the convertible mark's first day, not the dinar's last" in WITHDRAWN["BAD"]["note"]
        assert "končila v průběhu roku 1993" in WITHDRAWN["CSK"]["note"] and "A year is not a day" in WITHDRAWN["CSK"]["note"]


# --- 05: batch C11, rates, successors, succession ------------------------------------------------------------------------

SOURCED = {"HRD": ("HRK", 1000.0, NN_682, '"Vrijednost 1 kune iznosi 1000 hrvatskih dinara."'),
           "MKN": ("MKD", 100.0, NBRM93, '"the reduction of denar value in ratio 100:1 was realized"')}
UNSOURCED = {"ROK": ("ROL", 100), "BGJ": ("BGK", 1000.0), "BGK": ("BGL", 1000.0), "BAD": ("BAM", 100.0),
             "YUD": ("YUN", 10000.0), "YUN": ("YUR", 10.0)}
NO_RATE = {"CSJ": "CZK", "CSK": "CZK", "DDM": "DEM", "ALK": "ALL", "YUR": None}


class TestSuccessors:
    @pytest.mark.parametrize("code", sorted(SOURCED))
    def test_sourced_replacements(self, code):
        r = ALL[code]
        succ, rate, src, quote = SOURCED[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == (
            succ, rate, src, "replacement")
        assert quote in r["note"] and r["note"].count("Conversion rate (2.0.0 C11):") == 1

    @pytest.mark.parametrize("code", sorted(UNSOURCED))
    def test_unsourced_values_unchanged(self, code):
        r = ALL[code]
        assert (r["replaced_by"], r["conversion_rate"]) == UNSOURCED[code]
        assert r["conversion_rate_source"] is None and r["succession"] is None and r["recheck_date"] == recheck(r["code"])

    @pytest.mark.parametrize("code", sorted(NO_RATE))
    def test_no_rate(self, code):
        r = ALL[code]
        assert r["replaced_by"] == NO_RATE[code] and r["conversion_rate"] is None and r["succession"] is None

    def test_ddm_two_ratios(self):
        n = WITHDRAWN["DDM"]["note"]
        assert '"für 1 Mark der Deutschen Demokratischen Republik 1 Deutsche Mark gutgeschrieben wird"' in n
        assert '"daß für 2 Mark der Deutschen Demokratischen Republik 1 Deutsche Mark gutgeschrieben wird"' in n
        assert "Two ratios, not one: conversion_rate stays null and succession null." in n

    def test_one_story_per_chain(self):
        # Two records for one chain must not contradict each other: each successor exists and no chain loops.
        for code in BATCH:
            seen, c = set(), code
            while c is not None and c in ALL:
                assert c not in seen, f"{code}: the chain loops at {c}"
                seen.add(c)
                c = ALL[c]["replaced_by"]
            assert c is None or c in ACTIVE or c in WITHDRAWN, (code, c)
        assert WITHDRAWN["YUN"]["replaced_by"] == "YUR" and HISTORICAL["YUR"]["replaced_by"] is None


# --- 06: batch C11, notes ------------------------------------------------------------------------------------------------

OLD_OPENINGS = {
    "ROK": "Revalued at 100:1 into the Romanian Leu (ROL) on 1952-01-28.",
    "BGJ": "Revalued at 1000:1 into the Lev (BGK) on 1997-07-05.",
    "BGK": "Revalued at 1000:1 into the Lev (BGL) on 1999-07-05.",
    "CSJ": "Short-lived transitional code used during the dissolution of Czechoslovakia in early 1993.",
    "CSK": "Replaced at 1:1 by the Czech Koruna (CZK) and Slovak Koruna (SKK) on 1993-02-08",
    "DDM": "Replaced at 1:1 by the Deutsche Mark (DEM) on 1990-07-01 during German reunification.",
    "HRD": "Replaced at 1000:1 by the Croatian Kuna (HRK) on 1994-05-30.",
    "BAD": "Replaced at 100:1 by the Convertible Mark (BAM) on 1998-06-22 after the Dayton Agreement.",
    "YUD": "Revalued at 10000:1 into the Convertible Dinar (YUN) on 1990-01-01.",
    "YUN": "Revalued at 10:1 into the Reformed Dinar (YUR) on 1992-07-01.",
    "YUR": "Revalued at 1000000:1 into the October Dinar on 1993-10-01.",
    "MKN": "Replaced at 100:1 by the Macedonian Denar (MKD) on 1993-05-05.",
    "ALK": "Replaced at 1:1 by the Albanian Lek (ALL) on 1965-08-16.",
}


class TestNotes:
    @pytest.mark.parametrize("code", BATCH)
    def test_the_opening_is_a_source_and_the_old_one_is_quoted(self, code):
        n = ALL[code]["note"]
        if code in WITHDRAWN:
            assert n.startswith(f'ISO List Three (SIX, published 2026-01-01) names it "{WITHDRAWN[code]["iso_name"]}", ')
        else:
            assert n.startswith('Not in ISO List Three: Unicode CLDR names it "')
        assert f'Until 2.0.0 C11 this note began "{OLD_OPENINGS[code]}' in n
        assert not n.startswith(OLD_OPENINGS[code])


# --- 07: the docs --------------------------------------------------------------------------------------------------------

class TestTheDocsRecordC11:
    def test_the_readme(self):
        assert 'Session C11 ("pin to what will still exist") pinned dtolnay/rust-toolchain to the head of its `master`' in SOURCING_LOG
        assert ("Batch C11 (central and south-eastern Europe: ROK, BGJ, BGK, CSJ, CSK, DDM, HRD, BAD, YUD, YUN, YUR, MKN, "
                "ALK) sourced no last day and two rates, both replacements") in SOURCING_LOG
        assert "SIT alone keeps its code" in SOURCING_LOG
