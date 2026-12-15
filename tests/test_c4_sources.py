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
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
RECHECK = "2027-06-30"
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402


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
        assert (r["iso_withdrawn"]["text"], r["recheck_date"]) == ("2005-12", RECHECK)  # minor unit still unsourced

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
