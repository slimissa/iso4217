"""
The v1.9.7 mutation sweep (hygiene rule 10: a check that cannot fail is not a check).

Every v1.9.7 item has at least one mutant here: a copy of the project with one defect put in, run against the test or check
that must notice. Killed = that command passes on the unmutated copy (the control) and fails on the mutated one.

Items 01 to 05 (the data corrections and what depends on them) stopped under the release's rule D2 in the first bundle: no
attached primary source gave the day CUC, USS or ANG ceased to be legal tender. Their X-mutants attack the guards that held the
stopped state: the dated exceptions of tests/test_six_list_one_parity.py, the ISO 3166 snapshot's checksum, and the rule that
`source.verified_against` names no SIX list while a correction is blocked. The corrections landed in the second bundle (CUC,
Y-mutants, items b01 and b05) and the third (USS, ANG and XCG, the source metadata: Z-mutants, items c01 to c04); since then
the X-mutants put a removed exception back, and the Y- and Z-mutants attack each landed record against its source.

Kinds: "pytest" (a test file, optionally -k) and "shell" (a command run from the copy's root). The machinery is the v1.9.6
sweep's: the same project copy, edits in the copy only, an anchor that must match exactly once.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

from test_gate_mutations import pristine, tree  # noqa: F401  (fixtures)

PY = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]


@dataclass(frozen=True)
class Mutant:
    id: str
    fix: str
    defect: str
    edits: tuple[tuple[str, str, str], ...]
    kind: str
    target: str
    expr: str = ""


def M(id, fix, defect, edits, target, expr="", kind="pytest"):
    return Mutant(id, fix, defect, tuple(edits), kind, target, expr)


PARITY = "tests/test_six_list_one_parity.py"
XCG_HEAD = '"code": "XCG",\n        "source_url": "https://www.caribbean-guilder.com/faq",'
REG = "iso4217.json"
SNAP = "tools/iso3166_snapshot.json"
FACTS = "tests/fixtures/six_list_one_facts.json"
SIXF = "tools/six_facts.py"
PKG = "wrappers/javascript/package.json"
WF = ".github/workflows/validate.yml"
XL = "tools/check_cross_language.sh"
REL = "scripts/release.sh"
ADR15 = "docs/decisions/wrapper-lookup-contract.md"
ADR10 = "docs/decisions/country-currency-taxonomy.md"
CONTRIB = "CONTRIBUTING.md"
DATA_T = "tests/test_v197_data_corrections.py"
ALLOW = "docs/COUNTRY_CURRENCY_ALLOWLIST.md"
PARSE = "tools/parse_source.py"
CUC_NOTE_START = '"note": "ISO List Three (SIX, published 2026-01-01): WthdrwlDt 2021-06. ISO 4217 amendment 178'
CU_ALLOW = ('    {\n      "country": "CU",\n      "currency": "CUC",\n      "side": "4217-only",\n'
            '      "category": "out-of-scope-historical",\n      "reason": "CUC was demonetized in January 2021.",\n'
            '      "source": "registry CUC note",\n      "date": "2021-01"\n    },\n')

# Since v2.0.0 the snapshot is ISO 3166 v1.14.1, which lists XCG for CW; the hand edit puts ANG back.
CW_SNAPSHOT = ('        "alpha_2": "CW",\n        "alpha_3": "CUW",\n        "borders": [],\n        "calling_codes": [\n'
               '          "599"\n        ],\n        "currency_codes": [\n          "XCG"\n        ],')

MUTANTS = [
    # -- 01, 02, 04: the stopped data corrections; the parity guard holds each code's state ---------------------------
    # X01 since the second v1.9.7 bundle: CUC landed, so its exception is gone; putting it back must fail as stale.
    # X01, X02, X05, X06, X07, X09 and X10 since v2.0.0 B: the List One parity check takes no exceptions (brief D6), so
    # "an exception put back" is no longer a defect that can be written. Each mutant puts back what an exception used to
    # excuse, or the exception machinery itself, and the exact check must fail.
    M("X01-cuc-blocked-exception-put-back", "01", "CUC, which List One no longer lists, is active again (XCG renamed)",
      [(REG, XCG_HEAD, XCG_HEAD.replace('"XCG"', '"CUC"'))],
      PARITY, "every_active_code_is_in_list_one"),
    M("X02-uss-blocked-exception-put-back", "02", "USS, which List One no longer lists, is active instead of USN",
      [(REG, '"code": "USN",', '"code": "USS",')],
      PARITY, "every_list_one_code_is_active"),
    M("X03-snapshot-cw-edited-by-hand", "03", "the ISO 3166 snapshot's CW currency is edited by hand (never by hand: re-vendor)",
      [(SNAP, CW_SNAPSHOT, CW_SNAPSHOT.replace('"XCG"', '"ANG"'))],
      "python3 tools/vendor_iso3166.py --check --offline", kind="shell"),
    # X04 to X06 since the third v1.9.7 bundle: ANG and XCG landed, so the mutants attack the landed state.
    M("X04-xcg-with-a-wrong-numeric", "04", "XCG is active with a numeric List One does not give",
      [(REG, '"code": "XCG",\n        "source_url": "https://www.caribbean-guilder.com/faq",\n        "numeric_reused": true,\n'
             '        "classification": "circulating",\n        "numeric": "532",',
        '"code": "XCG",\n        "source_url": "https://www.caribbean-guilder.com/faq",\n        "numeric_reused": true,\n'
        '        "classification": "circulating",\n        "numeric": "999",')],
      PARITY, "numeric_code_and_minor_units_agree"),
    M("X05-ang-blocked-exception-put-back", "04", "ANG is active again instead of XCG",
      [(REG, XCG_HEAD, XCG_HEAD.replace('"XCG"', '"ANG"'))],
      PARITY, "the_active_codes_are_exactly_list_ones"),
    M("X06-xcg-blocked-exception-put-back", "04", "XCG, which List One lists, is not active",
      [(REG, XCG_HEAD, XCG_HEAD.replace('"XCG"', '"XCQ"'))],
      PARITY, "every_list_one_code_is_active"),
    # -- 05: the source metadata claims no more than the data ---------------------------------------------------------
    M("X07-list-one-claimed-as-verified", "05", "verified_against stops naming SIX List One though active is List One",
      [(REG, '"SIX ISO 4217 List One (published 2026-09-17)",', '"SIX ISO 4217 first list (published 2026-09-17)",')],
      PARITY, "SourceMetadata"),
    # -- 06: the parity guard and its tool ----------------------------------------------------------------------------
    M("X08-a-fixture-row-altered", "06", "List One's numeric for EUR is changed in the fixture",
      [(FACTS, '      "code": "EUR",\n      "numeric": "978",', '      "code": "EUR",\n      "numeric": "979",')],
      PARITY, "numeric_code_and_minor_units_agree"),
    M("X09-an-exception-past-its-expiry", "06", "an exception list with an expiry date is back in the parity check",
      [(PARITY, 'LIST_ONE = {row["code"]: row for row in FACTS["codes"]}\n',
        'LIST_ONE = {row["code"]: row for row in FACTS["codes"]}\nEXCEPTIONS = {"XBA": ("not_active", "deferred", "2027-03-31")}\n')],
      PARITY, "NoExceptions"),
    M("X10-a-stale-exception-kept", "06", "a helper that excuses a code (USD) is back in the parity check",
      [(PARITY, 'LIST_ONE = {row["code"]: row for row in FACTS["codes"]}\n',
        'LIST_ONE = {row["code"]: row for row in FACTS["codes"]}\n\n\ndef _excused(code, direction):\n    return code == "USD"\n')],
      PARITY, "NoExceptions"),
    M("X11-six-facts-writes-zero-for-na", "06", "the tool writes minor units 0 for List One's N.A.",
      [(SIXF, 'None if minor in ("", "N.A.") else int(minor)', '0 if minor in ("", "N.A.") else int(minor)')],
      "tests/test_six_facts.py", ""),
    # -- 07 to 10: coverage and harness ---------------------------------------------------------------------------------
    M("X12-npm-test-loses-a-suite", "07", "npm test stops running collection_order.test.js",
      [(PKG, " && node collection_order.test.js", "")],
      "tests/test_js_test_script.py", ""),
    M("X13-ci-cross-language-step-removed", "08", "the cross-language job no longer runs the check",
      [(WF, "      - name: Run the cross-language check\n        run: bash tools/check_cross_language.sh\n", "")],
      "tests/test_ci_topology.py", "cross_language"),
    M("X14-ci-cross-language-allows-skips", "08", "the CI job excuses missing toolchains",
      [(WF, "        run: bash tools/check_cross_language.sh\n",
        "        run: bash tools/check_cross_language.sh --allow-skip go --allow-skip rust\n")],
      "tests/test_ci_topology.py", "cross_language"),
    M("X15-the-unicode-escape-is-back", "09", "the pass mark is printf's \\u2713 again (literal under C/POSIX)",
      [(XL, "    printf '  %-12s %s pass\\n' \"$1\" \"$MARK_PASS\"", "    printf '  %-12s \\u2713 pass\\n' \"$1\"")],
      "tests/test_check_cross_language.py", "Marks"),
    M("X16-the-default-timeout-is-300-again", "10", "release.sh waits 300 s for CI by default",
      [(REL, "\nPOLL_TIMEOUT=1200\n", "\nPOLL_TIMEOUT=300\n")],
      "tests/test_release_poll_timeout.py", ""),
    # -- 11 and 12: the documents ---------------------------------------------------------------------------------------
    M("X17-adr-0015-amendment-removed", "11", "ADR 0015 no longer states the collection-order contract",
      [(ADR15, "## Amendment 1 (v1.9.6): collection order", "## Notes")],
      "tests/test_decision_records_v197.py", ""),
    M("X18-cuc-question-reopened", "11", "ADR 0010 says again that the CUC question is not decided",
      [(ADR10, "Open question, answered in v1.9.7:** whether CUC", "Open question, not decided here:** whether CUC")],
      "tests/test_decision_records_v197.py", ""),
    # -- the second v1.9.7 bundle: the CUC correction (items b01, b05; b02 to b04 stopped then, landed in the third) ------
    M("Y01-cuc-rate-stored-the-wrong-way-round", "b01", "conversion_rate is 24 (CUP per CUC), against the field's direction",
      [(REG, '"conversion_rate": 0.041666666666666664,', '"conversion_rate": 24.0,')],
      DATA_T, "TestCUC"),
    # Y02, Z01, Z05: on legal_tender_end since 2.0.0 removed its alias withdrawn_date.
    M("Y02-cuc-day-derived-from-the-month", "b01", "legal_tender_end is List Three's month, made a day (2021-06-01)",
      [(REG, '"legal_tender_end": "2021-06-30",', '"legal_tender_end": "2021-06-01",')],
      DATA_T, "TestCUC"),
    M("Y03-cuc-stale-note-kept", "b01", "the moved record still says it is ISO-listed as active",
      [(REG, CUC_NOTE_START, '"note": "Still ISO-listed as active. ISO List Three (SIX, published 2026-01-01): WthdrwlDt 2021-06. ISO 4217 amendment 178')],
      DATA_T, "TestCUC"),
    M("Y04-cuc-source-back-to-the-unread-iso-page", "b01", "source_url points at iso.org/obp, never read",
      [(REG, '"source_url": "https://latablilla.uo.edu.cu/wp-content/uploads/2020/12/goc-2020-ex73.pdf",',
        '"source_url": "https://www.iso.org/obp/ui/#iso:code:4217:CUC",')],
      DATA_T, "TestCUC"),
    M("Y05-cuc-allowlist-entry-kept", "b01", "the CU/CUC allow-list entry outlives the active record it excused",
      [(ALLOW, '    {\n      "country": "CO",', CU_ALLOW + '    {\n      "country": "CO",')],
      "python3 tools/check_country_codes.py --membership", kind="shell"),
    M("Y06-readme-count-not-updated", "b01", "README still says 165 active after the USS move",
      [("README.md", "| **Active ISO 4217 currencies** | 178 —", "| **Active ISO 4217 currencies** | 177 —")],
      DATA_T, "TestReadmeCounts"),
    M("Y07-cuc-back-in-the-curated-set", "b05", "ACTIVE_ISO_CODES still lists CUC",
      [(PARSE, '    "CRC", "CUP", "CVE", "CZK",', '    "CRC", "CUC", "CUP", "CVE", "CZK",')],
      DATA_T, "TestTheCuratedActiveSet"),
    M("Y08-the-curated-set-drifts-further", "b05", "a code the registry has is dropped from ACTIVE_ISO_CODES",
      [(PARSE, '    "CRC", "CUP", "CVE", "CZK",', '    "CRC", "CVE", "CZK",')],
      DATA_T, "TestTheCuratedActiveSet"),
    # -- the third v1.9.7 bundle: USS (c01), CW/SX in the allow-list and ANG -> XCG (c03), the source metadata (c04) --------
    M("Z01-uss-day-derived-from-the-month", "c01", "USS legal_tender_end is List Three's month, made a day (2014-03-01)",
      [(REG, '"legal_tender_end": null,\n        "legal_tender_end_source": "https://www.six-group.com/dam/download/'
             'financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf",',
        '"legal_tender_end": "2014-03-01",\n        "legal_tender_end_source": "https://www.six-group.com/dam/download/'
             'financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf",')],
      DATA_T, "TestUSS"),
    M("Z02-uss-replaced-by-the-next-day-code", "c01", "USS is said to be replaced by USN, not USD",
      [(REG, '"replaced_by": "USD",\n        "conversion_rate": 1.0,\n        "conversion_rate_source": null,\n        "note": "ISO List Three (SIX, published 2026-01-01): WthdrwlDt 2014-03.',
        '"replaced_by": "USN",\n        "conversion_rate": 1.0,\n        "conversion_rate_source": null,\n        "note": "ISO List Three (SIX, published 2026-01-01): WthdrwlDt 2014-03.')],
      DATA_T, "TestUSS"),
    M("Z03-uss-stale-active-note-kept", "c01", "the moved USS record keeps its active note",
      [(REG, '"note": "ISO List Three (SIX, published 2026-01-01): WthdrwlDt 2014-03.',
        '"note": "US Dollar (same day) — funds code for settlement purposes. Pegged 1:1 to USD. Not a separate currency. ISO List Three (SIX, published 2026-01-01): WthdrwlDt 2014-03.')],
      DATA_T, "TestUSS"),
    M("Z04-uss-allowlist-entry-kept", "c01", "the US/USS allow-list entry outlives the active record it excused",
      [(ALLOW, '    {\n      "country": "UY",\n      "currency": "UYI",',
        '    {\n      "country": "US",\n      "currency": "USS",\n      "side": "4217-only",\n'
        '      "category": "allow-list-with-reason",\n      "reason": "funds code",\n      "source": "registry USS"\n    },\n'
        '    {\n      "country": "UY",\n      "currency": "UYI",')],
      "python3 tools/check_country_codes.py --membership", kind="shell"),
    M("Z05-ang-day-derived-from-the-month", "c03", "ANG legal_tender_end is List Three's month, made a day (2025-03-31)",
      [(REG, '"legal_tender_end": "2025-06-30",', '"legal_tender_end": "2025-03-31",')],
      DATA_T, "TestANG"),
    M("Z06-ang-stale-note-kept", "c03", "the moved ANG record still says XCG is not yet active",
      # Anchored on replaced_by since v2.0.0, when iso_withdrawn and iso_entries came to sit after withdrawn_date (after
      # recheck_date since 2.0.0).
      [(REG, '"replaced_by": "XCG",\n        "conversion_rate": 1.0,\n        "conversion_rate_source": "https://www.caribbean-guilder.com/faq",\n        "note": "',
        '"replaced_by": "XCG",\n        "conversion_rate": 1.0,\n        "conversion_rate_source": "https://www.caribbean-guilder.com/faq",\n        "note": "To be replaced by the Caribbean Guilder (XCG) — not yet active. ')],
      DATA_T, "TestANG"),
    M("Z07-xcg-peg-date-carried-from-ang", "c03", "XCG's pegged_since is ANG's 1971-01-01, which no source gives for XCG",
      [(REG, '"pegged_since": "2025-03-31",', '"pegged_since": "1971-01-01",')],
      DATA_T, "TestXCG"),
    M("Z08-xcg-numeric-reuse-not-flagged", "c03", "XCG says numeric_reused false although 532 was ANG's",
      [(REG, '"code": "XCG",\n        "source_url": "https://www.caribbean-guilder.com/faq",\n        "numeric_reused": true,',
        '"code": "XCG",\n        "source_url": "https://www.caribbean-guilder.com/faq",\n        "numeric_reused": false,')],
      # Not `enrich_field.py --field numeric_reused --check`: it inserts a missing field and never re-derives one that is
      # present, so this defect passes it (finding recorded for v2.0.0).
      DATA_T, "TestXCG"),
    M("Z09-xcg-symbol-carried-from-ang", "c03", "XCG keeps ANG's symbol instead of Cg",
      [(REG, '"symbol": "Cg",', '"symbol": "ƒ",')],
      DATA_T, "TestXCG"),
    # Z10 since v2.0.0: ISO 3166 v1.14.1 lists XCG for CW, so the v1.9.7 lag entry is gone; putting it back must fail as stale.
    M("Z10-cw-lag-entry-outlives-the-3166-fix", "c03", "the CW/XCG lag entry is kept after ISO 3166 lists XCG",
      [(ALLOW, '    {\n      "country": "FK",',
        '    {\n      "country": "CW",\n      "currency": "XCG",\n      "side": "4217-only",\n      "category": "fix-in-3166",\n'
        '      "reason": "ISO 3166 lags ISO 4217",\n      "source": "3166 snapshot v1.8.0"\n    },\n    {\n      "country": "FK",')],
      "python3 tools/check_country_codes.py --membership", kind="shell"),
    M("Z11-ang-back-in-the-curated-set", "c03", "ACTIVE_ISO_CODES still lists ANG",
      [(PARSE, '"AED", "AFN", "ALL", "AMD", "AOA",', '"AED", "AFN", "ALL", "AMD", "ANG", "AOA",')],
      DATA_T, "TestTheCuratedActiveSet"),
    # Z12 since v2.0.0: the count moved to 128 when 11 codes left for historical_non_iso (A2), then 129 with AYM (A3).
    M("Z12-readme-withdrawn-count-not-updated", "c03", "README still says 128 withdrawn after AYM joined",
      [("README.md", "| **Withdrawn ISO 4217 currencies** | 129 —", "| **Withdrawn ISO 4217 currencies** | 128 —")],
      DATA_T, "TestReadmeCounts"),
    M("Z13-list-three-not-named", "c04", "verified_against names List One but drops List Three",
      [(REG, ',\n      "SIX ISO 4217 List Three (published 2026-01-01)"\n    ],', '\n    ],')],
      DATA_T, "TestTheSourceMetadata"),
    M("Z14-amendment-bumped-for-the-lists", "c04", "the lists are recorded as an amendment (last_amendment_applied 181)",
      [(REG, '"last_amendment_applied": 180,', '"last_amendment_applied": 181,')],
      DATA_T, "TestTheSourceMetadata"),
    M("X19-the-stale-count-is-back", "12", "CONTRIBUTING states a test count again",
      [(CONTRIB, "Every test must pass and none may be skipped", "Expect **768 tests passing**. Every test must pass and none may be skipped")],
      "tests/test_contributing_counts.py", ""),
]


def _apply(tree_root: Path, m: Mutant) -> None:
    for rel, old, new in m.edits:
        path = tree_root / rel
        text = path.read_text(encoding="utf-8")
        n = text.count(old)
        assert n == 1, f"{m.id}: the anchor occurs {n} times in {rel} (must be exactly 1): {old[:80]!r}"
        assert old != new
        path.write_text(text.replace(old, new), encoding="utf-8")


def _run(m: Mutant, root: Path) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("RH_RELEASE_SH", "RH_BUMP_PY")}
    if m.kind == "pytest":
        cmd = PY + [m.target] + (["-k", m.expr] if m.expr else [])
    else:
        cmd = m.target.split()
    if shutil.which(cmd[0]) is None and not Path(cmd[0]).exists():
        pytest.fail(f"{m.id}: {cmd[0]} is not installed (hygiene rule 7)")
    return subprocess.run(cmd, cwd=root, capture_output=True, text=True, env=env, timeout=900)


_controls: dict[tuple, int] = {}


@pytest.mark.parametrize("m", MUTANTS, ids=lambda m: m.id)
def test_every_mutant_is_killed(m: Mutant, pristine, tree):  # noqa: F811
    key = (m.kind, m.target, m.expr)
    if key not in _controls:
        control = _run(m, pristine)
        assert control.returncode == 0, f"{m.id}: the control is red:\n{(control.stdout + control.stderr)[-1500:]}"
        _controls[key] = 0
    _apply(tree, m)
    mutated = _run(m, tree)
    assert mutated.returncode != 0, f"{m.id}: SURVIVED. The guard passes with this defect: {m.defect}"
    if m.kind == "pytest":
        assert mutated.returncode == 1, f"{m.id}: pytest exited {mutated.returncode}:\n{(mutated.stdout + mutated.stderr)[-1200:]}"


def test_every_item_has_a_mutant_and_ids_are_unique():
    ids = [m.id for m in MUTANTS]
    assert len(ids) == len(set(ids))
    assert {m.fix for m in MUTANTS} >= {f"{n:02d}" for n in range(1, 13)}, "items 01 to 12 each need at least one mutant"
    assert {m.fix for m in MUTANTS} >= {"b01", "b05"}, "the second bundle's landed items each need a mutant"
    assert {m.fix for m in MUTANTS} >= {"c01", "c03", "c04"}, "the third bundle's data items each need a mutant"


def test_every_target_file_exists():
    root = Path(__file__).resolve().parent.parent
    for m in MUTANTS:
        for rel, _old, _new in m.edits:
            assert (root / rel).is_file(), f"{m.id}: {rel} does not exist"
        if m.kind == "pytest":
            assert (root / m.target).is_file(), f"{m.id}: {m.target} does not exist"
