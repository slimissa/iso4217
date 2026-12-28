"""2.0.0 session C8: "every change traceable to a page; every page to its issuer". The owner's decisions P1 to P6 of
2026-12-22 and legal-tender batch C8 (Uruguay, Bolivia, Nicaragua, Mexico, Ecuador). Each value C8 sets, keeps or
removes, held to the text that states it (SPEC.md of the C8 patch set lists the documents and URLs).

  01  P2: ADR 0018's "replacement" covers a new unit at a quoted ratio, old notes exchanged or carried on; no record
      changed value, MGF pending.
  02  P1, P3, P4: BRN's note on the later loss of legal tender; PEI's minor unit 2 from the BCRP's book; ARY and PES
      named as List Three names them.
  03  P5: PES's successor from the BCRP's 1985 Inti regulation, which cannot tell PES from PEH and gives no ratio.
  04  P6: ECV unchanged (no tier 1-4 text found); the patch is empty.
  05  Batch C8: no last day, each note says why (BOP with both readings).
  06  Five replacements with the quoted ratio; NIC and ECS unsourced; MXP and MXN_OLD agree.
  07  The batch notes open with List Three's facts; the unsourced openings are quoted, not stated.
  08  The README and PROVENANCE record C8.
"""
from __future__ import annotations

import json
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
BATCH = ["UYN", "UYP", "BOP", "NIC", "MXP", "MXN_OLD", "ECS"]
RECHECK = "2027-06-30"

BCRP_BOOK = "https://www.bcrp.gob.pe/docs/Publicaciones/libros/billetes-emitidos/billetes-emitidos-por-el-bcrp-4.pdf"
UY14316 = "https://www.impo.com.uy/bases/decretos-ley/14316-1974"
UY636 = "https://www.impo.com.uy/bases/decretos/636-1992"
BO901 = "https://www.bcb.gob.bo/webdocs/normativa/leyes/1986/LEY901.pdf"
BANXICO = "https://www.banxico.org.mx/billetes-y-monedas/d/%7BDCC42A73-34E2-0488-6A0E-008B43768CA9%7D.pdf"


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


# --- 01: P2, the amended definition --------------------------------------------------------------------------------------

class TestReplacementDefinition:
    ADR = text("docs/decisions/withdrawal-dates.md")

    def test_the_dated_amendment_quotes_the_old_wording(self):
        assert '## Amendment (2026-12-22): "replacement" covers notes carried on at a ratio' in self.ADR
        assert '"**`"replacement"`**: new notes and coins exchanged for the\nold ones.' in self.ADR
        assert "whether the old\n   notes and coins were exchanged for new ones or carried on at the new value" in self.ADR

    @pytest.mark.parametrize("path", ["README.md", "docs/PROVENANCE.md", "CONTRIBUTING.md", "schema.json", "tools/validate.py",
                                      "wrappers/python/README.md", "wrappers/rust/README.md", "wrappers/javascript/README.md",
                                      "wrappers/go/iso4217.go", "wrappers/rust/src/lib.rs", "wrappers/python/iso4217.py",
                                      "wrappers/javascript/index.d.ts", "wrappers/javascript/index.js"])
    def test_no_doc_states_the_old_definition(self, path):
        s = text(path)
        assert "new notes and coins exchanged" not in s and "(notes exchanged, the ratio" not in s

    def test_no_record_changed_value_and_mgf_waits(self):
        assert ALL["MGF"]["succession"] is None and ALL["MGF"]["conversion_rate_source"] is not None
        assert "MGF, which session C6 left null" in self.ADR


# --- 02: P1, P3, P4 -------------------------------------------------------------------------------------------------------------

class TestOwnerDecisions:
    def test_brn_renaming_and_its_later_loss_of_legal_tender(self):
        r = WITHDRAWN["BRN"]
        assert r["succession"] == "renaming"
        assert ("that is an end for those notes as cruzeiros, not an end of BRN, which a renaming does not have"
                in r["note"])

    def test_pei_minor_unit(self):
        r = WITHDRAWN["PEI"]
        assert (r["minor_units"], r["minor_units_source"]) == (2, BCRP_BOOK)
        assert "Minor unit (2.0.0 C8, owner decision P3)" in r["note"] and "until an owner decides" not in r["note"]

    @pytest.mark.parametrize("code, name", [("ARY", "Peso"), ("PES", "Sol")])
    def test_names_from_list_three(self, code, name):
        assert WITHDRAWN[code]["name"] == name == WITHDRAWN[code]["iso_name"]
        rows = [line for line in text("iso4217.csv").splitlines() if line.startswith(code + ",")]
        assert len(rows) == 1 and f",{name}," in rows[0] and "alternative code" not in rows[0]


# --- 03: P5, PES ----------------------------------------------------------------------------------------------------------------

class TestPesFromTheInti:
    NOTE = WITHDRAWN["PES"]["note"]

    def test_s4_quoted(self):
        assert '"la nueva unidad monetaria Inti a establecerse a partir del 1o. de febrero de 1985"' in self.NOTE
        assert ('"Los billetes y monedas en Soles de Oro puestos en circulación por el Banco Central de Reserva del Perú '
                'continúan siendo de aceptación forzosa') in self.NOTE
        assert "filed under Ley 24064 although it is not the text of that law; read on its page images" in self.NOTE

    def test_it_cannot_tell_pes_from_peh(self):
        assert "so the regulation cannot tell PES from PEH" in self.NOTE
        stated = self.NOTE.split("Until 2.0.0 C8 this note said")[0]
        assert "follows a year later" not in stated

    def test_what_did_not_change(self):
        r = WITHDRAWN["PES"]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["legal_tender_end"],
                r["succession"]) == ("PEI", 1000.0, None, None, None)


# --- 04: P6, ECV ----------------------------------------------------------------------------------------------------------------

def test_ecv_unchanged_without_a_text():
    r = WITHDRAWN["ECV"]
    assert (r["legal_tender_applicable"], r["legal_tender_end_source"], r["replaced_by"]) == (True, None, "USD")


# --- 05: batch C8, no last day --------------------------------------------------------------------------------------------------

class TestBatchDays:
    @pytest.mark.parametrize("code", BATCH)
    def test_no_day_and_the_reason(self, code):
        r = ALL[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == (None, None, recheck(r["code"]))
        assert "Legal tender (2.0.0 C8): " in r["note"]

    def test_bop_both_readings(self):
        note = WITHDRAWN["BOP"]["note"]
        assert '"El peso boliviano, dejará de tener curso legal a partir del primero de enero de 1988"' in note
        assert "Two readings (31 December 1987 under Ley 901 as enacted, 31 December 1989 as extended)" in note

    def test_uruguay_until_the_exchange_order(self):
        for c in ("UYN", "UYP"):
            assert '"Mientras el Banco Central del Uruguay no disponga el canje de los billetes y monedas en circulación"' \
                in WITHDRAWN[c]["note"]

    def test_mexico_coins_only(self):
        assert "That notice covers coins only" in WITHDRAWN["MXP"]["note"]


# --- 06: successors, rates and succession ------------------------------------------------------------------------------------

REPLACEMENTS = {
    "UYN": ("UYP", 1000.0, UY14316, '"equivalente a $ 1.000 (mil pesos)"'),
    "UYP": ("UYU", 1000.0, UY636, 'equivalente a N$ 1.000 (mil nuevos pesos)"'),
    "BOP": ("BOB", 1000000.0, BO901, '"Un BOLIVIANO tendrá una paridad equivalente a un millón de pesos bolivianos'),
    "MXP": ("MXN", 1000.0, BANXICO, 'equivalente a 1,000 pesos de la unidad anterior"'),
    "MXN_OLD": ("MXN", 1000.0, BANXICO, 'equivalente a 1,000 pesos de la unidad anterior"'),
}


class TestSuccessorsAndRates:
    @pytest.mark.parametrize("code", sorted(REPLACEMENTS))
    def test_each_replacement_has_its_quoted_ratio(self, code):
        r = ALL[code]
        succ, rate, src, quote = REPLACEMENTS[code]
        assert (r["replaced_by"], float(r["conversion_rate"]), r["conversion_rate_source"], r["succession"]) == \
            (succ, rate, src, "replacement")
        assert "Conversion rate (2.0.0 C8): " in r["note"] and quote in r["note"]

    @pytest.mark.parametrize("code, succ, rate", [("NIC", "NIO", 5000000.0), ("ECS", "USD", 25000.0)])
    def test_unsourced_rates_stay_unsourced(self, code, succ, rate):
        r = WITHDRAWN[code]
        if code == "ECS":  # 2.0.3 D1: the Congress's certified copy of the law (tests/test_d1_sources.py)
            assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
                (succ, rate, "https://natlex.ilo.org/dyn/natlex2/r/natlex/fe/details?p3_isn=56066", "replacement")
            assert "is not sourced" in r["note"] and "Conversion rate (2.0.3 D1):" in r["note"]
            return
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            (succ, rate, None, None)
        assert "is not sourced" in r["note"]

    def test_mxp_and_mxn_old_agree(self):
        a, b = WITHDRAWN["MXP"], HISTORICAL["MXN_OLD"]
        for k in ("replaced_by", "conversion_rate_source", "succession", "legal_tender_end", "numeric"):
            assert a[k] == b[k], k
        assert float(a["conversion_rate"]) == float(b["conversion_rate"])

    @pytest.mark.parametrize("code", BATCH)
    def test_a_successor_existed_when_the_code_ended(self, code):
        succ = ALL[code]["replaced_by"]
        if succ is None or succ in ACTIVE:
            return
        assert ALL[succ]["code_lifetime"]["to"][:7] >= ALL[code]["code_lifetime"]["to"][:7]


# --- 07: the notes ------------------------------------------------------------------------------------------------------------------

class TestNotesWithoutUnsourcedClaims:
    @pytest.mark.parametrize("code", BATCH)
    def test_no_unsourced_opening_is_stated(self, code):
        stated = ALL[code]["note"].split("Until 2.0.0 C8 this note began")[0]
        for claim in ("Revalued at", "Replaced at", "reintroduced", "since 1884"):
            assert claim not in stated, claim

    @pytest.mark.parametrize("code", ["UYN", "UYP", "BOP", "NIC", "MXP", "ECS"])
    def test_each_note_opens_with_list_three(self, code):
        r = WITHDRAWN[code]
        assert r["note"].startswith(f'ISO List Three (SIX, published 2026-01-01) names it "{r["iso_name"]}"')

    @pytest.mark.parametrize("code", ["UYP", "NIC", "MXN_OLD", "ECS"])
    def test_the_old_opening_is_quoted(self, code):
        assert 'Until 2.0.0 C8 this note began "' in ALL[code]["note"]

    def test_uyp_day_from_its_decree(self):
        assert "From 1 March 1993 (Decreto 636/992, Artículo 1)" in WITHDRAWN["UYP"]["note"]


# --- 08: the docs ---------------------------------------------------------------------------------------------------------------------

class TestTheDocsRecordC8:
    def test_the_readme(self):
        s = text("README.md")
        assert "Batch C8 (Uruguay, Bolivia, Nicaragua, Mexico and Ecuador: UYN, UYP, BOP, NIC, MXP, ECS, and in " \
               "`historical_non_iso` MXN_OLD) found no last day" in SOURCING_LOG
        assert "Session C8 applied four owner decisions" in SOURCING_LOG

    def test_the_provenance(self):
        sourced = [r for r in ALL.values() if r["conversion_rate_source"] is not None]
        p = text("docs/PROVENANCE.md")
        assert len(sourced) == 64 and "Sourced on 64 records since 2.0.0 C3:" in p  # C11: + HRD, MKN; C12: + ILP, ILR, ISJ, MTP; R1: + XEU; 2.0.3 D1: + GWP, MLF, ECS
        assert "and since 2.0.0 C8 UYN (Decreto-Ley 14.316, IMPO)" in p
