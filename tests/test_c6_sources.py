"""
2.0.0 session C6: "Meaning lives in fields, not in sentences."

One section per patch:

  01  Owner decision D1 (ADR 0018, amendment of 2026-12-21): a SIX amendment sources a legal-tender day only where it
      quotes the issuer's text with that day. validate.py checks the two dated markers both ways. CUC's amendment 178
      paraphrases, so it no longer sources the day; the Gaceta Oficial's own copy of Decreto-Ley 37/2021 (No. 51
      Extraordinaria, 21 June 2021, Artículo 2) does. SLL's notice is the issuer's text that SIX hosts.
  02  TMM: ISO 4217 amendment 142 quotes, in quotation marks, the transition rules of the Central Bank of Turkmenistan
      ("will cease to be legal tender after 31 December 2009"): legal_tender_end 2009-12-31, source the amendment.
  03  Owner decision D2 (ADR 0018, amendment of 2026-12-21): `succession` on every withdrawn and historical_non_iso
      record, "replacement", "renaming" or null; validate.py both ways; "replacement" only where the note quotes the
      text that fixes the ratio (conversion_rate_source: 30 records), null elsewhere.
  04  succession in the four wrappers (a nullable string), the fixture, the CLI and every export, appended after
      legal_tender_applicable (SQL 20 columns, CSV and Parquet 24); null on active rows.
  05  The renamings found: GHP (amendment 139, the Bank of Ghana had the code changed to GHS) and ZWN (amendment 133,
      ZWD stayed the code of the redenominated dollar). ZWD's successor is ZWR (amendment 141), in the same commit so
      that no ZWD -> ZWN -> ZWD loop exists between two commits. YUM, CSD, MGF, RHD, ZWC and AOK stay null (SPEC.md).
  06  C5's leftovers: ESA's and ESB's `name` from List Three (L1). RUR (L2: Decree No 822 on pravo.gov.ru or kremlin.ru)
      and STD (L3: the BCSTP's reform page) are unchanged: neither site could be read (SPEC.md lists the URLs).
  07  (empty: batch C6, legal tender. No last day of RHD, ZWC, ZWD, ZWN, ZWR, ZWL, AOK, AON or AOR was found in a text
      that states it; SPEC.md has the table.)
  08  Batch C6, rates and successors: ZWL is followed by ZWG at SIX's factor 2498.7242 (amendment 177; unsourced, no
      Reserve Bank text read), not by USD; MGF's rate of 5 is sourced by Loi n° 94-004, Article 7, and its succession
      stays null (a change of unit fits neither renaming nor replacement). No minor unit of the batch was sourced.
  09  The README records C6 and the two owner decisions C5 waited for; its succession counts are the registry's.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SOURCING_LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")  # 2.0.0 R1 (D3): the README's narrative, moved
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
ADR = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
ADR_FLAT = " ".join(ADR.split())
RECHECK = "2027-06-30"
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)

SIX_AMENDMENTS = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
A178 = SIX_AMENDMENTS + "dl-currency-iso-amendment-178.pdf"
GO51 = "https://www.gacetaoficial.gob.cu/sites/default/files/goc-2021-ex51.pdf"


def _codes(registry, check):
    return sorted({e.code for e in check(registry)})


def _with(code, **changes):
    reg = copy.deepcopy(REGISTRY)
    rec = next(r for r in reg["currencies"]["withdrawn"] if r["code"] == code)
    rec.update(changes)
    return reg


# --- 01: D1, SIX sources a day only by quoting the issuer --------------------------------------------------------------

class TestTheAdrRule:
    def test_the_amendment_quotes_the_old_wording_and_states_the_rule(self):
        assert "## Amendment (2026-12-21): SIX sources a day only by quoting the issuer" in ADR
        assert '"The issuer: a central bank, an official gazette, or a SIX amendment that states a day"' in ADR_FLAT
        assert "only where it quotes the issuer's own text that states that day" in ADR_FLAT
        assert "\"Issuer's text, as SIX quotes it (2.0.0 C6):\"" in ADR_FLAT
        assert "\"Issuer's text, as SIX hosts it (2.0.0 C6):\"" in ADR_FLAT

    def test_the_old_table_row_is_kept_as_approved(self):
        assert "| The issuer: a central bank, an official gazette, or a SIX amendment that states a day |" in ADR

    def test_line_46_is_corrected_with_its_old_wording_quoted(self):
        assert 'CUC 2021-06-30 (as written on 2026-11-29: "SIX amendment 178, which states the day"; corrected on ' \
               '2026-12-21' in ADR_FLAT
        assert "CUC 2021-06-30 (SIX amendment 178, which states the day;" not in ADR


class TestTheValidatorBothWays:
    def test_the_registry_passes(self):
        assert validate.validate_six_legal_tender_day(REGISTRY) == []

    def test_a_day_from_an_amendment_without_the_marker_fails(self):
        note = WITHDRAWN["CUC"]["note"]
        reg = _with("CUC", legal_tender_end_source=A178)
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["SIX_DAY_NOT_ISSUER_QUOTED"]
        assert "Issuer's text, as SIX quotes it" not in note

    def test_the_marker_needs_a_quotation_after_it(self):
        reg = _with("CUC", legal_tender_end_source=A178,
                    note="Issuer's text, as SIX quotes it (2.0.0 C6): the amendment says it ended in June.")
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["SIX_DAY_NOT_ISSUER_QUOTED"]
        reg = _with("CUC", legal_tender_end_source=A178,
                    note="Issuer's text, as SIX quotes it (2.0.0 C6): \"the last day is 30 June 2021\".")
        assert _codes(reg, validate.validate_six_legal_tender_day) == []

    def test_a_hosted_document_needs_its_marker(self):
        sll = WITHDRAWN["SLL"]
        reg = _with("SLL", note=sll["note"].split(" Issuer's text, as SIX hosts it")[0])
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["SIX_HOSTED_TEXT_NOT_NAMED"]

    def test_a_marker_without_a_six_day_fails(self):
        reg = _with("SLL", legal_tender_end_source="https://bsl.gov.sl/notice.pdf")
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY"]
        reg = _with("SLL", legal_tender_end=None)
        assert "ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY" in _codes(reg, validate.validate_six_legal_tender_day)

    def test_a_six_source_without_a_day_is_not_this_rule(self):
        # USS, XFU, XRE, CHC, ESB: legal_tender_applicable false, a SIX list or amendment, no day.
        for code in ("USS", "XFU", "XRE", "CHC", "ESB"):
            r = WITHDRAWN[code]
            assert r["legal_tender_end"] is None and "six-group.com" in r["legal_tender_end_source"]

    def test_the_main_validation_runs_the_check(self):
        src = (ROOT / "tools" / "validate.py").read_text(encoding="utf-8")
        assert "result.errors.extend(validate_six_legal_tender_day(registry))" in src


class TestCucUnderTheSixRule:
    def test_the_day_stands_on_the_gacetas_own_copy(self):
        r = WITHDRAWN["CUC"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == ("2021-06-30", GO51, recheck(r["code"]))

    def test_the_note_keeps_isos_description_and_quotes_both_decrees(self):
        note = WITHDRAWN["CUC"]["note"]
        assert "amendment 178 (SIX, 4 February 2025) moved CUC to List Three" in note
        assert "the amendment-178 sentence above is ISO's description in SIX's own words" in note
        assert '"en el plazo de ciento ochenta (180) días, contados" from 1 January 2021' in note
        assert "day 180 is 29 or 30 June by counting" in note
        assert '"A partir del día primero de julio de 2021, el peso convertible deja de tener aceptación en las ' \
               'tiendas"' in note
        assert "so the last day is 30 June 2021" in note
        assert "read on a university mirror, not on the Gaceta's own copy" in note

    def test_the_rate_keeps_its_source(self):
        r = WITHDRAWN["CUC"]
        assert r["conversion_rate_source"].endswith("/goc-2020-ex73.pdf")


class TestSllIsTheIssuersText:
    def test_the_source_is_the_notice_six_hosts_and_the_note_says_so(self):
        r = WITHDRAWN["SLL"]
        assert r["legal_tender_end"] == "2023-12-31"
        assert r["legal_tender_end_source"].startswith("https://www.six-group.com/dam/download/banking-services/")
        assert "Issuer's text, as SIX hosts it (2.0.0 C6): the notice quoted above is the Bank of Sierra Leone's own " \
               "text" in r["note"]


def test_every_day_sourced_on_six_was_checked():
    six_days = sorted(c for c, r in {**WITHDRAWN, **HISTORICAL}.items()
                      if r.get("legal_tender_end") and "six-group.com" in (r.get("legal_tender_end_source") or ""))
    assert six_days == ["SLL", "TMM"]


# --- 02: TMM under the SIX rule ------------------------------------------------------------------------------------------

A142 = SIX_AMENDMENTS + "dl_currency_iso_amendment_142.pdf"


class TestTmmUnderTheSixRule:
    def test_the_day_from_amendment_142(self):
        r = WITHDRAWN["TMM"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == ("2009-12-31", A142, recheck(r["code"]))

    def test_the_note_quotes_the_issuer_under_the_marker_and_names_it(self):
        note = WITHDRAWN["TMM"]["note"]
        assert "Issuer's text, as SIX quotes it (2.0.0 C6): ISO 4217 amendment 142 (SIX, 27 October 2008)" in note
        assert '"Banknotes of the outstanding currency will continue to be the legal tender in parallel with the new ' \
               'series currency until 31 December 2009. The outstanding banknotes and coins will cease to be legal ' \
               'tender after 31 December 2009"' in note
        assert "without naming whose text it is" in note and "the Central Bank of Turkmenistan" in note
        assert "found, it replaces the amendment as the source" in note

    def test_without_the_marker_the_validator_refuses_it(self):
        note = WITHDRAWN["TMM"]["note"].split(" Issuer's text, as SIX quotes it")[0]
        assert _codes(_with("TMM", note=note), validate.validate_six_legal_tender_day) == ["SIX_DAY_NOT_ISSUER_QUOTED"]

    def test_the_counts_follow(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        days = [r for r in WITHDRAWN.values() if r["legal_tender_end"] is not None]
        # C10: + 4; R1: + ISJ. 2.0.0 R1 (D3): the count is the generated table's, the history docs/sourcing-log.md.
        assert len(days) == 36 and f"| Last legal-tender day sourced | {len(days)} of the 129 withdrawn records;" in readme
        assert "since 2.0.0 C6 TMM, from ISO 4217 amendment 142" in SOURCING_LOG


# --- 03: succession, the field (owner decision D2) -----------------------------------------------------------------------

SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
ALL = {**WITHDRAWN, **HISTORICAL}


class TestSuccessionTheField:
    @pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
    def test_a_required_key_with_three_values(self, definition):
        d = SCHEMA["definitions"][definition]
        assert "succession" in d["required"]
        assert d["properties"]["succession"]["oneOf"] == [{"type": "null"},
                                                            {"type": "string", "enum": ["replacement", "renaming"]}]

    def test_every_record_carries_it(self):
        assert all("succession" in r for r in ALL.values()) and len(ALL) == 135

    def test_it_follows_legal_tender_applicable_in_the_file(self):
        import re
        text = (ROOT / "iso4217.json").read_text(encoding="utf-8")
        assert len(re.findall(r'"legal_tender_applicable": (?:true|false),\n +"succession": ', text)) == 135

    def test_replacement_exactly_where_a_quoted_text_fixes_the_ratio(self):
        replacement = {c for c, r in ALL.items() if r["succession"] == "replacement"}
        assert replacement == {c for c, r in ALL.items() if r["conversion_rate_source"] is not None
                               and r["succession"] != "renaming" and c != "MGF"}
        assert len(replacement) == 59  # 2.0.3 D1: + GWP, MLF, ECS. 2.0.0 R1: + XEU. 2.0.0 C12: + ILP, ILR, ISJ (batch C12). 2.0.0 C11: + HRD, MKN (batch C11). 2.0.0 C10: + GNS, GNE (P1), UAK, LTT, LVR, PLZ (batch C10); 2.0.0 C7: + BRB, BRC, BRE, BRR, ARP, ARA, PEI, ARL, ARM; C8: + UYN, UYP, BOP, MXP, MXN_OLD

    def test_the_schema_refuses_a_value_outside_the_three(self):
        import jsonschema
        doc = copy.deepcopy(REGISTRY)
        doc["currencies"]["withdrawn"][0]["succession"] = "merger"
        assert list(jsonschema.Draft7Validator(SCHEMA).iter_errors(doc))


class TestSuccessionValidatorBothWays:
    def test_the_registry_passes(self):
        assert validate.validate_succession(REGISTRY) == []

    def test_a_value_outside_the_three(self):
        assert _codes(_with("DEM", succession="merger"), validate.validate_succession) == ["SUCCESSION_INVALID"]

    def test_replacement_needs_its_successor_and_the_quoted_ratio(self):
        assert _codes(_with("DEM", replaced_by=None), validate.validate_succession) == ["REPLACEMENT_WITHOUT_SUCCESSOR"]
        assert _codes(_with("GHC", succession="replacement"), validate.validate_succession) == ["REPLACEMENT_UNSOURCED"]

    def test_renaming_needs_every_part(self):
        reg = _with("GHC", succession="renaming")  # rate 10000, no rate source, no source, no passage
        assert _codes(reg, validate.validate_succession) == ["RENAMING_NOT_QUOTED", "RENAMING_RATE_NOT_ONE",
                                                              "RENAMING_RATE_UNSOURCED", "RENAMING_UNSOURCED"]
        reg = _with("DEM", succession="renaming", conversion_rate=1, legal_tender_end_source="https://example.org/x",
                    note="Renamed (2.0.0 C6): \"x\".")
        assert _codes(reg, validate.validate_succession) == ["RENAMING_WITH_DAY"]
        reg = _with("USS", succession="renaming", note=WITHDRAWN["USS"]["note"] + " Renamed (2.0.0 C6): \"x\".",
                    conversion_rate_source="https://example.org/x")
        assert "RENAMING_NOT_APPLICABLE" in _codes(reg, validate.validate_succession)
        reg = _with("AYM", succession="renaming", conversion_rate=1, conversion_rate_source="https://example.org/x",
                    legal_tender_end_source="https://example.org/x", note="Renamed (2.0.0 C6): \"x\".")
        assert _codes(reg, validate.validate_succession) == ["RENAMING_WITHOUT_SUCCESSOR"]

    def test_a_renamed_passage_needs_the_field(self):
        reg = _with("GHC", note=WITHDRAWN["GHC"]["note"] + " Renamed (2.0.0 C6): \"x\".")
        assert _codes(reg, validate.validate_succession) == ["RENAMED_PASSAGE_WITHOUT_RENAMING"]

    def test_the_c4_source_without_a_day_error_has_exactly_this_exception(self):
        reg = _with("GHC", legal_tender_end_source="https://example.org/x")
        assert _codes(reg, validate.validate_legal_tender_applicable) == ["LEGAL_TENDER_SOURCE_WITHOUT_DAY"]
        reg = _with("GHC", legal_tender_end_source="https://example.org/x", succession="renaming")
        assert _codes(reg, validate.validate_legal_tender_applicable) == []

    def test_the_main_validation_runs_the_check(self):
        src = (ROOT / "tools" / "validate.py").read_text(encoding="utf-8")
        assert "result.errors.extend(validate_succession(registry))" in src

    def test_the_adr_records_decision_d2(self):
        assert "## Amendment (2026-12-21): renamings, a field" in ADR
        assert "\"replacement\" is never set by default" in ADR_FLAT
        prov = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
        assert "| `succession` | withdrawn, historical_non_iso | ADR 0018 (amendment of 2026-12-21" in prov
        assert "- `succession` (since 2.0.0 C6)" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")


# --- 04: succession in the wrappers and the exports ------------------------------------------------------------------------

CSV_DIALECTS = (("iso4217.csv", ","), ("iso4217.excel.csv", ","), ("iso4217.european.csv", ";"), ("iso4217.tsv", "\t"))


class TestTheExportsCarrySuccession:
    def test_it_is_the_last_column_everywhere(self):
        import csv
        import pyarrow as pa
        import pyarrow.parquet as pq
        for name, delim in CSV_DIALECTS:
            with open(ROOT / name, encoding="utf-8-sig", newline="") as f:
                header = next(csv.reader(f, delimiter=delim))
            assert len(header) == 24 and header[-2:] == ["legal_tender_applicable", "succession"], name
        schema = pq.read_schema(ROOT / "iso4217.parquet")
        assert len(schema.names) == 24 and schema.names[-1] == "succession"
        assert schema.field("succession").type == pa.string() and schema.field("succession").nullable
        for name in ("iso4217.sql", "iso4217.postgresql.sql", "iso4217.mysql.sql", "iso4217.sqlite.sql"):
            sql = (ROOT / name).read_text(encoding="utf-8")
            assert "legal_tender_applicable, succession) VALUES" in sql, name
            assert ("CHECK (succession IN ('replacement', 'renaming'))" if "sqlite" in name else
                    "succession               VARCHAR(20)") in sql, name

    def test_each_export_value_is_the_registrys(self):
        import csv
        import pyarrow.parquet as pq
        with open(ROOT / "iso4217.csv", encoding="utf-8", newline="") as f:
            rows = {r["code"]: r["succession"] for r in csv.DictReader(f)}
        pq_rows = {r["code"]: r["succession"] for r in pq.read_table(ROOT / "iso4217.parquet").to_pylist()}
        for code, rec in ALL.items():
            assert rows[code] == (rec["succession"] or "") and pq_rows[code] == rec["succession"], code
        for rec in REGISTRY["currencies"]["active"]:
            assert rows[rec["code"]] == "" and pq_rows[rec["code"]] is None, rec["code"]

    def test_an_exporter_refuses_a_value_outside_the_three(self, tmp_path):
        import subprocess
        reg = copy.deepcopy(REGISTRY)
        reg["currencies"]["withdrawn"][0]["succession"] = "merger"
        (tmp_path / "iso4217.json").write_text(json.dumps(reg, ensure_ascii=False), encoding="utf-8")
        for tool, extra in (("export_sql.py", ["--dialect", "sqlite"]), ("export_csv.py", ["--dialect", "rfc"]),
                            ("export_parquet.py", [])):
            done = subprocess.run([sys.executable, str(ROOT / "tools" / tool), "--registry", str(tmp_path / "iso4217.json"),
                                   "--stdout", *extra], capture_output=True, text=True, errors="replace")
            assert done.returncode != 0 and "Invalid 'succession'" in done.stderr, (tool, done.stderr[-300:])

    def test_the_four_wrappers_the_fixture_and_the_cli_read_it(self):
        group = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))["adr0018_fields"]
        assert group["fields"][-1] == "succession" and group["vector_count"] == len(group["records"]) * (len(group["fields"]) + 5) + \
            len(group["unknown_minor_units"]["calls"])
        assert {r["fields"]["succession"] for r in group["records"]} <= {None, "replacement", "renaming"}
        go = (ROOT / "wrappers" / "go" / "iso4217.go").read_text(encoding="utf-8")
        rs = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "Succession *string `json:\"succession,omitempty\"`" in go
        assert "pub succession: Option<String>," in rs
        assert "get succession()" in (ROOT / "wrappers" / "javascript" / "index.js").read_text(encoding="utf-8")
        assert "readonly succession: string | null;" in (ROOT / "wrappers" / "javascript" / "index.d.ts").read_text(
            encoding="utf-8")
        assert "def succession(self) -> Optional[str]:" in (ROOT / "wrappers" / "python" / "iso4217.py").read_text(
            encoding="utf-8")
        assert '    "succession",\n)' in (ROOT / "wrappers" / "python" / "iso4217_cli.py").read_text(encoding="utf-8")

    def test_the_python_wrapper_reads_it(self):
        sys.path.insert(0, str(ROOT / "wrappers" / "python"))
        from iso4217 import CurrencyRegistry
        reg = CurrencyRegistry()
        assert reg.currency("DEM").succession == "replacement"
        assert reg.currency("GHC").succession is None and reg.currency("USD").succession is None


# --- 05: the renamings found ----------------------------------------------------------------------------------------------

A139 = SIX_AMENDMENTS + "dl_currency_iso_amendment_139.pdf"
A133 = SIX_AMENDMENTS + "dl_currency_iso_amendment_133.pdf"


class TestTheRenamings:
    @pytest.mark.parametrize("code,new,src", [("GHP", "GHS", A139), ("ZWN", "ZWD", A133)])
    def test_each_is_a_renaming_with_every_part(self, code, new, src):
        r = WITHDRAWN[code]
        assert (r["succession"], r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"]) == \
            ("renaming", new, 1.0, src)
        assert (r["legal_tender_applicable"], r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == \
            (True, None, src, recheck(code))  # 2.0.0 R1 (D1)
        assert "Renamed (2.0.0 C6): ISO 4217 amendment" in r["note"]

    def test_ghp_quotes_amendment_139_and_drops_the_false_sentences(self):
        note = WITHDRAWN["GHP"]["note"]
        assert '"(15/06/07 - The Bank of Ghana requested that we change the alpha code from GHP to GHS)"' in note
        assert '"Ghana Cedi GHP 939" to Table A.3 "effective immediately"' in note
        assert note.startswith("ISO List Three (SIX, published 2026-01-01) names it \"Ghana Cedi\", entity GHANA")
        assert 'Until 2.0.0 C6 this note called GHP an "Alternative code for the old Ghanaian Cedi' in note
        assert "conversion_rate was 10000" in note

    def test_zwn_quotes_amendment_133(self):
        note = WITHDRAWN["ZWN"]["note"]
        assert '"ZWD will remain the valid currency code for the time being"' in note
        assert "ZWN never had notes of its own" in note
        assert "amendment 141 (SIX, 31 July 2008) shows that the 2008 redenomination was from ZWD to ZWR" in note

    def test_zwd_is_followed_by_zwr_at_the_factor_six_states(self):
        r = WITHDRAWN["ZWD"]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            ("ZWR", 1e10, None, None)
        assert '"(the exchange factor to be pegged at ZWD 10,000,000,000 :ZWR 1)"' in r["note"]
        assert "Until 2.0.0 C6 this record read replaced_by ZWN and conversion_rate 1000" in r["note"]

    def test_no_successor_chain_loops(self):
        for code in ALL:
            seen, cur = set(), code
            while cur in ALL and ALL[cur]["replaced_by"] is not None:
                assert cur not in seen, (code, cur)
                seen.add(cur)
                cur = ALL[cur]["replaced_by"]

    @pytest.mark.parametrize("code", ["YUM", "CSD", "MGF", "RHD", "ZWC", "AOK"])
    def test_the_other_candidates_stay_not_established(self, code):
        assert WITHDRAWN[code]["succession"] is None

    def test_the_counts(self):
        kinds = [r["succession"] for r in ALL.values()]
        # 2.0.0 C7: BRN renamed; nine replacements (tests/test_c7_sources.py).
        # 2.0.0 C8: five more replacements (tests/test_c8_sources.py).
        assert (kinds.count("renaming"), kinds.count("replacement"), kinds.count(None)) == (4, 59, 72)  # 2.0.3 D1: GWP, MLF, ECS; 2.0.0 R1: XEU; 2.0.0 C10: GNS, GNE, UAK, LTT, LVR, PLZ replacements; C11: HRD, MKN; C12: ILP, ILR, ISJ, MTP renamed


# --- 06: C5's leftovers ---------------------------------------------------------------------------------------------------

class TestTheLeftovers:
    def test_the_spanish_names_are_list_threes(self):
        assert WITHDRAWN["ESA"]["name"] == WITHDRAWN["ESA"]["iso_name"] == "Spanish Peseta"
        assert WITHDRAWN["ESB"]["name"] == WITHDRAWN["ESB"]["iso_name"] == '"A" Account (convertible Peseta Account)'

    def test_the_exports_carry_the_new_names(self):
        import csv
        with open(ROOT / "iso4217.csv", encoding="utf-8", newline="") as f:
            names = {r["code"]: r["name"] for r in csv.DictReader(f)}
        assert (names["ESA"], names["ESB"]) == ("Spanish Peseta", '"A" Account (convertible Peseta Account)')
        for lang in ("python", "javascript", "go", "rust"):
            copy_ = json.loads((ROOT / "wrappers" / lang / "iso4217.json").read_text(encoding="utf-8"))
            esb = next(r for r in copy_["currencies"]["withdrawn"] if r["code"] == "ESB")
            assert esb["name"] == '"A" Account (convertible Peseta Account)', lang

    def test_rur_and_std_are_unchanged(self):
        rur, std = WITHDRAWN["RUR"], WITHDRAWN["STD"]
        assert rur["legal_tender_end_source"] == "https://www.cbr.ru/Collection/Collection/File/7815/ar_1998.pdf"
        assert "Decree" not in rur["note"]
        assert (std["legal_tender_end"], std["conversion_rate_source"]) == (None, None)


# --- 08: batch C6, rates, successors and minor units -------------------------------------------------------------------------

BATCH_C6 = {"RHD": "1978 to 1981", "ZWC": "1989-12", "ZWD": "2008-08", "ZWN": "2006-09", "ZWR": "2009-06",
            "ZWL": "2024-09", "AOK": "1991-03", "AON": "2000-02", "AOR": "2000-02"}
LOI_94_004 = ("https://www.assemblee-nationale.mg/wp-content/uploads/2020/11/"
              "Loi-n°-94-004-PORTANT-STATUTS-DE-LA-BANQUE-CENTRALE-DE-MADAGASCAR.pdf")


class TestBatchC6:
    def test_the_list_three_months_were_checked(self):
        for code, month in BATCH_C6.items():
            assert WITHDRAWN[code]["iso_withdrawn"]["text"] == month, code

    @pytest.mark.parametrize("code", sorted(BATCH_C6))
    def test_no_day_was_found(self, code):
        r = WITHDRAWN[code]
        assert r["legal_tender_end"] is None and r["recheck_date"] == recheck(r["code"]) and r["minor_units_source"] is None

    def test_zwl_is_followed_by_zwg_not_usd(self):
        r = WITHDRAWN["ZWL"]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            ("ZWG", 2498.7242, None, None)
        assert '"the new currency ZWG will replace the old currency ZWL"' in r["note"]
        assert "Three events touch ZWL, and only the last is the end of the code" in r["note"]
        assert "Until 2.0.0 C6 this record read replaced_by USD and conversion_rate null" in r["note"]

    def test_zwg_existed_when_zwl_ended(self):
        active = {r["code"] for r in REGISTRY["currencies"]["active"]}
        assert "ZWG" in active

    def test_mgf_rate_from_its_law_and_no_succession(self):
        r = WITHDRAWN["MGF"]
        assert (r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == (5.0, LOI_94_004, None)
        assert "Conversion rate (2.0.0 C6): Loi n° 94-004" in r["note"]
        assert '"Le Franc Malgache est l\'unité monétaire de Madagascar."' in r["note"]
        assert '"(valant cinq francs Malgaches) sont admises"' in r["note"]
        assert "a renaming does not fit" in r["note"]

    @pytest.mark.parametrize("code", ["RHD", "ZWC", "ZWR", "AOK", "AON", "AOR"])
    def test_the_others_are_unchanged(self, code):
        r = WITHDRAWN[code]
        assert (r["conversion_rate_source"], r["succession"], r["legal_tender_end_source"]) == (None, None, None)


# --- 09: the README records C6 ----------------------------------------------------------------------------------------------

class TestTheReadmeRecordsC6:
    README = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_the_decisions_and_the_batch_are_recorded(self):
        assert "In C6 (owner decision D1, ADR 0018 amended 2026-12-21) a SIX amendment sources a day only where it quotes" \
               in SOURCING_LOG
        assert "Also in C6 (owner decision D2), `succession` records how a code ended: GHP and ZWN are renamings" in SOURCING_LOG
        assert "Batch C6 (Zimbabwe and Angola: RHD, ZWC, ZWD, ZWN, ZWR, ZWL, AOK, AON, AOR) found no last day" in SOURCING_LOG
        assert "waits for an owner decision" not in SOURCING_LOG and "waits for an owner decision" not in SOURCING_LOG

    def test_the_succession_counts_are_the_registrys(self):
        w = [r["succession"] for r in WITHDRAWN.values()]
        assert (w.count("renaming"), w.count("replacement"), w.count(None)) == (4, 55, 70)  # 2.0.3 D1 (GWP, MLF, ECS), 2.0.0 R1 (XEU), 2.0.0 C7, C8, C10 (GNS, GNE, UAK, LTT, LVR, PLZ), C11 (HRD), C12 (ILP, ILR, ISJ; MTP renamed)
        assert {c for c, r in HISTORICAL.items() if r["succession"] is not None} == {"ARL", "ARM", "MXN_OLD", "MKN"}  # C7, C8, C11
        assert all(HISTORICAL[c]["succession"] == "replacement" for c in ("ARL", "ARM", "MXN_OLD", "MKN"))
        assert ('`succession` ("renaming" on 4 and "replacement" on 55 of the 129, null on the other 70; "replacement" '  # R1; 2.0.3 D1
                'on 4 of the 6 `historical_non_iso` records, null on the other 2)') in self.README

    def test_the_replaced_by_claim_is_true(self):
        nulls = sorted(c for c, r in WITHDRAWN.items() if r["replaced_by"] is None)
        assert nulls == ["ARY", "AYM", "BEC", "BEL", "ESA", "ESB", "LUC", "LUL"]  # ARY: 2.0.0 C7; PEH left in C9 (P2)
        assert "null for AYM, which List Three gives none, and since 2.0.0 C5 for BEC, BEL, LUC, LUL, ESA and ESB" \
            in self.README

    def test_the_null_and_unsourced_count_is_the_registrys(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        n = sum(1 for r in recs if r["legal_tender_end"] is None and r["legal_tender_end_source"] is None)
        assert n == 89 and f"| Last day null and unsourced | {n} of the 135 |" in self.README  # 2.0.3 D1: MLF sourced;  # 2.0.0 R1 (D3): the table;  # 2.0.0 R1: ISJ sourced;  # 2.0.0 C12: MTP renamed;  # C10: - UAK, LTT, LVR, PLZ;  # 2.0.0 C7: BRN renamed
