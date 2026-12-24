"""
2.0.0 session C4: "Null means not yet, never means never."

One section per patch:

  01  SLL: the Bank of Sierra Leone's notice of 10 March 2023 (the maintainer's S4, a scan read from its page image),
      points 1 and 2, is the source; the 2024 Act is the second quote; the C3 "registry reads" sentence is gone.
  02  ZMK: both source fields move from the laws.africa mirror to the National Assembly's page for the Act; the
      quotes come from S5 (the Government Printer's text, a scan read from its page images) with page numbers.
  03  AZM: Presidential Decree No. 189 of 7 February 2005 (S6, e-qanun.az), points 1 and 2: legal tender to 31 December
      2006, 1 new manat = 5000 old; the note's wrong 2007-01-01 is corrected; List Three's month stays.
  04  TRL and CUC: neither official text could be read (Law No 5083 on mevzuat.gov.tr and resmigazete.gov.tr; the
      Gaceta on gacetaoficial.gob.cu), so TRL keeps the TCMB text and CUC keeps the mirror, whose note now says that it
      is one and which official reference it reproduces. The URLs are listed in SPEC.md.
  05  (empty: the second pass on ROL, BYR, GHC, MRO and STD found no document to quote; SPEC.md has the table.)
  06  legal_tender_applicable (owner decision A, ADR 0018 amendment of 2026-12-15): the schema, and
      tools/validate.py both ways, on synthetic records; every record carries the key, true until patch 08.
  07  legal_tender_applicable in the exports (the last column, after conversion_rate_source), the CLI and the four
      wrappers (the adr0018_fields group of tests/cross_language_consistency.json holds the values).
  08  The codes that were never notes or coins (R3): six, each from a quoted tier 1-4 text; the other ten candidates
      stay true (SPEC.md says why).
  09  The README states the C4 progress, and its counts are the registry's.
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
RECHECK = "2027-06-30"
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)


# --- 01: SLL from the Bank of Sierra Leone's notice (owner decision P1) ------------------------------------------------

BSL_NOTICE = ("https://www.six-group.com/dam/download/banking-services/interbank-clearing/en/news/"
              "public-notice-redenomination-leone.pdf")


class TestSllFromTheNotice:
    def test_the_day_and_its_source(self):
        r = WITHDRAWN["SLL"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == ("2023-12-31", BSL_NOTICE)

    def test_points_1_and_2_are_quoted_first_and_the_act_second(self):
        note = WITHDRAWN["SLL"]["note"]
        p1 = ('"The transition period, wherein Old Leones (The Pre-Redenomination Notes and Coins) shall continue to be '
              'legal tender in Sierra Leone, is hereby extended to 31st December 2023."')
        p2 = '"In the absence of any further extension, Old Leones shall cease to be Legal Tender in Sierra Leone on 1st January 2024."'
        assert p1 in note and p2 in note
        assert "amendment 175" in note and "dated 10th March 2023" in note and "read from its page image" in note
        assert note.index(p2) < note.index("Second quote: The Bank of Sierra Leone (Amendment) Act, 2024")

    def test_the_reading_sentence_is_gone_and_the_history_stays(self):
        note = WITHDRAWN["SLL"]["note"]
        assert "registry reads" not in note
        assert "until 30th September, 2022" in note and "31 March 2023" in note


# --- 02: ZMK from the National Assembly's text (owner decision P2) -----------------------------------------------------

ZM_NODE = "https://www.parliament.gov.zm/node/3128"


class TestZmkFromTheNationalAssembly:
    def test_both_sources_are_the_assembly_page(self):
        r = WITHDRAWN["ZMK"]
        assert (r["legal_tender_end"], r["conversion_rate"]) == ("2013-06-30", 1000.0)
        assert r["legal_tender_end_source"] == r["conversion_rate_source"] == ZM_NODE

    def test_the_quotes_carry_their_pages(self):
        note = WITHDRAWN["ZMK"]["note"]
        assert "Section 3 (p. 184): \"'expiry date' means the 30th June, 2013\"" in note
        assert ("section 6(2) (p. 185): \"Notwithstanding anything contained in this Act or any other written law, the "
                "existing currency shall continue to be legal tender until the expiry date after which it shall cease to be "
                "legal tender.\"") in note
        assert "section 4(2) (p. 185)" in note and "so that one thousand Kwacha shall yield a face value of one Kwacha" in note

    def test_no_mirror_and_no_ocr_caveat(self):
        r = WITHDRAWN["ZMK"]
        assert "laws.africa" not in json.dumps(r) and "OCR" not in r["note"]


# --- 03: AZM's legal tender end and ratio (owner decision P3) -----------------------------------------------------------

AZ_DECREE = "https://e-qanun.az/framework/7363"


class TestAzmFromTheDecree:
    def test_day_ratio_and_sources(self):
        r = WITHDRAWN["AZM"]
        assert (r["legal_tender_end"], r["conversion_rate"]) == ("2006-12-31", 5000.0)
        assert r["legal_tender_end_source"] == r["conversion_rate_source"] == AZ_DECREE
        assert (r["iso_withdrawn"]["text"], r["recheck_date"]) == ("2005-12", recheck(r["code"]))  # minor unit still unsourced

    def test_points_1_and_2_in_azerbaijani_with_a_gloss(self):
        note = WITHDRAWN["AZM"]["note"]
        assert "1 yeni manat 5000 köhnə manata bərabər tutulsun" in note
        assert "2006-cı il yanvarın 1-dən dekabrın 31-dək köhnə nümunəli pul nişanları qanuni ödəniş vasitəsi kimi" in note
        assert "(from 1 January to 31 December 2006 the old notes are accepted as legal tender" in note
        assert "Decrees No. 503 of 27 December 2006 and No. 216 of 10 February 2010" in note

    def test_the_2007_error_is_corrected(self):
        note = WITHDRAWN["AZM"]["note"]
        assert not note.startswith("Revalued") and "point 1 says 1 January 2006" in note


# --- 04: TRL and CUC official sources (owner decisions P4, P5) ----------------------------------------------------------

TCMB = "https://www3.tcmb.gov.tr/ytlkampanya/ytlsitedokuman/tcmb/YTLHUKUKIBOYUTDokuman.pdf"
CUC_MIRROR = "https://latablilla.uo.edu.cu/wp-content/uploads/2020/12/goc-2020-ex73.pdf"


class TestTrlAndCuc:
    def test_trl_keeps_its_day_ratio_and_the_tcmb_text(self):
        r = WITHDRAWN["TRL"]
        assert (r["legal_tender_end"], r["conversion_rate"]) == ("2005-12-31", 1000000)
        assert r["legal_tender_end_source"] == r["conversion_rate_source"] == TCMB

    def test_cuc_says_its_url_is_a_mirror_and_of_what(self):
        r = WITHDRAWN["CUC"]
        assert r["source_url"] == r["conversion_rate_source"] == CUC_MIRROR
        note = r["note"]
        assert "Gaceta Oficial No. 73 Extraordinaria, 10 December 2020, GOC-2020-856-EX73" in note
        assert "are a mirror of that issue on a Cuban university's site, not the official copy" in note


# --- 06: legal_tender_applicable, the schema and the validator (owner decision A) ---------------------------------------

SIX_TEXT = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/lists/list-three.xml"
NOT_LT = 'Not legal tender (2.0.0 C4): List Three marks it a fund: "<CcyNm IsFund=\\"WAHR\\">".'


def _rec(**over):
    rec = {"code": "ZZZ", "legal_tender_applicable": True, "legal_tender_end": "2002-02-17",
           "legal_tender_end_source": "https://example.org/day", "minor_units_source": "https://example.org/unit",
           "conversion_rate": None, "conversion_rate_source": None, "note": "", "recheck_date": None}
    rec.update(over)
    return rec


def _codes(rec, section="withdrawn"):
    reg = {"currencies": {"withdrawn": [rec] if section == "withdrawn" else []},
           "historical_non_iso": [rec] if section == "historical" else []}
    return sorted(e.code for e in validate.validate_legal_tender_applicable(reg) + validate.validate_recheck_date(reg))


def _never(**over):
    base = dict(legal_tender_applicable=False, legal_tender_end=None, legal_tender_end_source=SIX_TEXT, note=NOT_LT)
    base.update(over)
    return _rec(**base)


class TestTheApplicableSchema:
    @pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
    def test_a_required_boolean(self, definition):
        d = SCHEMA["definitions"][definition]
        assert d["properties"]["legal_tender_applicable"]["type"] == "boolean"
        assert "legal_tender_applicable" in d["required"]

    @pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
    def test_false_means_no_day_and_a_source(self, definition):
        import jsonschema
        v = jsonschema.Draft7Validator({"allOf": SCHEMA["definitions"][definition]["allOf"]})
        ok = {"legal_tender_applicable": False, "legal_tender_end": None, "legal_tender_end_source": SIX_TEXT,
              "conversion_rate": None, "conversion_rate_source": None}
        assert not list(v.iter_errors(ok))
        assert list(v.iter_errors({**ok, "legal_tender_end": "2014-03-28"}))
        assert list(v.iter_errors({**ok, "legal_tender_end_source": None}))
        assert not list(v.iter_errors({**ok, "legal_tender_applicable": True, "legal_tender_end_source": None}))


class TestTheApplicableRulesBothWays:
    def test_a_sourced_cash_record_passes(self):
        assert _codes(_rec()) == []

    def test_not_yet_is_both_null_with_a_recheck_date(self):
        assert _codes(_rec(legal_tender_end=None, legal_tender_end_source=None, recheck_date=RECHECK)) == []

    def test_never_passes_and_counts_as_sourced(self):
        rec = _never()
        assert _codes(rec) == []  # no recheck date needed: its source is set and its minor unit is sourced
        assert _codes(_never(minor_units_source=None, recheck_date=RECHECK)) == []  # other fields count as before
        assert _codes(_never(minor_units_source=None)) == ["NULL_SOURCE_WITHOUT_RECHECK"]

    def test_never_with_a_day_is_refused(self):
        assert _codes(_never(legal_tender_end="2014-03-28")) == ["LEGAL_TENDER_DAY_NOT_APPLICABLE"]

    def test_never_without_its_text_is_refused(self):
        assert "LEGAL_TENDER_NOT_APPLICABLE_UNSOURCED" in _codes(_never(legal_tender_end_source=None,
                                                                       recheck_date=RECHECK))

    def test_never_without_the_dated_passage_is_refused(self):
        assert _codes(_never(note="A funds code.")) == ["LEGAL_TENDER_NOT_APPLICABLE_NOT_QUOTED"]

    def test_a_source_without_a_day_on_a_cash_record_is_refused(self):
        assert _codes(_rec(legal_tender_end=None)) == ["LEGAL_TENDER_SOURCE_WITHOUT_DAY"]

    def test_historical_records_are_checked(self):
        assert _codes(_never(legal_tender_end="2001-01-01"), "historical") == ["LEGAL_TENDER_DAY_NOT_APPLICABLE"]

    def test_validate_wires_it(self, tmp_path):
        data = copy.deepcopy(REGISTRY)
        rec = data["currencies"]["withdrawn"][0]
        rec["legal_tender_applicable"] = False
        path = tmp_path / "iso4217.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        codes = [e.code for e in validate.validate(path, ROOT / "schema.json").errors]
        assert "LEGAL_TENDER_NOT_APPLICABLE_NOT_QUOTED" in codes and "SCHEMA_VIOLATION" in codes


class TestTheApplicableIsWrittenDown:
    def test_adr_provenance_contributing_readme(self):
        adr = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
        assert "## Amendment (2026-12-15): codes that were never notes or coins" in adr
        assert "| `legal_tender_applicable` | withdrawn, historical_non_iso |" in (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
        assert "`legal_tender_applicable` (since 2.0.0 C4)" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        assert "| `legal_tender_applicable` | withdrawn, historical_non_iso |" in (ROOT / "README.md").read_text(encoding="utf-8")

    def test_every_record_carries_the_key(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        assert all(isinstance(r["legal_tender_applicable"], bool) for r in recs)


# --- 07: the exports and the wrappers carry it ---------------------------------------------------------------------------

class TestTheExportsCarryTheApplicable:
    def test_it_is_the_last_column_of_every_export(self):
        import csv
        import pyarrow as pa
        import pyarrow.parquet as pq
        for name, delim in (("iso4217.csv", ","), ("iso4217.excel.csv", ","), ("iso4217.european.csv", ";"),
                            ("iso4217.tsv", "\t")):
            with open(ROOT / name, encoding="utf-8-sig", newline="") as f:
                header = next(csv.reader(f, delimiter=delim))
            # 2.0.0 C6 appends succession after it; the pair stays together and in order.
            assert header[-3:-1] == ["conversion_rate_source", "legal_tender_applicable"], name
        schema = pq.read_schema(ROOT / "iso4217.parquet")
        assert schema.names[-2] == "legal_tender_applicable" and schema.field("legal_tender_applicable").type == pa.bool_()
        for name in ("iso4217.sql", "iso4217.postgresql.sql", "iso4217.mysql.sql", "iso4217.sqlite.sql"):
            sql = (ROOT / name).read_text(encoding="utf-8")
            assert "conversion_rate_source, legal_tender_applicable, succession) VALUES" in sql, name
            assert ("INTEGER  NULL CHECK (legal_tender_applicable IN (0, 1))" if "sqlite" in name else
                    "legal_tender_applicable  BOOLEAN") in sql, name

    def test_each_export_value_is_the_registrys(self):
        import csv
        import pyarrow.parquet as pq
        with open(ROOT / "iso4217.csv", encoding="utf-8", newline="") as f:
            rows = {r["code"]: r["legal_tender_applicable"] for r in csv.DictReader(f)}
        pq_rows = {r["code"]: r["legal_tender_applicable"] for r in pq.read_table(ROOT / "iso4217.parquet").to_pylist()}
        for rec in list(WITHDRAWN.values()) + list(HISTORICAL.values()):
            want = rec["legal_tender_applicable"]
            assert rows[rec["code"]] == ("true" if want else "false"), rec["code"]
            assert pq_rows[rec["code"]] is want, rec["code"]
        for rec in REGISTRY["currencies"]["active"]:
            assert rows[rec["code"]] == "" and pq_rows[rec["code"]] is None, rec["code"]

    def test_the_sql_literal_is_true_or_false(self):
        sql = (ROOT / "iso4217.postgresql.sql").read_text(encoding="utf-8")
        for code, rec in WITHDRAWN.items():
            line = next(l for l in sql.splitlines() if l.startswith("INSERT") and f"VALUES ('{code}'," in l)
            # 2.0.0 C6: succession follows, a quoted string or NULL.
            tail = "NULL" if rec["succession"] is None else f"'{rec['succession']}'"
            assert line.endswith((", TRUE, " if rec["legal_tender_applicable"] else ", FALSE, ") + tail + ");"), code

    def test_an_exporter_refuses_a_day_on_a_never_record(self, tmp_path):
        import subprocess
        data = copy.deepcopy(REGISTRY)
        rec = next(r for r in data["currencies"]["withdrawn"] if r["legal_tender_end"] is not None)
        rec["legal_tender_applicable"] = False
        (tmp_path / "iso4217.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        for tool, extra in (("export_sql.py", ["--dialect", "sqlite"]), ("export_csv.py", ["--dialect", "rfc"]),
                            ("export_parquet.py", [])):
            done = subprocess.run([sys.executable, str(ROOT / "tools" / tool), "--registry", str(tmp_path / "iso4217.json"),
                                   "--stdout", *extra], capture_output=True, text=True, errors="replace")
            assert done.returncode != 0 and "not applicable for legal tender" in done.stderr, (tool, done.stderr[-300:])

    def test_the_four_wrappers_and_the_cli_read_it(self):
        group = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))["adr0018_fields"]
        assert "legal_tender_applicable" in group["fields"]
        assert all(isinstance(r["fields"]["legal_tender_applicable"], bool) for r in group["records"])
        go = (ROOT / "wrappers" / "go" / "iso4217.go").read_text(encoding="utf-8")
        rs = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "LegalTenderApplicable *bool `json:\"legal_tender_applicable,omitempty\"`" in go
        assert "pub legal_tender_applicable: Option<bool>," in rs
        assert "get legalTenderApplicable()" in (ROOT / "wrappers" / "javascript" / "index.js").read_text(encoding="utf-8")
        assert "def legal_tender_applicable(self)" in (ROOT / "wrappers" / "python" / "iso4217.py").read_text(encoding="utf-8")
        cli = (ROOT / "wrappers" / "python" / "iso4217_cli.py").read_text(encoding="utf-8")
        # 2.0.0 C6: succession follows it in the CLI's lookup fields.
        assert '    "legal_tender_applicable",\n' in cli and '    "succession",\n)' in cli


# --- 08: the codes that were never notes or coins (R3) -------------------------------------------------------------------

A158 = ("https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
        "dl_currency_iso_amendment_158.pdf")
SARB = "https://www.resbank.co.za/en/home/about-us/history"
NEVER = {  # code: (legal_tender_end_source, a phrase the dated passage quotes)
    "USS": (A158, '"Table A.2 – Funds codes registered with the Maintenance Agency"'),
    "XRE": (SIX_TEXT, '<CcyNm IsFund="WAHR">RINET Funds Code</CcyNm>'),
    "XFU": (SIX_TEXT, '<CcyNm IsFund="WAHR">UIC-Franc</CcyNm>'),
    "ZAL": (SARB, '"another rate for capital account payments for non-residents"'),
    "CHC": (SIX_TEXT, '"WIR Franc (for electronic)"'),
    "ESB": (SIX_TEXT, '""A" Account (convertible Peseta Account)"'),
}
STAY = ("BEC", "BEL", "LUC", "LUL", "ESA", "ADP", "ECV", "XEU", "XFO", "AYM")  # R3 candidates left true


class TestTheCodesThatWereNeverCash:
    def test_the_six_and_only_the_six(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        assert sorted(r["code"] for r in recs if r["legal_tender_applicable"] is False) == sorted(NEVER)

    @pytest.mark.parametrize("code", sorted(NEVER))
    def test_each_has_its_text_quoted(self, code):
        rec = WITHDRAWN[code]
        source, phrase = NEVER[code]
        assert (rec["legal_tender_applicable"], rec["legal_tender_end"], rec["legal_tender_end_source"]) == (
            False, None, source)
        passage = rec["note"][rec["note"].index("Not legal tender (2.0.0 C4): "):]
        assert phrase in passage, code

    @pytest.mark.parametrize("code", STAY)
    def test_the_other_candidates_stay_cash_until_a_text_says_otherwise(self, code):
        assert WITHDRAWN[code]["legal_tender_applicable"] is True

    def test_uss_keeps_its_removal_date_in_the_note(self):
        uss = WITHDRAWN["USS"]
        assert uss["recheck_date"] == recheck(uss["code"])  # its rate's source is still null
        assert "amendment 158 (SIX, 28 March 2014), with immediate effect" in uss["note"]
        assert "Until 2.0.0 C4 legal_tender_end read 2014-03-28" in uss["note"]

    def test_xfu_has_every_source_and_no_recheck_date(self):
        xfu = WITHDRAWN["XFU"]
        assert [k for k in validate.source_fields(xfu) if xfu[k] is None] == [] and xfu["recheck_date"] is None
        assert "The UIC-Franc is withdrawn from Table A.1 because it has long been replaced by the ECU" in xfu["note"]

    def test_the_others_keep_their_recheck_date(self):
        for code in ("XRE", "ZAL", "CHC", "ESB"):
            assert WITHDRAWN[code]["recheck_date"] == recheck(WITHDRAWN[code]["code"]), code


# --- 09: the README records C4 -----------------------------------------------------------------------------------------

README = (ROOT / "README.md").read_text(encoding="utf-8")


class TestTheReadmeRecordsC4:
    def test_the_not_applicable_count_is_the_registrys(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        na = sorted(r["code"] for r in recs if r["legal_tender_applicable"] is False)
        assert f"since 2.0.0 C4 `legal_tender_applicable` (false on {len(na)}, codes that were never notes or coins)" in README
        # 2.0.0 R1 (D3): the count is the generated table's; the six are named in docs/sourcing-log.md.
        assert (f"| Not applicable (`legal_tender_applicable` false: never notes or coins) | {len(na)} of the "
                f"{len(recs)} |") in README
        assert "USS, XRE, XFU, ZAL, CHC, ESB" in SOURCING_LOG and sorted("USS, XRE, XFU, ZAL, CHC, ESB".split(", ")) == na

    def test_the_candidates_left_true_are_named(self):
        assert ("the other ten (" + ", ".join(STAY) + ") stay `true` until one is found") in SOURCING_LOG

    def test_the_source_moves_and_the_second_pass_are_stated(self):
        assert "a second search in C4 found none for ROL, BYR, GHC, MRO or STD" in SOURCING_LOG
        assert "SLL's day moved from its 2024 Act to the Bank of Sierra Leone's notice of 10 March 2023" in SOURCING_LOG
        assert "CUC's note says its source is a mirror" in SOURCING_LOG

    def test_the_fully_sourced_count(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        done = [r for r in recs if not [k for k in validate.source_fields(r) if r[k] is None]]
        assert f"| Every source set (`recheck_date` null) | {len(done)} of the {len(recs)} |" in README  # R1 (D3)
        assert all(r["recheck_date"] is None for r in done) and "XFU" in {r["code"] for r in done}
