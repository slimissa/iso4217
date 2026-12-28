"""
2.0.0 session C5: "No successor before it existed."

One section per patch:

  01  BEC, BEL, LUC, LUL, ESA and ESB lose the euro as successor (owner decision P1): ISO withdrew them in 1990-03,
      1978 to 1981 and 1994-12, before the euro. No tier 1-3 text read names a successor or a rate, so replaced_by
      and conversion_rate are null; the Banque Nationale de Belgique's text on the end of the dual exchange market
      (5 March 1990) is quoted for the four Belgian and Luxembourg codes. The false "Withdrawn alongside ... adopted
      the Euro" sentences go.
  02  ESA and ESB: the notes say only what List Three (S2) or the P1 text (the Orden of 23 January 1981) says; ESB's
      "Account B" and ESA's "Account A" go.
  03  STD keeps a null day (owner decision P3): NAP 20/2017, Article 4 ("A partir de 30 de Junho": last day 29 June)
      and the BCSTP's reform page ("até 30 de Junho": last day 30 June) are both quoted with their dates.
  04  (empty: CUC. STOP. The brief's P4 says a SIX amendment may not source a legal-tender day; ADR 0018's decision
      table says it may, "a SIX amendment that states a day", and names CUC's 2021-06-30 from amendment 178. SPEC.md.)
  05  Batch C5, legal tender: RUR's last day, 31 December 1998, from the Bank of Russia's Annual Report 1998 (pp. 132,
      134). RUR had no note; it is written from the texts quoted. The other eleven codes are unchanged (SPEC.md; GHP is
      a STOP: it is the new cedi's first code, renamed GHS, not the old cedi).
  06  Batch C5, rates: RUR (the same report, p. 129) and VEB (a Comunicado of the Banco Central de Venezuela). No
      minor unit of the batch was sourced.
  07  The README records C5, and its counts are the registry's; ADR 0018 records decision P1, PROVENANCE its rule.
"""

from __future__ import annotations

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
import validate  # noqa: E402,F401
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)


# --- 01: the pre-euro funds codes lose their euro successor (owner decision P1) -----------------------------------------

PRE_EURO = {"BEC": "1990-03", "BEL": "1990-03", "LUC": "1990-03", "LUL": "1990-03", "ESA": "1981-12", "ESB": "1994-12"}
NBB_QUOTE = ('"Le 5 mars 1990, les autorités belges et luxembourgeoises ont par ailleurs supprimé le double marché des '
             'changes,"')


class TestNoSuccessorBeforeItExisted:
    @pytest.mark.parametrize("code", sorted(PRE_EURO))
    def test_no_successor_and_no_rate(self, code):
        r = WITHDRAWN[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"]) == (None, None, None)
        assert r["code_lifetime"]["to"] == PRE_EURO[code] == r["iso_withdrawn"]["to"]  # List Three's month stays

    @pytest.mark.parametrize("code", sorted(PRE_EURO))
    def test_the_false_sentences_are_gone_and_the_note_says_why(self, code):
        note = WITHDRAWN[code]["note"]
        assert "adopted the Euro" not in note and "mirrors the irrevocable" not in note and "Pegged" not in note
        assert "pegged 1:1" not in note
        assert "What became of it (2.0.0 C5): " in note and "replaced_by is null and conversion_rate is null" in note

    @pytest.mark.parametrize("code", ["BEC", "BEL", "LUC", "LUL"])
    def test_the_nbb_text_on_the_dual_market_is_quoted(self, code):
        note = WITHDRAWN[code]["note"]
        assert "Banque Nationale de Belgique, Bulletin, February 1991, preamble of its Report 1990, p. 17" in note
        assert NBB_QUOTE in note and "pratiquement disparu" in note

    @pytest.mark.parametrize("code,old_rate", [("BEC", "40.3399"), ("ESA", "166.386"), ("ESB", "166.386")])
    def test_the_old_values_are_recorded(self, code, old_rate):
        assert f"until 2.0.0 C5 they read EUR and {old_rate}" in WITHDRAWN[code]["note"]

    def test_their_currencies_keep_the_euro(self):
        for currency in ("BEF", "LUF", "ESP"):
            assert WITHDRAWN[currency]["replaced_by"] == "EUR"

    def test_every_successor_existed_when_the_code_ended(self):
        # The euro (1999-01) is the successor only of codes whose ISO withdrawal is not earlier than 1999.
        for r in list(WITHDRAWN.values()):
            if r["replaced_by"] == "EUR":
                assert r["iso_withdrawn"]["to"] >= "1999-01", r["code"]

    def test_esb_stays_never_cash(self):
        assert WITHDRAWN["ESB"]["legal_tender_applicable"] is False
        assert "Not legal tender (2.0.0 C4): " in WITHDRAWN["ESB"]["note"]


# --- 02: ESA and ESB notes from List Three (owner decision P2) -----------------------------------------------------------

ORDEN = '"adquirirán la condición de cuentas extranjeras en pesetas convertibles"'


class TestTheSpanishNotesFromListThree:
    def test_esa_says_what_list_three_says(self):
        note = WITHDRAWN["ESA"]["note"]
        assert note.startswith('ISO List Three (SIX, published 2026-01-01) names it "Spanish Peseta", entity SPAIN, '
                               'withdrawn "1978 to 1981"; until 2.0.0 C5 this note called it "Funds code for Spanish '
                               'Peseta Account A", which no text read states.')
        assert "it does not name ESA" in note and ORDEN in note

    def test_esb_says_what_list_three_says(self):
        note = WITHDRAWN["ESB"]["note"]
        assert note.startswith('ISO List Three (SIX, published 2026-01-01) names it ""A" Account (convertible Peseta '
                               'Account)", entity SPAIN, withdrawn 1994-12; until 2.0.0 C5 this note said "Account B", '
                               'which List Three does not.')
        assert ORDEN in note and "Boletín Oficial del Estado, 27 January 1981, pp. 1869-1870" in note

    def test_no_note_claims_an_account_letter_list_three_does_not_give(self):
        assert "Funds code for Spanish Peseta Account" not in WITHDRAWN["ESA"]["note"].replace('called it "Funds code for Spanish Peseta Account A"', "")
        assert "Account B" not in WITHDRAWN["ESB"]["note"].replace('said "Account B"', "")


# --- 03: STD keeps null with both texts quoted (owner decision P3) -------------------------------------------------------


class TestStdKeepsNull:
    def test_the_day_stays_null_and_the_record_waits(self):
        r = WITHDRAWN["STD"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == (None, None, recheck(r["code"]))

    def test_both_texts_are_quoted_with_their_dates(self):
        note = WITHDRAWN["STD"]["note"]
        assert "NAP 20/2017 of 8 December 2017" in note and "Diário da República No. 185, 14 December 2017" in note
        assert ('"A partir de 30 de Junho de 2018, as notas e moedas da Actual Família da Dobra perdem o poder '
                'liberatório"') in note
        assert ('"As notas e moedas de Dobras actualmente em circulação serão aceites como meio de pagamento até 30 de '
                'Junho de 2018."') in note
        assert "the last day would be 29 June 2018" in note and "makes 30 June the last day" in note

    def test_the_revaluation_day_is_kept_and_supported(self):
        note = WITHDRAWN["STD"]["note"]
        assert note.startswith("Revalued at 1000:1 into the Dobra (STN) on 2018-01-01.")
        assert '"entrarão em circulação no dia 1 de Janeiro de 2018"' in note


# --- 05: batch C5, legal tender -------------------------------------------------------------------------------------------

CBR_1998 = "https://www.cbr.ru/Collection/Collection/File/7815/ar_1998.pdf"
BATCH = ("AFA", "BGL", "SRG", "RUR", "MGF", "GHP", "SDD", "VEB", "VEF", "TMM", "YUM", "CSD")


class TestBatchC5LegalTender:
    def test_rur_from_the_bank_of_russia(self):
        r = WITHDRAWN["RUR"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == ("1998-12-31", CBR_1998, recheck(r["code"]))
        note = r["note"]
        assert ('"предусматривала параллельное обращение на протяжении всего 1998 года денежных знаков старого и '
                'нового образцов"') in note
        assert '"в связи с прекращением их обращения с 1 января 1999 года"' in note
        assert "The report speaks of circulation (обращение), not of legal tender in those words." in note

    def test_rur_note_is_written_from_the_sources_only(self):
        note = WITHDRAWN["RUR"]["note"]
        assert note.startswith("ISO List Three (SIX, published 2026-01-01) lists RUR for eleven entities; the RUSSIAN "
                               "FEDERATION entry reads WthdrwlDt 2004-01")
        entries = WITHDRAWN["RUR"]["iso_entries"]
        assert len(entries) == 11
        assert {e["text"] for e in entries if e["entity"] == "RUSSIAN FEDERATION"} == {"2004-01"}
        others = sorted(e["text"] for e in entries if e["entity"] != "RUSSIAN FEDERATION")
        assert (others[0], others[-1]) == ("1993-01", "1995-05")

    # 2.0.0 C6: TMM's day is sourced since owner decision D1 (amendment 142 quotes the issuer); tests/test_c6_sources.py.
    # 2.0.0 C6: GHP is a renaming (decision D2): a source with no day; tests/test_c6_sources.py.
    @pytest.mark.parametrize("code", [c for c in BATCH if c not in ("RUR", "TMM", "GHP")])
    def test_the_other_eleven_keep_a_null_day(self, code):
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == (None, None, recheck(r["code"]))

    def test_the_list_three_months_were_checked(self):
        months = {"AFA": "2003-01", "BGL": "2003-11", "SRG": "2003-12", "RUR": "2004-01", "MGF": "2004-12",
                  "GHP": "2007-06", "SDD": "2007-07", "VEB": "2008-01", "VEF": "2018-08", "TMM": "2009-01",
                  "YUM": "2003-07", "CSD": "2006-10"}
        for code, month in months.items():
            assert WITHDRAWN[code]["iso_withdrawn"]["text"] == month, code


# --- 06: batch C5, rates and minor units ----------------------------------------------------------------------------------

BCV = "https://bcv.org.ve/system/files/documentos/avisopibi080307.pdf"


class TestBatchC5Rates:
    def test_rur_rate_from_the_same_report(self):
        r = WITHDRAWN["RUR"]
        assert (r["conversion_rate"], r["conversion_rate_source"]) == (1000, CBR_1998)
        assert ('Conversion rate (2.0.0 C5): the same report, p. 129: "Ранее обращавшиеся денежные знаки образца '
                '1993—1995 годов подлежали замене на новые в соотношении 1000:1."') in r["note"]

    def test_veb_rate_from_the_bcv(self):
        r = WITHDRAWN["VEB"]
        assert (r["conversion_rate"], r["conversion_rate_source"]) == (1000.0, BCV)
        assert '"Así, por ejemplo, 1.000 bolívares actuales equivaldrán a un bolívar fuerte."' in r["note"]
        assert r["legal_tender_end"] is None and r["recheck_date"] == recheck(r["code"])

    def test_no_other_rate_or_minor_unit_of_the_batch_is_sourced(self):
        for code in BATCH:
            r = WITHDRAWN[code]
            assert r["minor_units_source"] is None, code
            # GHP: 2.0.0 C6, a renaming's rate of 1 (amendment 139); MGF: 2.0.0 C6, Loi n° 94-004.
            if code not in ("RUR", "VEB", "GHP", "MGF"):
                assert r["conversion_rate_source"] is None, code

    def test_the_rate_sources_pass_the_validator(self):
        assert validate.validate_conversion_rate_source(REGISTRY) == []


# --- 07: the README records C5 --------------------------------------------------------------------------------------------

README = (ROOT / "README.md").read_text(encoding="utf-8")


class TestTheReadmeRecordsC5:
    def test_the_batch_is_named_with_what_it_sourced(self):
        assert ("Batch C5 (the twelve 1998-2018 redenominations: " + ", ".join(BATCH) + ") sourced RUR's day and rate") in SOURCING_LOG
        # 2.0.0 C6: GHP's owner decision came (D2); the sentence says so.
        assert "the other ten wait for a central bank or gazette text; GHP, which waited for an owner decision in C5" in SOURCING_LOG

    def test_the_stops_and_the_corrections_are_stated(self):
        # 2.0.0 C6: the decision came (D1); the sentence says what it changed.
        assert "CUC's day, from SIX amendment 178, waited for an owner decision" in SOURCING_LOG
        assert "STD's note quotes the two texts of its central bank that give two last days (29 or 30 June 2018)" in SOURCING_LOG
        assert "BEC, BEL, LUC, LUL, ESA and ESB have no successor and no rate" in SOURCING_LOG

    def test_the_counts_are_the_registrys(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        days = [r for r in WITHDRAWN.values() if r["legal_tender_end"] is not None]
        rated = [r for r in recs if r["conversion_rate"] is not None]
        sourced = [r for r in rated if r["conversion_rate_source"] is not None]
        # 2.0.0 R1 (D3): the generated table.
        assert f"| Last legal-tender day sourced | {len(days)} of the {len(WITHDRAWN)} withdrawn records;" in README
        assert f"| Rate sourced (`conversion_rate_source`) | {len(sourced)} of the {len(rated)} records with a rate;" in README
        # 2.0.0 C6: + TMM's day; + GHP, ZWN (renamings), MGF (its law); ZWL gets SIX's factor, unsourced.
        # 2.0.0 C7: + BRB, BRC, BRN, BRE, BRR, ARP, ARA, PEI, ARL, ARM sourced; BRN rated (1); ARY, PEH no longer rated.
        # 2.0.0 C8: + UYN, UYP, BOP, MXP, MXN_OLD sourced.
        # 2.0.0 C9 (owner decision P2): PEH rated again (1000, unsourced, as PES).
        # 2.0.0 C10 (owner decision P1): GNS and GNE rated and sourced (1, the BCRG's book).
        # 2.0.0 C10 (batch C10): + UAK, LTT, LVR, PLZ days.
        assert (len(days), len(sourced), len(rated)) == (36, 64, 103)  # 2.0.3 D1: + MLF's day, + GWP's, MLF's and ECS's rates; R1: + ISJ's day, + XEU's rate; C10: + UAK, LTT, LVR, PLZ rate sources; C11: + HRD, MKN; C12: + ILP, ILR, ISJ, MTP (ISJ, MTP rated)


    def test_adr_and_provenance_record_decision_p1(self):
        adr = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
        assert "## Amendment (2026-12-21): no successor before it existed" in adr
        prov = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
        assert "the replacement existed on the day the code ended" in prov
