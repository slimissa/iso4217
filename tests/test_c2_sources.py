"""
2.0.0 session C2: "Pinned, quoted, and said once."

One section per patch (patch 01, the toolchain pins, is tests/test_ci_toolchain_pins.py):

  02  recheck_date means "at least one source field of this record is still null" (owner decision P1, ADR 0018
      amendment of 2026-12-13), checked both ways on the data and by tools/validate.py.
  03  MCF: conversion_rate null (owner decision P2); 2866/98 has no line for Monaco and the 6.55957 was derived.
  04  IEP, ITL, LUF, BEF, GRD: the C1 quotes re-read in the documents (owner decision P3); no value changes, each note
      now names the page or section, and LUF quotes both Luxembourg statements.
  05  The 2007-2026 euro adopters (SIT, CYP, MTL, SKK, EEK, LVL, LTL, HRK, BGN): the last legal-tender day, each from
      the ECB or, for HRK, the Narodne novine; each note quotes it.
  06  Their conversion rates: each equals Article 1 of the Council Regulation that fixed it; no value changes.
  07  Their minor units: sourced for SIT, CYP, SKK, LTL, HRK and BGN (recheck_date clears); MTL, EEK, LVL keep theirs.
  08  README and PROVENANCE record batch 2, the recheck rule and the progress.
  09  Guards the C2 mutants (tests/test_v200_mutations.py) need: the ADR amendment, the schema text, validate() wiring.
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

sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)


def _records():
    return list(WITHDRAWN.values()) + list(HISTORICAL.values())


# --- 02: recheck_date covers every unsourced field (owner decision P1) -------------------------------------------------

class TestTheRecheckRule:
    def test_every_record_with_a_recheck_date_has_a_null_source_field(self):
        for r in _records():
            if r["recheck_date"] is not None:
                assert any(r[k] is None for k in validate.source_fields(r)), r["code"]

    def test_every_record_whose_source_fields_are_all_set_has_no_recheck_date(self):
        for r in _records():
            if all(r[k] is not None for k in validate.source_fields(r)):
                assert r["recheck_date"] is None, r["code"]

    def test_every_recheck_date_is_the_batches_deadline(self):
        # 2.0.0 R1 (decision D1): two deadlines now, each record's by what blocks it (tests/recheck_reasons.py).
        # 2.0.3 D1 (decision D2): a record re-checked after a dated attempt waits until 2027-12-31 (tests/test_d1_sources.py).
        assert {r["recheck_date"] for r in _records()} - {None} == {"2027-12-31", "2028-06-30"}  # 2.0.3 D1: none left at 2027-06-30
        assert all(r["recheck_date"] == recheck(r["code"]) for r in _records() if r["recheck_date"] is not None)

    def test_the_source_fields_are_the_three_kinds(self):
        seen = set()
        for r in _records():
            seen |= set(validate.source_fields(r))
        # 2.0.0 C3 (owner decision P4): conversion_rate_source joins them where the rate is set.
        assert seen == {"legal_tender_end_source", "minor_units_source", "numeric_source", "conversion_rate_source"}

    def test_a_null_numeric_source_alone_keeps_a_recheck_date(self):
        # XFO and XRE: numeric kept, unsourced (C0, O4); their day is null too.
        for code in ("XFO", "XRE"):
            r = WITHDRAWN[code]
            assert r["numeric_source"] is None and r["recheck_date"] == recheck(r["code"]), code

    def test_the_validator_passes_the_registry(self):
        assert validate.validate_recheck_date(REGISTRY) == []


class TestTheValidatorBothWays:
    def _with(self, code, **changes):
        data = copy.deepcopy(REGISTRY)
        rec = next(r for r in data["currencies"]["withdrawn"] if r["code"] == code)
        rec.update(changes)
        return [e.code for e in validate.validate_recheck_date(data)]

    def test_a_recheck_date_with_every_source_set_is_refused(self):
        # 2.0.0 C3: IEP, not USS, whose rate has no source since owner decision P4.
        assert self._with("IEP", recheck_date=RECHECK) == ["RECHECK_WITHOUT_NULL_SOURCE"]

    def test_a_null_source_with_no_recheck_date_is_refused(self):
        assert self._with("CUC", recheck_date=None) == ["NULL_SOURCE_WITHOUT_RECHECK"]

    def test_a_null_numeric_source_counts(self):
        # XFU: day null, so make it fully sourced except the numeric source.
        codes = self._with("XFU", legal_tender_end="2013-11-30", legal_tender_end_source="https://example.org/a",
                           numeric_source=None, recheck_date=None)
        assert codes == ["NULL_SOURCE_WITHOUT_RECHECK"]

    def test_historical_records_are_checked(self):
        data = copy.deepcopy(REGISTRY)
        data["historical_non_iso"][0]["recheck_date"] = None
        assert [e.code for e in validate.validate_recheck_date(data)] == ["NULL_SOURCE_WITHOUT_RECHECK"]

    # 2.0.0 C3 (owner decision P4): USS left this list (its rate of 1.0 has no quoted source); C2's six joined it.
    @pytest.mark.parametrize("code", ["IEP", "NLG", "SIT", "CYP", "SKK", "LTL", "HRK", "BGN"])
    def test_the_three_fully_sourced_records(self, code):
        r = WITHDRAWN[code]
        assert all(r[k] is not None for k in validate.source_fields(r)) and r["recheck_date"] is None

    def test_uss_waits_for_its_rates_source(self):
        r = WITHDRAWN["USS"]
        assert [k for k in validate.source_fields(r) if r[k] is None] == ["conversion_rate_source"]
        assert r["recheck_date"] == recheck(r["code"])


# --- 03: MCF has no sourced conversion rate (owner decision P2) -------------------------------------------------------

class TestMonaco:
    MCF = HISTORICAL["MCF"]

    def test_the_rate_is_null(self):
        assert self.MCF["conversion_rate"] is None

    def test_the_note_no_longer_credits_2866_98_with_a_monaco_rate(self):
        note = self.MCF["note"]
        assert "per ECB Council Regulation" not in note
        assert "Article 1, has no line for Monaco" in note and "conversion_rate is null" in note

    def test_the_rest_of_the_record_is_unchanged(self):
        # P2 changes the rate and the note only; the day stays unsourced (C1) and the replacement stays EUR.
        assert (self.MCF["replaced_by"], self.MCF["legal_tender_end"], self.MCF["recheck_date"]) == ("EUR", None, recheck(self.MCF["code"]))
        assert self.MCF["minor_units"] == 2 and self.MCF["numeric"] == "250"

    def test_the_exports_carry_the_null(self):
        import csv
        with open(ROOT / "iso4217.csv", encoding="utf-8", newline="") as fh:
            row = next(r for r in csv.DictReader(fh) if r["code"] == "MCF")
        assert row["conversion_rate"] == ""

    def test_the_fixture_carries_the_null(self):
        fixture = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))
        rec = next(r for r in fixture["adr0018_fields"]["records"] if r["code"] == "MCF")
        assert rec["fields"]["conversion_rate"] is None


# --- 04: the C1 quotes, re-read in the documents themselves (owner decision P3) --------------------------------------

ECB_SPEECH = "https://www.ecb.europa.eu/press/key/date/2002/html/sp020228.en.html"
RECHECKED = {
    # code: (legal_tender_end kept, source kept, what the C2 passage must say)
    "IEP": ("2002-02-09",
            "https://centralbank.ie/docs/default-source/consumer-hub-library/the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2",
            ["section 1 of the bulletin (p. 89)", "(p. 108)", '"the day immediately following"',
             "9 February 2002 is the last day of legal tender, not the first day without."]),
    "ITL": ("2002-02-28", "https://www.bancaditalia.it/servizi-cittadino/servizi/cambio-banconote/cambio-lira-euro/",
            ['section "Quadro giuridico"', '"At midnight tonight, the 12 national currencies of the euro area will cease '
             'to be legal tender."']),
    "LUF": ("2002-02-28", "https://www.bcl.lu/en/publications/bulletins_bcl/Bull_2001_2/Bulletin_2001_2_chap_4.pdf",
            ["p. 130, section 4.1", "le franc luxembourgeois n'aura plus de cours légal", "keeps the central bank's day"]),
    "BEF": ("2002-02-28", ECB_SPEECH, ["the speech's third paragraph", "the ECB stays the source"]),
    "GRD": ("2002-02-28", ECB_SPEECH, ["the speech's third paragraph", "the ECB stays the source"]),
}


class TestTheC1QuotesRechecked:
    @pytest.mark.parametrize("code", sorted(RECHECKED))
    def test_no_value_changes(self, code):
        day, url, _ = RECHECKED[code]
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == (day, url)

    @pytest.mark.parametrize("code", sorted(RECHECKED))
    def test_the_note_names_where_the_quote_is(self, code):
        note = WITHDRAWN[code]["note"]
        assert note.startswith("Legal tender (2.0.0 C1): ")
        k = note.index("Checked against the document")
        assert k < note.index("Conversion rate (2.0.0 C1)")
        for phrase in RECHECKED[code][2]:
            assert phrase in note, (code, phrase)

    def test_luxembourgs_two_statements_are_both_quoted(self):
        note = WITHDRAWN["LUF"]["note"]
        assert "A partir du 1er mars, seuls les billets et pièces en euros auront cours légal" in note  # the BCL
        assert "A partir du 28 février 2002, le franc luxembourgeois n'aura plus de cours légal" in note  # the government

    def test_only_the_five_gained_a_c2_passage(self):
        with_passage = {c for c, r in WITHDRAWN.items() if "(2.0.0 C2)" in (r.get("note") or "")
                        and "Checked against the document" in r["note"]}
        assert with_passage == set(RECHECKED)


# --- 05: the last legal-tender day of the 2007-2026 euro adopters (brief, Part 2, B1 and B2) --------------------------

ECB_CO = "https://www.ecb.europa.eu/euro/changeover/{}/html/index.en.html"
ADOPTERS = {
    # code: (legal_tender_end, legal_tender_end_source, a phrase of the quoted text the note carries)
    "SIT": ("2007-01-14", ECB_CO.format("slovenia"), "14 January 2007: Last day on which tolar banknotes and coins were legal tender"),
    "CYP": ("2008-01-31", ECB_CO.format("cyprus"), "31 January 2008: Last day on which Cyprus pound banknotes and coins will be legal tender"),
    "MTL": ("2008-01-31", ECB_CO.format("malta"), "31 January 2008: Last day on which Maltese lira banknotes and coins will be legal tender"),
    "SKK": ("2009-01-16", ECB_CO.format("slovakia"), "16 January 2009: Last day on which Slovak koruna banknotes and coins will be legal tender"),
    "EEK": ("2011-01-14", ECB_CO.format("estonia"), "The kroon will cease to be legal tender from 15 January 2011."),
    "LVL": ("2014-01-14", ECB_CO.format("latvia"), "the lats ceased to be legal tender on 15 January 2014."),
    # 2.0.0 C3 (P3): the source is now the national law, Article 26(1); the ECB line stays in the note as a second quote.
    "LTL": ("2015-01-15", "https://e-seimas.lrs.lt/rs/legalact/TAD/c0c22033d44011e39bf688e133d06adf",
            "16/01/2015: Euro banknotes and coins become sole legal tender."),
    "HRK": ("2023-01-14", "https://narodne-novine.nn.hr/clanci/sluzbeni/2022_07_85_1302.html",
            "do 14. siječnja 2023. u 24:00 sata."),
    "BGN": ("2026-01-31", ECB_CO.format("bulgaria"), "1 February 2026: Euro banknotes and coins become the sole legal tender."),
}
LIST_THREE_MONTH = {"SIT": "2007-01", "CYP": "2008-01", "MTL": "2008-01", "SKK": "2009-01", "EEK": "2011-01",
                    "LVL": "2014-01", "LTL": "2014-12", "HRK": "2023-01", "BGN": "2026-01"}


class TestTheLaterAdoptersDays:
    def test_the_batch_is_list_threes_rows(self):
        # Brief, Part 2: verify against S2 first. iso_withdrawn is List Three's latest WthdrwlDt (HRK has two rows,
        # 2015-06 and 2023-01; the latest is kept), and each is replaced by EUR.
        for code, month in LIST_THREE_MONTH.items():
            r = WITHDRAWN[code]
            assert (r["iso_withdrawn"]["text"], r["replaced_by"]) == (month, "EUR"), code
        assert [e["text"] for e in WITHDRAWN["HRK"]["iso_entries"]] == ["2015-06", "2023-01"]

    @pytest.mark.parametrize("code", sorted(ADOPTERS))
    def test_each_day_and_source(self, code):
        day, url, _ = ADOPTERS[code]
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == (day, url)

    @pytest.mark.parametrize("code", sorted(ADOPTERS))
    def test_each_note_quotes_its_source(self, code):
        note = WITHDRAWN[code]["note"]
        assert note.startswith("Legal tender (2.0.0 C2): "), code
        assert ADOPTERS[code][2] in note, code

    def test_no_day_is_list_threes_month_end_or_the_changeover_day(self):
        # ADR 0018 rule 2: a month is not a day. BGN's old 2026-01-01 was the changeover day, not the last day.
        for code, (day, _u, _q) in ADOPTERS.items():
            assert not day.endswith("-01-01"), code
        assert WITHDRAWN["BGN"]["legal_tender_end"] == "2026-01-31"

    def test_each_day_is_the_end_of_the_dual_circulation(self):
        # Two weeks or so for most, a month for Cyprus, Malta and Bulgaria (brief B1: the legal tender's end by law,
        # not the end of exchange at banks).
        lengths = {"SIT": 14, "CYP": 31, "MTL": 31, "SKK": 16, "EEK": 14, "LVL": 14, "LTL": 15, "HRK": 14, "BGN": 31}
        for code, n in lengths.items():
            assert ADOPTERS[code][0].endswith(f"-01-{n:02d}"), code
            assert WITHDRAWN[code]["legal_tender_end"].endswith(f"-01-{n:02d}"), code  # patch 09: the registry too

    def test_no_source_is_iso_org_or_an_aggregator(self):
        for code, (_d, url, _q) in ADOPTERS.items():
            assert "iso.org" not in url and "wikipedia" not in url, code
            src = WITHDRAWN[code]["legal_tender_end_source"]  # patch 09: the registry too
            assert "iso.org" not in src and "wikipedia" not in src, code


# --- 06: their conversion rates, from the Council Regulation that fixed each (brief, Part 2, B3) ----------------------

from decimal import Decimal  # noqa: E402

REGULATIONS = {
    # code: (regulation as cited, OJ reference, the rate as the regulation prints it)
    "SIT": ("Council Regulation (EC) No 1086/2006 of 11 July 2006", "OJ L 195, 15.7.2006, p. 1", "239,640"),
    "CYP": ("Council Regulation (EC) No 1135/2007 of 10 July 2007", "OJ L 256, 2.10.2007, p. 2", "0,585274"),
    "MTL": ("Council Regulation (EC) No 1134/2007 of 10 July 2007", "OJ L 256, 2.10.2007, p. 1", "0,429300"),
    "SKK": ("Council Regulation (EC) No 694/2008 of 8 July 2008", "OJ L 195, 24.7.2008, p. 3", "30,1260"),  # C3: page
    "EEK": ("Council Regulation (EU) No 671/2010 of 13 July 2010", "OJ L 196, 28.7.2010, p. 4", "15,6466"),
    "LVL": ("Council Regulation (EU) No 870/2013 of 9 July 2013", "OJ L 243, 12.9.2013, p. 1", "0,702804"),
    "LTL": ("Council Regulation (EU) No 851/2014 of 23 July 2014", "OJ L 233, 6.8.2014, p. 21", "3,45280"),
    "HRK": ("Council Regulation (EU) 2022/1208 of 12 July 2022", "OJ L 187, 14.7.2022, p. 18", "7,53450"),  # C3: page
    "BGN": ("Council Regulation (EU) 2025/1409 of 8 July 2025", "OJ L, 2025/1409, 14.7.2025", "1,95583"),
}


class TestTheLaterAdoptersRates:
    @pytest.mark.parametrize("code", sorted(REGULATIONS))
    def test_each_rate_is_the_regulations_exactly(self, code):
        printed = REGULATIONS[code][2]
        assert Decimal(repr(WITHDRAWN[code]["conversion_rate"])) == Decimal(printed.replace(",", "."))

    @pytest.mark.parametrize("code", sorted(REGULATIONS))
    def test_each_note_cites_the_regulation(self, code):
        reg, oj, printed = REGULATIONS[code]
        note = WITHDRAWN[code]["note"]
        assert f"Conversion rate (2.0.0 C2): {reg} ({oj})" in note
        tail = note.split("Conversion rate (2.0.0 C2): ", 1)[1]
        assert printed in tail or printed.replace(",", ".") in tail  # SKK quotes the ECB's "30.1260"
        assert "units of this currency per euro." in note
        assert "ECB Council Regulation" not in note

    def test_the_rate_comes_after_the_day(self):
        for code in REGULATIONS:
            note = WITHDRAWN[code]["note"]
            assert note.index("Legal tender (2.0.0 C2)") < note.index("Conversion rate (2.0.0 C2)"), code

    def test_two_regulations_were_cited_through_national_texts(self):
        # SKK and HRK: C2 named the regulation from national texts and said its OJ text was not read. 2.0.0 C3 (P2) read
        # it (the maintainer's S4 and S5): no note says "not read" any more; tests/test_c3_sources.py holds the quotes.
        for code in ("SKK", "HRK"):
            assert "not read" not in WITHDRAWN[code]["note"], code
            assert "(read in the Official Journal in 2.0.0 C3)" in WITHDRAWN[code]["note"], code


# --- 07: their minor units, where the issuer or its gazette states the subdivision (brief, Part 2, B4) ----------------

MINOR_UNIT_SOURCES = {
    "SIT": ("https://www.bsi.si/en/cash/the-story-of-the-tolar", "the tolar, which was divided into 100 stotins."),
    "CYP": ("https://www.centralbank.cy/en/banknotes-and-coins/cyprus-pound",
            "the Cyprus pound became denominated into 100 cent."),
    "SKK": ("https://nbs.sk/en/banknotes-and-coins/slovak-currency/", "The Slovak crown is divided into 100 hellers"),
    "LTL": ("https://e-seimas.lrs.lt/rs/legalact/TAD/TAIS.5512/", "yra litas, kurį sudaro 100 centų."),
    "HRK": ("https://narodne-novine.nn.hr/clanci/sluzbeni/1994_05_37_682.html", "lipu - stoti dio kune"),
    "BGN": ("https://www.bnb.bg/bnbweb/groups/public/documents/bnb_download/newbnblaw_a2_bg.pdf",
            "е левът, разделен на 100 стотинки."),
}
NOT_FOUND = {"MTL", "EEK", "LVL"}


class TestTheLaterAdoptersMinorUnits:
    @pytest.mark.parametrize("code", sorted(MINOR_UNIT_SOURCES))
    def test_six_are_sourced_and_their_recheck_date_clears(self, code):
        url, phrase = MINOR_UNIT_SOURCES[code]
        r = WITHDRAWN[code]
        assert (r["minor_units"], r["minor_units_source"], r["recheck_date"]) == (2, url, None)
        assert "Minor unit (2.0.0 C2): " in r["note"] and phrase in r["note"]

    @pytest.mark.parametrize("code", sorted(NOT_FOUND))
    def test_three_stay_unsourced_with_their_recheck_date(self, code):
        r = WITHDRAWN[code]
        assert (r["minor_units_source"], r["recheck_date"]) == (None, recheck(r["code"]))
        assert r["legal_tender_end"] is not None  # their day is sourced (05)
        assert "Minor unit (2.0.0 C2)" not in r["note"]

    def test_the_batch_is_split_exactly(self):
        assert set(MINOR_UNIT_SOURCES) | NOT_FOUND == set(ADOPTERS)
        assert not set(MINOR_UNIT_SOURCES) & NOT_FOUND


# --- 08: the docs record batch 2 -------------------------------------------------------------------------------------

README = (ROOT / "README.md").read_text(encoding="utf-8")
PROVENANCE = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")


class TestTheDocsRecordBatchTwo:
    def _mus(self):
        recs = _records()
        return sum(1 for r in recs if r["minor_units_source"]), len(recs)

    def test_the_minor_unit_counts_add_up(self):
        mus, n = self._mus()
        assert f"Set on {mus} of the {n} records" in README and f"null on {n - mus}." in README
        assert f"null on the other {n - mus};" in PROVENANCE

    def test_the_progress_names_the_nine(self):
        assert "since 2.0.0 C2 the nine later euro adopters: SIT, CYP, MTL, SKK, EEK, LVL, LTL, HRK, BGN" in SOURCING_LOG
        # 2.0.0 C3: 28 since batch 3 (four of the ten redenominations).
        # 2.0.0 C4: AZM in, USS out (a funds code, owner decision A); "the nine later euro adopters" in PROVENANCE.
        # 2.0.0 C5: RUR in (the Bank of Russia's Annual Report 1998).
        # The legal_tender_end row's count; the conversion_rate_source row happens to say 28 too.
        # 2.0.0 C6: + TMM (decision D1), and CUC's source named.
        assert "left the field). Sourced on 36 records: CUC (since 2.0.0 C6 from Decreto-Ley 37/2021" in PROVENANCE  # C10: + 4; R1: + ISJ; 2.0.3 D1: + MLF

    def test_the_recheck_rule_is_stated_as_decided(self):
        assert "set while any source field of the record" in README
        assert "ADR 0018 (amended 2026-12-13, owner decision P1)" in PROVENANCE

    def test_the_rates_are_held_to_their_regulations(self):
        assert "`tests/test_c2_sources.py` the nine later adopters' rates" in PROVENANCE
        assert "MCF since 2.0.0 C2" in PROVENANCE


# --- 09: guards the C2 mutants need (patch 09) ------------------------------------------------------------------------

class TestTheRecheckRuleIsWrittenDownAndWired:
    def test_the_adr_amendment_is_dated(self):
        adr = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
        assert "## Amendment (2026-12-13): what `recheck_date` waits for" in adr
        assert "decided by the owner on 2026-12-13 (decision P1" in adr

    def test_the_schema_states_it(self):
        schema = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
        desc = schema["definitions"]["withdrawnCurrency"]["properties"]["recheck_date"]["description"]
        assert "at least one source field of this record is still null" in desc and "both ways" in desc

    def test_validate_wires_it(self, tmp_path):
        data = copy.deepcopy(REGISTRY)
        next(r for r in data["currencies"]["withdrawn"] if r["code"] == "IEP")["recheck_date"] = RECHECK  # C3: IEP
        path = tmp_path / "iso4217.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        result = validate.validate(path, ROOT / "schema.json")
        assert "RECHECK_WITHOUT_NULL_SOURCE" in [e.code for e in result.errors]
