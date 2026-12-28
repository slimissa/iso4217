"""2.0.0 session C7: "one chain, every link sourced". Brazil (BRB, BRC, BRN, BRE, BRR), Argentina (ARP, ARA, ARY, and in
historical_non_iso ARL and ARM) and Peru (PES, PEH, PEI), plus CUC's article numbers. Every value C7 sets, keeps or
removes, held to the text that states it (SPEC.md of the C7 patch set lists the documents and URLs).

  01  CUC: Decreto-Ley 37/2021 cites Artículo 3.2 of Decreto-Ley 17; the note gives both decrees' numbers as printed.
  02  Brazil: no last day (a term, the central bank's dates, or "até D"); each note says what was read.
  03  Argentina and Peru: no last day (an undefined per-denomination column; the central bank's dates); PEI's minor unit
      left for an owner decision.
  04  Successors, rates and succession: nine replacements with the quoted ratio, BRN a renaming, ARY's and PEH's
      successors nulled, ARP's minor unit sourced.
  05  The notes open with List Three's facts; the unsourced openings are quoted, not stated.
  06  The README and PROVENANCE record C7.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SOURCING_LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")  # 2.0.0 R1 (D3): the README's narrative, moved
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)

REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {c["code"]: c for c in REGISTRY["historical_non_iso"]}
ACTIVE = {c["code"]: c for c in REGISTRY["currencies"]["active"]}
ALL = {**WITHDRAWN, **HISTORICAL}
BATCH = ["BRB", "BRC", "BRN", "BRE", "BRR", "ARP", "ARA", "ARY", "PES", "PEH", "PEI", "ARL", "ARM"]
RECHECK = "2027-06-30"

DL2284 = "https://www.planalto.gov.br/ccivil_03/decreto-lei/del2284.htm"
RES1565 = "https://www.bcb.gov.br/pre/normativos/res/1989/pdf/res_1565_v2_l.pdf"
RES1689 = "https://www.bcb.gov.br/pre/normativos/res/1990/pdf/res_1689_v2_l.pdf"
RES2010 = "https://normativos.bcb.gov.br/Lists/Normativos/Attachments/43582/Res_2010_v2_L.pdf"
BCBHIST = "https://www.bcb.gov.br/ingles/museu-espacos/refmone-i.asp?frame=1"
BCRA = "https://www.bcra.gob.ar/billetes-y-monedas-emisiones-anteriores/"
L22707 = "https://www.argentina.gob.ar/normativa/nacional/norma-266066/texto"
D2128 = "https://www.argentina.gob.ar/normativa/nacional/decreto-2128-1991-7384/texto"
BCRP91 = "https://www.bcrp.gob.pe/docs/Transparencia/Normas-Legales/regulaciones/comunicado-18-IV-91.pdf"
BCRP_BOOK = "https://www.bcrp.gob.pe/docs/Publicaciones/libros/billetes-emitidos/billetes-emitidos-por-el-bcrp-4.pdf"


def _codes(registry, check):
    return sorted({e.code for e in check(registry)})


def _with(code, **fields):
    doc = copy.deepcopy(REGISTRY)
    for rec in doc["currencies"]["withdrawn"] + doc["historical_non_iso"]:
        if rec["code"] == code:
            rec.update(fields)
    return doc


# --- 01: CUC, the decree articles as printed ------------------------------------------------------------------------------

class TestCucArticles:
    NOTE = WITHDRAWN["CUC"]["note"]

    def test_the_2021_decree_cites_article_3_2(self):
        assert 'the 180-day term of "Artículo 3.2 del Decreto-Ley 17" has run out' in self.NOTE

    def test_the_2020_decree_numbers_as_printed(self):
        assert 'prints its Artículo 2 as "Artículo 2.1." followed by paragraphs "2." and "3.", cited here as 2.2 and 2.3' \
            in self.NOTE
        assert 'and its Artículo 3 as "Artículo 3.1." followed by "2."' in self.NOTE
        assert "so they do not contradict each other" in self.NOTE

    def test_the_mirror_is_said(self):
        assert "Decreto-Ley 17 was read only on that mirror: the Gaceta answers 403 to its URL." in self.NOTE
        assert "read through a fetch tool's stored copy" in self.NOTE

    def test_the_day_and_the_chain_stay(self):
        r = WITHDRAWN["CUC"]
        assert (r["legal_tender_end"], r["succession"], r["replaced_by"]) == ("2021-06-30", "replacement", "CUP")
        assert r["legal_tender_end_source"].endswith("/goc-2021-ex51.pdf")


# --- 02: Brazil, no last day ----------------------------------------------------------------------------------------------

class TestBrazilDays:
    @pytest.mark.parametrize("code", ["BRB", "BRC", "BRN", "BRE", "BRR"])
    def test_no_day_and_the_reason_in_the_note(self, code):
        r = WITHDRAWN[code]
        assert r["legal_tender_end"] is None and r["recheck_date"] == recheck(r["code"])
        assert "Legal tender (2.0.0 C7): " in r["note"]

    def test_brb_a_term_of_twelve_months_both_readings(self):
        note = WITHDRAWN["BRB"]["note"]
        assert '"No prazo de doze meses, a partir da vigência deste decreto-lei, os cruzeiros perderão o valor ' \
               'liberatório"' in note
        assert "either the day before the anniversary of the decree's entry into force or the anniversary itself" in note
        assert "lets the Conselho Monetário Nacional extend that term" in note

    def test_brr_until_15_september_both_readings(self):
        note = WITHDRAWN["BRR"]["note"]
        assert "permanecem em circulação como meios de pagamento até 15.09.94." in note
        assert "may name the last day (15 September 1994) or the first day without (last day 14 September)" in note
        assert "speaks of means of payment, not of curso legal" in note

    def test_brn_and_bre_leave_the_dates_to_the_central_bank(self):
        assert "nos prazos estabelecidos pelo Banco Central do Brasil" in WITHDRAWN["BRN"]["note"]
        assert '"permanecem circulando normalmente"' in WITHDRAWN["BRE"]["note"]


# --- 03: Argentina and Peru, no last day --------------------------------------------------------------------------------

class TestArgentinaPeruDays:
    @pytest.mark.parametrize("code", ["ARP", "ARA", "ARL", "ARM", "PEI", "ARY", "PES", "PEH"])
    def test_no_day(self, code):
        r = ALL[code]
        assert (r["legal_tender_end"], r["recheck_date"]) == (None, recheck(r["code"]))

    @pytest.mark.parametrize("code", ["ARP", "ARA", "ARM"])
    def test_the_bcra_column_is_undefined(self, code):
        note = ALL[code]["note"]
        assert "Legal tender (2.0.0 C7): " in note and "would be derived from" in note

    def test_ley_22707_leaves_the_end_to_the_bank(self):
        note = HISTORICAL["ARL"]["note"]
        assert '"hasta tanto se disponga su oportuno canje por el Banco Central de la República Argentina"' in note
        assert '"en el plazo y forma que este último determinase"' in note

    def test_the_inti_until_the_issuer_withdraws_it(self):
        note = WITHDRAWN["PEI"]["note"]
        assert '"hasta que el instituto emisor disponga su retiro"' in note

    def test_pei_minor_unit_decided_by_the_owner(self):
        # 2.0.0 C8 (owner decision P3): C7 left 0 for an owner; the owner chose the BCRP book's 100 céntimos.
        r = WITHDRAWN["PEI"]
        assert (r["minor_units"], r["minor_units_source"]) == (2, BCRP_BOOK)
        assert '"Divisible en 100 céntimos", so minor_units is 2' in r["note"]


# --- 04: successors, rates and succession -----------------------------------------------------------------------------

REPLACEMENTS = {  # code: (replaced_by, rate, source, a quotation the note carries)
    "BRB": ("BRC", 1000.0, DL2284, '"seu valor paritário será de mil cruzeiros por um cruzado."'),
    "BRC": ("BRN", 1000.0, RES1565, 'equivalente a Cz$ 1.000,00 (mil cruzados)'),
    "BRE": ("BRR", 1000.0, RES2010, 'que circulará com equivalência a cr$1.000,00 (mil cruzeiros)'),
    "BRR": ("BRL", 2750.0, BCBHIST, '"CR$ 2.750 = R$ 1"'),
    "ARP": ("ARA", 1000.0, BCRA, '"fue de 1 A = 1000 $a"'),
    "ARA": ("ARS", 10000.0, D2128, '"Establécese la paridad de UN PESO ($1) equivalente a DIEZ MIL AUSTRALES (A 10.000)."'),
    "PEI": ("PEN", 1000000.0, BCRP91, '"equivalente a un millón de intis"'),
    "ARL": ("ARP", 10000.0, L22707, "equivalente a diez mil (10.000) pesos (ley 18.188)"),
    "ARM": ("ARL", 100.0, BCRA, '"1 $Ley = 100 m$n"'),
}


class TestSuccessorsAndRates:
    @pytest.mark.parametrize("code", sorted(REPLACEMENTS))
    def test_each_replacement_has_its_quoted_ratio(self, code):
        r = ALL[code]
        succ, rate, src, quote = REPLACEMENTS[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            (succ, rate, src, "replacement")
        assert "Conversion rate (2.0.0 C7): " in r["note"] and quote in r["note"]

    def test_brn_is_a_renaming_of_bre(self):
        r = WITHDRAWN["BRN"]
        assert (r["succession"], r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"],
                r["legal_tender_end"], r["legal_tender_end_source"]) == ("renaming", "BRE", 1.0, RES1689, None, RES1689)
        assert 'Renamed (2.0.0 C7): Lei 8.024 of 1990, art. 1: "Passa a denominar-se cruzeiro a moeda nacional"' in r["note"]
        assert '"Permanecem possuindo poder liberatório e curso legal:"' in r["note"]
        assert "The notes were not exchanged: they carried on as cruzeiros." in r["note"]

    def test_brn_without_its_passage_is_refused(self):
        note = WITHDRAWN["BRN"]["note"].replace("Renamed (2.0.0 C7): ", "")
        assert "RENAMING_NOT_QUOTED" in _codes(_with("BRN", note=note), validate.validate_succession)

    @pytest.mark.parametrize("code, former", [("ARY", "ARP")])  # PEH: 2.0.0 C9 (P2), the test below
    def test_the_successors_that_did_not_fit_are_null(self, code, former):
        r = WITHDRAWN[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            (None, None, None, None)
        assert f"until C7 this record read replaced_by {former}" in r["note"]
        assert "replaced_by is null and conversion_rate is null" in r["note"]

    def test_peh_has_the_inti_again_as_pes(self):
        # 2.0.0 C9 (owner decision P2): C7's null for PEH was withdrawn; PES and PEH share one story.
        for code in ("PES", "PEH"):
            r = WITHDRAWN[code]
            assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
                ("PEI", 1000.0, None, None)

    def test_pes_keeps_the_inti_unsourced(self):
        r = WITHDRAWN["PES"]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            ("PEI", 1000.0, None, None)

    def test_arp_minor_unit_from_ley_22707(self):
        r = WITHDRAWN["ARP"]
        assert (r["minor_units"], r["minor_units_source"]) == (2, L22707)
        assert "\"La centésima parte del peso argentino se denominará 'centavo'\"" in r["note"]

    @pytest.mark.parametrize("code", BATCH)
    def test_a_successor_existed_when_the_code_ended(self, code):
        r = ALL[code]
        succ = r["replaced_by"]
        if succ is None:
            return
        if succ in ACTIVE:
            return
        ended = r["code_lifetime"]["to"][:7]
        assert ALL[succ]["code_lifetime"]["to"][:7] >= ended, (code, succ)

    def test_no_loop_in_the_three_chains(self):
        for start in ("BRB", "ARM", "PES"):
            seen, c = [], start
            while c in ALL and ALL[c]["replaced_by"]:
                assert c not in seen, seen
                seen.append(c)
                c = ALL[c]["replaced_by"]
            assert c in ACTIVE, (start, seen, c)

    def test_the_validator_passes_them(self):
        for check in (validate.validate_succession, validate.validate_conversion_rate_source,
                      validate.validate_recheck_date):
            assert [e for e in check(REGISTRY) if e.severity == "error"] == []


# --- 05: the notes, without unsourced claims ----------------------------------------------------------------------------

class TestNotesWithoutUnsourcedClaims:
    @pytest.mark.parametrize("code", BATCH)
    def test_no_unsourced_opening_is_stated(self, code):
        stated = ALL[code]["note"].split("Until 2.0.0 C7 this note began")[0]
        assert "Revalued at" not in stated and "Alternative ISO 4217 code" not in stated
        assert "Withdrawn alongside" not in stated

    @pytest.mark.parametrize("code", sorted(set(BATCH) - {"ARL", "ARM"}))
    def test_each_withdrawn_note_opens_with_list_three(self, code):
        r = WITHDRAWN[code]
        assert r["note"].startswith(f'ISO List Three (SIX, published 2026-01-01) names it "{r["iso_name"]}"')

    @pytest.mark.parametrize("code", ["BRB", "BRC", "BRN", "ARY", "PES", "PEH"])
    def test_the_old_opening_is_quoted(self, code):
        assert "Until 2.0.0 C7 this note began \"" in WITHDRAWN[code]["note"]

    def test_ary_is_no_alternative_code_of_a_cldr_code(self):
        note = WITHDRAWN["ARY"]["note"]
        assert "ARL is a Unicode CLDR code rather than an ISO 4217 code, and List Three has no ARL" in note
        assert HISTORICAL["ARL"]["origin"]["text"] == "Unicode CLDR currency code, not ISO 4217"


# --- 06: the docs record C7 -------------------------------------------------------------------------------------------------

class TestTheDocsRecordC7:
    README = (ROOT / "README.md").read_text(encoding="utf-8")
    PROVENANCE = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")

    def test_the_readme(self):
        assert "Batch C7 (Brazil, Argentina and Peru: BRB, BRC, BRN, BRE, BRR, ARP, ARA, ARY, PES, PEH, PEI, and in " \
               "`historical_non_iso` ARL and ARM) found no last day" in SOURCING_LOG
        assert "(since 2.0.0 C6, GHP and ZWN are renamings, and since 2.0.0 C7 BRN and since 2.0.0 C12 MTP: no day," in SOURCING_LOG
        assert "Decreto-Ley 37/2021 cites Artículo 3.2 of Decreto-Ley 17" in SOURCING_LOG

    def test_the_provenance_rate_sources(self):
        sourced = [r for r in ALL.values() if r["conversion_rate_source"] is not None]
        # 2.0.0 C8: + UYN, UYP, BOP, MXP, MXN_OLD (tests/test_c8_sources.py).
        # 2.0.0 C10: + GNS, GNE, UAK, LTT, LVR, PLZ; C11: + HRD, MKN (tests/test_c11_sources.py).
        # 2.0.0 C12: + ILP, ILR, ISJ, MTP (tests/test_c12_sources.py).
        # 2.0.0 R1: + XEU (tests/test_r1_sources.py).
        # 2.0.3 D1: + GWP, MLF, ECS (tests/test_d1_sources.py).
        assert len(sourced) == 64 and "Sourced on 64 records since 2.0.0 C3:" in self.PROVENANCE
        assert "and since 2.0.0 C7 BRB (Decreto-Lei 2.284)" in self.PROVENANCE
