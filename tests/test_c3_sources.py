"""
2.0.0 session C3: "Every number has a page."

One section per patch (patch 01, the Rust pin, is tests/test_ci_toolchain_pins.py):

  02  SKK and HRK: Article 1 of Council Regulations (EC) No 694/2008 and (EU) 2022/1208, read in the Official Journal
      (the maintainer's S4 and S5), quoted with the page; the rates equal the regulations'.
  03  LTL and BGN: the national texts for the last day. LTL's source becomes Law No XII-828, Article 26(1) (15 calendar
      days, legal-tender wording); BGN's note says that 31 January is the reading of "one month" (no counting rule).
      Neither day changes.
  04  conversion_rate_source (owner decision P4, ADR 0018 amendment of 2026-12-15): the schema, and tools/validate.py
      both ways (null rate -> null source; set rate, null source -> recheck_date) and the quoted-text check, on
      synthetic records so the section holds before and after the data is filled.
  05  conversion_rate_source in the exports (the last column, after iso_name), the CLI and the four wrappers (the
      adr0018_fields group of tests/cross_language_consistency.json holds the values).
  06  The rate sources already quoted: the 21 euro predecessors (EUR-Lex ELI of the regulation their note names), CUC
      (the Gaceta) and ANG (the CBCS). Every other set rate keeps a null source; USS's recheck_date returns.
  07  Batch 3, the ten 2005-2023 redenominations (B1, B2): four days from a document read in this session (TRL, MZM,
      ZMK, SLL); six stay null with their recheck date (ROL, AZM, GHC, BYR, MRO, STD). List Three's month,
      replaced_by and code_lifetime are untouched.
  08  Batch 3 (B3, B4): the four ratios quoted from the same documents (or, MZM and SLL, the text that fixes the
      ratio), equal to the registry's; no old subdivision is stated in any text read, so minor_units_source stays null.
  09  The docs state the progress the data shows (README, CONTRIBUTING).
"""

from __future__ import annotations

import copy
import json
import sys
from decimal import Decimal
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


def _records():
    return list(WITHDRAWN.values()) + list(HISTORICAL.values())


# --- 02: the Slovak and Croatian conversion regulations, read (owner decision P2) --------------------------------------

ARTICLE_1 = {
    # code: (OJ reference with page, Article 1's inserted line, the rate)
    "SKK": ("OJ L 195, 24.7.2008, p. 3", '"= 30,1260 Slovak korunas"', "30.1260"),
    "HRK": ("OJ L 187, 14.7.2022, p. 18", '"= 7,53450 Croatian kuna"', "7.53450"),
}


class TestTheTwoRegulationsRead:
    @pytest.mark.parametrize("code", sorted(ARTICLE_1))
    def test_the_note_quotes_article_1_with_its_page(self, code):
        oj, line, _ = ARTICLE_1[code]
        note = WITHDRAWN[code]["note"]
        assert f"({oj}), Article 1, inserts into Article 1 of Council Regulation (EC) No 2866/98" in note
        assert f"the line {line}" in note
        assert "not read" not in note

    @pytest.mark.parametrize("code", sorted(ARTICLE_1))
    def test_the_rate_equals_the_regulations(self, code):
        assert Decimal(repr(WITHDRAWN[code]["conversion_rate"])) == Decimal(ARTICLE_1[code][2])

    def test_no_note_in_the_registry_says_a_source_was_not_read(self):
        for r in _records():
            assert "was not read in this session" not in (r.get("note") or ""), r["code"]


# --- 03: national texts for the LTL and BGN last days (owner decision P3) -----------------------------------------------

LTL_LAW = "https://e-seimas.lrs.lt/rs/legalact/TAD/c0c22033d44011e39bf688e133d06adf"


class TestTheNationalTexts:
    def test_neither_day_changes(self):
        assert WITHDRAWN["LTL"]["legal_tender_end"] == "2015-01-15"
        assert WITHDRAWN["BGN"]["legal_tender_end"] == "2026-01-31"

    def test_ltl_is_sourced_to_article_26_and_keeps_the_ecb_as_second_quote(self):
        r = WITHDRAWN["LTL"]
        assert r["legal_tender_end_source"] == LTL_LAW
        note = r["note"]
        assert "Law No XII-828" in note and "Article 26(1)" in note
        assert "kaip teisėta ir privaloma priimti mokėjimo priemonė" in note  # legal tender, not just "payments"
        assert "15 kalendorinių dienų nuo euro įvedimo dienos" in note
        assert note.index("Article 26(1)") < note.index("Second quote: European Central Bank")
        assert "16/01/2015: Euro banknotes and coins become sole legal tender." in note

    def test_bgn_says_the_day_is_a_reading_of_one_month(self):
        note = WITHDRAWN["BGN"]["note"]
        assert "Article 24 gives a length, not a day" in note
        assert "counting the month as 1 to 31 January 2026 is the registry's reading" in note
        assert WITHDRAWN["BGN"]["legal_tender_end_source"] == "https://www.ecb.europa.eu/euro/changeover/bulgaria/html/index.en.html"


# --- 04: conversion_rate_source, the schema and the validator (owner decision P4) ---------------------------------------

ELI_2866 = "https://eur-lex.europa.eu/eli/reg/1998/2866/oj"
EURO_NOTE = ("Conversion rate (2.0.0 C1): Council Regulation (EC) No 2866/98 of 31 December 1998, Article 1 (OJ L 359, "
             "31.12.1998, p. 1), fixes 1 euro at 6,55957; conversion_rate is that rate, units of this currency per euro.")


def _record(**over):
    """A withdrawn record with every other source set, so only the rate's source decides recheck_date."""
    rec = {"code": "ZZZ", "conversion_rate": 6.55957, "conversion_rate_source": ELI_2866, "note": EURO_NOTE,
           "source_url": "https://example.org/list", "legal_tender_end": "2002-02-17",
           "legal_tender_end_source": "https://example.org/day", "minor_units_source": "https://example.org/unit",
           "recheck_date": None}
    rec.update(over)
    return rec


def _codes(rec, section="withdrawn"):
    reg = {"currencies": {"withdrawn": [rec] if section == "withdrawn" else []},
           "historical_non_iso": [rec] if section == "historical" else []}
    return sorted(e.code for e in validate.validate_recheck_date(reg) + validate.validate_conversion_rate_source(reg))


class TestTheSchema:
    @pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
    def test_the_field_is_a_nullable_url(self, definition):
        prop = SCHEMA["definitions"][definition]["properties"]["conversion_rate_source"]
        assert prop["oneOf"][0] == {"type": "null"}
        assert prop["oneOf"][1]["pattern"] == "^https?://"

    @pytest.mark.parametrize("definition", ["withdrawnCurrency", "historicalNonIsoCurrency"])
    def test_a_null_rate_with_a_source_is_refused_by_the_schema(self, definition):
        import jsonschema
        rule = {"allOf": SCHEMA["definitions"][definition]["allOf"]}
        v = jsonschema.Draft7Validator(rule)
        assert list(v.iter_errors({"conversion_rate": None, "conversion_rate_source": ELI_2866}))
        assert not list(v.iter_errors({"conversion_rate": None, "conversion_rate_source": None}))
        assert not list(v.iter_errors({"conversion_rate": 6.55957, "conversion_rate_source": ELI_2866}))


class TestTheValidatorBothWays:
    def test_a_sourced_rate_passes(self):
        assert _codes(_record()) == []

    def test_a_null_rate_with_a_source_is_refused(self):
        assert _codes(_record(conversion_rate=None)) == ["CONVERSION_RATE_SOURCE_WITHOUT_RATE"]

    def test_a_null_rate_and_a_null_source_is_not_unsourced(self):
        rec = _record(conversion_rate=None, conversion_rate_source=None)
        assert "conversion_rate_source" not in validate.source_fields(rec)
        assert _codes(rec) == []

    def test_a_set_rate_with_a_null_source_needs_a_recheck_date(self):
        rec = _record(conversion_rate_source=None)
        assert "conversion_rate_source" in validate.source_fields(rec)
        assert _codes(rec) == ["NULL_SOURCE_WITHOUT_RECHECK"]
        assert _codes(_record(conversion_rate_source=None, recheck_date=RECHECK)) == []

    def test_a_recheck_date_with_the_rate_sourced_too_is_refused(self):
        assert _codes(_record(recheck_date=RECHECK)) == ["RECHECK_WITHOUT_NULL_SOURCE"]

    def test_historical_records_are_checked(self):
        assert _codes(_record(conversion_rate=None), "historical") == ["CONVERSION_RATE_SOURCE_WITHOUT_RATE"]


class TestTheSourceIsQuoted:
    @pytest.mark.parametrize("url", [ELI_2866, "https://data.europa.eu/eli/reg/1998/2866/oj",
                                     "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:31998R2866",
                                     "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A31998R2866"])
    def test_a_eur_lex_address_of_the_named_regulation_passes(self, url):
        assert _codes(_record(conversion_rate_source=url)) == []

    @pytest.mark.parametrize("note_names, url", [("No 694/2008", "https://eur-lex.europa.eu/eli/reg/2008/694/oj"),
                                                 ("(EU) 2022/1208", "https://eur-lex.europa.eu/eli/reg/2022/1208/oj")])
    def test_each_way_the_journal_writes_a_number(self, note_names, url):
        assert _codes(_record(note=f"Conversion rate: Council Regulation {note_names}, Article 1.",
                              conversion_rate_source=url)) == []

    def test_a_regulation_the_note_does_not_name_is_refused(self):
        url = "https://eur-lex.europa.eu/eli/reg/2008/694/oj"
        assert _codes(_record(conversion_rate_source=url)) == ["CONVERSION_RATE_SOURCE_NOT_QUOTED"]

    def test_a_url_the_record_cites_for_a_quoted_document_passes(self):
        assert _codes(_record(conversion_rate_source="https://example.org/day")) == []
        assert _codes(_record(conversion_rate_source="https://example.org/list")) == []

    def test_a_dated_rate_passage_carries_any_other_url(self):
        # Notes carry no URLs (NOTE_CONTAINS_URL), so a national text is named in a dated passage.
        note = 'Conversion rate (2.0.0 C3): Law No 1/2005, Article 3: "1000 units"; conversion_rate is that ratio.'
        assert _codes(_record(conversion_rate_source="https://bank.example/law", note=note)) == []

    def test_any_other_url_is_refused(self):
        note = "Legal tender until 17 February 2002; the rate is 6,55957 per euro."
        assert _codes(_record(conversion_rate_source="https://example.org/other", note=note)) == [
            "CONVERSION_RATE_SOURCE_NOT_QUOTED"]

    def test_a_note_silent_on_the_rate_is_refused(self):
        rec = _record(conversion_rate_source="https://example.org/day", note="Legal tender until 17 February 2002.")
        assert _codes(rec) == ["CONVERSION_RATE_SOURCE_NOT_QUOTED"]


class TestTheRuleIsWrittenDownAndWired:
    def test_validate_wires_it(self, tmp_path):
        data = copy.deepcopy(REGISTRY)
        rec = data["currencies"]["withdrawn"][0]
        rec["conversion_rate"], rec["conversion_rate_source"] = None, ELI_2866
        path = tmp_path / "iso4217.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        codes = [e.code for e in validate.validate(path, ROOT / "schema.json").errors]
        assert "CONVERSION_RATE_SOURCE_WITHOUT_RATE" in codes and "SCHEMA_VIOLATION" in codes

    def test_the_adr_amendment(self):
        adr = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
        assert "## Amendment (2026-12-15): a source field for the conversion rate" in adr


# --- 05: the exports and the wrappers carry it (owner decision P4) -------------------------------------------------------

class TestTheExportsCarryIt:
    def test_it_is_the_last_column_of_every_export(self):
        import csv
        import pyarrow.parquet as pq
        for name, delim in (("iso4217.csv", ","), ("iso4217.excel.csv", ","), ("iso4217.european.csv", ";"),
                            ("iso4217.tsv", "\t")):
            with open(ROOT / name, encoding="utf-8-sig", newline="") as f:
                header = next(csv.reader(f, delimiter=delim))
            # 2.0.0 C4 appends legal_tender_applicable after it; the pair stays together and in order.
            # 2.0.0 C6 appends succession after them; the three stay together and in order.
            assert header[-4:-1] == ["iso_name", "conversion_rate_source", "legal_tender_applicable"], name
        assert pq.read_schema(ROOT / "iso4217.parquet").names[-4:-1] == ["iso_name", "conversion_rate_source",
                                                                         "legal_tender_applicable"]
        for name in ("iso4217.sql", "iso4217.postgresql.sql", "iso4217.mysql.sql", "iso4217.sqlite.sql"):
            sql = (ROOT / name).read_text(encoding="utf-8")
            assert "conversion_rate, iso_name, conversion_rate_source, legal_tender_applicable, succession) VALUES" in sql, name

    def test_each_export_value_is_the_registrys(self):
        import csv
        with open(ROOT / "iso4217.csv", encoding="utf-8", newline="") as f:
            rows = {r["code"]: r["conversion_rate_source"] for r in csv.DictReader(f)}
        for rec in _records():
            assert rows[rec["code"]] == (rec.get("conversion_rate_source") or ""), rec["code"]

    def test_the_four_wrappers_read_it(self):
        group = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))["adr0018_fields"]
        assert "conversion_rate_source" in group["fields"]
        go = (ROOT / "wrappers" / "go" / "iso4217.go").read_text(encoding="utf-8")
        rs = (ROOT / "wrappers" / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
        assert "ConversionRateSource *string `json:\"conversion_rate_source,omitempty\"`" in go
        assert "pub conversion_rate_source: Option<String>," in rs
        assert "get conversionRateSource()" in (ROOT / "wrappers" / "javascript" / "index.js").read_text(encoding="utf-8")
        assert "def conversion_rate_source(self)" in (ROOT / "wrappers" / "python" / "iso4217.py").read_text(encoding="utf-8")


# --- 06: the conversion-rate sources already quoted (owner decision P4) -------------------------------------------------

ELI = "https://eur-lex.europa.eu/eli/reg/{}/{}/oj"
RATE_SOURCES = {c: ELI.format(1998, 2866) for c in ("ATS", "BEF", "DEM", "ESP", "FIM", "FRF", "IEP", "ITL", "LUF", "NLG",
                                                     "PTE")}
RATE_SOURCES.update({
    "GRD": ELI.format(2000, 1478), "SIT": ELI.format(2006, 1086), "CYP": ELI.format(2007, 1135),
    "MTL": ELI.format(2007, 1134), "SKK": ELI.format(2008, 694), "EEK": ELI.format(2010, 671),
    "LVL": ELI.format(2013, 870), "LTL": ELI.format(2014, 851), "HRK": ELI.format(2022, 1208),
    "BGN": ELI.format(2025, 1409),
    "CUC": "https://latablilla.uo.edu.cu/wp-content/uploads/2020/12/goc-2020-ex73.pdf",  # Resolución 177/2020, TERCERO
    "ANG": "https://www.caribbean-guilder.com/faq",  # "The exchange rate ... is 1:1."
})
# Filled by later patches of this session (batch 3, patch 08); listed here so this section stays exact.
LATER = {"TRL", "MZM", "ZMK", "SLL", "AZM", "RUR", "VEB"}  # AZM: 2.0.0 C4 (P3); RUR, VEB: 2.0.0 C5 (B3)
LATER |= {"GHP", "ZWN"}  # 2.0.0 C6 (decision D2): renamings, a rate of 1 from the amendment that shows the code change
LATER |= {"MGF"}  # 2.0.0 C6 (batch C6): Loi n° 94-004, Article 7, the ariary worth five francs
# 2.0.0 C7 (batch C7): Brazil (BRN a renaming), Argentina (ARL and ARM in historical_non_iso) and Peru; tests/test_c7_sources.py.
LATER |= {"BRB", "BRC", "BRN", "BRE", "BRR", "ARP", "ARA", "ARL", "ARM", "PEI"}
# 2.0.0 C8 (batch C8): Uruguay, Bolivia and Mexico (MXN_OLD in historical_non_iso); tests/test_c8_sources.py.
LATER |= {"UYN", "UYP", "BOP", "MXP", "MXN_OLD"}
# 2.0.0 C10 (owner decision P1): GNS and GNE, the BCRG's book; tests/test_c10_sources.py.
LATER |= {"GNS", "GNE"}
LATER |= {"UAK", "LTT", "LVR", "PLZ"}  # 2.0.0 C10 (batch C10)
LATER |= {"HRD", "MKN"}  # 2.0.0 C11 (batch C11: MKN in historical_non_iso); tests/test_c11_sources.py
LATER |= {"ILP", "ILR", "ISJ", "MTP"}  # 2.0.0 C12 (batch C12: MTP a renaming); tests/test_c12_sources.py
LATER |= {"XEU"}  # 2.0.0 R1 (P3): Council Regulation (EC) No 1103/97; tests/test_r1_sources.py
LATER |= {"GWP", "MLF"}  # 2.0.3 D1: the BCEAO's history of the UMOA, Tome II; tests/test_d1_sources.py
LATER |= {"ECS"}  # 2.0.3 D1: the Congreso Nacional's certified copy of the law; tests/test_d1_sources.py


class TestTheQuotedRateSources:
    def test_every_record_carries_the_key(self):
        assert all("conversion_rate_source" in r for r in _records())

    @pytest.mark.parametrize("code", sorted(RATE_SOURCES))
    def test_each_quoted_source(self, code):
        assert WITHDRAWN[code]["conversion_rate_source"] == RATE_SOURCES[code]

    def test_no_other_rate_is_sourced(self):
        others = {r["code"] for r in _records() if r["conversion_rate_source"] is not None} - set(RATE_SOURCES)
        assert others == LATER

    def test_uss_is_the_one_recheck_date_that_returns(self):
        # Its rate of 1.0 is the registry's reading of a funds code; amendment 158 states no rate.
        uss = WITHDRAWN["USS"]
        assert (uss["conversion_rate"], uss["conversion_rate_source"], uss["recheck_date"]) == (1.0, None, recheck(uss["code"]))

    def test_the_validator_passes_them(self):
        assert validate.validate_conversion_rate_source(REGISTRY) == []
        assert validate.validate_recheck_date(REGISTRY) == []

    def test_provenance_has_the_row(self):
        prov = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
        assert "| `conversion_rate_source` | withdrawn, historical_non_iso |" in prov


# --- 07: batch 3, the last legal-tender day (brief, Part 2, B1 and B2) --------------------------------------------------

BATCH3 = ("ROL", "TRL", "AZM", "MZM", "GHC", "ZMK", "BYR", "MRO", "STD", "SLL")
# S2, List Three (published 2026-01-01): the month, and the code that replaced each (the registry's replaced_by).
LIST_THREE = {"ROL": ("2005-06", "RON"), "TRL": ("2005-12", "TRY"), "AZM": ("2005-12", "AZN"), "MZM": ("2006-06", "MZN"),
              "GHC": ("2008-01", "GHS"), "ZMK": ("2012-12", "ZMW"), "BYR": ("2017-01", "BYN"), "MRO": ("2017-12", "MRU"),
              "STD": ("2017-12", "STN"), "SLL": ("2023-12", "SLE")}
# Days re-sourced in a later session keep their value; their legal-tender passage is dated by that session.
REQUOTED = {"SLL": "C4", "ZMK": "C4"}
RATE_REQUOTED = {"ZMK": "C4"}
DAYS3 = {
    "TRL": ("2005-12-31", "https://www3.tcmb.gov.tr/ytlkampanya/ytlsitedokuman/tcmb/YTLHUKUKIBOYUTDokuman.pdf",
            ["Türk Lirası, 1/1/2006 tarihinden başlamak üzere yasal para niteliğini kaybettiğinden"]),
    "MZM": ("2012-12-31", "https://www.bancomoc.mz/media/uz3lu15c/aviso_3_ggbm_2006.pdf",
            ["perdem o poder liberatório na República de Moçambique",
             "terminaram o seu curso legal aos 31 de Dezembro de 2012", "which the registry reads as the last day"]),
    # 2.0.0 C4 (P2): the National Assembly's page for the Act replaces the laws.africa mirror.
    "ZMK": ("2013-06-30", "https://www.parliament.gov.zm/node/3128",
            ["the existing currency shall continue to be legal tender until the expiry date"]),
    # 2.0.0 C4 (P1): the source is the BSL notice of 10 March 2023; the Act is the second quote, the C3 history stays.
    "SLL": ("2023-12-31", "https://www.six-group.com/dam/download/banking-services/interbank-clearing/en/news/"
                          "public-notice-redenomination-leone.pdf",
            ["ceased to be legal tender effective 31st December, 2023.",
             "the existing currency shall continue to be legal tender until 30th September, 2022",
             "Old Leones shall cease to be Legal Tender in Sierra Leone on 1st January 2024."]),
}


class TestBatchThreeDays:
    def test_the_batch_is_list_threes_rows(self):
        for code, (month, repl) in LIST_THREE.items():
            r = WITHDRAWN[code]
            assert (r["iso_withdrawn"]["text"], r["replaced_by"], r["code_lifetime"]["to"]) == (month, repl, month), code

    @pytest.mark.parametrize("code", sorted(DAYS3))
    def test_each_day_its_source_and_its_quote(self, code):
        day, url, phrases = DAYS3[code]
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == (day, url)
        assert r["note"].startswith(f"Legal tender (2.0.0 {REQUOTED.get(code, 'C3')}): ")
        for phrase in phrases:
            assert phrase in r["note"], phrase

    # AZM left the six in 2.0.0 C4 (P3: Presidential Decree No. 189, tests/test_c4_sources.py).
    @pytest.mark.parametrize("code", sorted(set(BATCH3) - set(DAYS3) - {"AZM"}))
    def test_the_six_without_a_document_stay_null(self, code):
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == (None, None, recheck(r["code"]))


# --- 08: batch 3, the redenomination ratios and minor units (brief, Part 2, B3 and B4) ---------------------------------

RATIOS3 = {
    "TRL": (Decimal("1000000"), DAYS3["TRL"][1], "1 milyon Türk Lirası eşittir 1 Yeni Türk Lirası değişim oranında"),
    "MZM": (Decimal("1000"), "https://bancomoc.mz/media/plzfseox/14_21_tb1_pt_lei_7_2005_taxa-de-conversao-metical-nova-familia.pdf",
            "É fixada em 1000 unidades a taxa de conversão"),
    "ZMK": (Decimal("1000"), DAYS3["ZMK"][1], "so that one thousand Kwacha shall yield a face value of one Kwacha"),
    "SLL": (Decimal("1000"), "https://bsl.gov.sl/Currency%20Redenominaation,%202022-1.pdf",
            "so that one thousand Leones shall yield a face value of one Leone"),
}


class TestBatchThreeRates:
    @pytest.mark.parametrize("code", sorted(RATIOS3))
    def test_each_ratio_equals_the_texts_and_is_quoted(self, code):
        ratio, url, phrase = RATIOS3[code]
        r = WITHDRAWN[code]
        assert Decimal(repr(r["conversion_rate"])) == ratio
        assert r["conversion_rate_source"] == url
        assert f"Conversion rate (2.0.0 {RATE_REQUOTED.get(code, 'C3')}): " in r["note"] and phrase in r["note"]
        assert "Revalued at" not in r["note"]  # the unsourced sentence (and SLL's wrong 2022-01-01) is gone

    @pytest.mark.parametrize("code", BATCH3)
    def test_no_old_subdivision_is_sourced(self, code):
        # B4: no text read in this session states the old currency's subdivision; TRL and BYR keep 0, unconfirmed.
        r = WITHDRAWN[code]
        assert r["minor_units_source"] is None and r["recheck_date"] == recheck(r["code"])
        assert r["minor_units"] == (0 if code in ("TRL", "BYR") else 2)

    @pytest.mark.parametrize("code", sorted(set(BATCH3) - set(RATIOS3) - {"AZM"}))  # AZM: 2.0.0 C4 (P3)
    def test_the_six_others_keep_an_unsourced_rate(self, code):
        assert WITHDRAWN[code]["conversion_rate"] is not None and WITHDRAWN[code]["conversion_rate_source"] is None


# --- 09: the docs record batch 3 and the sourcing progress --------------------------------------------------------------

class TestTheDocsStateTheProgress:
    README = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_the_rate_source_counts_are_the_registrys(self):
        recs = _records()
        rated = [r for r in recs if r["conversion_rate"] is not None]
        sourced = [r for r in rated if r["conversion_rate_source"] is not None]
        # 2.0.0 R1 (D3): the generated table.
        assert (f"| Rate sourced (`conversion_rate_source`) | {len(sourced)} of the {len(rated)} records with a rate; "
                f"the other {len(rated) - len(sourced)} keep a `recheck_date` |") in self.README
        done = [r for r in recs if r["recheck_date"] is None]
        assert f"| Every source set (`recheck_date` null) | {len(done)} of the {len(recs)} |" in self.README

    def test_batch_three_is_named(self):
        assert "Batch 3 (the ten 2005-2023 redenominations: ROL, TRL, AZM, MZM, GHC, ZMK, BYR, MRO, STD, SLL)" in SOURCING_LOG
        assert "since 2.0.0 C3 four of the ten 2005-2023 redenominations: TRL, MZM, ZMK, SLL" in SOURCING_LOG

    def test_contributing_names_the_field(self):
        assert "`conversion_rate_source` (since 2.0.0 C3)" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
