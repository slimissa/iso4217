"""
2.0.0 mutation sweep, sessions A1, A2, A3 (ADR 0018), B (List One's X-codes), C0 (one breaking release), C1 (the first
legal-tender sourcing batch), C2 (the second batch and the toolchain pins), C3 (the third batch and the rate's source
field), C4 (official sources for batch 3, and the codes that were never notes or coins) and C5 (no successor before it
existed, and the 1998-2018 redenominations): each fix has at
least one mutant, and every mutant is killed by the guard named for it. Until C0 this file was test_v1100_mutations.py, named
for the release then planned (v1.10.0); the owner made it 2.0.0 on 2026-12-07.

Items: a01 the ISO 3166 schema 1.1.0 detector, a02 the v1.14.1 re-vendor, a03 the schema's new optional fields, a04 the List
Three facts, a05 the iso_withdrawn fill, a06 the List Three parity test. A2 items: b00 claims at the tag, b01 the nullable
schema, b02 the historical_non_iso loaders, b03 legal_tender_end, b04 the historical move, b06 the placeholder rates, b08 the
required fields, b11 the enforcement checks, b12 the docs. b05, b07, b09 and b10 made no change, so they have no mutant.
A3 items ("nothing the registry knows is lost on the way out"): c01 the nullable minor_units and its errors, c02 AYM, c03 the
CLDR origins and removals, c04 code_lifetime.to, c05 the exports, c06 the wrappers' ADR 0018 fields and historical_non_iso,
c07 the provenance checks, c08 the docs. B items ("if ISO lists it, the registry lists it as ISO"): d01 the nullable symbol
and format(), d02 the classification values and IsFund, d03 the eight X-codes moved to active, d04 the six added, d05 the
x_codes fixture group, d06 the exact List One parity, d07 iso_name, d08 verified_against, d09 the docs. C0 items ("one
breaking release, said once, done once"): e01 manual runs of Version and Hygiene, e02 the offline checks, e03
minor_units_source and the central-bank claim, e04 XFU's numeric and numeric_source, e05 XAD's amendment 179, e06 the
removal of withdrawn_date from schema, data and tools, e07 from the exports, e08 from the wrappers, e09 the docs. C1 items
("every day the registry states, an issuer stated first"): f01 XFU's null numeric in the four wrappers and the CLI, f02 XFU's
minor unit and symbol, f03 XFO's note, f04 the minor-unit sources or deadlines of CUC, USS and ANG, f05 the legal-tender days
of the 2002 euro changeover, f06 their conversion rates, f07 their minor-unit sources, f08 the docs. C2 items ("pinned,
quoted, and said once"): g01 the exact toolchain pins and the dated Rust exception, g02 recheck_date over every source
field (both ways), g03 MCF's derived rate removed, g04 the C1 quotes re-read in the documents, g05 the legal-tender days
of the 2007-2026 euro adopters, g06 their conversion rates, g07 their minor-unit sources, g08 the docs. C3 items ("every
number has a page"): h01 the exact Rust pin, h02 Article 1 of 694/2008 and 2022/1208 quoted, h03 LTL's and BGN's national
texts, h04 conversion_rate_source in the schema and the validator (both ways), h05 in the exports and the wrappers, h06
the rate sources already quoted, h07 batch 3's days, h08 its ratios, h09 the docs. C4 items ("null means not yet, never
means never"): i01 SLL from the Bank of Sierra Leone's notice, i02 ZMK from the National Assembly's page, i03 AZM's day and
ratio, i04 TRL and CUC (CUC's mirror said), i06 legal_tender_applicable in the schema and the validator (both ways), i07 in
the exports and the wrappers, i08 the six codes that were never notes or coins, i09 the docs; i05 (batch 3's second pass)
changed nothing, so it has no mutant. C5 items ("no successor before it existed"): j01 the pre-euro funds codes lose
their euro successor, j02 ESA's and ESB's notes from List Three, j03 STD keeps null with both texts quoted, j05 RUR's
day, j06 RUR's and VEB's rates, j07 the docs; j04 (CUC) was a STOP and changed nothing. C6 items ("meaning lives in
fields, not in sentences"): k01 the SIX rule in ADR 0018 and the validator (both ways), with CUC's and SLL's data, k02
TMM's day under it, k03 succession in the schema and the validator (both ways), k04 in the exports and the wrappers, k05
the renamings (GHP, ZWN, and ZWD's successor), k06 ESA's and ESB's names, k08 batch C6's successors and rates (ZWL,
MGF), k09 the docs; k07 (batch C6's days) changed nothing, so it has no mutant. C7 items ("one chain, every link
sourced"): l01 CUC's decree articles as printed, l02 Brazil's null days and their readings, l03 Argentina's and Peru's
null days and PEI's minor unit kept, l04 batch C7's successors, rates and succession (BRN a renaming; ARY's and PEH's
successors nulled), l05 the notes without unsourced claims, l06 the docs. C8 items ("every change traceable to a
page"): m01 ADR 0018's amended "replacement" (P2), m02 BRN's note, PEI's minor unit, ARY's and PES's names (P1, P3,
P4), m03 PES from the 1985 Inti regulation (P5), m05 batch C8's null days, m06 its successors and rates, m07 its notes,
m08 the docs; m04 (ECV, P6) changed nothing, so it has no mutant. C9 items ("two codes for one currency get one
story"): n01 MGF's succession null, Loi n° 2003-004 unread (P1), n02 PES and PEH one story (P2), n03 MXP and MXN_OLD one
story, minor unit and symbol null (P3), n04 no name calls a code an alternative (P4), n05 batch C9's null days, n07 its
notes (one passage per pair), n08 the docs; n06 (batch C9's successors and rates) changed nothing, so it has no mutant.
C10 items ("a code is not a symbol"): o01 GNS and GNE from the BCRG's book (P1), o02 MXP's and MXN_OLD's "$" (P2), o03
the symbol sweep (P3), o04 the withdrawn_format fixture (P3), o05 batch C10's days, o06 its rates and replacements, o07
its notes, o08 the docs. C11 items ("pin to what will still exist"): p01 the rust-toolchain pin on `master` and its
manual check (O1-O3), p02 the apply.sh template's scratch pass (O4), p03 LVR's and ROL's symbols null (P1), p04 batch
C11's null days and their readings, p05 its two sourced rates (HRD, MKN) and DDM's two ratios, p06 its notes, p07 the
docs. C12 items ("the last batch leaves a map, not a guess"): q01 batch C12's null days (ISJ's re-read named, TPE's
regulation), q02 its three sourced rates (ILP, ILR, ISJ) and MTP's renaming, q03 its notes, q04 the docs. R1 items
("release what is proven; date what is not"): r01 ISJ's day from Lög nr. 35/1979, r02 the fragments re-read, r03
the eleven codes no batch covered, r04 ADR 0018's amendment of 2026-12-24 and validate_recheck_reason, r05 the
Recheck passages and their dates, r06 the active and non_iso symbols (D2), r07 the active_non_iso_format group, r08
the generated README counters (D3), r09 the docs. R2 items ("nothing ships that says it is unchecked"): s01 USDP's
symbol (a formula's code), s02 the non_iso to-dos and the NOTE_HAS_TODO rule, s03 HRD, MKN, ILP, ILR, MTP and XEU read
in full, s04 DDM from the Staatsvertrag and the 1991 coin notice, s05 ALK's booklet read in full (its rate kept null),
s06 BAD's and TPE's recheck reasons, s07 the docs. R3 items ("sign what is proven, list what is open"): t01 the
owner's decisions on the Proposed ADRs, t02 ADR 0010's six rows against List One, t03 the CHANGELOG's 2.0.0 section,
t04 the 2.0.0 release claims. M3 items (2.0.2, "a release says what it contains; a registry says who reads it"):
x01 the ISO 3166 fetch's retry policy, x02 the release manifest (CC-1), x03 release.sh's manifest steps, x04 the
consumers (CC-5). D1 items (2.0.3, "a retry is evidence too: record it, never round it up"): y01 GWP and MLF
from the BCEAO's texts and the after-retry recheck table, y02 DDM, y03 ECS, y04 the logged rechecks, y05 VED's
classification, y06 the Python wrapper's dev extra, y07 the docs.

Kinds: "pytest" (a test file, optionally -k), "shell" (a command run from the copy's root), "go" (go test -run in
wrappers/go) and "cargo" (cargo test --lib with a name filter in wrappers/rust). The machinery is the v1.9.6
and v1.9.7 sweeps': the same project copy, edits in the copy only, an anchor that must match exactly once, and a control
run on the unbroken copy first.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import pytest

from test_gate_mutations import pristine, tree  # noqa: F401  (fixtures)

PY = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]
_CARGO_TARGET = Path(tempfile.gettempdir()) / "iso4217-v200-mutation-cargo-target"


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


VENDOR = "tools/vendor_iso3166.py"
VENDOR_T = "tests/test_vendor_iso3166.py"
META = "tools/iso3166_snapshot.meta.json"
AGG = "tools/export_aggregated.py"
AGG_T = "tests/test_export_aggregated.py"
REG = "iso4217.json"
SCHEMA = "schema.json"
SCHEMA_T = "tests/test_adr0018_schema.py"
SIXF = "tools/six_facts.py"
SIXF_T = "tests/test_six_facts.py"
FACTS3 = "tests/fixtures/six_list_three_facts.json"
FILL = "tools/fill_iso_withdrawn.py"
FILL_T = "tests/test_fill_iso_withdrawn.py"
PARITY3 = "tests/test_six_list_three_parity.py"
REL = "scripts/release.sh"
CLAIMS = "tools/check_release_claims.py"
CLAIMS_T = "tests/test_check_release_claims.py"
HYGIENE = ".github/workflows/version-and-hygiene.yml"
VALIDATE = "tools/validate.py"
LOADERS_T = "tests/test_historical_non_iso_loaders.py"
LTE_T = "tests/test_legal_tender_end.py"
RATES_T = "tests/test_conversion_rates.py"
ENRICH = "tools/enrich_field.py"
FRESH = "tools/check_registry_freshness.py"
PROV = "tools/check_provenance.py"
ENFORCE_T = "tests/test_adr0018_enforcement.py"
ADR18 = "docs/decisions/withdrawal-dates.md"
A178 = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-178.pdf"
# 2.0.0 C1 sourced FRF's and ATS's days (the French decrees, the Austrian Eurogesetz): the anchors are their new lines.
FRF_SRC = "https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000000409970"
FRF_LTE = ('        "entity": "France",\n        "legal_tender_applicable": true,\n        "succession": \"replacement\",\n        "legal_tender_end": "2002-02-17",\n        "legal_tender_end_source": "'
           + FRF_SRC + '",\n        "recheck_date": "2028-06-30",\n        "iso_withdrawn": {"text": "2002-03"')
ATS_LTE = ('        "entity": "Austria",\n        "legal_tender_applicable": true,\n        "succession": \"replacement\",\n        "legal_tender_end": "2002-02-28",\n        "legal_tender_end_source": '
           '"https://www.ris.bka.gv.at/Dokumente/BgblPdf/2000_72_1/2000_72_1.pdf",\n        "recheck_date": "2028-06-30",\n')
RATE_NULL = '        "conversion_rate": {\n          "oneOf": [\n            {"type": "null"},\n'
MKD_REUSED = '"code": "MKD",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:MKD",\n        "numeric_reused": false,'

# A3 (c01 to c08)
PYW = "wrappers/python/iso4217.py"
JSW = "wrappers/javascript/index.js"
GOW = "wrappers/go/iso4217.go"
RSW = "wrappers/rust/src/lib.rs"
CLI = "wrappers/python/iso4217_cli.py"
ESQL = "tools/export_sql.py"
ECSV = "tools/export_csv.py"
EPQ = "tools/export_parquet.py"
DIALECTS = "tools/check_sql_dialects.py"
XFMT_T = "tests/test_exports_cross_format.py"
NULLMU_T = "tests/test_null_minor_units_exports.py"
FIELDS_T = "tests/test_wrapper_adr0018_fields.py"
ORDER_T = "tests/test_wrapper_collection_order.py"
CLI_T = "wrappers/python/tests/test_cli.py"
ADR6 = "docs/decisions/code-lifetime.md"
MU_NULL = '"minor_units": {\n          "oneOf": [\n            {"type": "null"},\n            {"type": "integer", "minimum": 0, "maximum": 18}\n          ],'
AYM_MU = '        "iso_name": "Azerbaijan Manat",\n        "minor_units": null,'  # v2.0.0 B: iso_name follows name
MCF_HEAD = '  {\n    "code": "MCF",\n    "code_lifetime": {"from": null, "to": "2002-02-17"},\n'
MCF_SRC = "https://github.com/unicode-org/cldr/blob/release-49/common/bcp47/currency.xml#L176"
FRF_LIFE = '        "code": "FRF",\n        "code_lifetime": {"from": null, "to": "2002-03"},'

# Session B (d01 to d09)
PARITY1 = "tests/test_six_list_one_parity.py"
XCODES_T = "tests/test_wrapper_x_codes.py"
XVAL_T = "tests/test_x_codes_validation.py"
ISO_NAME_T = "tests/test_fill_iso_name.py"
SIXF_T = "tests/test_six_facts.py"
VALIDATE = "tools/validate.py"
SIXF = "tools/six_facts.py"
ENRICH_F = "tools/enrich_field.py"
FILL_NAME = "tools/fill_iso_name.py"
FIXTURE = "tests/cross_language_consistency.json"
XAU_HEAD = ('        "code": "XAU",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:XAU",\n'
            '        "numeric_reused": false,\n        "classification": "precious_metal",\n        "numeric": "959",\n'
            '        "name": "Gold",\n        "iso_name": "Gold",\n        "minor_units": null,\n        "symbol": null,\n')

FRF_ISO = '"iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01"},\n        "iso_entries": [\n          {"entity": "ANDORRA", "numeric": "250"'
# Since A2 patch 04 the codes ISO never listed are in the top-level historical_non_iso list (4-space indent). A3 removed
# ADF (no source for its existence); these mutants use MCF, which CLDR lists.
ADF_DATE = '    "name": "Monégasque Franc",\n    "minor_units": 2,\n    "minor_units_source": null,\n    "symbol": "F",\n    "entity": "France",\n    "synthetic": false,\n'
MONTH = '"pattern": "^\\\\d{4}-(0[1-9]|1[0-2])$",\n              "description": "First month'

MUTANTS = [
    # -- a01: the ISO 3166 schema 1.1.0 detector ------------------------------------------------------------------------
    M("A01-any-schema-version-accepted", "a01", "the detector no longer checks the declared schema_version",
      [(VENDOR, '    if meta.get("schema_version") != schema_version:\n        return False\n', "")],
      VENDOR_T, "exactly_one or unknown_schema"),
    M("A02-1.1.0-detector-dropped", "a01", "SCHEMAS lists only the 1.0.0 detector again",
      [(VENDOR, '    "iso3166-1.14.0+": _is_iso3166_1_14_0_plus,\n', "")],
      VENDOR_T, "every_known_schema or fixture"),
    M("A03-1.1.0-detector-checks-1.0.0", "a01", "the 1.1.0 detector is a copy of the 1.0.0 one",
      [(VENDOR, 'return _has_iso3166_shape(doc, "1.1.0")', 'return _has_iso3166_shape(doc, "1.0.0")')],
      VENDOR_T, "fixture or committed"),
    # -- a02: the ISO 3166 v1.14.1 re-vendor ------------------------------------------------------------------------------
    M("A04-meta-still-names-1.8.0", "a02", "the meta file names v1.8.0 while the snapshot is v1.14.1",
      # 2.0.1 M2: the meta object repeats source_version (CC-2), so the anchor names the top-level line.
      [(META, '"source": "iso3166",\n  "source_version": "1.15.10",', '"source": "iso3166",\n  "source_version": "1.8.0",')],
      VENDOR_T, "committed_meta"),
    M("A05-docstring-says-two-again", "a02", "export_aggregated.py's docstring still says the withdrawn list reuses two codes",
      [(AGG, "reuses five live alpha-2 codes", "reuses two live alpha-2 codes")],
      AGG_T, "docstring"),
    M("A06-join-prefers-the-withdrawn-entry", "a02", "the region join resolves GE, BQ, BY (and AI, SK) to the withdrawn entity",
      [(AGG, "        entry = active_index.get(country)\n",
        "        entry = withdrawn_index.get(country) or active_index.get(country)\n")],
      AGG_T, "Vendored"),
    M("A07-region-export-not-regenerated", "a02", "currencies_by_region.parquet is the v1.8.0 build (XCD's subregion null)",
      [("currencies_by_region.parquet", "(binary: rewritten by _apply)", "XCD's Americas subregion set to null")],
      "python3 tools/export_aggregated.py --check", kind="shell"),
    # -- a03: the schema's new optional fields ---------------------------------------------------------------------------
    # A08 since A2: iso_withdrawn is required (schema 1.6.0); the mutant makes it optional again.
    M("A08-iso-withdrawn-optional-again", "a03", "iso_withdrawn is no longer required on withdrawn records",
      [(SCHEMA, '        "code_lifetime",\n        "iso_withdrawn",\n', '        "code_lifetime",\n')],
      SCHEMA_T, ""),
    M("A09-a-day-passes-as-a-month", "a03", "iso_withdrawn.from accepts a trailing day (pattern unanchored at the end)",
      [(SCHEMA, MONTH, MONTH.replace("$", "", 1))],
      SCHEMA_T, "IsoWithdrawn"),
    M("A10-legal-tender-end-without-source", "a03", "a legal_tender_end day validates with no source",
      [(SCHEMA, '      "then": {\n        "required": ["legal_tender_end_source"],\n        "properties": {"legal_tender_end_source": {"type": "string"}}\n      }',
        '      "then": {\n        "properties": {"legal_tender_end_source": {}}\n      }')],
      SCHEMA_T, "LegalTenderEnd"),
    M("A11-historical-record-may-claim-iso", "a03", "a historical_non_iso record accepts iso_withdrawn",
      # Anchored on the required list's last line since A2 lengthened it.
      [(SCHEMA, '                   "conversion_rate", "conversion_rate_source", "code_lifetime"],\n      "additionalProperties": false,',
        '                   "conversion_rate", "conversion_rate_source", "code_lifetime"],\n      "additionalProperties": true,')],
      SCHEMA_T, "HistoricalNonIso"),
    M("A12-schema-bumped-but-meta-not", "a03", "schema.json says 2.0.0 while iso4217.json's meta.schema_version says 1.8.0",
      [(REG, '    "schema_version": "2.0.0",', '    "schema_version": "1.8.0",')],
      "python3 tools/check_version_consistency.py", kind="shell"),
    # -- a04: the List Three facts ----------------------------------------------------------------------------------------
    M("A13-trailing-whitespace-kept", "a04", "List Three text is not trimmed (BURMA keeps its no-break space)",
      [(SIXF, "return None if value is None else value.rstrip()", "return value")],
      SIXF_T, "three"),
    M("A14-rows-sorted-by-code", "a04", "List Three rows are sorted by code instead of kept in the list's order",
      [(SIXF, '    return {\n        "description": "Facts derived from SIX\'s ISO 4217 List Three',
        '    rows.sort(key=lambda r: r["code"])\n    return {\n        "description": "Facts derived from SIX\'s ISO 4217 List Three')],
      SIXF_T, "three"),
    M("A15-fixture-edited-by-hand", "a04", "the committed List Three fixture is edited (FRF's FRANCE row)",
      [(FACTS3, '"entity": "FRANCE",\n      "text": "2002-03"', '"entity": "FRANCE",\n      "text": "2002-04"')],
      PARITY3, ""),
    # -- a05: the iso_withdrawn fill --------------------------------------------------------------------------------------
    M("A16-year-range-ends-in-january", "a05", "a year range's `to` is January of the last year, not December",
      [(FILL, 'start, end = f"{m.group(1)}-01", f"{m.group(2)}-12"', 'start, end = f"{m.group(1)}-01", f"{m.group(2)}-01"')],
      FILL_T, ""),
    M("A17-earliest-row-taken", "a05", "iso_withdrawn takes the earliest row, not the latest (FRF would read 1999-01)",
      [(FILL, "latest_to = max(span[1] for span, _ in parsed)", "latest_to = min(span[1] for span, _ in parsed)")],
      FILL_T, ""),
    M("A18-hand-edit-of-iso-withdrawn", "a05", "FRF's iso_withdrawn is edited by hand",
      [(REG, FRF_ISO, FRF_ISO.replace('"to": "2002-03"', '"to": "2002-04"'))],
      "python3 tools/fill_iso_withdrawn.py --check", kind="shell"),
    M("A19-missing-numeric-invented", "a05", "a List Three row without a numeric gets 000 instead of null",
      [(FILL, '"numeric": r["numeric"], "text": r["text"]}', '"numeric": r["numeric"] or "000", "text": r["text"]}')],
      FILL_T, ""),
    M("A20-gate-step-dropped", "a05", "release.sh no longer runs fill_iso_withdrawn.py --check",
      [(REL, '    run_gate_step "fill_iso_withdrawn.py --check"   python3 tools/fill_iso_withdrawn.py --check\n', "")],
      "python3 tools/check_audit_table.py", kind="shell"),
    # -- a06: the List Three parity test ----------------------------------------------------------------------------------
    M("A21-iso-claim-on-a-non-list-three-code", "a06", "MCF, which List Three does not list, carries an iso_withdrawn",
      [(REG, ADF_DATE, ADF_DATE.replace('"synthetic": false,\n',
        '"synthetic": false,\n    "iso_withdrawn": {"text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01"},\n'))],
      PARITY3, ""),
    # A22 since A3: AYM is in `withdrawn` and its exception is gone; the mutant takes the record out again.
    M("A22-aym-missing-again", "a06", "AYM is missing from the registry with no exception",
      [(REG, '      },\n      {\n        "code": "AYM",', '      },\n      {\n        "code": "AYQ",')],
      PARITY3, ""),
    M("A23-exception-expired", "a06", "an exception's expiry has passed",
      # Since A2 the exception list shrinks to nothing; the mutant adds an expired one.
      [(PARITY3, '}\n\n# List Three codes that are active in the registry',
        '    "AYM": ("not_in_registry", MOVES_IN_A2, "2026-01-01"),\n}\n\n# List Three codes that are active in the registry')],
      PARITY3, ""),
    M("A24-active-set-grows", "a06", "the active-in-List-Three set names a code List Three does not list",
      [(PARITY3, 'ACTIVE_IN_LIST_THREE = {"EUR", "IDR", "MWK", "PEN", "RON", "SDG", "SZL", "TRY"}',
        'ACTIVE_IN_LIST_THREE = {"EUR", "IDR", "MWK", "PEN", "RON", "SDG", "SZL", "TRY", "USD"}')],
      PARITY3, ""),
    M("A25-a-stale-exception-kept", "a06", "an exception for a code that is in List Three (FRF) is added",
      [(PARITY3, 'EXCEPTIONS = {\n', 'EXCEPTIONS = {\n    "FRF": ("not_in_list_three", MOVES_IN_A2, "2027-03-31"),\n')],
      PARITY3, ""),
    # -- session A2 (the replacing half of ADR 0018): b00 to b12; b05, b07, b09 and b10 changed nothing ------------------
    M("B01-released-version-checked-at-head", "b00", "check_release_claims.py ignores the tag and checks HEAD",
      [(CLAIMS, "    commit = None if args.head else released_commit(args.version)\n", "    commit = None\n")],
      CLAIMS_T, "later_tree or json_names"),
    M("B02-tag-found-but-head-read", "b00", "the tag's worktree is made but the claims are read from HEAD",
      [(CLAIMS, "            run(args.version, claims, root)\n", "            run(args.version, claims, None)\n")],
      CLAIMS_T, "later_tree"),
    M("B03-doc-facts-read-at-the-tag", "b00", "doc-facts are checked at the tag instead of the working tree",
      [(CLAIMS, "            run(args.version, claims, root)\n",
        "            run(args.version, claims, root)\n            run(DOC_FACTS_KEY, doc_facts, root)\n"),
       (CLAIMS, "    run(DOC_FACTS_KEY, doc_facts, None)\n", "    if not commit:\n        run(DOC_FACTS_KEY, doc_facts, None)\n")],
      CLAIMS_T, "doc_facts_are_checked_against_the_working_tree"),
    M("B04-ci-checkout-without-tags", "b00", "the Windows claims job checks out shallow again",
      [(HYGIENE, "        with:\n          fetch-depth: 0\n", "")],
      CLAIMS_T, "ci_jobs"),
    M("B05-null-rate-refused", "b01", "conversion_rate may not be null",
      [(SCHEMA, RATE_NULL, RATE_NULL.replace('{"type": "null"},', '{"type": "number", "maximum": -1},'))],
      SCHEMA_T, "take_a_value_or_null"),
    M("B06-historical-overlap-unchecked", "b02", "validate.py lets a historical_non_iso code sit in another section too",
      [(VALIDATE, "    for code in sorted(historical_codes & (set(active_codes) | set(withdrawn_codes) | set(non_iso_codes))):",
        "    for code in sorted(historical_codes & set()):")],
      LOADERS_T, "another_section"),
    M("B07-historical-iso-claim-unchecked", "b02", "validate.py lets a historical_non_iso record carry an ISO claim",
      [(VALIDATE, '        for claim in ("iso_withdrawn", "iso_entries", "source_url"):', "        for claim in ():")],
      LOADERS_T, "each_rule"),
    M("B08-day-derived-from-the-month", "b03", "FRF gets 2002-03-31, the last day of ISO's month, with no source",
      [(REG, FRF_LTE, FRF_LTE.replace('"legal_tender_end": "2002-02-17",', '"legal_tender_end": "2002-03-31",')
        .replace('"legal_tender_end_source": "' + FRF_SRC + '",', '"legal_tender_end_source": null,'))],
      ENFORCE_T, "no_day_is_derived"),
    # Since 2.0.0 C0 the alias is gone (owner decision O2); the mutant brings it back, with its old day.
    M("B09-alias-out-of-step", "b03", "ATS carries the removed withdrawn_date again, with its old day",
      [(REG, ATS_LTE, ATS_LTE + '        "withdrawn_date": "1999-01-01",\n')],
      LTE_T, "alias"),
    # 2.0.0 C6 (decision D1) re-anchored: CUC's day stands on Decreto-Ley 37/2021 (the Gaceta's own copy); the mutant
    # puts back amendment 178, which paraphrases and quotes no text of the issuer.
    M("B10-cuc-day-cites-the-gaceta", "b03", "CUC's day cites amendment 178 again, a SIX paraphrase",
      [(REG, '"legal_tender_end_source": "https://www.gacetaoficial.gob.cu/sites/default/files/goc-2021-ex51.pdf"',
        '"legal_tender_end_source": "' + A178 + '"')],
      LTE_T, "cucs_day"),
    M("B11-historical-record-keeps-iso-org", "b04", "MCF keeps an iso.org source_url in historical_non_iso",
      [(REG, '    "code": "MCF",\n', '    "code": "MCF",\n    "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:MCF",\n')],
      PARITY3, "no_iso_claim"),
    M("B12-mxn-old-not-synthetic", "b04", "MXN_OLD loses its synthetic flag",
      [(REG, '    "synthetic": true,\n', '    "synthetic": false,\n')],
      PARITY3, "mxn_old"),
    M("B13-mkd-reuse-flag-stale", "b04", "MKD keeps numeric_reused true after MKN left withdrawn",
      [(REG, MKD_REUSED, MKD_REUSED.replace('"numeric_reused": false,', '"numeric_reused": true,'))],
      "python3 tools/enrich_field.py --field numeric_reused --check", kind="shell"),
    M("B14-zwl-placeholder-back", "b06", "ZWL's 1.0 placeholder rate is back",
      [(REG, '"replaced_by": "ZWG",\n        "conversion_rate": 2498.7242,',
        '"replaced_by": "ZWG",\n        "conversion_rate": 1.0,')],  # 2.0.0 C6 re-anchored: SIX's factor replaced it
      RATES_T, ""),
    M("B15-legal-tender-end-optional", "b08", "legal_tender_end is no longer a required key",
      [(SCHEMA, '        "legal_tender_applicable",\n        "succession",\n        "legal_tender_end",\n',
        '        "legal_tender_applicable",\n        "succession",\n')],  # 2.0.0 C6 re-anchored (succession)
      SCHEMA_T, "TestTheNewFieldsAreRequired"),
    M("B16-enrich-recheck-off", "b11", "enrich_field.py --check stops re-deriving numeric_reused",
      [(ENRICH, '            if "numeric_reused" in e and e["numeric_reused"] != derive_numeric_reused(e, data)]',
        "            if False]")],
      ENFORCE_T, "rechecks"),
    M("B17-recheck-dates-ignored", "b11", "the freshness check no longer reads recheck_date",
      [(FRESH, "    overdue = overdue_rechecks(args.root, today)\n", "    overdue = []\n")],
      ENFORCE_T, "recheck_dates"),
    M("B18-iso-org-source-accepted", "b11", "check_provenance.py accepts an iso.org legal_tender_end_source",
      [(PROV, '        if src and "iso.org" in src:', "        if False:")],
      ENFORCE_T, "issuer_source"),
    M("B19-docstring-count-stale", "b12", "export_aggregated.py's docstring says 44 single pegs again",
      [(AGG, "(all 41\nsingle pegs have one", "(all 44\nsingle pegs have one")],
      AGG_T, "docstring_states"),
    M("B20-adr-says-ten-again", "b12", "ADR 0018 says FRF has ten entities again",
      [(ADR18, "FRF under twelve entities", "FRF under ten entities")],
      ENFORCE_T, "corrected_facts"),
    # -- session A3: c01 to c08 ----------------------------------------------------------------------------------------------
    # c01: minor_units may be null on a withdrawn record (AYM), and every conversion refuses to guess a scale.
    M("C01-null-minor-units-refused", "c01", "schema.json no longer allows a null minor_units on a withdrawn record",
      [(SCHEMA, MU_NULL, '"minor_units": {\n          "oneOf": [\n            {"type": "integer", "minimum": 0, "maximum": 18}\n          ],')],
      "python3 tools/validate.py", kind="shell"),
    M("C02-python-guesses-zero", "c01", "the Python wrapper converts AYM with 0 decimals instead of raising",
      [(PYW, '        if n is None:\n            raise ValueError(f"{self.code} has no known minor unit")\n        return n\n',
        '        return 0 if n is None else n\n')],
      FIELDS_T, "unknown_minor_units"),
    M("C03-javascript-guesses-zero", "c01", "the JavaScript wrapper converts AYM with 0 decimals instead of throwing",
      [(JSW, "    if (n === null || n === undefined) {\n      throw new Error(`${this.code} has no known minor unit`);\n    }\n",
        "    if (n === null || n === undefined) {\n      return 0;\n    }\n")],
      FIELDS_T, "javascript"),
    M("C04-go-guesses-zero", "c01", "the Go wrapper's checked conversions return 0 decimals for a nil MinorUnits",
      [(GOW, '\tif c.MinorUnits == nil {\n\t\treturn 0, fmt.Errorf("%s has %w", c.Code, ErrUnknownMinorUnits)\n\t}\n',
        '\tif c.MinorUnits == nil {\n\t\treturn 0, nil\n\t}\n')],
      "TestCheckedConversionsReturnErrUnknownMinorUnits|TestPlainConversionsPanicOnUnknownMinorUnits|TestADR0018FieldsFixture",
      kind="go"),
    M("C05-rust-guesses-zero", "c01", "the Rust wrapper's try_ conversions use 0 decimals for a None minor_units",
      [(RSW, "        self.minor_units.ok_or(MinorError::UnknownMinorUnits)\n", "        Ok(self.minor_units.unwrap_or(0))\n")],
      "unknown_minor_unit", kind="cargo"),
    M("C06-sql-null-minor-units-fatal", "c01", "export_sql.py refuses a withdrawn record's null minor_units",
      [(ESQL, '                                   and entry["classification"] not in ("circulating", "indexation", "settlement"))):\n        pass\n    elif',
        '                                   and entry["classification"] not in ("circulating", "indexation", "settlement"))):\n        raise SystemExit(1)\n    elif')],
      NULLMU_T, "sql"),
    # c02: AYM, from ISO's List Three, with nulls where List Three gives nothing.
    M("C07-aym-minor-units-invented", "c02", "AYM gets minor_units 2, which List Three does not give",
      [(REG, AYM_MU, AYM_MU.replace("null", "2"))],
      PARITY3, "AYM"),
    M("C08-aym-iso-withdrawn-by-hand", "c02", "AYM's iso_withdrawn is edited by hand",
      [(REG, '"iso_withdrawn": {"text": "2005-10", "from": "2005-10", "to": "2005-10"',
        '"iso_withdrawn": {"text": "2005-11", "from": "2005-10", "to": "2005-10"')],
      "python3 tools/fill_iso_withdrawn.py --check", kind="shell"),
    # c03: historical_non_iso keeps only the codes Unicode CLDR lists (owner decision O3), each citing a release tag.
    M("C09-adf-kept-without-a-source", "c03", "ADF, which CLDR does not list, is back in historical_non_iso",
      [(REG, MCF_HEAD, '  {\n    "code": "ADF",\n    "name": "Andorran Franc"\n  },\n' + MCF_HEAD)],
      PARITY3, "list_three_does_not_list"),
    M("C10-cldr-cited-at-a-branch", "c03", "MCF cites CLDR's main branch instead of the release-49 tag",
      [(REG, MCF_SRC, MCF_SRC.replace("release-49", "main"))],
      PARITY3, "cite_unicode_cldr"),
    # c04: code_lifetime.to is iso_withdrawn.to (ADR 0006 Amendment 1); historical records take their own source's end.
    M("C11-frf-lifetime-kept-as-a-day", "c04", "FRF's code_lifetime.to keeps the day 2002-02-17 instead of ISO's 2002-03",
      [(REG, FRF_LIFE, FRF_LIFE.replace('"to": "2002-03"', '"to": "2002-02-17"'))],
      "python3 tools/fill_iso_withdrawn.py --check", kind="shell"),
    M("C12-fill-writes-from-not-to", "c04", "fill_iso_withdrawn.py writes iso_withdrawn.from into code_lifetime.to",
      [(FILL, '_set_lifetime_to(block, code, derived[code]["iso_withdrawn"]["to"], "        ")',
        '_set_lifetime_to(block, code, derived[code]["iso_withdrawn"]["from"], "        ")')],
      FILL_T, ""),
    M("C13-historical-end-dropped", "c04", "a historical record's lifetime ignores CLDR's end (MCF would read null)",
      [(FILL, '        to = (origin.get("cldr") or {}).get("to")\n', "        to = None\n")],
      "python3 tools/fill_iso_withdrawn.py --check", kind="shell"),
    M("C14-enrich-recheck-off", "c04", "enrich_field.py --check no longer compares code_lifetime.to with iso_withdrawn.to",
      [(ENRICH, "        if iso_to is not None and lt.get(\"to\") != iso_to:", "        if False:")],
      ENFORCE_T, "rechecks_code_lifetime_to"),
    # c05: the exports carry the ADR 0018 columns, nulls and the historical rows.
    M("C15-sql-drops-historical-rows", "c05", "export_sql.py leaves the historical_non_iso rows out",
      [(ESQL, '    ("withdrawn", "withdrawn"),\n    ("historical_non_iso", "historical_non_iso"),\n)',
        '    ("withdrawn", "withdrawn"),\n)')],
      "python3 tools/export_sql.py --check", kind="shell"),
    M("C16-postgres-without-a-transaction", "c05", "the PostgreSQL file is no longer wrapped in BEGIN/COMMIT",
      [(ESQL, '    "postgresql": ("BEGIN;", "COMMIT;"),', '    "postgresql": ("", ""),')],
      "tests/test_export_sql.py", ""),
    M("C17-csv-null-written-as-text", "c05", "export_csv.py writes a null as the text NULL",
      [(ECSV, '    if value is None:\n        return ""', '    if value is None:\n        return "NULL"')],
      "python3 tools/export_csv.py --check", kind="shell"),
    M("C18-parquet-day-as-string", "c05", "export_parquet.py types legal_tender_end as a string, not date32",
      [(EPQ, 'pa.field("legal_tender_end", pa.date32(), nullable=True)', 'pa.field("legal_tender_end", pa.string(), nullable=True)')],
      "tests/test_export_parquet.py", ""),
    M("C19-require-ignored", "c05", "check_sql_dialects.py --require passes when a database was not given",
      [(DIALECTS, "    missing = [n for n in sorted(required) if not getattr(args, n)]", "    missing = []")],
      XFMT_T, "require"),
    M("C20-csv-not-regenerated", "c05", "iso4217.csv's MCF row is edited by hand",
      [("iso4217.csv", "MCF,250,Monégasque Franc,2,F,France,historical_non_iso,", "MCF,250,Monégasque Franc,2,F,France,withdrawn,")],
      "python3 tools/export_csv.py --check", kind="shell"),
    # c06: the wrappers expose the ADR 0018 fields and historical_non_iso, last in every collection.
    M("C21-python-historical-first", "c06", "the Python wrapper resolves and lists historical_non_iso first",
      [(PYW, "        for section in (self._active, self._withdrawn, self._non_iso, self._historical_non_iso):",
        "        for section in (self._historical_non_iso, self._active, self._withdrawn, self._non_iso):")],
      ORDER_T, "Python"),
    M("C22-javascript-loses-iso-equivalent", "c06", "the JavaScript wrapper's isoEquivalent is always null",
      [(JSW, "    return this._data.iso_equivalent || null;", "    return null;")],
      FIELDS_T, "javascript"),
    M("C23-go-currency-skips-historical", "c06", "Go's Currency() and AllCurrencies() leave historical_non_iso out",
      [(GOW, ", {r.nonISO, r.nonISOOrder}, {r.historical, r.historicalOrder}}", ", {r.nonISO, r.nonISOOrder}}")],
      "TestADR0018FieldsFixture", kind="go"),
    M("C24-rust-currency-skips-historical", "c06", "Rust's currency() and all_currencies() leave historical_non_iso out",
      [(RSW, "            (&non_iso, &non_iso_order),\n            (&historical_non_iso, &historical_non_iso_order),\n",
        "            (&non_iso, &non_iso_order),\n")],
      "adr0018_fields", kind="cargo"),
    M("C25-cli-all-without-historical", "c06", "the CLI's --all no longer includes historical_non_iso",
      [(CLI, "                + registry.all_historical_non_iso())", ")")],
      CLI_T, "all_is_union or historical"),
    # c07: check_provenance.py requires an origin for every historical record, CLDR at a release tag, MXN_OLD's equivalent.
    M("C26-origin-not-required", "c07", "check_provenance.py no longer looks at historical_non_iso origins",
      [(PROV, "            out.extend(_origin_findings(rec, registry))\n", "            pass\n")],
      ENFORCE_T, "origin"),
    M("C27-branch-accepted", "c07", "check_provenance.py accepts CLDR at any ref, a branch included",
      [(PROV, 'CLDR_SOURCE = re.compile(r"https://github\\.com/unicode-org/cldr/blob/release-[0-9][0-9.-]*/common/")',
        'CLDR_SOURCE = re.compile(r"https://github\\.com/unicode-org/cldr/blob/")')],
      ENFORCE_T, "origin"),
    M("C28-synthetic-equivalent-unchecked", "c07", "a synthetic record's iso_equivalent need not be a withdrawn code",
      [(PROV, "        if rec.get(\"iso_equivalent\") not in withdrawn:", "        if False:")],
      ENFORCE_T, "origin"),
    # c08: the docs state the A3 counts and the amendments.
    M("C29-readme-count-stale", "c08", "the README says 7 historical_non_iso entries",
      [("README.md", "historical_non_iso[]    6 entries", "historical_non_iso[]    7 entries")],
      ENFORCE_T, "a3_counts"),
    M("C30-adr-0006-not-amended", "c08", "ADR 0006's Amendment 1 heading is gone",
      [(ADR6, "## Amendment 1 (v2.0.0): `to` is a fact of ISO's lists", "## Notes")],
      ENFORCE_T, "a3_counts"),
    # -- session B: d01 to d09 ----------------------------------------------------------------------------------------------
    # d01: symbol may be null (never ""), and format() prints the code in its place, the same in all four wrappers.
    M("D01-aym-symbol-empty-again", "d01", "AYM's symbol is \"\" again instead of null",
      [(REG, '        "minor_units": null,\n        "minor_units_source": null,\n        "symbol": null,\n        "entity": "Azerbaijan",',
        '        "minor_units": null,\n        "minor_units_source": null,\n        "symbol": "",\n        "entity": "Azerbaijan",')],
      "python3 tools/validate.py", kind="shell"),
    M("D02-python-format-without-the-code", "d01", "the Python wrapper prints nothing where a symbol is missing",
      [(PYW, "        return self.code if s is None else s", '        return "" if s is None else s')],
      XCODES_T, "format_without_a_symbol"),
    M("D03-javascript-format-without-the-code", "d01", "the JavaScript wrapper prints nothing where a symbol is missing",
      [(JSW, "    const symbol = this.symbol === null ? this.code : this.symbol;",
        "    const symbol = this.symbol === null ? '' : this.symbol;")],
      XCODES_T, "javascript"),
    M("D04-go-format-without-the-code", "d01", "the Go wrapper prints nothing where a symbol is missing",
      [(GOW, "\tsymbol := c.Code\n\tif c.Symbol != nil {", "\tsymbol := \"\"\n\tif c.Symbol != nil {")],
      "TestXCodesFixture", kind="go"),
    M("D05-rust-format-without-the-code", "d01", "the Rust wrapper prints nothing where a symbol is missing",
      [(RSW, "        let symbol = self.symbol.as_deref().unwrap_or(&self.code);",
        "        let symbol = self.symbol.as_deref().unwrap_or(\"\");")],
      "x_codes", kind="cargo"),
    M("D06-sql-writes-an-empty-symbol", "d01", "export_sql.py writes '' for a null symbol",
      [(ESQL, '        f"{text(row.symbol)}, "', '        f"\'{esc(row.symbol or \'\')}\', "')],
      "python3 tools/export_sql.py --check", kind="shell"),
    # d02: the classification values for the X-codes; funds follow List One's IsFund.
    M("D07-xad-not-a-fund", "d02", "XAD is classified supranational_unit though List One marks it IsFund=\"true\"",
      [(REG, '        "numeric_reused": false,\n        "classification": "fund",\n        "numeric": "396",',
        '        "numeric_reused": false,\n        "classification": "supranational_unit",\n        "numeric": "396",')],
      PARITY1, "fund_if_and_only_if"),
    M("D08-six-facts-loses-isfund", "d02", "six_facts.py writes is_fund false for every code",
      [(SIXF, '"is_fund": (entry.find("CcyNm").get("IsFund") if entry.find("CcyNm") is not None else None) == "true",',
        '"is_fund": False,')],
      SIXF_T, "is_fund"),
    M("D09-validate-lacks-testing", "d02", "validate.py does not know the value `testing`",
      [(VALIDATE, '"bond_market_unit", "testing", "no_currency"}', '"bond_market_unit", "no_currency"}')],
      "python3 tools/validate.py --no-schema", kind="shell"),
    # d03: the eight non-ISO X-codes are active, built from List One only; currencies may not lose their facts.
    M("D10-xau-keeps-its-old-minor-units", "d03", "XAU keeps the non-ISO minor units 2 List One does not give",
      [(REG, XAU_HEAD, XAU_HEAD.replace('"minor_units": null', '"minor_units": 2'))],
      PARITY1, "numeric_code_and_minor_units_agree"),
    M("D11-validate-lets-a-currency-be-null", "d03", "validate.py no longer refuses a null on a currency of a country",
      [(VALIDATE, '            if currency.get(field, 0) is None and not countryless:',
        '            if currency.get(field, 0) is None and False:')],
      XVAL_T, "refused_by_validate_py"),
    M("D12-rust-loses-explicit-nulls", "d03", "the Rust loader drops XAU's null central_bank and gives it \"\"",
      [(RSW, 'const NULL_IS_NOT_ABSENT: [&str; 3] = ["central_bank", "is_independent", "numeric"];',
        'const NULL_IS_NOT_ABSENT: [&str; 3] = ["", "", "numeric"];')],
      "x_codes", kind="cargo"),
    M("D13-go-absent-is-unknown", "d03", "Go reads an absent is_independent as nil instead of false",
      [(GOW, "func (o optBool) orDefault(d bool) *bool {\n\tif !o.set {\n\t\treturn &d\n\t}",
        "func (o optBool) orDefault(d bool) *bool {\n\tif !o.set {\n\t\treturn nil\n\t}")],
      "TestCrossLanguageConsistency|TestIsIndependent|TestXAUIsActiveNotNonISO", kind="go"),
    M("D14-csv-writes-false-for-unknown", "d03", "export_csv.py writes false for an X-code's null is_independent",
      [(ECSV, '        is_independent = ""  # v2.0.0 B: an explicit null', '        is_independent = "false"  # v2.0.0 B: an explicit null')],
      "python3 tools/export_csv.py --check", kind="shell"),
    # d04: the six X-codes that were absent.
    M("D15-xts-classified-no-currency", "d04", "enrich_field.py classifies XTS as no_currency",
      [(ENRICH_F, '    "XTS": "testing",', '    "XTS": "no_currency",')],
      "python3 tools/enrich_field.py --field classification --check", kind="shell"),
    M("D16-xbc-numeric-reuse-hidden", "d04", "XBC's numeric_reused is false though XRE carries 957",
      [(REG, '        "code": "XBC",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:XBC",\n        "numeric_reused": true,',
        '        "code": "XBC",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:XBC",\n        "numeric_reused": false,')],
      "python3 tools/enrich_field.py --field numeric_reused --check", kind="shell"),
    # d05: the x_codes group, read by all four runners.
    M("D17-x-codes-vector-count-off", "d05", "the x_codes group declares one vector fewer than it holds",
      [(FIXTURE, '    "vector_count": 60', '    "vector_count": 59')],
      XCODES_T, "vector_count"),
    M("D18-npm-test-skips-x-codes", "d05", "npm test no longer runs x_codes.test.js",
      [("wrappers/javascript/package.json", " && node x_codes.test.js", "")],
      "tests/test_js_test_script.py", ""),
    # d06: active is exactly List One's codes, with no exceptions.
    M("D19-xts-missing-from-active", "d06", "XTS is not active (renamed XTQ)",
      [(REG, '        "code": "XTS",', '        "code": "XTQ",')],
      PARITY1, "exactly_list_ones"),
    # d07: iso_name is ISO's name, written by tools/fill_iso_name.py.
    M("D20-jpy-iso-name-by-hand", "d07", "JPY's iso_name is edited by hand",
      [(REG, '        "name": "Japanese Yen",\n        "iso_name": "Yen",', '        "name": "Japanese Yen",\n        "iso_name": "Japanese Yen",')],
      "python3 tools/fill_iso_name.py --check", kind="shell"),
    M("D21-fill-takes-the-earliest-row", "d07", "fill_iso_name.py names a withdrawn code after its earliest List Three row",
      [(FILL_NAME, '        latest_to = max(parse_withdrawn(r["text"])[1] for r in rows)',
        '        latest_to = min(parse_withdrawn(r["text"])[1] for r in rows)')],
      ISO_NAME_T, "latest_row"),
    M("D22-six-facts-keeps-trailing-spaces", "d07", "six_facts.py keeps List One's trailing spaces in a name",
      [(SIXF, '            "name": (entry.findtext("CcyNm") or "").rstrip(" ") or None,',
        '            "name": (entry.findtext("CcyNm") or "") or None,')],
      SIXF_T, "trailing_spaces"),
    M("D23-csv-drops-iso-name", "d07", "export_csv.py writes iso_name empty on every row",
      [(ECSV, "        iso_name=_csv_cell(_iso_name(entry, status, code)),", "        iso_name=\"\",")],
      "python3 tools/export_csv.py --check", kind="shell"),
    M("D24-gate-skips-iso-name", "d07", "release.sh's gate no longer runs fill_iso_name.py --check",
      [("scripts/release.sh", '    run_gate_step "fill_iso_name.py --check"        python3 tools/fill_iso_name.py --check\n', "")],
      "tests/test_ci_parity.py", ""),
    M("D25-ci-job-removed", "d07", "the check-iso-name CI job is gone",
      [(".github/workflows/version-and-hygiene.yml",
        "      - name: Check iso_name\n        run: python3 tools/fill_iso_name.py --check\n",
        "      - name: Check iso_name\n        run: echo skipped\n")],
      "python3 tools/check_audit_table.py", kind="shell"),
    # d08: verified_against names only what the repository shows was checked.
    M("D26-swift-claimed-again", "d08", "verified_against names the SWIFT table again",
      [(REG, '      "SIX ISO 4217 List One (published 2026-09-17)",',
        '      "SWIFT ISO 4217 public table",\n      "SIX ISO 4217 List One (published 2026-09-17)",')],
      ENFORCE_T, "VerifiedAgainst"),
    # d09: the docs state B's counts.
    M("D27-readme-metals-count-stale", "d09", "the README says 5 precious metals",
      [("README.md", '| `precious_metal` | XAU, XAG, XPT, XPD (List One "N.A." minor units, no country). | 4 |',
        '| `precious_metal` | XAU, XAG, XPT, XPD (List One "N.A." minor units, no country). | 5 |')],
      ENFORCE_T, "b_counts"),
    M("D28-name-described-as-isos-again", "d09", "schema.json says again that `name` is ISO's official name",
      [(SCHEMA, "The registry's common English name for the currency (e.g. \\\"Japanese Yen\\\"). Not ISO's",
        "Official English name of the currency per ISO 4217 (e.g. \\\"Japanese Yen\\\"). Not ISO's")],
      ENFORCE_T, "b_counts"),
]

# Session C0 (e01 to e09)
CI_TRIG_T = "tests/test_ci_triggers.py"
V197_T = "tests/test_v197_mutations.py"
OFFLINE_T = "tests/test_offline_runs.py"
MUS_T = "tests/test_minor_units_source.py"
NUMSRC_T = "tests/test_numeric_sources.py"
XAD_T = "tests/test_xad_amendment_179.py"
UTC_T = "tests/test_utc_dates.py"
DOCS_T = "tests/test_v200_docs.py"
A157 = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_157.pdf"
A179 = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-179.pdf"

MUTANTS += [
    # e01: Version and Hygiene can be re-run by hand.
    M("E01-hygiene-not-runnable-by-hand", "e01", "version-and-hygiene.yml loses workflow_dispatch",
      [(HYGIENE, "  pull_request:\n  workflow_dispatch:\n", "  pull_request:\n")],
      CI_TRIG_T, "by_hand"),
    # e02: no test needs the network.
    M("E02-x03-control-networked-again", "e02", "X03's control runs the snapshot check without --offline, so it needs the network",
      # The replacement is split so that this line is not itself a networked --check for the scan to find.
      [(V197_T, 'vendor_iso3166.py --check --offline", kind="shell"', 'vendor_iso3166.py ' + '--check", kind="shell"')],
      VENDOR_T, "networked"),
    M("E03-offline-check-still-fetches", "e02", "--check --offline goes on to fetch the tag",
      [(VENDOR, "    if args.offline:\n        print(f\"  offline: not compared", "    if False:\n        print(f\"  offline: not compared")],
      VENDOR_T, "offline_check_passes"),
    M("E04-offline-run-leaves-cargo-online", "e02", "ISO4217_OFFLINE=1 no longer sets CARGO_NET_OFFLINE",
      [("tests/conftest.py", '    "CARGO_NET_OFFLINE": "true",\n', "")],
      OFFLINE_T, "settings or subprocess"),
    # e03: minor units answer to a source of their own; the central-bank claim is gone.
    M("E05-central-bank-claimed-again", "e03", "verified_against names the central-bank websites again",
      [(REG, '      "SIX ISO 4217 List One (published 2026-09-17)",',
        '      "Central bank official websites for minor unit verification",\n      "SIX ISO 4217 List One (published 2026-09-17)",')],
      MUS_T, "central_bank_claim"),
    M("E06-iso-org-accepted-as-a-minor-unit-source", "e03", "check_provenance.py accepts an iso.org minor_units_source",
      [(PROV, '    if "iso.org" in src:\n        return [f"{kind} {code}: minor_units_source points',
        '    if False:\n        return [f"{kind} {code}: minor_units_source points')],
      MUS_T, "bad_source"),
    M("E07-a-withdrawn-record-without-minor-units-source", "e03", "ATS has no minor_units_source key",
      [(REG, '"name": "Austrian Schilling",\n        "iso_name": "Schilling",\n        "minor_units": 2,\n        "minor_units_source": null,\n',
        '"name": "Austrian Schilling",\n        "iso_name": "Schilling",\n        "minor_units": 2,\n')],
      "python3 tools/validate.py", kind="shell"),
    # e04: XFU has no ISO numeric (amendment 157); XFO and XRE are marked; numeric_reused follows the tool.
    M("E08-xfu-numeric-back", "e04", "XFU carries 956 again, citing amendment 157",
      [(REG, '        "numeric": null,\n        "numeric_source": "' + A157 + '",',
        '        "numeric": "956",\n        "numeric_source": "' + A157 + '",')],
      NUMSRC_T, "xfu"),
    M("E09-xbb-still-reused", "e04", "XBB keeps numeric_reused true after XFU gave up 956",
      [(REG, '        "code": "XBB",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:XBB",\n        "numeric_reused": false,',
        '        "code": "XBB",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:XBB",\n        "numeric_reused": true,')],
      "python3 tools/enrich_field.py --field numeric_reused --check", kind="shell"),
    M("E10-enrich-cannot-correct-a-set-value", "e04", "enrich_field.py's write path leaves a wrong value already set",
      [(ENRICH, '            if entry["numeric_reused"] != reused:\n                text = rewrite_active_field(',
        '            if False:\n                text = rewrite_active_field(')],
      NUMSRC_T, "write_path"),
    M("E11-sql-writes-an-empty-numeric", "e04", "export_sql.py writes '' for XFU's null numeric",
      [(ESQL, '        f"{text(row.numeric_code)}, "', '        f"\'{esc(row.numeric_code or \'\')}\', "')],
      "python3 tools/export_sql.py --check", kind="shell"),
    M("E12-null-numeric-needs-no-source", "e04", "the schema accepts a null numeric with no numeric_source",
      [(SCHEMA, '"then": {"required": ["numeric_source"], "properties": {"numeric_source": {"type": "string"}}}', '"then": {}')],
      NUMSRC_T, "requires_a_source"),
    # e05: XAD cites amendment 179.
    M("E13-xad-cites-iso-org-again", "e05", "XAD's source_url is the iso.org page again",
      [(REG, '        "code": "XAD",\n        "source_url": "' + A179 + '",',
        '        "code": "XAD",\n        "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:XAD",')],
      XAD_T, "source_url"),
    # e06: withdrawn_date is gone from the schema, the data and the tools.
    M("E14-schema-takes-withdrawn-date-back", "e06", "withdrawnCurrency defines withdrawn_date again",
      [(SCHEMA, '"entity": {\n          "type": "string",\n          "minLength": 2\n        },\n        "replaced_by": {',
        '"entity": {\n          "type": "string",\n          "minLength": 2\n        },\n        "withdrawn_date": {"type": ["string", "null"]},\n        "replaced_by": {')],
      SCHEMA_T, "WithdrawnDateIsRemoved"),
    M("E15-fill-anchors-on-the-removed-field", "e06", "fill_iso_withdrawn.py writes after a withdrawn_date line again",
      [(FILL, """anchor = re.search(r'        "recheck_date": """, """anchor = re.search(r'        "withdrawn_date": """)],
      "python3 tools/fill_iso_withdrawn.py --check", kind="shell"),
    M("E16-update-tool-writes-a-placeholder-day", "e06", "update_from_iso.py dates a moved code with today again",
      [("tools/update_from_iso.py", '                    moved["legal_tender_end"] = None\n',
        '                    moved["withdrawn_date"] = str(datetime.now(timezone.utc).date())  # UTC, matching the freshness checks and release.sh\n')],
      UTC_T, "update_from_iso"),
    # e07: the exports drop the column.
    M("E17-dialect-check-expects-the-column", "e07", "check_sql_dialects.py expects withdrawn_date again",
      [(DIALECTS, '"legal_tender_end_source", "recheck_date", "code_lifetime_to", "replaced_by", "conversion_rate",',
        '"legal_tender_end_source", "recheck_date", "withdrawn_date", "code_lifetime_to", "replaced_by", "conversion_rate",')],
      "python3 tools/check_sql_dialects.py", kind="shell"),
    M("E18-parquet-keeps-the-column", "e07", "export_parquet.py's schema still declares withdrawn_date",
      [(EPQ, '        pa.field("recheck_date", pa.date32(), nullable=True),\n',
        '        pa.field("recheck_date", pa.date32(), nullable=True),\n        pa.field("withdrawn_date", pa.date32(), nullable=True),\n')],
      "python3 tools/export_parquet.py --check", kind="shell"),
    # e08: the wrappers drop it.
    M("E19-python-alias-back", "e08", "the Python Currency has withdrawn_date again",
      [(PYW, "    @property\n    def legal_tender_end(self)",
        "    @property\n    def withdrawn_date(self) -> Optional[str]:\n        return self._data.get(\"legal_tender_end\")\n\n"
        "    @property\n    def legal_tender_end(self)")],
      FIELDS_T, "WithdrawnDateIsGone"),
    M("E20-go-alias-back", "e08", "the Go Currency has WithdrawnDate again",
      [(GOW, '	ReplacedBy *string `json:"replaced_by,omitempty"`', '	WithdrawnDate *string `json:"withdrawn_date,omitempty"`\n	ReplacedBy    *string `json:"replaced_by,omitempty"`')],
      FIELDS_T, "WithdrawnDateIsGone"),
    M("E21-fixture-count-not-moved", "e08", "the adr0018_fields group still declares 135 vectors (before C6's field)",
      [(FIXTURE, '    "vector_count": 141', '    "vector_count": 135')],  # 2.0.0 C6 re-anchored
      FIELDS_T, "vector_count"),
    # e09: the docs name 2.0.0 and amend ADR 0018 decision 3.
    M("E22-adr-0018-amendment-missing", "e09", "ADR 0018 has no dated amendment of decision 3",
      [(ADR18, "## Amendment (2026-12-07): decision 3, and the release number", "## Notes on decision 3")],
      DOCS_T, "Adr0018Amendment"),
    M("E23-planned-release-unmarked", "e09", "ADR 0018 still says its target is v1.10.0, unmarked",
      [(ADR18, "Target release: v1.10.0 (minor; changes the schema), as planned at the time; to ship as 2.0.0, a major "
               "release, under the amendment of 2026-12-07 below.", "Target release: v1.10.0 (minor; changes the schema).")],
      DOCS_T, "Adr0018Amendment"),
    M("E24-contributors-sent-to-swift", "e09", "CONTRIBUTING.md asks for the SWIFT table again",
      [("CONTRIBUTING.md", "  - SIX ISO 4217 List One (active codes", "  - SWIFT ISO 4217 public table\n  - SIX ISO 4217 List One (active codes")],
      DOCS_T, "contributors"),
    M("E25-readme-columns-stale", "e09", "the README still says the SQL table has nineteen columns (before C6)",
      [("README.md", "one `currencies` table with twenty columns", "one `currencies` table with nineteen columns")],
      DOCS_T, "export_shape"),
]

# Session C1 (f01 to f08)
C1_T = "tests/test_c1_sources.py"
GO_COPY = "wrappers/go/iso4217.json"
A158 = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf"
XFU_MU = '        "iso_name": "UIC-Franc",\n        "minor_units": null,'
IEP_SRC = "https://centralbank.ie/docs/default-source/consumer-hub-library/the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2"
DEM_SRC = "https://www.bundesbank.de/de/aufgaben/bargeld/haeufig-gestellte-fragen-faq-/haeufig-gestellte-fragen-zu-dm-muenzen"
NLG_LTE = ('        "entity": "Netherlands",\n        "legal_tender_applicable": true,\n        "succession": \"replacement\",\n        "legal_tender_end": "2002-01-27",\n        "legal_tender_end_source": '
           '"https://zoek.officielebekendmakingen.nl/stb-2001-652.pdf",\n        "recheck_date": null,')
MCF_LTE = ('    "legal_tender_end": null,\n    "legal_tender_end_source": null,\n    "recheck_date": "2028-06-30",\n'
           '    "replaced_by": "EUR",\n    "conversion_rate": null,')  # 2.0.0 C2 (P2): MCF's rate is null
GRD_1478 = ("Council Regulation (EC) No 1478/2000 of 19 June 2000 (OJ L 167, 7.7.2000, p. 1), which inserts Greece's rate "
            "into Article 1 of Council Regulation (EC) No 2866/98")

MUTANTS += [
    # f01: XFU's numeric is null in all four wrappers (owner decision of 2026-12-08), and the CLI sorts it.
    M("F01-go-null-numeric-reads-empty", "f01", "Go reads XFU's null numeric as \"\" again",
      [(GOW, 'Numeric:               raw.Numeric.orDefault(""),',
        'Numeric:               optString{set: raw.Numeric.v != nil, v: raw.Numeric.v}.orDefault(""),')],
      "TestADR0018FieldsFixture", kind="go"),
    M("F02-rust-null-numeric-dropped", "f01", "the Rust loader drops XFU's null numeric and defaults it to \"\"",
      [(RSW, 'const NULL_IS_NOT_ABSENT: [&str; 3] = ["central_bank", "is_independent", "numeric"];',
        'const NULL_IS_NOT_ABSENT: [&str; 3] = ["central_bank", "is_independent", ""];')],
      "adr0018_fields", kind="cargo"),
    M("F03-js-null-numeric-reads-empty", "f01", "the JavaScript getter returns \"\" for XFU's null numeric again",
      [(JSW, "    if (this._data.numeric === null) return null;\n", "")],
      FIELDS_T, "javascript"),
    M("F04-python-null-numeric-reads-empty", "f01", "the Python wrapper returns \"\" for XFU's null numeric",
      [(PYW, 'return self._data.get("numeric", "")', 'return self._data.get("numeric") or ""')],
      FIELDS_T, "TestPythonWrapper and test_fields"),
    M("F05-cli-sort-raises-on-null", "f01", "list --sort numeric_code compares None with a string again",
      [(CLI, '(c.numeric is None, c.numeric or "", c.code)', '(c.numeric, c.code)')],
      CLI_T, "null_numeric_last"),
    M("F06-fixture-numeric-unpinned", "f01", "the adr0018_fields group no longer reads numeric",
      [(FIXTURE, '      "iso_name",\n      "numeric",\n', '      "iso_name",\n')],
      FIELDS_T, "TestTheFixture"),
    # f02: XFU has no minor unit and no symbol (SIX amendment 157).
    M("F07-xfu-minor-unit-back", "f02", "XFU carries the unsourced minor unit 0 again",
      [(REG, XFU_MU, XFU_MU.replace('"minor_units": null,', '"minor_units": 0,'))],
      C1_T, "Xfu"),
    M("F08-xfu-symbol-back", "f02", "XFU carries its code as a symbol again",
      [(REG, f'"minor_units_source": "{A157}",\n        "symbol": null,', f'"minor_units_source": "{A157}",\n        "symbol": "XFU",')],
      C1_T, "minor_units_and_symbol_are_null"),
    M("F09-xfu-minor-unit-unsourced", "f02", "XFU's minor_units_source is null again",
      [(REG, f'        "minor_units_source": "{A157}",', '        "minor_units_source": null,')],
      C1_T, "cites_amendment_157"),
    # f03: XFO's note says what List Three states.
    M("F10-xfo-withdrawn-2003-again", "f03", "XFO's note says it was withdrawn in 2003 again",
      [(REG, '"note": "ISO List Three (SIX, published 2026-01-01) lists XFO once',
        '"note": "Withdrawn from ISO 4217 in 2003. ISO List Three (SIX, published 2026-01-01) lists XFO once')],
      C1_T, "Xfo"),
    # f04: CUC, USS, ANG: a minor-unit source or a deadline.
    M("F11-cuc-deadline-lost", "f04", "CUC's unsourced minor unit has no recheck date",
      [(REG, '"recheck_date": "2028-06-30",\n        "iso_withdrawn": {"text": "2021-06"',
        '"recheck_date": null,\n        "iso_withdrawn": {"text": "2021-06"')],
      C1_T, "recheck_date_is_null_only"),
    M("F12-uss-minor-unit-unsourced", "f04", "USS's minor unit no longer cites amendment 158",
      [(REG, f'"minor_units_source": "{A158}",', '"minor_units_source": null,')],
      C1_T, "uss_cites_amendment_158"),
    # f05: the legal-tender days of the 2002 euro changeover.
    M("F13-dem-end-of-acceptance", "f05", "DEM's day is 28 February 2002, the end of acceptance, not of legal tender",
      [(REG, '"legal_tender_end": "2001-12-31",', '"legal_tender_end": "2002-02-28",')],
      C1_T, "each_day_and_source"),
    M("F14-nlg-first-day-without", "f05", "NLG's day is 28 January 2002, the first day it was no longer legal tender",
      [(REG, '"legal_tender_end": "2002-01-27",', '"legal_tender_end": "2002-01-28",')],
      LTE_T, "sourced_day_is_kept"),
    M("F15-frf-list-threes-month-end", "f05", "FRF's day is 2002-03-31, the end of List Three's month, with the decree kept",
      [(REG, '"legal_tender_end": "2002-02-17",', '"legal_tender_end": "2002-03-31",')],
      C1_T, "each_day_and_source"),
    M("F16-mcf-gets-the-francs-day", "f05", "MCF is given the French franc's day and decree",
      [(REG, MCF_LTE, MCF_LTE.replace('"legal_tender_end": null,\n    "legal_tender_end_source": null,',
                                      f'"legal_tender_end": "2002-02-17",\n    "legal_tender_end_source": "{FRF_SRC}",'))],
      C1_T, "monaco"),
    M("F17-iep-source-iso-org", "f05", "IEP's day cites iso.org",
      [(REG, f'"legal_tender_end_source": "{IEP_SRC}",', '"legal_tender_end_source": "https://www.iso.org/obp/ui/#iso:code:4217:IEP",')],
      LTE_T, "iso_org"),
    M("F18-csv-not-regenerated", "f05", "the CSV still has DEM's day null",
      [("iso4217.csv", f",2001-12-31,{DEM_SRC},", ",,,")],
      "python3 tools/export_csv.py --check", kind="shell"),
    # f06: the conversion rates of Council Regulation (EC) No 2866/98.
    M("F19-itl-rate-truncated", "f06", "ITL's rate is 1936.2, not Article 1's 1 936,27",
      [(REG, '"conversion_rate": 1936.27,', '"conversion_rate": 1936.2,')],
      C1_T, "each_rate_is_article_1s_exactly"),
    M("F20-grd-regulation-uncited", "f06", "GRD's note cites 2866/98 alone, not the regulation that inserted Greece",
      [(REG, GRD_1478, "Council Regulation (EC) No 2866/98")],
      C1_T, "each_note_cites_the_regulation"),
    # f07: the minor-unit sources of the euro legacy currencies.
    M("F21-nlg-deadline-kept", "f07", "NLG keeps a recheck date though its day and minor unit are both sourced",
      [(REG, NLG_LTE, NLG_LTE.replace('"recheck_date": null,', '"recheck_date": "2027-06-30",'))],
      C1_T, "recheck_date_is_null_only"),
    M("F22-dem-minor-unit-from-a-lead", "f07", "DEM's minor unit cites Wikipedia, a lead and not a source",
      [(REG, '        "minor_units_source": null,\n        "symbol": "DM",',
        '        "minor_units_source": "https://en.wikipedia.org/wiki/Deutsche_Mark",\n        "symbol": "DM",')],
      C1_T, "ten_others"),
    M("F23-go-copy-not-synced", "f07", "the Go wrapper's copy still has XFU's minor unit 0",
      [(GO_COPY, XFU_MU, XFU_MU.replace('"minor_units": null,', '"minor_units": 0,'))],
      "python3 tools/sync_wrappers.py --check", kind="shell"),
    # f08: the docs.
    M("F24-readme-count-stale", "f08", "the README still says 3 sourced days",
      [("README.md", "`legal_tender_end` (a sourced day on ", "`legal_tender_end` (a sourced day on 1")],  # 2.0.3 D1: anchored on the prefix
      C1_T, "readme_counts"),
    M("F25-provenance-ecb-again", "f08", "PROVENANCE calls 2866/98 the ECB's again",
      [("docs/PROVENANCE.md", "| Eurozone irrevocable conversion rates | Council Regulation (EC) No 2866/98, Article 1,",
        "| Eurozone irrevocable conversion rates | ECB Council Regulation (EC) No 2866/98, Article 1,")],
      C1_T, "provenance_claims"),
]

# Session C2 (g01 to g08)
C2_T = "tests/test_c2_sources.py"
PINS_T = "tests/test_ci_toolchain_pins.py"
VAL = "tools/validate.py"
MUTANTS += [
    # g01: every toolchain version exact; Rust's `stable` the one dated exception, with its version printed.
    M("G01-python-minor-only-again", "g01", "monitor-amendments.yml asks for Python '3.12' again",
      [(".github/workflows/monitor-amendments.yml", "python-version: '3.12.16'", "python-version: '3.12'")],
      PINS_T, "every_toolchain_version_is_exact"),
    M("G02-node-major-only-again", "g01", "the cross-language job asks for Node '20' again",
      [(".github/workflows/validate.yml",
        "      - name: Set up Node.js\n        uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0\n"
        "        with:\n          node-version: '26.15.1'",  # 2.0.1 M1: re-anchored on the Node 26 pin and setup-node v7.2.0
        "      - name: Set up Node.js\n        uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0\n"
        "        with:\n          node-version: '20'")],
      PINS_T, "every_toolchain_version_is_exact"),
    M("G03-rust-version-not-printed", "g01", "the cross-language job installs `stable` Rust without printing its version",
      [(".github/workflows/validate.yml",
        "      - name: Print the Rust toolchain version\n        run: rustc --version && cargo --version\n", "")],
      PINS_T, "every_toolchain_version_is_exact or print"),
    M("G04-checker-accepts-stable", "g01", "the checker lets a non-x.y.z version through (C3: was the expiry mutant)",
      [(PINS_T, "            if not EXACT.fullmatch(value):", "            if not EXACT.fullmatch(value) and value != \"stable\":")],
      PINS_T, "stable_is_refused"),
    M("G05-contributing-drops-the-pin-rule", "g01", "CONTRIBUTING.md no longer says how a toolchain is pinned",
      [("CONTRIBUTING.md", "## Toolchain pins\n", "## Toolchains\n")],
      PINS_T, "pins_are_written_down"),
    # g02: recheck_date covers every unsourced field, both ways.
    M("G06-validator-allows-a-needless-recheck", "g02", "the validator accepts a recheck date on a fully sourced record",
      [(VAL, "            if when is not None and not unsourced:", "            if False:")],
      C2_T, "BothWays"),
    M("G07-validator-ignores-numeric-source", "g02", "the validator counts only the day's and the minor unit's sources",
      [(VAL, 'return sorted(k for k in record if k.endswith("_source")',
        'return sorted(k for k in record if k in ("legal_tender_end_source", "minor_units_source")')],
      C2_T, "three_kinds or numeric"),
    M("G08-validator-not-wired", "g02", "validate() never calls the recheck check",
      [(VAL, "    result.errors.extend(validate_recheck_date(registry))\n", "")],
      C2_T, "wired"),
    M("G09-iep-recheck-back", "g02", "IEP, fully sourced, gets a recheck date again",
      [(REG, '"legal_tender_end_source": "https://centralbank.ie/docs/default-source/consumer-hub-library/'
             'the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2",\n        "recheck_date": null,',
        '"legal_tender_end_source": "https://centralbank.ie/docs/default-source/consumer-hub-library/'
        'the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2",\n        "recheck_date": "2027-06-30",')],
      "python3 tools/validate.py", kind="shell"),
    M("G10-adr-amendment-missing", "g02", "ADR 0018 has no dated amendment for recheck_date",
      [(ADR18, "## Amendment (2026-12-13): what `recheck_date` waits for", "## Notes on recheck_date")],
      C2_T, "WrittenDown"),
    # g03: MCF has no sourced conversion rate.
    M("G11-mcf-rate-back", "g03", "MCF carries the derived 6.55957 again",
      [(REG, '    "conversion_rate": null,\n    "conversion_rate_source": null,\n    "note": "No conversion rate (2.0.0 C2',
        '    "conversion_rate": 6.55957,\n    "conversion_rate_source": null,\n    "note": "No conversion rate (2.0.0 C2')],
      C2_T, "Monaco"),
    M("G12-mcf-note-credits-2866", "g03", "MCF's note credits Regulation 2866/98 with a Monaco rate again",
      [(REG, "Council Regulation (EC) No 2866/98, Article 1, has no line for Monaco;",
        "per ECB Council Regulation (EC) No 2866/98;")],
      C2_T, "Monaco"),
    M("G13-mcf-fixture-not-moved", "g03", "the fixture still expects MCF's 6.55957",
      [(FIXTURE, '        "why": "a Unicode CLDR origin; code_lifetime.to is CLDR\'s end",\n        "fields": {\n'
                 '          "minor_units": 2,\n          "replaced_by": "EUR",\n          "conversion_rate": null,',
        '        "why": "a Unicode CLDR origin; code_lifetime.to is CLDR\'s end",\n        "fields": {\n'
        '          "minor_units": 2,\n          "replaced_by": "EUR",\n          "conversion_rate": 6.55957,')],
      FIELDS_T, "python"),
    # g04: the C1 quotes, re-read in the documents.
    M("G14-luf-government-unquoted", "g04", "LUF's note no longer quotes the government's statement",
      [(REG, "reads instead \\\"A partir du 28 février 2002, le franc luxembourgeois n'aura plus de cours légal\\\", "
             "one day earlier", "differs by one day")],
      C2_T, "luxembourg"),
    M("G15-iep-first-day-without", "g04", "IEP's note reads 9 February as the first day without",
      [(REG, "9 February 2002 is the last day of legal tender, not the first day without.",
        "10 February 2002 is the first day without legal tender.")],
      C2_T, "names_where"),
    # g05: the legal-tender days of the 2007-2026 euro adopters.
    M("G16-bgn-changeover-day", "g05", "BGN's day is the changeover day again",
      [(REG, '"legal_tender_end": "2026-01-31",', '"legal_tender_end": "2026-01-01",')],
      C2_T, "each_day_and_source"),
    M("G17-lvl-first-day-without", "g05", "LVL's day is the first day without legal tender",
      [(REG, '"legal_tender_end": "2014-01-14",', '"legal_tender_end": "2014-01-15",')],
      C2_T, "dual_circulation"),
    M("G18-skk-list-threes-month-end", "g05", "SKK's day is the end of List Three's month",
      [(REG, '"legal_tender_end": "2009-01-16",', '"legal_tender_end": "2009-01-31",')],
      C2_T, "each_day_and_source"),
    M("G19-hrk-source-wikipedia", "g05", "HRK's day cites Wikipedia",
      [(REG, '"legal_tender_end_source": "https://narodne-novine.nn.hr/clanci/sluzbeni/2022_07_85_1302.html",',
        '"legal_tender_end_source": "https://en.wikipedia.org/wiki/Croatian_kuna",')],
      C2_T, "aggregator"),
    M("G20-csv-not-regenerated", "g05", "the CSV still has no day for LTL",
      [("iso4217.csv", ",2015-01-15,https://e-seimas.lrs.lt/rs/legalact/TAD/c0c22033d44011e39bf688e133d06adf,", ",,,")],
      "python3 tools/export_csv.py --check", kind="shell"),
    M("G21-go-copy-not-synced", "g05", "the Go wrapper's copy still has no day for HRK",
      [("wrappers/go/iso4217.json", '"legal_tender_end": "2023-01-14",', '"legal_tender_end": null,')],
      "python3 tools/sync_wrappers.py --check", kind="shell"),
    # g06: their conversion rates.
    M("G22-ltl-rate-off", "g06", "LTL's rate is 3.4529",
      [(REG, '"conversion_rate": 3.4528', '"conversion_rate": 3.4529')],
      C2_T, "regulations_exactly"),
    M("G23-mtl-wrong-regulation", "g06", "MTL's note cites Cyprus's regulation",
      [(REG, "Council Regulation (EC) No 1134/2007", "Council Regulation (EC) No 1135/2007")],
      C2_T, "cites_the_regulation"),
    # g07: their minor-unit sources.
    M("G24-cyp-source-dropped", "g07", "CYP loses its minor-unit source but keeps no recheck date",
      [(REG, '"minor_units_source": "https://www.centralbank.cy/en/banknotes-and-coins/cyprus-pound",',
        '"minor_units_source": null,')],
      "python3 tools/validate.py", kind="shell"),
    M("G25-bgn-subdivision-misquoted", "g07", "BGN's note quotes a thousand stotinki",
      [(REG, "е левът, разделен на 100 стотинки.", "е левът, разделен на 1000 стотинки.")],
      C2_T, "minor_units or MinorUnits"),
    # g08: the docs.
    M("G26-readme-minor-null-count-stale", "g08", "the README still says the minor unit is null on 131",
      [("README.md", "the syli \"divisé en 100 cauris\"), null on 121.", "the syli \"divisé en 100 cauris\"), null on 131.")],
      C2_T, "minor_unit_counts"),
    M("G27-provenance-count-stale", "g08", "PROVENANCE still says 15 sourced days",
      [("docs/PROVENANCE.md", "left the field). Sourced on 3", "left the field). Sourced on 1")],  # 2.0.3 D1: anchored on the prefix (35 -> 36)
      C2_T, "progress"),
]

# Session C3 (h01 to h09)
C3_T = "tests/test_c3_sources.py"
LTE_T = "tests/test_legal_tender_end.py"
WF = ".github/workflows/validate.yml"
SCH_CRS_NULL = (  # 2.0.0 C6 re-anchored: the succession rules follow the never-cash rule
    '          "then": {"properties": {"conversion_rate_source": {"type": "null"}}}\n        },\n        {\n          "if": {"properties": {"legal_tender_applicable": {"const": false}}, "required": ["legal_tender_applicable"]},\n          "then": {"properties": {"legal_tender_end": {"type": "null"}, "legal_tender_end_source": {"type": "string"}}}\n        },\n        {\n          "if": {"properties": {"succession": {"const": "renaming"}}, "required": ["succession"]},\n          "then": {"properties": {"replaced_by": {"type": "string"}, "conversion_rate": {"const": 1},\n                                  "conversion_rate_source": {"type": "string"}, "legal_tender_applicable": {"const": true},\n                                  "legal_tender_end": {"type": "null"}, "legal_tender_end_source": {"type": "string"}}}\n        },\n        {\n          "if": {"properties": {"succession": {"const": "replacement"}}, "required": ["succession"]},\n          "then": {"properties": {"replaced_by": {"type": "string"}, "conversion_rate_source": {"type": "string"}}}\n        }\n      ],\n      "properties": {\n        "code": {\n          "type": "string",')
MUTANTS += [
    # h01: Rust pinned to 1.100.1, the version printed after each Rust step.
    M("H01-rust-stable-again", "h01", "validate-wrappers installs Rust `stable` again",
      [(WF, "          # `toolchain` (action.yml at this SHA); an x.y.z value is passed to `rustup toolchain install` unchanged.\n"
            "          toolchain: 1.100.1\n",
        "          # `toolchain` (action.yml at this SHA); an x.y.z value is passed to `rustup toolchain install` unchanged.\n"
            "          toolchain: stable\n")],
      PINS_T, "every_toolchain_version_is_exact"),
    M("H02-rust-pin-unwritten", "h01", "CONTRIBUTING's pin list no longer names Rust 1.100.1",
      [("CONTRIBUTING.md", "Rust `1.100.1`", "Rust `stable`")],
      PINS_T, "pins_are_written_down"),
    # h02: Article 1 of Regulations 694/2008 and 2022/1208, quoted with the page.
    M("H03-skk-line-misquoted", "h02", "SKK's note quotes a rate Article 1 does not print",
      [(REG, '= 30,1260 Slovak korunas', '= 30,126 Slovak korunas')],
      C3_T, "article_1"),
    M("H04-hrk-rate-off", "h02", "HRK's rate differs from Article 1's 7,53450",
      [(REG, '"conversion_rate": 7.5345,', '"conversion_rate": 7.5346,')],
      C3_T, "rate_equals_the_regulations"),
    # h03: LTL from its law, BGN's month said to be a reading.
    M("H05-ltl-source-back-to-the-ecb", "h03", "LTL's day is sourced to the ECB again, not Law No XII-828",
      [(REG, '"legal_tender_end_source": "https://e-seimas.lrs.lt/rs/legalact/TAD/c0c22033d44011e39bf688e133d06adf",',
        '"legal_tender_end_source": "https://www.ecb.europa.eu/euro/changeover/lithuania/html/index.en.html",')],
      C3_T, "national_texts or ltl"),
    M("H06-bgn-reading-unsaid", "h03", "BGN's note no longer says 31 January is the registry's reading",
      [(REG, "counting the month as 1 to 31 January 2026 is the registry's reading", "the law sets the day")],
      C3_T, "bgn_says"),
    # h04: the field, both ways, and the quoted-text check.
    M("H07-null-rate-counts-as-unsourced", "h04", "a null rate's null source asks for a recheck date",
      [(VAL, '                  and not (k == "conversion_rate_source" and record.get("conversion_rate") is None))',
        '                  and True)')],
      C3_T, "null_rate_and_a_null_source"),
    M("H08-rate-source-check-not-wired", "h04", "validate() never calls the conversion-rate-source check",
      [(VAL, "    result.errors.extend(validate_conversion_rate_source(registry))\n", "")],
      C3_T, "TestTheRuleIsWrittenDownAndWired"),
    M("H09-schema-allows-a-source-without-a-rate", "h04", "the withdrawn schema lets a null rate carry a source",
      [(SCHEMA, SCH_CRS_NULL, SCH_CRS_NULL.replace('{"type": "null"}}}', '{"type": ["null", "string"]}}}', 1))],
      C3_T, "refused_by_the_schema"),
    M("H10-any-regulation-passes", "h04", "a EUR-Lex URL passes whatever regulation the note names",
      [(VAL, "                quoted = _names_regulation(note, *reg)\n", "                quoted = True\n")],
      C3_T, "does_not_name"),
    # h05: the exports, the CLI and the four wrappers carry it.
    M("H11-go-misreads-the-field", "h05", "Go reads conversion_rate_source from a misspelt key",
      [(GOW, '`json:"conversion_rate_source"`  // 2.0.0 C3', '`json:"conversion_rate_sources"`  // 2.0.0 C3')],
      "TestADR0018FieldsFixture", kind="go"),
    M("H12-rust-drops-the-field", "h05", "Rust's Currency never carries conversion_rate_source",
      [(RSW, "            conversion_rate_source: raw.conversion_rate_source,\n", "            conversion_rate_source: None,\n")],
      "adr0018_fields", kind="cargo"),
    M("H13-javascript-loses-the-field", "h05", "the JavaScript wrapper's conversionRateSource is always null",
      [(JSW, "    return this._data.conversion_rate_source || null;", "    return null;")],
      FIELDS_T, "javascript"),
    M("H14-python-loses-the-field", "h05", "the Python wrapper's conversion_rate_source is always None",
      [(PYW, '        return self._data.get("conversion_rate_source")', "        return None")],
      FIELDS_T, "Python"),
    M("H15-sql-export-without-the-column", "h05", "export_sql.py no longer writes conversion_rate_source",
      [(ESQL, '"conversion_rate", "iso_name", "conversion_rate_source",\n    "legal_tender_applicable", "succession",\n)',
        '"conversion_rate", "iso_name",\n    "legal_tender_applicable", "succession",\n)')],  # 2.0.0 C6 re-anchored
      "python3 tools/export_sql.py --check", kind="shell"),
    M("H16-csv-not-regenerated", "h05", "the CSV still has no value for CUC's rate source",
      [("iso4217.csv", ",https://latablilla.uo.edu.cu/wp-content/uploads/2020/12/goc-2020-ex73.pdf,true,replacement\n",
        ",,true,replacement\n")],  # 2.0.0 C6 re-anchored: succession is the last column
      "python3 tools/export_csv.py --check", kind="shell"),
    # h06: the rate sources already quoted; USS waits for its own.
    M("H17-iep-rate-unsourced", "h06", "IEP's rate source is null again",
      [(REG, '"conversion_rate": 0.787564,\n        "conversion_rate_source": "https://eur-lex.europa.eu/eli/reg/1998/2866/oj"',
        '"conversion_rate": 0.787564,\n        "conversion_rate_source": null')],
      C3_T, "each_quoted_source"),
    M("H18-skk-unnamed-regulation", "h06", "SKK's rate source is a regulation its note does not name",
      [(REG, '"conversion_rate_source": "https://eur-lex.europa.eu/eli/reg/2008/694/oj"',
        '"conversion_rate_source": "https://eur-lex.europa.eu/eli/reg/2008/695/oj"')],
      "python3 tools/validate.py", kind="shell"),
    M("H19-uss-recheck-cleared", "h06", "USS's recheck date is cleared although its rate has no source",
      [(REG, '"legal_tender_end": null,\n        "legal_tender_end_source": "https://www.six-group.com/dam/download/'
             'financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf",\n'
             '        "recheck_date": "2028-06-30",',
        '"legal_tender_end": null,\n        "legal_tender_end_source": "https://www.six-group.com/dam/download/'
             'financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf",\n'
             '        "recheck_date": null,')],
      "python3 tools/validate.py", kind="shell"),
    # h07: batch 3's days, each from a document read.
    M("H20-zmk-day-off", "h07", "ZMK's day is the day after the Act's expiry date",
      [(REG, '"legal_tender_end": "2013-06-30",', '"legal_tender_end": "2013-07-01",')],
      C3_T, "each_day_its_source"),
    M("H21-rol-guessed", "h07", "ROL gets a day and a source from a search snippet, with no document read",
      [(REG, '"iso_name": "Old Leu",\n        "minor_units": 2,\n        "minor_units_source": null,\n        "symbol": null,\n        "entity": "Romania",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": null,\n        "legal_tender_end_source": null,',
        '"iso_name": "Old Leu",\n        "minor_units": 2,\n        "minor_units_source": null,\n        "symbol": null,\n        "entity": "Romania",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": "2006-12-31",\n        "legal_tender_end_source": "https://bnro.ro/apage.aspx?pid=2785",')],
      C3_T, "six_without_a_document"),
    # h08: batch 3's ratios.
    M("H22-mzm-ratio-off", "h08", "MZM's ratio is ten times Lei 7/2005's",
      [(REG, '"conversion_rate": 1000.0,\n        "conversion_rate_source": "https://bancomoc.mz/',
        '"conversion_rate": 10000.0,\n        "conversion_rate_source": "https://bancomoc.mz/')],
      C3_T, "ratio_equals"),
    M("H23-sll-stale-date-back", "h08", "SLL's note says again it was revalued on 2022-01-01",
      [(REG, "conversion_rate is that ratio, units of this currency per new leone.",
        "conversion_rate is that ratio, units of this currency per new leone. Revalued at 1000:1 into the Sierra Leonean "
        "Leone (SLE) on 2022-01-01.")],
      C3_T, "ratio_equals"),
    # h09: the docs.
    M("H24-readme-rate-count-stale", "h09", "the README still counts 103 records with a rate (before C5)",
      [("README.md", "| Rate sourced (`conversion_rate_source`) | ",
        "| Rate sourced (`conversion_rate_source`) | 1")],  # R1: the generated table; 2.0.3 D1: anchored on the prefix
      C3_T, "docs_state or rate_source_counts"),
    M("H25-contributing-field-unnamed", "h09", "CONTRIBUTING no longer names conversion_rate_source",
      [("CONTRIBUTING.md", "`conversion_rate_source` (since 2.0.0 C3)", "the rate's source")],
      C3_T, "contributing"),
]

# Session C4 (i01 to i09; i05, the second pass on batch 3, found nothing and changed nothing, so it has no mutant)
C4_T = "tests/test_c4_sources.py"
BSL_NOTICE = "https://www.six-group.com/dam/download/banking-services/interbank-clearing/en/news/public-notice-redenomination-leone.pdf"
SLL_ACT = "https://bsl.gov.sl/Currency%20Redenominaation,%202022-1.pdf"
ZM_MIRROR = "https://commons.laws.africa/akn/zm/act/2012/8/media/publication/zm-act-2012-8-publication-document.pdf"
L3_URL = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/lists/list-three.xml"
A158_URL = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf"
SCH_NEVER = (  # 2.0.0 C6 re-anchored: the succession rules follow the never-cash rule
    '"legal_tender_end_source": {"type": "string"}}}\n        },\n        {\n          "if": {"properties": {"succession": {"const": "renaming"}}, "required": ["succession"]},\n          "then": {"properties": {"replaced_by": {"type": "string"}, "conversion_rate": {"const": 1},\n                                  "conversion_rate_source": {"type": "string"}, "legal_tender_applicable": {"const": true},\n                                  "legal_tender_end": {"type": "null"}, "legal_tender_end_source": {"type": "string"}}}\n        },\n        {\n          "if": {"properties": {"succession": {"const": "replacement"}}, "required": ["succession"]},\n          "then": {"properties": {"replaced_by": {"type": "string"}, "conversion_rate_source": {"type": "string"}}}\n        }\n      ],\n      "properties": {\n        "code": {\n          "type": "string",')
MUTANTS += [
    # i01: SLL from the Bank of Sierra Leone's notice.
    M("I01-sll-act-again", "i01", "SLL's legal_tender_end_source is a URL other than the notice's",
      [(REG, f'"legal_tender_end_source": "{BSL_NOTICE}",', f'"legal_tender_end_source": "{SLL_ACT}",')],
      C4_T, "TestSllFromTheNotice"),
    M("I02-sll-point-2-unquoted", "i01", "SLL's note quotes point 1 but not point 2",
      [(REG, '; point 2: \\"In the absence of any further extension, Old Leones shall cease to be Legal Tender in Sierra Leone on '
             '1st January 2024.\\"', '')],
      C4_T, "points_1_and_2"),
    # i02: ZMK from the National Assembly's page.
    M("I03-zmk-mirror-again", "i02", "ZMK's rate source is the laws.africa mirror again",
      [(REG, '"conversion_rate": 1000.0,\n        "conversion_rate_source": "https://www.parliament.gov.zm/node/3128",',
        f'"conversion_rate": 1000.0,\n        "conversion_rate_source": "{ZM_MIRROR}",')],
      C4_T, "TestZmkFromTheNationalAssembly"),
    M("I04-zmk-quote-without-its-page", "i02", "ZMK's section 3 quote loses its page",
      [(REG, "Section 3 (p. 184): ", "Section 3: ")],
      C4_T, "quotes_carry_their_pages"),
    # i03: AZM's day and ratio from Decree No. 189.
    M("I05-azm-day-from-the-old-note", "i03", "AZM's last day is the old note's 2007-01-01",
      [(REG, '"legal_tender_end": "2006-12-31",\n        "legal_tender_end_source": "https://e-qanun.az/framework/7363",',
        '"legal_tender_end": "2007-01-01",\n        "legal_tender_end_source": "https://e-qanun.az/framework/7363",')],
      C4_T, "TestAzmFromTheDecree"),
    M("I06-azm-ratio-off", "i03", "AZM's ratio is a tenth of point 1's",
      [(REG, '"conversion_rate": 5000.0,\n        "conversion_rate_source": "https://e-qanun.az/framework/7363"',
        '"conversion_rate": 500.0,\n        "conversion_rate_source": "https://e-qanun.az/framework/7363"')],
      C4_T, "day_ratio_and_sources"),
    # i04: TRL and CUC keep their sources; CUC says its URL is a mirror.
    M("I07-cuc-mirror-unsaid", "i04", "CUC's note no longer says its URL is a mirror",
      [(REG, "; source_url and conversion_rate_source are a mirror of that issue on a Cuban university's site, not the "
             "official copy: the Gaceta's own site could not be reached in 2.0.0 C4", "")],
      C4_T, "cuc_says_its_url_is_a_mirror"),
    M("I08-trl-source-silently-replaced", "i04", "TRL's dead official URL is silently replaced by a news page",
      [(REG, '"conversion_rate": 1000000,\n        "conversion_rate_source": "https://www3.tcmb.gov.tr/',
        '"conversion_rate": 1000000,\n        "conversion_rate_source": "https://www.aa.com.tr/')],
      C4_T, "trl_keeps"),
    # i06: the field in the schema and the validator, both ways.
    M("I09-schema-never-without-a-source", "i06", "the withdrawn schema lets a never-cash record have no source",
      [(SCHEMA, SCH_NEVER, SCH_NEVER.replace('{"type": "string"}}}', '{"type": ["null", "string"]}}}', 1))],
      C4_T, "false_means_no_day_and_a_source"),
    M("I10-historical-schema-optional", "i06", "historical_non_iso no longer requires legal_tender_applicable",
      [(SCHEMA, '"legal_tender_applicable", "succession", "legal_tender_end", "legal_tender_end_source", "recheck_date", "replaced_by",',
        '"succession", "legal_tender_end", "legal_tender_end_source", "recheck_date", "replaced_by",')],  # 2.0.0 C6
      C4_T, "a_required_boolean"),
    M("I11-validator-lets-a-day-through", "i06", "validate.py lets a never-cash record keep a day",
      [(VAL, '            if applicable is False:\n                if day is not None:\n',
        '            if applicable is False:\n                if False:\n')],
      C4_T, "never_with_a_day"),
    M("I12-validator-skips-the-passage", "i06", "validate.py no longer asks for the dated passage",
      [(VAL, "                if not _NOT_APPLICABLE_PASSAGE.search(rec.get(\"note\") or \"\"):",
        "                if False:")],
      C4_T, "dated_passage"),
    M("I13-validator-one-way-only", "i06", "validate.py lets a cash record carry a source with no day",
      [(VAL, '            elif applicable is True and day is None and src is not None and rec.get("succession") != "renaming":',
        "            elif False:")],
      C4_T, "source_without_a_day"),
    M("I14-validator-unwired", "i06", "validate() never calls validate_legal_tender_applicable",
      [(VAL, "    result.errors.extend(validate_legal_tender_applicable(registry))\n", "")],
      C4_T, "validate_wires_it"),
    M("I15-adr-amendment-missing", "i06", "ADR 0018 has no amendment for decision A",
      [(ADR18, "## Amendment (2026-12-15): codes that were never notes or coins", "## Codes that were never notes or coins")],
      C4_T, "adr_provenance_contributing_readme"),
    M("I16-provenance-row-missing", "i06", "PROVENANCE has no row for legal_tender_applicable",
      [("docs/PROVENANCE.md", "| `legal_tender_applicable` | withdrawn, historical_non_iso | ADR 0018 (amendment of 2026-12-15",
        "| `legal_tender_applicable_` | withdrawn, historical_non_iso | ADR 0018 (amendment of 2026-12-15")],
      "python3 tools/check_provenance.py", kind="shell"),
    # i07: the exports, the CLI and the four wrappers carry it.
    M("I17-go-misreads-the-field", "i07", "Go reads legal_tender_applicable from a misspelt key",
      [(GOW, '`json:"legal_tender_applicable"` // 2.0.0 C4', '`json:"legal_tender_applicables"` // 2.0.0 C4')],
      "TestADR0018FieldsFixture", kind="go"),
    M("I18-rust-drops-the-field", "i07", "Rust's Currency never carries legal_tender_applicable",
      [(RSW, "            legal_tender_applicable: raw.legal_tender_applicable,\n", "            legal_tender_applicable: None,\n")],
      "adr0018_fields", kind="cargo"),
    M("I19-javascript-loses-the-field", "i07", "the JavaScript wrapper's legalTenderApplicable is always null",
      [(JSW, "    return typeof this._data.legal_tender_applicable === 'boolean' ? this._data.legal_tender_applicable : null;",
        "    return null;")],
      FIELDS_T, "javascript"),
    M("I20-python-loses-the-field", "i07", "the Python wrapper's legal_tender_applicable is always None",
      [(PYW, '        return self._data.get("legal_tender_applicable")', "        return None")],
      FIELDS_T, "Python"),
    M("I21-sql-writes-null", "i07", "export_sql.py writes NULL for every legal_tender_applicable",
      [(ESQL, '        return "NULL" if v is None else ("TRUE" if v else "FALSE")', '        return "NULL"')],
      "python3 tools/export_sql.py --check", kind="shell"),
    M("I22-csv-writes-python-booleans", "i07", "export_csv.py writes True/False, not true/false",
      [(ECSV, '    return "" if value is None else ("true" if value else "false")', '    return "" if value is None else str(value)')],
      "python3 tools/export_csv.py --check", kind="shell"),
    M("I23-parquet-exporter-accepts-a-day", "i07", "export_parquet.py writes a day for a never-cash record",
      [(EPQ, '    if value is False and entry.get("legal_tender_end") is not None:\n', '    if False:\n')],
      C4_T, "refuses_a_day"),
    M("I24-fixture-field-unpinned", "i07", "the adr0018_fields group no longer reads legal_tender_applicable",
      [(FIXTURE, '      "conversion_rate_source",\n      "legal_tender_applicable",\n      "succession"\n    ],',
        '      "conversion_rate_source",\n      "succession"\n    ],')],  # 2.0.0 C6 re-anchored
      C4_T, "four_wrappers_and_the_cli"),
    # i08: the codes that were never notes or coins.
    M("I25-uss-day-back", "i08", "USS gets amendment 158's date back as a legal-tender day",
      [(REG, f'"legal_tender_end": null,\n        "legal_tender_end_source": "{A158_URL}",',
        f'"legal_tender_end": "2014-03-28",\n        "legal_tender_end_source": "{A158_URL}",')],
      "python3 tools/validate.py", kind="shell"),
    M("I26-zal-cash-again-with-its-source", "i08", "ZAL is cash again but keeps the SARB page as a day's source",
      [(REG, '"entity": "South Africa",\n        "legal_tender_applicable": false,', '"entity": "South Africa",\n        "legal_tender_applicable": true,')],
      "python3 tools/validate.py", kind="shell"),
    M("I27-chc-unquoted", "i08", "CHC is never-cash with no dated passage",
      [(REG, ' Not legal tender (2.0.0 C4): ISO List Three (SIX, published 2026-01-01) names it \\"WIR Franc',
        ' ISO List Three (SIX, published 2026-01-01) names it \\"WIR Franc')],
      "python3 tools/validate.py", kind="shell"),
    M("I28-esa-made-never-cash-unread", "i08", "ESA is made never-cash from a guess, a seventh record",
      [(REG, '"entity": "Spain",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": null,\n        "legal_tender_end_source": null,',
        f'"entity": "Spain",\n        "legal_tender_applicable": false,\n        "succession": null,\n        "legal_tender_end": null,\n        "legal_tender_end_source": "{L3_URL}",')],
      C4_T, "six_and_only_the_six"),
    M("I29-xfu-recheck-kept", "i08", "XFU keeps a recheck date though every source is set",
      [(REG, f'"legal_tender_end_source": "{L3_URL}",\n        "recheck_date": null,',
        f'"legal_tender_end_source": "{L3_URL}",\n        "recheck_date": "2027-06-30",')],
      "python3 tools/validate.py", kind="shell"),
    M("I30-csv-not-regenerated", "i08", "the CSV still says USS was cash",
      [("iso4217.csv", "US Dollar (Same day),,false,\n", "US Dollar (Same day),,true,\n")],  # 2.0.0 C6 re-anchored
      "python3 tools/export_csv.py --check", kind="shell"),
    # i09: the docs.
    M("I31-readme-count-stale", "i09", "the README says five codes were never cash",
      [("README.md", "(false on 6, codes that were never notes or coins)", "(false on 5, codes that were never notes or coins)")],
      C4_T, "not_applicable_count"),
    M("I32-readme-second-pass-unsaid", "i09", "the README does not say the second pass on batch 3 found nothing",
      [("docs/sourcing-log.md", " (a second search in C4 found none for ROL, BYR, GHC, MRO or STD)", "")],
      C4_T, "second_pass"),
]

# Session C5 (j01 to j07; j04, CUC, was a STOP and changed nothing, so it has no mutant)
C5_T = "tests/test_c5_sources.py"
CBR_URL = "https://www.cbr.ru/Collection/Collection/File/7815/ar_1998.pdf"
MUTANTS += [
    # j01: the pre-euro funds codes lose their euro successor.
    M("J01-bec-keeps-the-euro", "j01", "BEC keeps replaced_by EUR and BEF's euro rate",
      [(REG, '"replaced_by": null,\n        "conversion_rate": null,\n        "conversion_rate_source": null,\n        "note": "Funds code used for international trade settlements.',
        '"replaced_by": "EUR",\n        "conversion_rate": 40.3399,\n        "conversion_rate_source": null,\n        "note": "Funds code used for international trade settlements.')],
      C5_T, "no_successor_and_no_rate"),
    M("J02-luc-gets-a-successor-that-did-not-exist", "j01", "LUC's successor is the euro again, with no rate",
      [(REG, '"replaced_by": null,\n        "conversion_rate": null,\n        "conversion_rate_source": null,\n        "note": "Funds code. What became of it (2.0.0 C5): Banque Nationale de Belgique, Bulletin, February 1991, preamble of its Report 1990, p. 17: \\"Le 5 mars 1990, les autorités belges et luxembourgeoises ont par ailleurs supprimé le double marché des changes,\\"; \\"L\'écart de cotation du franc entre les marchés libre et réglementé avait en effet pratiquement disparu\\". The text names no successor and no rate, so replaced_by is null and conversion_rate is null; until 2.0.0 C5 they read EUR and 40.3399, the euro rate of LUF, for a code ISO withdrew in 1990-03, nine years before the euro. Symbol (2.0.0 C10, owner decision P3): until 2.0.0 C10 symbol was \\"LUC\\", the code itself; no text read shows the issuer using the code as the currency\'s sign or abbreviation, so symbol is null (README: null where no source states one) and format prints the code in its place. Legal tender (2.0.0 R1): no issuer or gazette text was found that gives its last legal-tender day, or that says the code was never notes or coins (ADR 0018, amendment of 2026-12-15), so legal_tender_end stays null and legal_tender_applicable true. Recheck (2.0.0 R1): no-text-found."\n      },\n      {\n        "code": "LUL"',
        '"replaced_by": "EUR",\n        "conversion_rate": null,\n        "conversion_rate_source": null,\n        "note": "Funds code. What became of it (2.0.0 C5): Banque Nationale de Belgique, Bulletin, February 1991, preamble of its Report 1990, p. 17: \\"Le 5 mars 1990, les autorités belges et luxembourgeoises ont par ailleurs supprimé le double marché des changes,\\"; \\"L\'écart de cotation du franc entre les marchés libre et réglementé avait en effet pratiquement disparu\\". The text names no successor and no rate, so replaced_by is null and conversion_rate is null; until 2.0.0 C5 they read EUR and 40.3399, the euro rate of LUF, for a code ISO withdrew in 1990-03, nine years before the euro. Symbol (2.0.0 C10, owner decision P3): until 2.0.0 C10 symbol was \\"LUC\\", the code itself; no text read shows the issuer using the code as the currency\'s sign or abbreviation, so symbol is null (README: null where no source states one) and format prints the code in its place. Legal tender (2.0.0 R1): no issuer or gazette text was found that gives its last legal-tender day, or that says the code was never notes or coins (ADR 0018, amendment of 2026-12-15), so legal_tender_end stays null and legal_tender_applicable true. Recheck (2.0.0 R1): no-text-found."\n      },\n      {\n        "code": "LUL"')],
      C5_T, "successor_existed"),
    M("J03-the-false-euro-sentence-returns", "j01", "ESB's note says again it was withdrawn when Spain adopted the euro",
      [(REG, 'for a code ISO withdrew in 1994-12, years before the euro.',
        'for a code ISO withdrew in 1994-12, years before the euro. Withdrawn alongside ESP when Spain adopted the Euro.')],
      C5_T, "false_sentences"),
    M("J04-nbb-quote-misdated", "j01", "BEL's quote of the NBB has the wrong year",
      [(REG, '"note": "Funds code used for domestic financial transactions. What became of it (2.0.0 C5): Banque Nationale de Belgique, Bulletin, February 1991, preamble of its Report 1990, p. 17: \\"Le 5 mars 1990,',
        '"note": "Funds code used for domestic financial transactions. What became of it (2.0.0 C5): Banque Nationale de Belgique, Bulletin, February 1991, preamble of its Report 1990, p. 17: \\"Le 5 mars 1991,')],
      C5_T, "nbb_text"),
    # j02: ESA and ESB notes from List Three.
    M("J05-esa-account-a-again", "j02", "ESA's note opens again with the account letter no text gives",
      [(REG, '"note": "ISO List Three (SIX, published 2026-01-01) names it \\"Spanish Peseta\\"',
        '"note": "Funds code for Spanish Peseta Account A. ISO List Three (SIX, published 2026-01-01) names it \\"Spanish Peseta\\"')],
      C5_T, "esa_says"),
    M("J06-esa-orden-overclaimed", "j02", "ESA's note no longer says the Orden does not name it",
      [(REG, 'pesetas convertibles\\"; it does not name ESA.', 'pesetas convertibles\\".')],
      C5_T, "esa_says"),
    # j03: STD keeps null with both texts quoted.
    M("J07-std-gets-a-day", "j03", "STD gets 30 June 2018 although its two texts disagree",
      [(REG, '"entity": "São Tomé and Príncipe",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": null,\n        "legal_tender_end_source": null,',
        '"entity": "São Tomé and Príncipe",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": "2018-06-30",\n        "legal_tender_end_source": "https://www.bcstp.st/Reforma_Monetaria",')],
      C5_T, "StdKeepsNull"),
    M("J08-std-faq-unquoted", "j03", "STD's note drops the date from the reform page's answer",
      [(REG, 'aceites como meio de pagamento até 30 de Junho de 2018.', 'aceites como meio de pagamento.')],
      C5_T, "both_texts"),
    # j05: batch C5, legal tender.
    M("J09-rur-first-day-without", "j05", "RUR's day is the first day without (1 January 1999), not the last",
      [(REG, f'"legal_tender_end": "1998-12-31",\n        "legal_tender_end_source": "{CBR_URL}",',
        f'"legal_tender_end": "1999-01-01",\n        "legal_tender_end_source": "{CBR_URL}",')],
      C5_T, "rur_from"),
    M("J10-rur-from-the-press", "j05", "RUR's day cites a newspaper instead of the Bank of Russia",
      [(REG, f'"legal_tender_end": "1998-12-31",\n        "legal_tender_end_source": "{CBR_URL}",',
        '"legal_tender_end": "1998-12-31",\n        "legal_tender_end_source": "https://www.kommersant.ru/doc/20587",')],
      C5_T, "rur_from"),
    M("J11-rur-circulation-read-as-legal-tender", "j05", "RUR's note no longer says the report speaks of circulation",
      [(REG, 'The report speaks of circulation (обращение), not of legal tender in those words. ', '')],
      C5_T, "rur_from"),
    # 2.0.0 C6 re-anchored: owner decision D1 lets amendment 142 source TMM's day (it quotes the issuer); the mutant
    # takes the day away again.
    M("J12-tmm-day-from-six", "j05", "TMM loses amendment 142's day, which decision D1 allows",
      [(REG, '"entity": "Turkmenistan",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": "2009-12-31",\n        "legal_tender_end_source": "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_142.pdf",',
        '"entity": "Turkmenistan",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": null,\n        "legal_tender_end_source": null,')],
      LTE_T, "sourced_day"),
    # j06: batch C5, rates.
    M("J13-veb-rate-unquoted", "j06", "VEB's rate source has no quoting passage",
      [(REG, ' Conversion rate (2.0.0 C5): Banco Central de Venezuela, Comunicado', ' Banco Central de Venezuela, Comunicado')],
      "python3 tools/validate.py", kind="shell"),
    M("J14-rur-rate-misread", "j06", "RUR's rate is 100, not the report's 1000:1",
      [(REG, f'"conversion_rate": 1000,\n        "conversion_rate_source": "{CBR_URL}",', f'"conversion_rate": 100,\n        "conversion_rate_source": "{CBR_URL}",')],
      C5_T, "rur_rate"),
    # j07: the docs.
    M("J15-readme-rate-count-stale", "j07", "the README still says 28 of 97 rates are sourced",
      [("README.md", "| Rate sourced (`conversion_rate_source`) | ",
        "| Rate sourced (`conversion_rate_source`) | 2")],  # R1: the generated table; 2.0.3 D1: anchored on the prefix
      C5_T, "counts_are"),
    M("J16-readme-batch-unrecorded", "j07", "the README does not say what batch C5 sourced",
      [("docs/sourcing-log.md", ") sourced RUR's day and rate (the Bank of Russia's Annual Report 1998)", ") sourced nothing")],
      C5_T, "batch_is_named"),
    M("J17-adr-decision-p1-missing", "j07", "ADR 0018 does not record decision P1",
      [(ADR18, "## Amendment (2026-12-21): no successor before it existed", "## No successor before it existed")],
      C5_T, "decision_p1"),
    # 2.0.0 C6 re-anchored: the decision came (D1); the README says CUC waited for it.
    M("J18-readme-stops-unsaid", "j07", "the README does not say CUC waited for an owner decision",
      [("docs/sourcing-log.md", "CUC's day, from SIX amendment 178, waited for an owner decision", "CUC's day, from SIX amendment 178, stands")],
      C5_T, "stops_and"),
]

# Session C6 (k01 to k09; k07, batch C6's days, changed nothing, so it has no mutant)
C6_T = "tests/test_c6_sources.py"
VALIDATE = "python3 tools/validate.py"
MUTANTS += [
    # k01: the SIX rule, its validator, CUC and SLL.
    M("K01-six-check-unwired", "k01", "validate() never calls validate_six_legal_tender_day",
      [(VAL, "    result.errors.extend(validate_six_legal_tender_day(registry))\n", "")],
      C6_T, "main_validation_runs_the_check"),
    M("K02-paraphrase-passes", "k01", "the SIX marker passes with no quotation after it",
      [(VAL, "                if not quotes or '\"' not in note[quotes.end():]:", "                if not quotes:")],
      C6_T, "needs_a_quotation_after_it"),
    M("K03-marker-one-way-only", "k01", "a marker without a SIX-sourced day passes",
      [(VAL, "            if (quotes or hosts) and not six:", "            if False:")],
      C6_T, "marker_without_a_six_day"),
    M("K04-cuc-count-unsaid", "k01", "CUC's note no longer says day 180 is 29 or 30 June by counting",
      [(REG, " (day 180 is 29 or 30 June by counting)", "")],
      C6_T, "quotes_both_decrees"),
    M("K05-sll-hosted-unsaid", "k01", "SLL's note no longer says its source is the issuer's text that SIX hosts",
      [(REG, "Issuer's text, as SIX hosts it (2.0.0 C6): the notice quoted above", "The notice quoted above")],
      VALIDATE, kind="shell"),
    M("K06-adr-old-wording-unquoted", "k01", "ADR 0018's amendment no longer quotes the wording it replaces",
      [(ADR18, '"The issuer: a central bank, an', "The issuer: a central bank, an")],
      C6_T, "quotes_the_old_wording"),
    # k02: TMM's day from amendment 142.
    M("K07-tmm-unmarked", "k02", "TMM's day from amendment 142 without the issuer marker",
      [(REG, "Issuer's text, as SIX quotes it (2.0.0 C6): ISO 4217 amendment 142", "ISO 4217 amendment 142")],
      VALIDATE, kind="shell"),
    M("K08-tmm-first-day-without", "k02", "TMM's day is 1 January 2010, the first day without",
      [(REG, '"legal_tender_end": "2009-12-31",', '"legal_tender_end": "2010-01-01",')],
      LTE_T, "sourced_day"),
    M("K09-readme-day-count-stale", "k02", "the README still says 29 sourced days",
      [("README.md", "| Last legal-tender day sourced | ",
        "| Last legal-tender day sourced | 1")],  # R1: the generated table; 2.0.3 D1: anchored on the prefix
      C6_T, "counts_follow"),
    # k03: succession in the schema and the validator.
    M("K10-succession-optional", "k03", "the withdrawn schema no longer requires succession",
      [(SCHEMA, '        "legal_tender_applicable",\n        "succession",\n        "legal_tender_end",\n',
        '        "legal_tender_applicable",\n        "legal_tender_end",\n')],
      C6_T, "a_required_key"),
    M("K11-historical-enum-loose", "k03", "historical_non_iso accepts a fourth succession value",
      [(SCHEMA, '"succession": {"oneOf": [{"type": "null"}, {"type": "string", "enum": ["replacement", "renaming"]}], "description"',
        '"succession": {"oneOf": [{"type": "null"}, {"type": "string", "enum": ["replacement", "renaming", "merger"]}], "description"')],
      C6_T, "a_required_key"),
    M("K12-renaming-any-rate", "k03", "validate.py lets a renaming carry a rate other than 1",
      [(VAL, "                if isinstance(rate, bool) or rate != 1:", "                if False:")],
      C6_T, "renaming_needs_every_part"),
    M("K13-renamed-passage-one-way", "k03", "a \"Renamed (\" passage passes on a record that is not a renaming",
      [(VAL, "            elif _RENAMED_PASSAGE.search(note):", "            elif False:")],
      C6_T, "renamed_passage_needs_the_field"),
    M("K14-replacement-by-default", "k03", "validate.py lets \"replacement\" stand without the quoted ratio",
      [(VAL, '                if rec.get("conversion_rate_source") is None:\n                    err("REPLACEMENT_UNSOURCED"',
        '                if False:\n                    err("REPLACEMENT_UNSOURCED"')],
      C6_T, "replacement_needs"),
    M("K15-c4-exception-removed", "k03", "the C4 source-without-a-day error no longer exempts a renaming",
      [(VAL, ' and rec.get("succession") != "renaming":', ":")],
      VALIDATE, kind="shell"),
    M("K16-ghc-replacement-by-default", "k03", "GHC is set to replacement with no quoted ratio",
      [(REG, '"entity": "Ghana",\n        "legal_tender_applicable": true,\n        "succession": null,',
        '"entity": "Ghana",\n        "legal_tender_applicable": true,\n        "succession": "replacement",')],
      VALIDATE, kind="shell"),
    M("K17-succession-check-unwired", "k03", "validate() never calls validate_succession",
      [(VAL, "    result.errors.extend(validate_succession(registry))\n", "")],
      C6_T, "main_validation_runs_the_check"),
    # k04: the exports and the four wrappers carry it.
    M("K18-go-misreads-succession", "k04", "Go reads succession from a misspelt key",
      [(GOW, '`json:"succession"`', '`json:"successions"`')],
      "TestADR0018FieldsFixture", kind="go"),
    M("K19-rust-drops-succession", "k04", "Rust's Currency never carries succession",
      [(RSW, "            succession: raw.succession,\n", "            succession: None,\n")],
      "adr0018_fields", kind="cargo"),
    M("K20-javascript-loses-succession", "k04", "the JavaScript wrapper's succession is always null",
      [(JSW, "    return typeof this._data.succession === 'string' ? this._data.succession : null;", "    return null;")],
      FIELDS_T, "javascript"),
    M("K21-python-loses-succession", "k04", "the Python wrapper's succession is always None",
      [(PYW, '        return self._data.get("succession")', "        return None")],
      FIELDS_T, "Python"),
    M("K22-sql-writes-null-succession", "k04", "export_sql.py writes NULL for every succession",
      [(ESQL, "                                                                    text(row.succession)]",
        '                                                                    "NULL"]')],
      "python3 tools/export_sql.py --check", kind="shell"),
    M("K23-csv-accepts-any-succession", "k04", "export_csv.py writes a succession outside the three",
      [(ECSV, '    if value not in (None, "replacement", "renaming"):', "    if False:")],
      C6_T, "refuses_a_value_outside"),
    M("K24-fixture-succession-unpinned", "k04", "the adr0018_fields group no longer reads succession",
      [(FIXTURE, '      "legal_tender_applicable",\n      "succession"\n    ],', '      "legal_tender_applicable"\n    ],')],
      C6_T, "four_wrappers_the_fixture"),
    # k05: the renamings.
    M("K25-ghp-old-rate", "k05", "GHP keeps the rate of 10000 it never had",
      [(REG, '"replaced_by": "GHS",\n        "conversion_rate": 1.0,', '"replaced_by": "GHS",\n        "conversion_rate": 10000.0,')],
      VALIDATE, kind="shell"),
    M("K26-zwn-unmarked", "k05", "ZWN is a renaming with no \"Renamed (\" passage",
      [(REG, "Renamed (2.0.0 C6): ISO 4217 amendment 133", "ISO 4217 amendment 133")],
      VALIDATE, kind="shell"),
    M("K27-zwd-loops-back", "k05", "ZWD's successor is ZWN again, a loop with ZWN -> ZWD",
      [(REG, '"replaced_by": "ZWR",\n        "conversion_rate": 10000000000.0,',
        '"replaced_by": "ZWN",\n        "conversion_rate": 10000000000.0,')],
      C6_T, "no_successor_chain_loops"),
    # k06: ESA's and ESB's names.
    M("K28-esb-account-b-again", "k06", "ESB's name says Account B again",
      [(REG, '"name": "\\"A\\" Account (convertible Peseta Account)",', '"name": "Spanish Peseta (Account B)",')],
      C6_T, "spanish_names"),
    # k08: batch C6's successors and rates.
    M("K29-zwl-usd-again", "k08", "ZWL's successor is USD again",
      [(REG, '"replaced_by": "ZWG",\n        "conversion_rate": 2498.7242,', '"replaced_by": "USD",\n        "conversion_rate": 2498.7242,')],
      C6_T, "zwl_is_followed_by_zwg"),
    M("K30-mgf-rate-unquoted", "k08", "MGF's rate source has no quoting passage",
      [(REG, " Conversion rate (2.0.0 C6): Loi n° 94-004", " Loi n° 94-004")],
      VALIDATE, kind="shell"),
    M("K31-mgf-forced-replacement", "k08", "MGF is set to replacement without an owner decision (C8: it meets P2's definition; outside the batch)",
      [(REG, '"entity": "Madagascar",\n        "legal_tender_applicable": true,\n        "succession": null,',
        '"entity": "Madagascar",\n        "legal_tender_applicable": true,\n        "succession": "replacement",')],
      C6_T, "mgf_rate_from_its_law"),
    # k09: the docs.
    M("K32-readme-succession-count-stale", "k09", "the README counts no renaming",
      [("README.md", '"renaming" on 4 and "replacement" on ', '"renaming" on 0 and "replacement" on ')],  # 2.0.3 D1: anchored on the prefix
      C6_T, "succession_counts"),
    M("K33-readme-replaced-by-claim-stale", "k09", "the README says again replaced_by is null only for AYM",
      [("README.md", "(null for AYM, which List Three gives none, and since 2.0.0 C5 for BEC, BEL, LUC, LUL, ESA and ESB, "
                     "which ISO withdrew before the euro, and since 2.0.0 C7 for ARY, whose former successor does not fit)",
       "(null only for AYM, which List Three gives none)")],
      C6_T, "replaced_by_claim"),
    M("K34-readme-renamings-unsourced", "k09", "the README counts the two renamings as null and unsourced again",
      [("README.md", "| Last day null and unsourced | ", "| Last day null and unsourced | 1")],  # 2.0.3 D1: anchored on the prefix
      C6_T, "null_and_unsourced_count"),
]

# Session C7 (l01 to l06)
C7_T = "tests/test_c7_sources.py"
MUTANTS += [
    # l01: CUC's decree articles as printed.
    M("L01-cuc-cites-2-2-again", "l01", "CUC's note says Decreto-Ley 37/2021 cites Artículo 2.2",
      [(REG, "Artículo 3.2 del Decreto-Ley 17", "Artículo 2.2 del Decreto-Ley 17")],
      C7_T, "TestCucArticles"),
    M("L02-cuc-mirror-unsaid", "l01", "CUC's note no longer says Decreto-Ley 17 was read only on a mirror",
      [(REG, "Decreto-Ley 17 was read only on that mirror: the Gaceta answers 403 to its URL. ", "")],
      C7_T, "TestCucArticles"),
    # l02: Brazil, no last day.
    M("L03-brr-until-is-the-last-day", "l02", "BRR gets 15 September 1994 from an \"até\"",
      [(REG, '"symbol": "CR$",\n        "entity": "Brazil",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": null,',
        '"symbol": "CR$",\n        "entity": "Brazil",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": "1994-09-15",')],
      C7_T, "TestBrazilDays"),
    M("L04-brr-one-reading", "l02", "BRR's note gives one reading of \"até 15.09.94\"",
      [(REG, " or the first day without (last day 14 September)", "")],
      C7_T, "TestBrazilDays"),
    M("L05-brb-term-read-as-a-day", "l02", "BRB's note no longer says a twelve-month term names no day",
      [(REG, "either the day before the anniversary of the decree's entry into force or the anniversary itself",
        "the anniversary of the decree")],
      C7_T, "TestBrazilDays"),
    # l03: Argentina and Peru, no last day; PEI's minor unit kept.
    M("L06-arl-exchange-unquoted", "l03", "ARL's note no longer quotes Ley 22.707's exchange clause",
      [(REG, "hasta tanto se disponga su oportuno canje por el Banco Central de la República Argentina",
        "until the bank decides")],
      C7_T, "TestArgentinaPeruDays"),
    M("L07-pei-minor-unit-changed", "l03", "PEI's minor unit goes back to 0 against the owner's decision (C8 P3)",
      [(REG, '"name": "Peruvian Inti",\n        "iso_name": "Inti",\n        "minor_units": 2,',
        '"name": "Peruvian Inti",\n        "iso_name": "Inti",\n        "minor_units": 0,')],
      C7_T, "TestArgentinaPeruDays"),
    # l04: successors, rates and succession.
    M("L08-brn-rate-null-again", "l04", "BRN, a renaming, has its rate nulled again",
      [(REG, '"replaced_by": "BRE",\n        "conversion_rate": 1.0,', '"replaced_by": "BRE",\n        "conversion_rate": null,')],
      VALIDATE, kind="shell"),
    M("L09-brn-called-replacement", "l04", "BRN is set to replacement though its notes carried on",
      [(REG, '"symbol": "NCz$",\n        "entity": "Brazil",\n        "legal_tender_applicable": true,\n        "succession": "renaming",',
        '"symbol": "NCz$",\n        "entity": "Brazil",\n        "legal_tender_applicable": true,\n        "succession": "replacement",')],
      VALIDATE, kind="shell"),
    M("L10-ary-back-to-arp", "l04", "ARY's successor is ARP again, a code that had already ended",
      [(REG, '{"entity": "ARGENTINA", "numeric": "032", "text": "1989 to 1990"}\n        ],\n        "replaced_by": null,',
        '{"entity": "ARGENTINA", "numeric": "032", "text": "1989 to 1990"}\n        ],\n        "replaced_by": "ARP",')],
      C7_T, "TestSuccessorsAndRates"),
    # 2.0.0 C9 (P2): PEH's successor is PEI again; the mutant now takes it away.
    M("L11-peh-back-to-pei", "l04", "PEH loses the successor PES has (C7's null, withdrawn in C9)",
      [(REG, '{"entity": "PERU", "numeric": "604", "text": "1989 to 1990"}\n        ],\n        "replaced_by": "PEI",',
        '{"entity": "PERU", "numeric": "604", "text": "1989 to 1990"}\n        ],\n        "replaced_by": null,')],
      C7_T, "TestSuccessorsAndRates"),
    M("L12-ara-rate-misread", "l04", "ARA's rate is 1000, not Decreto 2128's 10000",
      [(REG, '"replaced_by": "ARS",\n        "conversion_rate": 10000.0,', '"replaced_by": "ARS",\n        "conversion_rate": 1000.0,')],
      C7_T, "TestSuccessorsAndRates"),
    M("L13-brr-replacement-unsourced", "l04", "BRR stays a replacement with no rate source",
      [(REG, '"conversion_rate_source": "https://www.bcb.gov.br/ingles/museu-espacos/refmone-i.asp?frame=1",',
        '"conversion_rate_source": null,')],
      VALIDATE, kind="shell"),
    M("L14-arp-minor-unit-unsourced", "l04", "ARP's minor unit loses Ley 22.707 as its source",
      [(REG, '"minor_units_source": "https://www.argentina.gob.ar/normativa/nacional/norma-266066/texto",',
        '"minor_units_source": null,')],
      C7_T, "TestSuccessorsAndRates"),
    # l05: the notes.
    M("L15-ary-alternative-code-again", "l05", "ARY's note calls it an alternative code of ARL again",
      [(REG, "; it does not say which peso.", ". Alternative ISO 4217 code for the Peso Ley (ARL).")],
      C7_T, "TestNotesWithoutUnsourcedClaims"),
    M("L16-brc-revalued-on-a-lead-day", "l05", "BRC's note states the lead's day again",
      [(REG, "The cruzado novo (BRN) replaced it at 1000 cruzados to 1 (below).",
        "Revalued at 1000:1 into the Cruzado Novo (BRN) on 1989-01-15.")],
      C7_T, "TestNotesWithoutUnsourcedClaims"),
    # l06: the docs.
    M("L17-readme-batch-unsaid", "l06", "the README does not name batch C7's codes",
      [("docs/sourcing-log.md", "Batch C7 (Brazil, Argentina and Peru: BRB, BRC, BRN, BRE, BRR,", "Batch C7 (Brazil: BRB, BRC, BRN, BRE, BRR,")],
      C7_T, "TestTheDocsRecordC7"),
    M("L18-provenance-rate-count-stale", "l06", "PROVENANCE still says 33 rate sources",
      [("docs/PROVENANCE.md", " records since 2.0.0 C3:", "0 records since 2.0.0 C3:")],  # 2.0.3 D1: anchored on the suffix
      C7_T, "TestTheDocsRecordC7"),
]

# Session C8 (m01 to m08; m04 was empty)
C8_T = "tests/test_c8_sources.py"
ADR18_C8 = "docs/decisions/withdrawal-dates.md"
MUTANTS += [
    # m01: P2, the amended definition.
    M("M01-adr-amendment-dropped", "m01", "ADR 0018 loses the dated amendment of 2026-12-22",
      [(ADR18_C8, '## Amendment (2026-12-22): "replacement" covers notes carried on at a ratio',
        '## Amendment (2026-12-22): replacement')],
      C8_T, "TestReplacementDefinition"),
    M("M02-schema-old-definition", "m01", "the schema description states the old definition again",
      [("schema.json", '\\"replacement\\": a change of monetary unit at a ratio that a quoted text states, whether the old notes and coins were exchanged or carried on at the new value',
        '\\"replacement\\": new notes and coins exchanged for the old ones, whether the old notes and coins were exchanged or carried on at the new value')],
      C8_T, "TestReplacementDefinition"),
    # m02: P1, P3, P4.
    M("M03-brn-later-loss-unsaid", "m02", "BRN's note no longer says the later loss of legal tender is not an end of BRN",
      [(REG, "that is an end for those notes as cruzeiros, not an end of BRN, which a renaming does not have",
        "that is the end of BRN")],
      C8_T, "TestOwnerDecisions"),
    M("M04-pei-minor-unit-unsourced", "m02", "PEI's minor unit 2 loses the BCRP's book as its source",
      [(REG, '"minor_units_source": "https://www.bcrp.gob.pe/docs/Publicaciones/libros/billetes-emitidos/billetes-emitidos-por-el-bcrp-4.pdf",',
        '"minor_units_source": null,')],
      C8_T, "TestOwnerDecisions"),
    M("M05-ary-old-name", "m02", "ARY is named an alternative code again",
      [(REG, '"name": "Peso",\n        "iso_name": "Peso",', '"name": "Argentine Peso Ley (alternative code)",\n        "iso_name": "Peso",')],
      C8_T, "TestOwnerDecisions"),
    M("M06-pes-old-name", "m02", "PES is named an alternative code again",
      [(REG, '"name": "Sol",\n        "iso_name": "Sol",', '"name": "Peruvian Sol (alternative code)",\n        "iso_name": "Sol",')],
      C8_T, "TestOwnerDecisions"),
    # m03: P5, PES.
    M("M07-pes-chosen-by-month", "m03", "PES's note chooses PEI by List Three's months again",
      [(REG, "(Artículo 11 sets no end). Until 2.0.0 C8 this note said",
        "(Artículo 11 sets no end). PES's withdrawal follows a year later, so replaced_by stays PEI. Until 2.0.0 C8 this note said")],
      C8_T, "TestPesFromTheInti"),
    M("M08-pes-rate-sourced-by-s4", "m03", "PES's rate is sourced from S4, which gives no ratio",
      [(REG, '{"entity": "PERU", "numeric": "604", "text": "1986-02"}\n        ],\n        "replaced_by": "PEI",\n        "conversion_rate": 1000.0,\n        "conversion_rate_source": null,',
        '{"entity": "PERU", "numeric": "604", "text": "1986-02"}\n        ],\n        "replaced_by": "PEI",\n        "conversion_rate": 1000.0,\n        "conversion_rate_source": "https://leyes.congreso.gob.pe/Documentos/Leyes/24064.pdf",')],
      VALIDATE, kind="shell"),
    # m05: batch C8's days.
    M("M09-bop-day-from-ley-901", "m05", "BOP gets Ley 901's first day, which later laws moved",
      [(REG, '"symbol": "b$",\n        "entity": "Bolivia",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": null,',
        '"symbol": "b$",\n        "entity": "Bolivia",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": "1987-12-31",')],
      C8_T, "TestBatchDays"),
    M("M10-bop-one-reading", "m05", "BOP's note gives one reading",
      [(REG, "Two readings (31 December 1987 under Ley 901 as enacted, 31 December 1989 as extended)", "One reading (31 December 1987)")],
      C8_T, "TestBatchDays"),
    # m06: successors and rates.
    M("M11-uyp-replacement-unsourced", "m06", "UYP stays a replacement with no rate source",
      [(REG, '"conversion_rate_source": "https://www.impo.com.uy/bases/decretos/636-1992",', '"conversion_rate_source": null,')],
      VALIDATE, kind="shell"),
    M("M12-mxn-old-rate-disagrees", "m06", "MXN_OLD's rate no longer matches MXP's",
      [(REG, '\n    "replaced_by": "MXN",\n    "conversion_rate": 1000.0,', '\n    "replaced_by": "MXN",\n    "conversion_rate": 100.0,')],
      C8_T, "TestSuccessorsAndRates"),
    M("M13-bop-rate-misread", "m06", "BOP's rate is 100000, not Ley 901's million",
      [(REG, '"replaced_by": "BOB",\n        "conversion_rate": 1000000.0,', '"replaced_by": "BOB",\n        "conversion_rate": 100000.0,')],
      C8_T, "TestSuccessorsAndRates"),
    # m07: the notes.
    M("M14-uyp-lead-day-again", "m07", "UYP's note states the lead's day again",
      [(REG, "From 1 March 1993 (Decreto 636/992, Artículo 1) the peso uruguayo",
        "Revalued at 1000:1 on 1993-01-01; the peso uruguayo")],
      C8_T, "TestNotesWithoutUnsourcedClaims"),
    M("M15-mxn-old-reintroduced", "m07", "MXN_OLD's note says MXN was reintroduced again",
      [(REG, "A synthetic identifier for the pre-1993 Mexican peso, which ISO List Three lists as MXP (ADR 0001);",
        "The code MXN was reintroduced; a synthetic identifier for the pre-1993 Mexican peso, which ISO List Three lists as MXP (ADR 0001);")],
      C8_T, "TestNotesWithoutUnsourcedClaims"),
    # m08: the docs.
    M("M16-readme-batch-unsaid", "m08", "the README does not name batch C8",
      [("docs/sourcing-log.md", "Batch C8 (Uruguay, Bolivia, Nicaragua, Mexico and Ecuador:", "Batch C8 (Uruguay:")],
      C8_T, "TestTheDocsRecordC8"),
    M("M17-provenance-c8-sources-unsaid", "m08", "PROVENANCE does not name the C8 rate sources",
      [("docs/PROVENANCE.md", "and since 2.0.0 C8 UYN (Decreto-Ley 14.316, IMPO)", "and UYN")],
      C8_T, "TestTheDocsRecordC8"),
]

# Session C9 (n01 to n08; n06 was empty)
C9_T = "tests/test_c9_sources.py"
MUTANTS += [
    # n01: P1, MGF.
    M("N01-mgf-replacement", "n01", "MGF is a replacement, though the 2005 change of unit was not read",
      [(REG, '"entity": "Madagascar",\n        "legal_tender_applicable": true,\n        "succession": null,',
        '"entity": "Madagascar",\n        "legal_tender_applicable": true,\n        "succession": "replacement",')],
      C9_T, "TestMgf"),
    M("N02-mgf-2003-law-read", "n01", "MGF's note says Loi n° 2003-004 was read",
      [(REG, "the 2005 change of monetary unit is in Loi n° 2003-004, which was not read",
        "the 2005 change of monetary unit is in Loi n° 2003-004, which was read")],
      C9_T, "TestMgf"),
    # n02: P2, PES and PEH.
    M("N03-peh-rate-disagrees", "n02", "PEH's rate is not PES's",
      [(REG, '{"entity": "PERU", "numeric": "604", "text": "1989 to 1990"}\n        ],\n        "replaced_by": "PEI",\n        "conversion_rate": 1000.0,',
        '{"entity": "PERU", "numeric": "604", "text": "1989 to 1990"}\n        ],\n        "replaced_by": "PEI",\n        "conversion_rate": 100.0,')],
      C9_T, "TestPesAndPeh"),
    M("N04-peh-c7-argument-back", "n02", "PEH's note states C7's argument again",
      [(REG, 'PES has the same name and numeric (withdrawn 1986-02). Successor (2.0.0 C9',
        'PES has the same name and numeric (withdrawn 1986-02). Nothing read ties PEH to the inti. Successor (2.0.0 C9')],
      C9_T, "TestPesAndPeh"),
    M("N05-pes-passage-drifts", "n02", "PES's Successor passage is not PEH's",
      [(REG, 'PEH has the same name and numeric (withdrawn \\"1989 to 1990\\"). Successor (2.0.0 C9, owner decision P2; PES and PEH carry the same passage): List Three gives two codes',
        'PEH has the same name and numeric (withdrawn \\"1989 to 1990\\"). Successor (2.0.0 C9, owner decision P2; PES and PEH carry the same passage): List Three gives several codes')],
      C9_T, "TestPesAndPeh"),
    # n03: P3, MXP and MXN_OLD.
    M("N06-mxp-minor-unit-back", "n03", "MXP's unsourced minor unit 0 is back",
      [(REG, '"name": "Mexican Peso (pre-1993)",\n        "iso_name": "Mexican Peso",\n        "minor_units": null,',
        '"name": "Mexican Peso (pre-1993)",\n        "iso_name": "Mexican Peso",\n        "minor_units": 0,')],
      C9_T, "TestMxpAndMxnOld"),
    M("N07-mxn-old-symbol-back", "n03", "MXN_OLD's symbol is the ISO code again",
      # 2.0.0 C10 (P2): re-anchored on the sign "$".
      [(REG, '\n    "minor_units_source": null,\n    "symbol": "$",\n    "entity": "Mexico",',
        '\n    "minor_units_source": null,\n    "symbol": "MXP",\n    "entity": "Mexico",')],
      C9_T, "TestMxpAndMxnOld"),
    M("N08-mxn-old-rate-an-integer", "n03", "MXN_OLD's rate is written 1000 again, MXP's 1000.0",
      [(REG, '\n    "replaced_by": "MXN",\n    "conversion_rate": 1000.0,', '\n    "replaced_by": "MXN",\n    "conversion_rate": 1000,')],
      C9_T, "TestMxpAndMxnOld"),
    # n04: P4, names.
    M("N09-gns-alternative-name", "n04", "GNS is named an alternative code again",
      # 2.0.0 C10 (P1): re-anchored on GNS's new minor unit and succession.
      [(REG, '"name": "Syli",\n        "iso_name": "Syli",\n        "minor_units": 2,\n        "minor_units_source": "https://www.bcrg-guinee.org/wp-content/uploads/2023/02/DIgital_Revue-Monnaie_BCRG_23-04-2022-4-2.pdf",\n        "symbol": "S",\n        "entity": "Guinea",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": null,\n        "legal_tender_end_source": null,\n        "recheck_date": "2028-06-30",\n        "iso_withdrawn": {"text": "1986-02"',
        '"name": "Guinean Syli (alternative code)",\n        "iso_name": "Syli",\n        "minor_units": 2,\n        "minor_units_source": "https://www.bcrg-guinee.org/wp-content/uploads/2023/02/DIgital_Revue-Monnaie_BCRG_23-04-2022-4-2.pdf",\n        "symbol": "S",\n        "entity": "Guinea",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": null,\n        "legal_tender_end_source": null,\n        "recheck_date": "2028-06-30",\n        "iso_withdrawn": {"text": "1986-02"')],
      C9_T, "TestNames"),
    M("N10-ugw-alternative-name", "n04", "UGW is named an alternative again",
      [(REG, '"name": "Old Shilling",', '"name": "Ugandan Shilling (old, alternative)",')],
      C9_T, "TestNames"),
    # n05: batch C9's null days.
    M("N11-gqe-day-from-the-accession", "n05", "GQE takes the accession day as a legal-tender end",
      [(REG, '"entity": "Equatorial Guinea",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": null,',
        '"entity": "Equatorial Guinea",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": "1985-01-01",')],
      C9_T, "TestLegalTender"),
    M("N12-ugw-legal-tender-drifts", "n05", "UGW's Legal tender passage is not UGS's",
      [(REG, 'UGS has the same numeric (withdrawn 1987-05). Legal tender (2.0.0 C9; UGS and UGW carry the same passage): the Bank of Uganda',
        'UGS has the same numeric (withdrawn 1987-05). Legal tender (2.0.0 C9; UGS and UGW carry the same passage): the central bank')],
      C9_T, "TestLegalTender"),
    # n07: batch C9's notes.
    M("N13-gne-opening-back", "n07", "GNE's note opens with the unsourced revaluation again",
      [(REG, 'ISO List Three (SIX, published 2026-01-01) names it \\"Syli\\", entity GUINEA, numeric 324, withdrawn 1989-12',
        'Revalued at 1:1 into the Guinean Franc (GNF) on 1986-01-01. ISO List Three (SIX, published 2026-01-01) names it \\"Syli\\", entity GUINEA, numeric 324, withdrawn 1989-12')],
      C9_T, "TestNotes"),
    M("N14-gne-successor-drifts", "n07", "GNE's Successor passage is not GNS's",
      [(REG, 'succession is null.\\" Until 2.0.0 C9 this note began \\"Revalued at 1:1',
        'succession is null for now.\\" Until 2.0.0 C9 this note began \\"Revalued at 1:1')],
      C9_T, "TestNotes"),
    M("N15-gqe-ekwele-assumed", "n07", "GQE's note no longer says the BEAC names the bipkwele",
      [(REG, "nothing read says whether GQE stood for the ekuele or the bipkwele", "GQE stood for the ekuele")],
      C9_T, "TestNotes"),
    # n08: the docs.
    M("N16-readme-batch-unsaid", "n08", "the README does not name batch C9",
      [("docs/sourcing-log.md", "Batch C9 (Africa: ZRZ, ZRN,", "Batch C9 (ZRZ, ZRN,")],
      C9_T, "TestTheDocsRecordC9"),
    M("N17-provenance-minor-unit-null-unsaid", "n08", "PROVENANCE does not say why MXP's and MXN_OLD's minor unit is null",
      [("docs/PROVENANCE.md", "(AYM since v2.0.0; MXP and MXN_OLD since 2.0.0 C9, owner decision P3)", "(AYM since v2.0.0)")],
      C9_T, "TestTheDocsRecordC9"),
]

# Session C10 (o01 to o08)
C10_T = "tests/test_c10_sources.py"
MUTANTS += [
    # o01: P1, GNS and GNE.
    M("O01-gne-rate-not-one", "o01", "GNE's rate is not the book's 1:1",
      [(REG, '"conversion_rate": 1.0,\n        "conversion_rate_source": "https://www.bcrg-guinee.org/wp-content/uploads/2023/02/DIgital_Revue-Monnaie_BCRG_23-04-2022-4-2.pdf",\n        "note": "ISO List Three (SIX, published 2026-01-01) names it \\"Syli\\", entity GUINEA, numeric 324, withdrawn 1989-12',
        '"conversion_rate": 1000.0,\n        "conversion_rate_source": "https://www.bcrg-guinee.org/wp-content/uploads/2023/02/DIgital_Revue-Monnaie_BCRG_23-04-2022-4-2.pdf",\n        "note": "ISO List Three (SIX, published 2026-01-01) names it \\"Syli\\", entity GUINEA, numeric 324, withdrawn 1989-12')],
      C10_T, "TestGuinea"),
    M("O02-gns-minor-unit-back-to-zero", "o01", "GNS's unsourced minor unit 0 is back",
      [(REG, '"name": "Syli",\n        "iso_name": "Syli",\n        "minor_units": 2,', '"name": "Syli",\n        "iso_name": "Syli",\n        "minor_units": 0,')],
      C10_T, "TestGuinea"),
    M("O03-gne-no-ratio-stated-again", "o01", "GNE's note states again that no ratio was read",
      [(REG, 'withdrawn 1989-12; GNS has the same name and numeric (withdrawn 1986-02). Legal tender',
        'withdrawn 1989-12; GNS has the same name and numeric (withdrawn 1986-02). no ratio was read in a quotable form. Legal tender')],
      C10_T, "TestGuinea"),
    # o02: P2, the Mexican sign.
    M("O04-mxp-sign-null-again", "o02", "MXP's sign is null again",
      [(REG, '"iso_name": "Mexican Peso",\n        "minor_units": null,\n        "minor_units_source": null,\n        "symbol": "$",',
        '"iso_name": "Mexican Peso",\n        "minor_units": null,\n        "minor_units_source": null,\n        "symbol": null,')],
      C10_T, "TestTheMexicanSign"),
    M("O05-mxn-old-minor-unit-guessed", "o02", "MXN_OLD gets a minor unit no text states",
      [(REG, '\n    "minor_units": null,\n    "minor_units_source": null,\n    "symbol": "$",\n    "entity": "Mexico",',
        '\n    "minor_units": 2,\n    "minor_units_source": null,\n    "symbol": "$",\n    "entity": "Mexico",')],
      C10_T, "TestTheMexicanSign"),
    # o03: P3, the sweep.
    M("O06-sit-symbol-dropped", "o03", "SIT loses the sign its issuer writes",
      [(REG, '"symbol": "SIT",', '"symbol": null,')], C10_T, "TestTheSymbolSweep"),
    M("O07-hrd-code-as-symbol-again", "o03", "HRD's code is its symbol again",
      [(REG, '"symbol": null,\n        "entity": "Croatia",', '"symbol": "HRD",\n        "entity": "Croatia",')],
      C10_T, "TestTheSymbolSweep"),
    # O08 re-anchored in 2.0.0 C11: since C11 (P1) LVR's symbol is null, so the mutant puts its code back.
    M("O08-lvr-kept-without-its-text", "o03", "LVR's code is its symbol again",
      [(REG, '"symbol": null,\n        "entity": "Latvia",', '"symbol": "LVR",\n        "entity": "Latvia",')],
      C10_T, "TestTheSymbolSweep"),
    # o04: P3, format.
    M("O09-fixture-format-with-a-space", "o04", "the fixture formats GEK with a space",
      [("tests/cross_language_consistency.json", '{"code": "GEK", "amount": 500, "formatted": "GEK500"}',
        '{"code": "GEK", "amount": 500, "formatted": "GEK 500"}')],
      C10_T, "TestFormatPrintsTheCode"),
    # o05: batch C10's days.
    M("O10-uak-day-is-the-start", "o05", "UAK's last day is the exchange's first",
      [(REG, '"legal_tender_end": "1996-09-16",', '"legal_tender_end": "1996-09-02",')], C10_T, "TestLegalTender"),
    M("O11-lvr-first-day-without", "o05", "LVR's day is the first day without, not the last",
      [(REG, '"legal_tender_end": "1993-10-17",', '"legal_tender_end": "1993-10-18",')], C10_T, "TestLegalTender"),
    M("O12-tjr-reading-chosen", "o05", "TJR takes one of two readings as its day",
      [(REG, '"entity": "Tajikistan",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": null,',
        '"entity": "Tajikistan",\n        "legal_tender_applicable": true,\n        "succession": null,\n        "legal_tender_end": "2000-10-29",')],
      C10_T, "TestLegalTender"),
    # o06: batch C10's successors and rates.
    M("O13-plz-not-a-replacement", "o06", "PLZ is not marked a replacement",
      [(REG, '"entity": "Poland",\n        "legal_tender_applicable": true,\n        "succession": "replacement",',
        '"entity": "Poland",\n        "legal_tender_applicable": true,\n        "succession": null,')],
      C10_T, "TestSuccessors"),
    M("O14-gek-rate-changed", "o06", "GEK's unsourced rate changes",
      [(REG, '"replaced_by": "GEL",\n        "conversion_rate": 1000000.0,', '"replaced_by": "GEL",\n        "conversion_rate": 1000.0,')],
      C10_T, "TestSuccessors"),
    # o07: batch C10's notes.
    M("O15-ltt-opening-back", "o07", "LTT's note opens with the unsourced sentence again",
      [(REG, '"note": "ISO List Three (SIX, published 2026-01-01) names it \\"Talonas\\"',
        '"note": "Replaced at 100:1 by the Lithuanian Litas (LTL) on 1993-06-25. ISO List Three (SIX, published 2026-01-01) names it \\"Talonas\\"')],
      C10_T, "TestNotes"),
    # o08: the docs.
    M("O16-readme-batch-unsaid", "o08", "the README does not name batch C10",
      [("docs/sourcing-log.md", "Batch C10 (the Soviet successor states and Poland:", "Batch C10 (")], C10_T, "TestTheDocsRecordC10"),
    M("O17-provenance-p3-unsaid", "o08", "PROVENANCE does not state the P3 rule",
      [("docs/PROVENANCE.md", "since 2.0.0 C10, owner decision P3, a code is not a symbol", "since 2.0.0 C10")],
      C10_T, "TestTheDocsRecordC10"),
]

# Session C11 (p01 to p07)
C11_T = "tests/test_c11_sources.py"
SUPPLY_T = "tests/test_ci_supply_chain.py"
RT_NEW = "d915a31d3cb64096b97269d1c7dd6373c82e7d31"
RT_OLD = "686976e191b89faba57d3206551f0f330d8cb249"
MUTANTS += [
    # p01: O1 to O3, the rust-toolchain pin (the four mutants the C11 brief names, and the manual check).
    M("P01-rust-toolchain-old-sha-back", "p01", "validate-wrappers pins the commit `stable` no longer keeps",
      [(WF, f"uses: dtolnay/rust-toolchain@{RT_NEW} # master\n        with:\n          components: rustfmt",
        f"uses: dtolnay/rust-toolchain@{RT_OLD} # master\n        with:\n          components: rustfmt")],
      SUPPLY_T, "PinnedCommitsStayOnABranch"),
    M("P02-rust-toolchain-stable-comment", "p01", "validate-sql-dialects' pin says `# stable` again",
      [(WF, f"{RT_NEW} # master\n        with:\n          # 2.0.0 C3: see validate-wrappers.",
        f"{RT_NEW} # stable\n        with:\n          # 2.0.0 C3: see validate-wrappers.")],
      SUPPLY_T, "PinnedCommitsStayOnABranch"),
    M("P03-rust-toolchain-input-removed", "p01", "a rust-toolchain step without `toolchain:` (the action's required input)",
      [(WF, "          # 2.0.0 C3: see validate-wrappers.\n          toolchain: 1.100.1\n",
        "          # 2.0.0 C3: see validate-wrappers.\n")],
      SUPPLY_T, "PinnedCommitsStayOnABranch"),
    M("P04-rust-toolchain-input-stable", "p01", "a rust-toolchain step installs `stable` again",
      [(WF, "          # 2.0.0 C3: see validate-wrappers.\n          toolchain: 1.100.1\n",
        "          # 2.0.0 C3: see validate-wrappers.\n          toolchain: stable\n")],
      SUPPLY_T, "PinnedCommitsStayOnABranch"),
    M("P05-manual-branch-check-unwritten", "p01", "CONTRIBUTING no longer gives the gh api command for `master`",
      [("CONTRIBUTING.md", "gh api repos/dtolnay/rust-toolchain/branches/master --jq .commit.sha\n", "")],
      SUPPLY_T, "manual_check"),
    # p02: O4, the apply.sh template.
    M("P06-apply-template-no-scratch-pass", "p02", "the template no longer adds a scratch worktree",
      [("CONTRIBUTING.md", 'git worktree add -q --detach "$tmp" HEAD', 'mkdir -p "$tmp"')],
      C11_T, "TestTheApplyTemplate"),
    M("P07-apply-template-sets-an-identity", "p02", "the template commits under an identity of its own",
      [("CONTRIBUTING.md", 'git -C "$dir" commit -q -F "$HERE/commit-messages/$nn.txt"',
        'git -C "$dir" -c user.name=bundle commit -q -F "$HERE/commit-messages/$nn.txt"')],
      C11_T, "TestTheApplyTemplate"),
    # p03: P1, LVR and ROL.
    M("P08-rol-code-as-symbol-again", "p03", "ROL's code is its symbol again",
      [(REG, '"iso_name": "Old Leu",\n        "minor_units": 2,\n        "minor_units_source": null,\n        "symbol": null,',
        '"iso_name": "Old Leu",\n        "minor_units": 2,\n        "minor_units_source": null,\n        "symbol": "ROL",')],
      C11_T, "TestP1TheCodesWereCodes"),
    M("P09-fixture-lvr-with-a-space", "p03", "the fixture formats LVR with a space",
      [("tests/cross_language_consistency.json", '{"code": "LVR", "amount": 1000.5, "formatted": "LVR1,000.50"}',
        '{"code": "LVR", "amount": 1000.5, "formatted": "LVR 1,000.50"}')],
      C11_T, "TestP1TheCodesWereCodes"),
    # p04: batch C11's legal tender.
    M("P10-hrd-reading-chosen", "p04", "HRD takes one of its two readings as its day",
      [(REG, '"entity": "Croatia",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": null,',
        '"entity": "Croatia",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": "1994-06-05",')],
      C11_T, "TestLegalTender"),
    M("P11-mkn-reading-dropped", "p04", "MKN's note no longer holds both readings",
      [(REG, "both readings (1993-11-29, 1993-11-30)", "one reading (1993-11-30)")], C11_T, "TestLegalTender"),
    # p05: batch C11's successors and rates.
    M("P12-mkn-rate-unsourced", "p05", "MKN's rate loses the report that states it",
      [(REG, '"conversion_rate_source": "https://www.nbrm.mk/WBStorage/Files/annual_report_1993.pdf"',
        '"conversion_rate_source": null')], C11_T, "TestSuccessors"),
    M("P13-ddm-one-ratio", "p05", "DDM gets a single 1:1 rate the Vertrag does not give",
      [(REG, '"replaced_by": "DEM",\n        "conversion_rate": null,', '"replaced_by": "DEM",\n        "conversion_rate": 1.0,')],
      C11_T, "TestSuccessors"),
    # p06: batch C11's notes.
    M("P14-bgj-opening-back", "p06", "BGJ's note opens with the unsourced sentence again",
      [(REG, '"note": "ISO List Three (SIX, published 2026-01-01) names it \\"Lev A/52\\"',
        '"note": "Revalued at 1000:1 into the Lev (BGK) on 1997-07-05. ISO List Three (SIX, published 2026-01-01) names it \\"Lev A/52\\"')],
      C11_T, "TestNotes"),
    # p07: the docs.
    M("P15-readme-batch-unsaid", "p07", "the README does not name batch C11",
      [("docs/sourcing-log.md", "Batch C11 (central and south-eastern Europe:", "Batch C11 (")], C11_T, "TestTheDocsRecordC11"),
]

# Session C12 (q01 to q04)
C12_T = "tests/test_c12_sources.py"
MUTANTS += [
    # q01: batch C12's legal tender.
    # 2.0.0 R1: re-anchored. ISJ's day is sourced; the mutant takes the first day without for the last day.
    M("Q01-isj-reading-taken-as-day", "q01", "ISJ takes 1 July 1981, the first day without, as its last day",
      [(REG, '"entity": "Iceland",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": "1981-06-30",',
        '"entity": "Iceland",\n        "legal_tender_applicable": true,\n        "succession": "replacement",\n        "legal_tender_end": "1981-07-01",')],
      C12_T, "TestLegalTender"),
    M("Q02-tpe-escudo-unsaid", "q01", "TPE's note no longer says the regulation leaves the escudo out",
      [(REG, "(Section 3.2) but not the escudo, and says", "(Section 3.2), and says")], C12_T, "TestLegalTender"),
    # q02: batch C12's successors and rates.
    M("Q03-isj-one-to-one-again", "q02", "ISJ back to the false 1:1",
      [(REG, '"replaced_by": "ISK",\n        "conversion_rate": 100.0,', '"replaced_by": "ISK",\n        "conversion_rate": 1.0,')],
      C12_T, "TestSuccessors"),
    M("Q04-mtp-a-replacement", "q02", "MTP called a replacement, not a renaming",
      [(REG, '"entity": "Malta",\n        "legal_tender_applicable": true,\n        "succession": "renaming",',
        '"entity": "Malta",\n        "legal_tender_applicable": true,\n        "succession": "replacement",')],
      C12_T, "TestSuccessors"),
    M("Q05-ilr-rate-unsourced", "q02", "ILR's rate loses the Bank of Israel page",
      [(REG, '"conversion_rate_source": "https://boi.org.il/en/economic-roles/notes/first-series-of-the-new-sheqel"',
        '"conversion_rate_source": null')], C12_T, "TestSuccessors"),
    # q03: batch C12's notes.
    M("Q06-vnc-opening-back", "q03", "VNC's note opens with the unsourced sentence again",
      [(REG, '"note": "ISO List Three (SIX, published 2026-01-01) names it \\"Old Dong\\"',
        '"note": "Replaced at 1:1 by the Vietnamese Dong (VND) on 1978-05-03. ISO List Three (SIX, published 2026-01-01) names it \\"Old Dong\\"')],
      C12_T, "TestNotes"),
    # q04: the docs.
    M("Q07-readme-batch-unsaid", "q04", "the README does not name batch C12",
      [("docs/sourcing-log.md", "Batch C12, the last legal-tender batch (Asia,", "Batch C12 (Asia,")], C12_T, "TestTheDocsRecordC12"),
]

# Session R1 (r01 to r09)
R1_T = "tests/test_r1_sources.py"
MUTANTS += [
    # r01: ISJ's day from Lög nr. 35/1979, 7. gr., quoted in full.
    M("R01-isj-quote-cut", "r01", "ISJ's note quotes 7. gr. with its middle cut out",
      [(REG, "skulu seðlar þeir og mynt, sem út var gefin fyrir 1. janúar 1981, hætta", "skulu seðlar [...] hætta")],
      R1_T, "TestIsj"),
    # r02: the fragments re-read.
    M("R02-ddm-paraphrase-again", "r02", "DDM's Article 10(5) is given in paraphrase again",
      [(REG, "Mit Wirkung vom 1. Juli 1990 wird die Deutsche Mark als Währung in der Deutschen Demokratischen Republik "
             "eingeführt.", "The Deutsche Mark is introduced as the currency from 1 July 1990.")],
      R1_T, "TestTheFragments"),
    # r03: the eleven codes no batch covered.
    M("R03-xeu-rate-unsourced", "r03", "XEU's rate of 1 loses Regulation 1103/97",
      [(REG, '"conversion_rate_source": "https://eur-lex.europa.eu/eli/reg/1997/1103/oj"', '"conversion_rate_source": null')],
      R1_T, "TestTheEleven"),
    # r04: ADR 0018's amendment of 2026-12-24 in the validator.
    M("R04-no-text-found-a-year-early", "r04", "the validator dates no-text-found 2027-06-30",
      [("tools/validate.py", '"two-readings": "2028-06-30", "no-text-found": "2028-06-30"}',
        '"two-readings": "2028-06-30", "no-text-found": "2027-06-30"}')],
      "tests/test_recheck_reason.py", "TestTheCategories"),
    M("R05-reason-without-date-passes", "r04", "a recheck reason on a record with recheck_date null passes",
      [("tools/validate.py", "            if when is None:\n                if found:",
        "            if when is None:\n                if False:")],
      "tests/test_recheck_reason.py", "TestTheValidatorBothWays"),
    # r05: the passages and their dates.
    M("R06-bop-loses-two-categories", "r05", "BOP's passage drops retry-source and mirror-only",
      [(REG, "Recheck (2.0.3 D1): retry-source, mirror-only, two-readings, no-text-found.",
        "Recheck (2.0.3 D1): two-readings, no-text-found.")],  # 2.0.3 D1: BOP's passage carries D1's tag now
      R1_T, "TestTheRecheckReasons"),
    # r06: active and non_iso symbols.
    M("R07-ved-symbol-back", "r06", "VED's symbol is its code again",
      [(REG, '"iso_name": "Bolívar Soberano",\n        "minor_units": 2,\n        "symbol": null,',
        '"iso_name": "Bolívar Soberano",\n        "minor_units": 2,\n        "symbol": "VED",')],
      R1_T, "TestTheSymbols"),
    # r07: the active_non_iso_format fixture group.
    M("R08-fixture-adds-a-space", "r07", "the fixture expects a space between the code and the amount",
      [("tests/cross_language_consistency.json", '"code": "BOV", "amount": 1000.5, "formatted": "BOV1,000.50"',
        '"code": "BOV", "amount": 1000.5, "formatted": "BOV 1,000.50"')],
      "tests/test_wrapper_adr0018_fields.py", "ActiveNonIso"),
    # r08: the generated counters.
    M("R09-readme-counter-stale", "r08", "the README's counters say 13 minor units sourced",
      [("README.md", "| Minor unit sourced (`minor_units_source`) | 14 of the 135 |",
        "| Minor unit sourced (`minor_units_source`) | 13 of the 135 |")],
      "tests/test_sourcing_progress.py", "TestTheGeneratedCounters"),
    # r09: the docs.
    M("R10-log-loses-r1", "r09", "docs/sourcing-log.md no longer has its R1 section",
      [("docs/sourcing-log.md", "## 2.0.0 R1: release what is proven, date what is not", "## Later")],
      R1_T, "TestTheDocs"),
]

# Session R2 (s01 to s07)
R2_T = "tests/test_r2_sources.py"
MUTANTS += [
    # s01: USDP's symbol, a formula's code.
    M("S01-usdp-symbol-back", "s01", "USDP's symbol is its code again",
      [(REG, '"name": "Pax Dollar",\n        "minor_units": 18,\n        "symbol": null,',
        '"name": "Pax Dollar",\n        "minor_units": 18,\n        "symbol": "USDP",')],
      R2_T, "TestUsdp"),
    # s02: the non_iso to-dos and the rule against them.
    M("S02-todo-rule-unwired", "s02", "tools/validate.py no longer runs the to-do rule",
      [("tools/validate.py", "    result.errors.extend(validate_note_todos(registry))\n", "")],
      "tests/test_note_todos.py", "TestTheRegistry"),
    M("S03-todo-rule-misses-tbd", "s02", "the to-do rule no longer catches TBD",
      [("tools/validate.py", 'r"\\b(VERIFY|TODO|FIXME|TBD)\\b"', 'r"\\b(VERIFY|TODO|FIXME)\\b"')],
      "tests/test_note_todos.py", "TestBothWays"),
    M("S04-tusd-entity-back", "s02", "TUSD's entity is Archblock again, a name its site does not give",
      [(REG, '"entity": "TrueUSD"', '"entity": "Archblock (formerly TrustToken)"')],
      R2_T, "TestTheToDos"),
    # s03: HRD, MKN, ILP, ILR, MTP and XEU read in full.
    M("S05-hrd-retry-again", "s03", "HRD still names retry-source after its items were read in full",
      [(REG, "was not among the saved copies. Recheck (2.0.0 R2): two-readings, no-text-found.",
        "was not among the saved copies. Recheck (2.0.0 R2): retry-source, two-readings, no-text-found.")],
      R2_T, "TestReadInFull"),
    M("S06-ilp-page-said-to-state-it", "s03", "ILP's note says the Sheqel Series page states the ratio",
      [(REG, "which implies 10 to 1 but does not say it", "which states 10 to 1")],
      R2_T, "TestReadInFull"),
    # s04: DDM from Article 10 and the 1991 coin notice.
    M("S07-ddm-paraphrase-back", "s04", "DDM's Article 10(5) loses its printed second sentence",
      [(REG, " Die von der Deutschen Bundesbank ausgegebenen, auf Deutsche Mark lautenden Banknoten und die von der "
             "Bundesrepublik Deutschland ausgegebenen, auf Deutsche Mark oder Pfennig lautenden Bundesmünzen sind vom "
             "1. Juli 1990 an alleiniges gesetzliches Zahlungsmittel.", "")],
      R2_T, "TestDdm"),
    # s05: ALK's booklet read in full, its rate kept null.
    M("S08-alk-rate-guessed", "s05", "ALK takes the 1965 ratio of 10, though no text says it is the 1947 lek",
      [(REG, '"replaced_by": "ALL",\n        "conversion_rate": null,', '"replaced_by": "ALL",\n        "conversion_rate": 10.0,')],
      R2_T, "TestAlk"),
    # s06: BAD and TPE.
    M("S09-tpe-retry-again", "s06", "TPE still names retry-source for a document that answers 404",
      [(REG, "names the escudo's last day. Recheck (2.0.0 R2): no-text-found.",
        "names the escudo's last day. Recheck (2.0.0 R2): retry-source, no-text-found.")],
      R2_T, "TestBadAndTpe"),
    # s07: the docs.
    M("S10-log-loses-r2", "s07", "docs/sourcing-log.md no longer has its R2 section",
      [("docs/sourcing-log.md", "## 2.0.0 R2: nothing ships that says it is unchecked", "## Later")],
      R2_T, "TestTheDocs"),
    M("S11-readme-r2-row-a-day", "s07", "the README's R2 row claims a day sourced",
      [("README.md", "7 non_iso to-dos | 0 | 0 | none |", "7 non_iso to-dos | 1 | 0 | none |")],
      "tests/test_sourcing_progress.py", "TestTheSessions"),
]

# Session R3 (t01 to t04)
R3_T = "tests/test_r3_release.py"
ADR10 = "docs/decisions/country-currency-taxonomy.md"
ADR13 = "docs/decisions/wrapper-numeric-contract.md"
ADR16 = "docs/decisions/rules-numbering.md"
CLAIMS = "tools/release_claims.json"
MUTANTS += [
    # t01: the owner's decisions of 2026-12-25.
    M("T01-adr-0013-proposed-again", "t01", "ADR 0013's status line is Proposed again",
      [(ADR13, "**Status:** Accepted 2026-12-25 by the owner. Evidence: `tests/test_wrapper_numeric_contract.py`",
        "**Status:** Proposed. Evidence: `tests/test_wrapper_numeric_contract.py`")],
      R3_T, "TestOwnerDecisions"),
    M("T02-adr-0016-reason-dropped", "t01", "ADR 0016 loses the line that says why it stays Proposed",
      [(ADR16, "**2026-12-25:** the owner kept it Proposed at the 2.0.0 release.", "**2026-12-25:**")],
      R3_T, "TestOwnerDecisions"),
    # t02: ADR 0010's six rows against List One.
    M("T03-as-row-likely-again", "t02", "AS's row is tagged [Likely] again",
      [(ADR10, 'CcyNm "US Dollar", Ccy USD, CcyNbr 840 | Add AS to USD `countries[]` as `territory`. | [Confirmed] |',
        'CcyNm "US Dollar", Ccy USD, CcyNbr 840 | Add AS to USD `countries[]` as `territory`. | [Likely] |')],
      R3_T, "TestAdr0010"),
    M("T04-gs-tag-overclaims", "t02", "GS's row claims its GBP outcome is confirmed",
      [(ADR10, "| [Confirmed] for List One's entry; GBP as the de facto currency rests on no list |", "| [Confirmed] |")],
      R3_T, "TestAdr0010"),
    # t03: the CHANGELOG.
    # The anchor is the heading's prefix, so the mutant applies before release.sh dates the heading and after (the
    # release gate runs this file on the bumped tree).
    M("T05-changelog-heading-altered", "t03", "the 2.0.0 heading is neither Unreleased nor dated",
      [("CHANGELOG.md", "## [2.0.0] — ", "## [2.0.0] — soon ")],
      R3_T, "TestChangelog"),
    M("T06-known-open-count-drifts", "t03", "Known open items miscounts the 2027-06-30 recheck dates",
      [("CHANGELOG.md", "is set on 126 records: 11 on 2027-06-30", "is set on 126 records: 12 on 2027-06-30")],
      R3_T, "TestChangelog"),
    # t04: the release claims.
    M("T07-claim-broken", "t04", "a 2.0.0 data claim names a string the tree does not hold",
      [(CLAIMS, '"contains": "NOTE_HAS_TODO"', '"contains": "NOTE_HAS_TODOS"')],
      R3_T, "TestClaims"),
    M("T08-version-claim-dropped", "t04", "the 2.0.0 entry loses its CHANGELOG-heading claim",
      [(CLAIMS, '"contains": "## [2.0.0] — 20",\n      "absent": "## [2.0.0] — Unreleased"',
        '"contains": "## [2.0.0]"')],
      R3_T, "TestClaims"),
]

# Session M3, 2.0.2 (x01 to x04)
MUTANTS += [
    # x01: the ISO 3166 fetch's retry policy (the owner's decision D1).
    M("X01-a-404-retried", "x01", "tools/http_retry.py retries a 404 like a 5xx",
      [("tools/http_retry.py", "            if exc.code == 404:\n", "            if exc.code == 4040:\n")],
      "tests/test_http_retry.py", "test_a_404_fails_at_once or test_vendor_iso3166_maps_the_policy_to_its_exit_codes"),
    M("X02-every-4xx-retried", "x01", "tools/http_retry.py retries every status",
      [("tools/http_retry.py", "    return code == 429 or 500 <= code <= 599\n", "    return True\n")],
      "tests/test_http_retry.py", "test_other_4xx_are_unreachable_at_once"),
]
MUTANTS += [
    # x02: the release manifest (Sentinel CC-1). Anchored on the generator, not on registry_release.json, whose hashes
    # change with every release.
    M("X03-a-file-dropped", "x02", "tools/gen_registry_release.py leaves pegs_summary.parquet out of the manifest",
      [("tools/gen_registry_release.py", '    ("pegs_summary.parquet", "aggregated"),\n', "")],
      "tests/test_registry_release.py", "test_no_published_artifact_is_missing_from_files or test_the_manifest_matches_the_tree"),
    M("X04-a-hash-byte-changed", "x02", "tools/gen_registry_release.py hashes one byte more than the file",
      [("tools/gen_registry_release.py", '"sha256": hashlib.sha256(data).hexdigest()', '"sha256": hashlib.sha256(data + b"\\0").hexdigest()')],
      "tests/test_registry_release.py", "test_the_manifest_matches_the_tree"),
    M("X05-version-not-VERSION", "x02", "tools/gen_registry_release.py writes a version other than VERSION",
      [("tools/gen_registry_release.py", '        "version": version,\n', '        "version": version + ".0",\n')],
      "tests/test_registry_release.py", "test_the_manifest_matches_the_tree"),
    M("X06-vendor-not-meta", "x02", "tools/gen_registry_release.py drops the snapshot pin read from the meta file",
      [("tools/gen_registry_release.py", '            "sha256": vm.get("snapshot_sha256"),\n', '            "sha256": None,\n')],
      "tests/test_registry_release.py", "test_the_manifest_matches_the_tree"),
]
MUTANTS += [
    # x03: release.sh's manifest steps.
    M("X07-manifest-not-regenerated", "x03", "release.sh no longer regenerates registry_release.json after the other artifacts",
      [("scripts/release.sh", '    python3 tools/gen_registry_release.py >/dev/null || fail_code "$EXIT_GATE" "gen_registry_release.py exited non-zero; $(mutated_hint)"\n', "")],
      "tests/test_release_manifest_step.py", "dry_run_manifest_is_the_released_tree"),
    M("X08-released-at-not-committed", "x03", "write_verification_doc leaves the stamped manifest out of the doc commit",
      [("scripts/release.sh", '    git add "$doc" registry_release.json || fail_code', '    git add "$doc" || fail_code')],
      "tests/test_release_manifest_step.py", "doc_commit_stamps"),
    M("X09-gate-without-release", "x03", "the gate checks the manifest without --release (a stamped released_at would pass)",
      [("scripts/release.sh", 'python3 tools/gen_registry_release.py --check --release --version "$VERSION"\n', 'python3 tools/gen_registry_release.py --check\n')],
      "tests/test_release_hygiene.py", "plan_lists_every_gate_step"),
]
MUTANTS += [
    # x04: the consumers (Sentinel CC-5).
    M("X10-a-consumer-field-not-in-the-schema", "x04", "tools/consumers.json names a field schema.json does not define",
      [("tools/consumers.json", '"currencies.active[].numeric"', '"currencies.active[].numeric_code"')],
      "tests/test_consumers_json.py", "resolves_against_schema_json"),
    M("X11-no-snapshot-fallback", "x04", "check_consumers_current.py gives up on a consumer without a .meta.json",
      [("tools/check_consumers_current.py", "            if not not_found(exc):\n                raise\n", "            raise\n")],
      "tests/test_check_consumers_current.py", "snapshots_meta_version"),
]
D1_T = "tests/test_d1_sources.py"
MUTANTS += [
    # y01: GWP and MLF from the BCEAO's texts; the after-retry recheck table (2.0.3 D1).
    M("Y01-mlf-day-without-its-quote", "y01", "MLF keeps its 1984-05-31 but its note loses the communiqué's sentence",
      [(REG, r'\"pour compter du 1er juin 1984, le franc malien émis par la Banque Centrale du Mali est démonétisé\"',
        "the communiqué's sentence")],
      D1_T, "test_each_changed_value_is_its_files_quote"),
    M("Y02-gwp-recheck-wrong-category", "y01", "GWP's 2.0.3 passage names two-readings, whose date is the same",
      [(REG, r'conversion_rate 65 is sourced and succession is \"replacement\". The 2.0.0 C9 passages above record what '
             r'that session could read. Recheck (2.0.3 D1): no-text-found."',
        r'conversion_rate 65 is sourced and succession is \"replacement\". The 2.0.0 C9 passages above record what '
        r'that session could read. Recheck (2.0.3 D1): two-readings."')],
      D1_T, "TestTheRecheck"),
    M("Y03-validator-ignores-the-tag", "y01", "tools/validate.py dates every passage by the 2.0.0 table",
      [("tools/validate.py", 'return RECHECK_CATEGORIES if tag.split(" ", 1)[0] == "2.0.0" else RECHECK_CATEGORIES_AFTER_RETRY',
        "return RECHECK_CATEGORIES")],
      "tests/test_recheck_reason.py", "TestAfterARetry"),
]
MUTANTS += [
    # y02: DDM from Drucksache 11/7171 (2.0.3 D1).
    M("Y04-ddm-drucksache-taken-as-enacted", "y02", "DDM drops retry-source as if the Drucksache were the gazette",
      [(REG, 'so to 30 June 1991. legal_tender_end stays null. Recheck (2.0.3 D1): retry-source, two-readings, '
             'no-text-found."',
        'so to 30 June 1991. legal_tender_end stays null. Recheck (2.0.3 D1): two-readings, no-text-found."'),
       (REG, '"recheck_date": "2027-12-31",\n        "iso_withdrawn": {"text": "1990-07 to 1990-09"',
        '"recheck_date": "2028-06-30",\n        "iso_withdrawn": {"text": "1990-07 to 1990-09"')],
      D1_T, "TestTheRecheck"),
    M("Y05-ddm-coins-reading-dropped", "y02", "DDM's note loses Article 1(4)'s words on the GDR's coins",
      [(REG, r'\"solange gesetzliches Zahlungsmittel, bis sie durch entsprechende Bundesmünzen ersetzt werden können\"',
        "until federal coins replace them")],
      D1_T, "TestDdm"),
]
MUTANTS += [
    # y03: ECS from the Libro auténtico (2.0.3 D1).
    M("Y06-ecs-rate-without-its-quote", "y03", "ECS keeps its rate source but its note loses Artículo 1's words",
      [(REG, r'\"canjeará los sucres en circulación por dólares de los Estados Unidos de América a una relación fija e '
             r'inalterable de veinticinco mil sucres por cada dólar\"', "Artículo 1's words")],
      D1_T, "test_each_changed_value_is_its_files_quote"),
    M("Y07-ecs-exchange-window-taken-as-legal-tender", "y03", "ECS's note calls the 180 days of exchange legal tender",
      [(REG, "exchange the sucres in circulation, which is an exchange window, not legal tender,",
        "exchange the sucres in circulation, which is legal tender,")],
      D1_T, "TestEcs"),
]
MUTANTS += [
    # y04: the logged rechecks (2.0.3 D1).
    M("Y08-csk-2-0-3-passage-with-the-r1-date", "y04", "CSK's 2.0.3 passage keeps the 2.0.0 date, 2027-06-30",
      [(REG, '"recheck_date": "2027-12-31",\n        "iso_withdrawn": {"text": "1993-03"',
        '"recheck_date": "2027-06-30",\n        "iso_withdrawn": {"text": "1993-03"')],
      D1_T, "TestTheRecheck or none_is_left"),
    M("Y09-sur-federation-sentence-dropped", "y04", "SUR's note loses the sentence on telegram 131-93's scope",
      [(REG, "Telegram No. 131-93 covers the Russian Federation only. ", "")],
      D1_T, "sur_names_the_federation"),
    M("Y10-ilp-keeps-retry-source", "y04", "ILP still names retry-source after its page was read in full",
      [(REG, "No issuer text read states that day, so legal_tender_end stays null. Recheck (2.0.3 D1): no-text-found.",
        "No issuer text read states that day, so legal_tender_end stays null. Recheck (2.0.3 D1): retry-source, "
        "no-text-found.")],
      D1_T, "TestTheRecheck"),
]
MUTANTS += [
    # y05: VED's classification (2.0.3 D1).
    M("Y11-ved-circulating", "y05", "VED is classified circulating, which amendment 170 rules out",
      [(REG, '"classification": "indexation",\n        "numeric": "926"', '"classification": "circulating",\n        "numeric": "926"')],
      D1_T, "TestVed"),
    M("Y12-ved-without-the-amendments-sentence", "y05", "VED's note loses amendment 170's sentence",
      [(REG, r'\"is introduced on 1 October 2021 for any internal needs during the redenomination process, but is not '
             r'replacing VES as the official currency code\"', "a code for internal needs")],
      D1_T, "TestVed"),
]
MUTANTS += [
    # y06: the Python wrapper's dev extra (2.0.3 D1).
    M("Y13-dev-extra-pytest-below-9", "y06", "the wrapper's dev extra caps pytest below 9 again",
      [("wrappers/python/setup.py", '"pytest>=9.2.0,<10",', '"pytest>=7.0,<9",')],
      D1_T, "TestTheDevExtra"),
]
MUTANTS += [
    # y07: the ADR 0018 amendment of 2026-12-28 (2.0.3 D1).
    M("Y14-adr-amendment-dates-back-to-r1", "y07", "the amendment's after-retry date reads 2027-06-30 again",
      [("docs/decisions/withdrawal-dates.md", "and\n   `mirror-only` → **2027-12-31**;", "and\n   `mirror-only` → **2027-06-30**;")],
      "tests/test_recheck_reason.py", "test_the_recheck_after_retry_amendment"),
]

# A07 needs a binary file: put the v1.8.0 build of currencies_by_region.parquet back. It is built in _apply, not by an anchor.
A07_ID = "A07-region-export-not-regenerated"


def _apply(tree_root: Path, m: Mutant) -> None:
    if m.id == A07_ID:
        _put_back_the_v180_region_export(tree_root)
        return
    for rel, old, new in m.edits:
        path = tree_root / rel
        text = path.read_text(encoding="utf-8")
        n = text.count(old)
        assert n == 1, f"{m.id}: the anchor occurs {n} times in {rel} (must be exactly 1): {old[:80]!r}"
        assert old != new
        path.write_text(text.replace(old, new), encoding="utf-8")


def _put_back_the_v180_region_export(tree_root: Path) -> None:
    """Rewrite XCD's Americas row as the v1.8.0 snapshot gave it (subregion null: AI was 'Caribbean' there)."""
    import pyarrow.parquet as pq
    import pyarrow as pa
    path = tree_root / "currencies_by_region.parquet"
    table = pq.read_table(path)
    rows = table.to_pylist()
    hits = [r for r in rows if r["region"] == "Americas" and r["currency_code"] == "XCD"]
    assert len(hits) == 1 and hits[0]["subregion"] == "Latin America and the Caribbean"
    hits[0]["subregion"] = None
    pq.write_table(pa.Table.from_pylist(rows, schema=table.schema), path)


def _command(m: Mutant, root: Path) -> tuple[list[str], Path, dict]:
    env = {k: v for k, v in os.environ.items() if k not in ("RH_RELEASE_SH", "RH_BUMP_PY")}
    if m.kind == "pytest":
        return PY + [m.target] + (["-k", m.expr] if m.expr else []), root, env
    if m.kind == "shell":
        return m.target.split(), root, env
    if m.kind == "go":
        env.update(GOFLAGS="-mod=mod")
        return ["go", "test", "-run", m.target, "-count=1", "."], root / "wrappers" / "go", env
    assert m.kind == "cargo", m.kind
    env.update(CARGO_TARGET_DIR=str(_CARGO_TARGET))
    # A shared target directory plus mtimes preserved by the copy let cargo reuse a binary built from another copy. Touch the
    # crate's sources so it is always rebuilt; the dependencies stay cached (the v1.9.6 sweep's rule).
    for src in (root / "wrappers" / "rust").rglob("*.rs"):
        os.utime(src, None)
    return ["cargo", "test", "--lib", m.target, "--quiet"], root / "wrappers" / "rust", env


def _run(m: Mutant, root: Path) -> subprocess.CompletedProcess:
    cmd, cwd, env = _command(m, root)
    if shutil.which(cmd[0]) is None and not (cwd / cmd[0]).exists():
        pytest.fail(f"{m.id}: {cmd[0]} is not installed (hygiene rule 7)")
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, timeout=1500)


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
    a1 = {f"a{n:02d}" for n in range(1, 7)}
    a2 = {"b00", "b01", "b02", "b03", "b04", "b06", "b08", "b11", "b12"}  # b05, b07, b09 and b10 changed nothing
    a3 = {f"c{n:02d}" for n in range(1, 9)}  # patches 01 to 08 of session A3
    b = {f"d{n:02d}" for n in range(1, 10)}  # patches 01 to 09 of session B
    c0 = {f"e{n:02d}" for n in range(1, 10)}  # patches 01 to 09 of session C0
    c1 = {f"f{n:02d}" for n in range(1, 9)}  # patches 01 to 08 of session C1
    c2 = {f"g{n:02d}" for n in range(1, 9)}  # patches 01 to 08 of session C2
    c3 = {f"h{n:02d}" for n in range(1, 10)}  # patches 01 to 09 of session C3 (10 is this sweep)
    c4 = {f"i{n:02d}" for n in range(1, 10)} - {"i05"}  # patches 01 to 09 of session C4; 05 (batch 3's second pass) was empty
    c5 = {f"j{n:02d}" for n in range(1, 8)} - {"j04"}  # patches 01 to 07 of session C5; 04 (CUC, a STOP) was empty
    c6 = {f"k{n:02d}" for n in range(1, 10)} - {"k07"}  # patches 01 to 09 of session C6; 07 (batch C6's days) was empty
    c7 = {f"l{n:02d}" for n in range(1, 7)}  # patches 01 to 06 of session C7 (07 is this sweep)
    c8 = {f"m{n:02d}" for n in range(1, 9)} - {"m04"}  # patches 01 to 08 of session C8; 04 (ECV, P6) was empty
    c9 = {f"n{n:02d}" for n in range(1, 9)} - {"n06"}  # patches 01 to 08 of session C9; 06 (batch C9's rates) was empty
    c10 = {f"o{n:02d}" for n in range(1, 9)}  # patches 01 to 08 of session C10
    c11 = {f"p{n:02d}" for n in range(1, 8)}  # patches 01 to 07 of session C11 (08 is this sweep)
    c12 = {f"q{n:02d}" for n in range(1, 5)}  # patches 01 to 04 of session C12 (05 is this sweep)
    r1 = {f"r{n:02d}" for n in range(1, 10)}  # patches 01 to 09 of session R1 (10 is this sweep)
    r2 = {f"s{n:02d}" for n in range(1, 8)}  # patches 01 to 07 of session R2 (08 is this sweep)
    r3 = {f"t{n:02d}" for n in range(1, 5)}  # patches 01 to 04 of session R3 (05 is this sweep)
    m3 = {"x01", "x02", "x03", "x04"}  # 2.0.2 M3: the patches with mutants (01 fetch, 02 manifest, 03 release.sh, 04 consumers)
    d1 = {"y01", "y02", "y03", "y04", "y05", "y06", "y07"}  # 2.0.3 D1: the patches with mutants
    assert {m.fix for m in MUTANTS} == a1 | a2 | a3 | b | c0 | c1 | c2 | c3 | c4 | c5 | c6 | c7 | c8 | c9 | c10 | c11 | c12 | r1 | r2 | r3 | m3 | d1, (
        "every A1, A2, A3, B, C0, C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, R1, R2, R3, M3 and D1 item that changed something "
        "needs a "
        "mutant")


def test_every_target_file_exists():
    root = Path(__file__).resolve().parent.parent
    for m in MUTANTS:
        for rel, _old, _new in m.edits:
            assert (root / rel).is_file(), f"{m.id}: {rel} does not exist"
        if m.kind == "pytest":
            assert (root / m.target).is_file(), f"{m.id}: {m.target} does not exist"
