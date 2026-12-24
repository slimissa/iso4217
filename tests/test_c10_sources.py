"""2.0.0 session C10: "a code is not a symbol". The owner's decisions P1 to P3 of 2026-12-23 and legal-tender batch C10
(the Soviet successor states and Poland). Each value C10 sets, keeps or removes, held to the text that states it (SPEC.md
of the C10 patch set lists the documents and URLs).

  01  P1: GNS and GNE, from the BCRG's "Histoire de la monnaie Guinéenne": replacements at 1, minor unit 2, no day.
  02  P2: MXP and MXN_OLD keep the sign "$" (the Decreto of 22 June 1992: "continuará representándose"); minor unit null.
  03  P3: of 32 withdrawn and historical records whose symbol was their own code, 29 are null; SIT, ROL, LVR kept it
      (2.0.0 C11, P1: ROL and LVR are null too, the code their issuers write being a code, not a sign; SIT keeps it).
  04  P3: `format` prints the code where a withdrawn symbol is null (the `withdrawn_format` fixture group).
  05  Batch C10: four days (UAK, LTT, LVR, PLZ); GEK, TJR, BYB, SUR null, each note saying why.
  06  Batch C10: four rates sourced and four replacements; GEK, TJR, BYB keep theirs unsourced, SUR null.
  07  The batch notes open with List Three's facts; the unsourced openings are quoted, not stated.
  08  The README and PROVENANCE record C10.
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
FIXTURE = json.loads((ROOT / "tests" / "cross_language_consistency.json").read_text(encoding="utf-8"))
RECHECK = "2027-06-30"

S4 = "https://www.bcrg-guinee.org/wp-content/uploads/2023/02/DIgital_Revue-Monnaie_BCRG_23-04-2022-4-2.pdf"
BANXICO = "https://www.banxico.org.mx/billetes-y-monedas/d/%7BDCC42A73-34E2-0488-6A0E-008B43768CA9%7D.pdf"
NBU = "https://bank.gov.ua/en/archive-news/all/21195748-the-ukrainian-hryvnia-marks-its-19th-anniversary"
LB = "https://www.lb.lt/lt/naujienos/litui-30-nacionalines-valiutos-ivedimo-istorija-ir-paslaptys"
LIKUMI = "https://likumi.lv/ta/id/233443"
BANKLV = "https://www.bank.lv/en/component/content/article/550-publications/3143-transition-from-latvian-ruble-to-lats"
DZU = "https://eli.gov.pl/eli/DU/1994/386/ogl/pol/pdf"
BATCH = ["SUR", "GEK", "UAK", "LTT", "LVR", "TJR", "BYB", "PLZ"]


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def stated(code):
    """The note without the quoted history at its end."""
    note = ALL[code]["note"]
    for marker in ("Until 2.0.0 C10 this note began", "Until 2.0.0 C9 this note began"):
        note = note.split(marker)[0]
    return note


def passage(code, head):
    note = ALL[code]["note"]
    start = note.index(head)
    marks = (" Until 2.0.0 C9 this note", " Until 2.0.0 C9 this record", " Until 2.0.0 C10 this note", " Until 2.0.0 C8",
             " Conversion rate (2.0.0 C8):", " Symbol (2.0.0 C10")
    ends = [i for i in (note.find(m, start + 1) for m in marks) if i != -1]
    return note[start:min(ends)] if ends else note[start:]


# --- 01: P1, GNS and GNE -------------------------------------------------------------------------------------------------

class TestGuinea:
    @pytest.mark.parametrize("code", ["GNS", "GNE"])
    def test_the_fields(self, code):
        r = WITHDRAWN[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"], r["minor_units"],
                r["minor_units_source"], r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == \
            ("GNF", 1.0, S4, "replacement", 2, S4, None, None, recheck(code))  # 2.0.0 R1 (D1)

    @pytest.mark.parametrize("code", ["GNS", "GNE"])
    def test_the_quotes(self, code):
        note = WITHDRAWN[code]["note"]
        assert ('le nouveau franc guinéen (GNF) remplace le syli sur la base de 1 syli = 1 GNF." (printed p. 28)' in note
                or 'remplace le syli sur la base de 1 syli = 1 GNF."; printed p. 29' in note)
        assert '"L\'échange se fait selon un principe de double parité: - Une parité interne égale : 1 GNF contre 1 Syli"' in note
        assert '"Le 2 Octobre 1972, le franc guinéen est remplacé par le « Syli » (divisé en 100 cauris)"' in note
        assert '"un syli sera ainsi divisé en 100 cauris en 1972"' in note
        assert 'The book says "cours légal" only of the 1960 franc guinéen (printed p. 9), so legal_tender_end is null.' in note

    @pytest.mark.parametrize("code", ["GNS", "GNE"])
    def test_c9s_no_ratio_sentence_is_only_quoted(self, code):
        assert "no ratio was read in a quotable form" not in stated(code).split("Until 2.0.0 C10 this record had")[0]
        assert "Until 2.0.0 C10 this record had minor_units 0 with no source" in WITHDRAWN[code]["note"]

    def test_one_story(self):
        for head in ("Legal tender (2.0.0 C10, owner decision P1", "Successor (2.0.0 C9, as amended in 2.0.0 C10"):
            assert passage("GNS", head) == passage("GNE", head)


# --- 02: P2, MXP and MXN_OLD ---------------------------------------------------------------------------------------------

class TestTheMexicanSign:
    @pytest.mark.parametrize("code", ["MXP", "MXN_OLD"])
    def test_dollar_sign_and_a_null_minor_unit(self, code):
        r = ALL[code]
        assert (r["symbol"], r["minor_units"], r["minor_units_source"]) == ("$", None, None)
        assert 'Symbol (2.0.0 C10, owner decision P2): "continuará" (shall go on being represented) states' in r["note"]
        assert '"La unidad continuará representándose con el símbolo "$"' in r["note"]
        assert "names no sign for the old one" not in r["note"].split("Until 2.0.0 C10 symbol was null")[0]


# --- 03: P3, the symbol sweep --------------------------------------------------------------------------------------------

SWEEP = ["BAD", "CHC", "CSD", "GEK", "GWE", "HRD", "ILP", "LTT", "LUC", "LUL", "LVR", "MKN", "MLF", "MZE", "PLZ", "ROL",
         "RUR", "SDD", "SDP", "SIT", "SRG", "SUR", "TJR", "UAK", "UGS", "UGW", "USS", "UYN", "UYP", "XFO", "XRE", "ZAL"]
KEPT = {"SIT": '"30 September 1992: SIT 1000 (issue from 15 January 1992), SIT 500 , SIT 100"'}
# 2.0.0 C11 (P1): C10 kept ROL and LVR on these quotes; the codes in them are ISO codes, not signs, so both are null.
# The quote stays in the note, with the C11 reason (tests/test_c11_sources.py checks the C11 passage).
KEPT_UNTIL_C11 = {"ROL": '"Symbol: RON (prev: ROL, 1 RON = 10,000 ROL)"',
                  "LVR": '"were calculated in lats starting June 28, 1993, according to the rate 1 LVL = 200 LVR"'}
OUT_OF_SCOPE_ACTIVE = {"CHF", "BOV", "CHE", "CHW", "CLF", "COU", "MXV", "USN", "UYI", "UYW", "VED"}
# 2.0.0 R1 (owner decision D2): the active ones were swept too; CHF alone keeps its code (the SNB writes "CHF 26.1
# billion"), tests/test_r1_sources.py.
KEPT_ACTIVE_R1 = {"CHF"}


class TestTheSymbolSweep:
    def test_no_other_withdrawn_symbol_is_its_code(self):
        assert sorted(c for c, r in ALL.items() if r["symbol"] == c) == sorted(KEPT)

    @pytest.mark.parametrize("code", sorted(set(SWEEP) - set(KEPT) - set(KEPT_UNTIL_C11)))
    def test_null_with_the_reason(self, code):
        r = ALL[code]
        assert r["symbol"] is None
        assert (f'Symbol (2.0.0 C10, owner decision P3): until 2.0.0 C10 symbol was "{code}", the code itself; no text '
                "read shows the issuer using the code as the currency's sign or abbreviation") in r["note"]

    @pytest.mark.parametrize("code", sorted(KEPT))
    def test_kept_with_the_issuers_text(self, code):
        r = ALL[code]
        assert r["symbol"] == code and KEPT[code] in r["note"]
        assert f'so symbol stays "{code}"' in r["note"]

    @pytest.mark.parametrize("code", sorted(KEPT_UNTIL_C11))
    def test_kept_until_c11_then_null_with_the_quote(self, code):
        r = ALL[code]
        assert r["symbol"] is None and KEPT_UNTIL_C11[code] in r["note"]
        assert f'Symbol (2.0.0 C11, P1): until 2.0.0 C11 symbol was "{code}", the code itself, kept in 2.0.0 C10 on' in r["note"]
        assert f'so symbol stays "{code}"' not in r["note"]

    def test_active_codes_are_out_of_scope(self):
        assert {c for c, r in ACTIVE.items() if r.get("symbol") == c} == KEPT_ACTIVE_R1 < OUT_OF_SCOPE_ACTIVE


# --- 04: P3, format ------------------------------------------------------------------------------------------------------

class TestFormatPrintsTheCode:
    def test_the_fixture_group(self):
        g = FIXTURE["withdrawn_format"]
        # 2.0.0 C11 (P1) adds LVR and ROL after C10's two; C10's two are unchanged.
        assert g["format"][:2] == [{"code": "PLZ", "amount": 1000.5, "formatted": "PLZ1,000.50"},
                                   {"code": "GEK", "amount": 500, "formatted": "GEK500"}]
        assert [v["code"] for v in g["format"]] == ["PLZ", "GEK", "LVR", "ROL"]
        assert all(WITHDRAWN[v["code"]]["symbol"] is None for v in g["format"])


# --- 05: batch C10, legal tender -----------------------------------------------------------------------------------------

DAYS = {"UAK": ("1996-09-16", NBU), "LTT": ("1993-07-20", LB), "LVR": ("1993-10-17", LIKUMI), "PLZ": ("1996-12-31", DZU)}


class TestLegalTender:
    @pytest.mark.parametrize("code", BATCH)
    def test_the_day_or_null(self, code):
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == DAYS.get(code, (None, None))
        assert r["legal_tender_applicable"] is True and r["recheck_date"] == recheck(r["code"])
        assert "Legal tender (2.0.0 C10):" in r["note"]

    def test_the_quotes(self):
        assert 'After September 16, 1996, the hryvnia became Ukraine\'s sole legal tender." The last day is 16 September 1996.' in WITHDRAWN["UAK"]["note"]
        assert '"gali būti naudojami tik iki 1993 m. liepos 20 d. 24 val."' in WITHDRAWN["LTT"]["note"]
        assert '"Latvijas banka paziņo, ka no 1993.gada 18.oktobra Latvijas rubļi nav"' in WITHDRAWN["LVR"]["note"]
        assert "so the last day is 17 October 1993; the exchange after it is not legal tender." in WITHDRAWN["LVR"]["note"]
        assert ('art. 3 ust. 2: "Stare złote przestaną być prawnymi środkami płatniczymi poczynając od dnia 1 stycznia '
                '1997 r." The last day is 31 December 1996') in WITHDRAWN["PLZ"]["note"]

    def test_two_readings_stay_null(self):
        assert "nor say whether 2 October was the first day without it (last day 1 October)" in WITHDRAWN["GEK"]["note"]
        assert "legal_tender_end is null, with both readings." in WITHDRAWN["TJR"]["note"]
        assert "was read only on commercial mirrors" in WITHDRAWN["BYB"]["note"]
        assert "covers one of the fifteen states in which the rouble circulated" in WITHDRAWN["SUR"]["note"]


# --- 06: batch C10, successors and rates ---------------------------------------------------------------------------------

RATES = {"UAK": ("UAH", 100000.0, NBU, "replacement"), "LTT": ("LTL", 100.0, LB, "replacement"),
         "LVR": ("LVL", 200.0, BANKLV, "replacement"), "PLZ": ("PLN", 10000.0, DZU, "replacement"),
         "GEK": ("GEL", 1000000.0, None, None), "TJR": ("TJS", 1000.0, None, None), "BYB": ("BYR", 1000.0, None, None),
         "SUR": ("RUR", None, None, None)}


class TestSuccessors:
    @pytest.mark.parametrize("code", BATCH)
    def test_the_fields(self, code):
        r = WITHDRAWN[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == RATES[code]

    @pytest.mark.parametrize("code", BATCH)
    def test_the_successor_existed_and_does_not_loop(self, code):
        succ, seen = WITHDRAWN[code]["replaced_by"], {code}
        while succ is not None and succ not in ACTIVE:
            assert succ not in seen
            seen.add(succ)
            assert ALL[succ]["code_lifetime"]["to"] >= ALL[code]["code_lifetime"]["to"], (code, succ)
            succ = ALL[succ]["replaced_by"]

    @pytest.mark.parametrize("code", ["UAK", "LTT", "LVR", "PLZ"])
    def test_a_replacement_quotes_its_ratio(self, code):
        assert "Conversion rate (2.0.0 C10):" in WITHDRAWN[code]["note"]
        assert 'succession "replacement".' in WITHDRAWN[code]["note"]

    def test_six_is_not_a_rate_source(self):
        assert "but SIX sources what a code is, not a rate" in WITHDRAWN["TJR"]["note"]


# --- 07: batch C10, the notes --------------------------------------------------------------------------------------------

class TestNotes:
    @pytest.mark.parametrize("code", BATCH)
    def test_opens_with_list_three(self, code):
        r = WITHDRAWN[code]
        assert r["note"].startswith(f'ISO List Three (SIX, published 2026-01-01) names it "{r["iso_name"]}", entity ')

    @pytest.mark.parametrize("code", BATCH)
    def test_the_old_opening_is_quoted_not_stated(self, code):
        assert 'Until 2.0.0 C10 this note began "' in WITHDRAWN[code]["note"]
        s = stated(code)
        for claim in ("Replaced at", "Revalued at", "transitional currency", "chain:", "No source in the registry states"):
            assert claim not in s, (code, claim)


# --- 08: the docs --------------------------------------------------------------------------------------------------------

class TestTheDocsRecordC10:
    README = text("README.md")
    PROV = text("docs/PROVENANCE.md")

    def test_the_readme(self):
        assert 'Session C10 ("a code is not a symbol") applied three owner decisions' in SOURCING_LOG
        assert ("Batch C10 (the Soviet successor states and Poland: SUR, GEK, UAK, LTT, LVR, TJR, BYB, PLZ) sourced four "
                "last days and four rates") in SOURCING_LOG

    def test_provenance(self):
        assert "since 2.0.0 C10, owner decision P3, a code is not a symbol" in self.PROV
        # 2.0.0 R1 (owner decision D2): the decision came; the row says what it did.
        assert "Active and non_iso codes whose symbol is their code wait for an owner decision" not in self.PROV
        assert "Since 2.0.0 R1, owner decision D2, the 18 active and non_iso records" in self.PROV
