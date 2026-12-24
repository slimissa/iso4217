"""
2.0.0 session C1: "Every day the registry states, an issuer stated first."

Each value C1 sets names the document that states it; each value it removes had none. One section per patch:

  02  XFU: no minor unit and no symbol, per SIX ISO 4217 amendment 157 (its row: "ZZ05_UIC-Franc  UIC-Franc  ---  ---").
  03  XFO: the note says what List Three states, and nothing no primary source supports.
  04  CUC, USS, ANG: a minor-unit source (USS: amendment 158's row) or a deadline (CUC, ANG: S3 and S5 state none).
  05  The 2002 euro changeover: the last legal-tender day of the twelve, each from its issuer, its gazette or the ECB.
  06  Their conversion rates: Article 1 of Council Regulation (EC) No 2866/98 (GRD: as inserted by No 1478/2000).
  07  Their minor units: sourced for IEP (Decimal Currency Act, 1969) and NLG (Muntwet 1987 as amended); the ten others
      keep their recheck date.

recheck_date (owner decision P4): null only when legal_tender_end and minor_units_source are both sourced.
"""

from __future__ import annotations

import json
from pathlib import Path
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)

ROOT = Path(__file__).resolve().parent.parent
SOURCING_LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")  # 2.0.0 R1 (D3): the README's narrative, moved
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}

SIX = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
A157 = SIX + "dl_currency_iso_amendment_157.pdf"
A158 = SIX + "dl_currency_iso_amendment_158.pdf"
RECHECK = "2027-06-30"
LIST_THREE = json.loads((ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))


# --- 02: XFU (owner decision P2 of 2026-12-08) ---------------------------------------------------------------------

class TestXfuHasNoMinorUnitOrSymbol:
    def test_minor_units_and_symbol_are_null(self):
        xfu = WITHDRAWN["XFU"]
        assert (xfu["minor_units"], xfu["symbol"]) == (None, None)

    def test_the_minor_unit_cites_amendment_157(self):
        assert WITHDRAWN["XFU"]["minor_units_source"] == A157

    def test_the_note_quotes_the_row(self):
        note = WITHDRAWN["XFU"]["note"]
        assert '"ZZ05_UIC-Franc  UIC-Franc  ---  ---"' in note
        assert 'gives the minor unit as "---" and states no symbol' in note

    def test_the_python_wrapper_refuses_a_conversion(self):
        import sys

        sys.path.insert(0, str(ROOT / "wrappers" / "python"))
        from iso4217 import CurrencyRegistry

        xfu = CurrencyRegistry(ROOT / "iso4217.json").currency("XFU")
        assert xfu.minor_units is None and xfu.symbol is None and xfu.numeric is None
        try:
            xfu.to_minor(1)
        except ValueError as e:
            assert str(e) == "XFU has no known minor unit"
        else:
            raise AssertionError("to_minor() of an amount in XFU must be refused")


# --- 03: XFO's note (owner decision P3 of 2026-12-08) ----------------------------------------------------------------

class TestXfoNoteIsListThrees:
    # C0 found the note described the railways' UIC-Franc (that is XFU) and dated the withdrawal 2003.
    REMOVED = (
        "Special settlement currency used by the BIS for international rail transport liabilities.",
        "Withdrawn from ISO 4217 in 2003.",
        "Withdrawn without a direct currency successor.",
    )

    def test_the_note_states_list_threes_row(self):
        (row,) = [r for r in LIST_THREE["rows"] if r["code"] == "XFO"]
        note = WITHDRAWN["XFO"]["note"]
        assert f'ISO List Three (SIX, published {LIST_THREE["published"]}) lists XFO once' in note
        assert f'entity "{row["entity"]}", name "{row["name"]}", no numeric code, WthdrwlDt {row["text"]}.' in note
        assert row["numeric"] is None

    def test_no_removed_sentence_is_back(self):
        note = WITHDRAWN["XFO"]["note"]
        assert [s for s in self.REMOVED if s in note] == []
        for word in ("rail", "BIS", "2003", "successor"):
            assert word not in note, word

    def test_what_the_registry_says_of_itself_stays(self):
        note = WITHDRAWN["XFO"]["note"]
        assert "conversion_rate is null (ADR 0018: no placeholder rates)" in note
        assert "Numeric 955 is not in List Three; unsourced; candidate question to the ISO 4217 Maintenance Agency." in note


# --- 04: CUC, USS, ANG (owner decision P4 of 2026-12-08) --------------------------------------------------------------

class TestMinorUnitSourcesOrDeadlines:
    def test_uss_cites_amendment_158_whose_row_states_the_minor_unit(self):
        uss = WITHDRAWN["USS"]
        # 2.0.0 C3 (owner decision P4): the rate of 1.0 has no quoted source, so the recheck date is back.
        assert (uss["minor_units"], uss["minor_units_source"], uss["recheck_date"]) == (2, A158, recheck(uss["code"]))
        assert (uss["conversion_rate"], uss["conversion_rate_source"]) == (1.0, None)
        assert 'amendment 158\'s row reads "UNITED STATES  US Dollar (Same day)  USS  998  2", minor unit 2' in uss["note"]

    def test_cuc_and_ang_have_none_and_a_deadline(self):
        # S3 (the Gaceta, Resolución 177/2020) and S5 (the CBCS FAQ) state no subdivision of CUC or of ANG; S5's
        # "cents" are the Caribbean guilder's (XCG).
        for code in ("CUC", "ANG"):
            r = WITHDRAWN[code]
            assert (r["minor_units_source"], r["recheck_date"]) == (None, recheck(r["code"])), code
            assert r["legal_tender_end"] is not None, code  # their day stays sourced


def test_recheck_date_is_null_only_when_the_day_and_the_minor_unit_are_both_sourced():
    for r in list(WITHDRAWN.values()) + list(HISTORICAL.values()):
        # 2.0.0 C4 (owner decision A): a code that was never notes or coins counts as sourced for legal tender once
        # its legal_tender_end_source (the text that shows what it is) is set; its day is null.
        day_sourced = r["legal_tender_end"] is not None or (r["legal_tender_applicable"] is False
                                                             and r["legal_tender_end_source"] is not None)
        sourced = day_sourced and r["minor_units_source"] is not None
        # 2.0.0 C3 (owner decision P4): and a set rate has its source.
        sourced = sourced and (r["conversion_rate"] is None or r["conversion_rate_source"] is not None)
        assert (r["recheck_date"] is None) == sourced, r["code"]
        if not sourced:
            assert r["recheck_date"] == recheck(r["code"]), r["code"]


# --- 05: the last legal-tender day of the twelve (brief, Part 2, B1 and B2) --------------------------------------------

ECB_SPEECH = "https://www.ecb.europa.eu/press/key/date/2002/html/sp020228.en.html"
CHANGEOVER = {
    # code: (legal_tender_end, legal_tender_end_source, a phrase of the quoted sentence the note carries)
    "ATS": ("2002-02-28", "https://www.ris.bka.gv.at/Dokumente/BgblPdf/2000_72_1/2000_72_1.pdf",
            "Mit Ablauf des 28. Februar 2002 verlieren die auf Schilling lautenden Banknoten"),
    "BEF": ("2002-02-28", ECB_SPEECH, "along with the lira, the Belgian and Luxembourg francs"),
    "DEM": ("2001-12-31",
            "https://www.bundesbank.de/de/aufgaben/bargeld/haeufig-gestellte-fragen-faq-/haeufig-gestellte-fragen-zu-dm-muenzen",
            "haben am 31. Dezember 2001 alle auf DM lautenden Zahlungsmittel"),
    "ESP": ("2002-02-28", "https://www.bde.es/f/webbde/Secciones/SalaPrensa/NotasInformativas/01/Arc/Fic/pres293.pdf",
            "medio de pago de curso legal (hasta el 28 de febrero)"),
    "FIM": ("2002-02-28",
            "https://suomenpankki.fi/globalassets/bof/fi/raha-ja-maksaminen/setelit-ja-kolikot/rahojen-aiheiden-kaytto---ohje-17.11.2023.pdf",
            "lakkasivat olemasta voimassa laillisina maksuvälineinä 1.3.2002"),
    "FRF": ("2002-02-17", "https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000000409970",
            "cesseront d'avoir cours légal à compter du 18 février 2002"),
    "GRD": ("2002-02-28", ECB_SPEECH, "the Finnish markka and the drachma"),
    "IEP": ("2002-02-09",
            "https://centralbank.ie/docs/default-source/consumer-hub-library/the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2",
            "The Irish pound ceased to be legal tender on 9 February 2002."),
    "ITL": ("2002-02-28", "https://www.bancaditalia.it/servizi-cittadino/servizi/cambio-banconote/cambio-lira-euro/",
            "Il 28 febbraio 2002 le banconote e le monete in lire hanno cessato di avere corso legale."),
    "LUF": ("2002-02-28", "https://www.bcl.lu/en/publications/bulletins_bcl/Bull_2001_2/Bulletin_2001_2_chap_4.pdf",
            "A partir du 1er mars, seuls les billets et pièces en euros auront cours légal"),
    "NLG": ("2002-01-27", "https://zoek.officielebekendmakingen.nl/stb-2001-652.pdf",
            "met ingang van 28 januari 2002 de gulden zijn hoedanigheid van wettig betaalmiddel verliest"),
    "PTE": ("2002-02-28",
            "https://www.bportugal.pt/sites/default/files/anexos/pdf-boletim/boletim_notas_e_moedas_2021_0.pdf",
            "perderam o respetivo curso legal no dia 1 de março de 2002"),
}


class TestTheEuroChangeoverDays:
    def test_the_batch_is_list_threes_2002_03(self):
        # Every code List Three gives "2002-03" for its latest row that the registry lists as withdrawn and replaced by
        # EUR: exactly the twelve (brief B: verify the list against S2 before starting).
        months = {c for c, r in WITHDRAWN.items() if r["iso_withdrawn"]["text"] == "2002-03" and r["replaced_by"] == "EUR"}
        assert months == set(CHANGEOVER)
        for code in CHANGEOVER:
            assert "2002-03" in {row["text"] for row in LIST_THREE["rows"] if row["code"] == code}, code

    def test_each_day_and_source(self):
        for code, (day, url, _quote) in CHANGEOVER.items():
            r = WITHDRAWN[code]
            assert (r["legal_tender_end"], r["legal_tender_end_source"]) == (day, url), code

    def test_each_note_quotes_its_source(self):
        for code, (_day, _url, quote) in CHANGEOVER.items():
            note = WITHDRAWN[code]["note"]
            assert note.startswith("Legal tender (2.0.0 C1): "), code
            assert quote in note, code

    def test_no_day_is_list_threes_month(self):
        # ADR 0018 rule 2: a month is not a day. None of the twelve days falls in 2002-03, the month List Three gives.
        assert [c for c, (day, _u, _q) in CHANGEOVER.items() if day.startswith("2002-03")] == []

    def test_the_four_that_ended_before_the_end_of_february(self):
        # Read carefully (brief B1): not every legacy currency lasted until 28 February 2002.
        early = {c: d for c, (d, _u, _q) in CHANGEOVER.items() if d != "2002-02-28"}
        assert early == {"DEM": "2001-12-31", "NLG": "2002-01-27", "IEP": "2002-02-09", "FRF": "2002-02-17"}

    def test_monaco_stays_null(self):
        # MCF (historical_non_iso): no allowed source states Monaco's day; it is not derived from the French franc's.
        mcf = HISTORICAL["MCF"]
        assert (mcf["legal_tender_end"], mcf["legal_tender_end_source"], mcf["recheck_date"]) == (None, None, recheck(mcf["code"]))


# --- 06: the irrevocable rates (brief, Part 2, B3) ---------------------------------------------------------------------

# Article 1 as EUR-Lex prints it: OJ L 359, 31.12.1998, p. 1 (https://eur-lex.europa.eu/eli/reg/1998/2866/oj/eng); GRD
# inserted by Council Regulation (EC) No 1478/2000, OJ L 167, 7.7.2000, p. 1 (https://eur-lex.europa.eu/eli/reg/2000/1478/oj/eng).
ARTICLE_1 = {
    "BEF": "40,3399", "DEM": "1,95583", "ESP": "166,386", "FRF": "6,55957", "IEP": "0,787564", "ITL": "1 936,27",
    "LUF": "40,3399", "NLG": "2,20371", "ATS": "13,7603", "PTE": "200,482", "FIM": "5,94573", "GRD": "340,750",
}


class TestTheEuroConversionRates:
    def test_each_rate_is_article_1s_exactly(self):
        from decimal import Decimal

        for code, printed in ARTICLE_1.items():
            want = Decimal(printed.replace(" ", "").replace(",", "."))
            assert Decimal(repr(WITHDRAWN[code]["conversion_rate"])) == want, code

    def test_the_direction_is_units_of_this_currency_per_euro(self):
        # The schema's direction, the same as CUC's sourced rate: 24 CUP per CUC, so 1/24 CUC per CUP.
        assert WITHDRAWN["CUC"]["conversion_rate"] == 1 / 24
        assert all(WITHDRAWN[c]["replaced_by"] == "EUR" and WITHDRAWN[c]["conversion_rate"] > 0.5 for c in ARTICLE_1)

    def test_each_note_cites_the_regulation(self):
        for code, printed in ARTICLE_1.items():
            note = WITHDRAWN[code]["note"]
            assert "Council Regulation (EC) No 2866/98" in note, code
            assert f"fixes 1 euro at {printed};" in note, code
            assert ("Council Regulation (EC) No 1478/2000" in note) == (code == "GRD"), code
            assert "ECB Council Regulation" not in note, code


# --- 07: the euro legacy minor units (brief, Part 2, B4) ---------------------------------------------------------------

MINOR_UNIT_SOURCES = {
    "IEP": ("https://www.irishstatutebook.ie/1969/en/act/pub/0023/sec0002.html",
            "shall be known as the new penny and shall be one-hundredth part of an Irish pound"),
    "NLG": ("https://zoek.officielebekendmakingen.nl/stb-1998-713.pdf", "de gulden is verdeeld in honderd centen"),
}


class TestTheEuroLegacyMinorUnits:
    def test_two_are_sourced_and_their_recheck_date_clears(self):
        for code, (url, phrase) in MINOR_UNIT_SOURCES.items():
            r = WITHDRAWN[code]
            assert (r["minor_units"], r["minor_units_source"], r["recheck_date"]) == (2, url, None), code
            assert "Minor unit (2.0.0 C1): " in r["note"] and phrase in r["note"], code

    def test_the_ten_others_keep_their_deadline(self):
        others = sorted(set(CHANGEOVER) - set(MINOR_UNIT_SOURCES))
        assert len(others) == 10
        for code in others:
            r = WITHDRAWN[code]
            assert (r["minor_units_source"], r["recheck_date"]) == (None, recheck(r["code"])), code
            assert "Minor unit (2.0.0 C1)" not in r["note"], code

    def test_a_minor_unit_source_is_never_iso_org_and_matches_the_value(self):
        # One-hundredth part: two decimal places, the registry's minor_units for both.
        for code in MINOR_UNIT_SOURCES:
            assert "iso.org" not in WITHDRAWN[code]["minor_units_source"]
            assert WITHDRAWN[code]["minor_units"] == 2


# --- 08: the docs record batch 1 ----------------------------------------------------------------------------------------

README = (ROOT / "README.md").read_text(encoding="utf-8")
PROVENANCE = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")


class TestTheDocsStateTheProgress:
    def _counts(self):
        recs = list(WITHDRAWN.values()) + list(HISTORICAL.values())
        w_day = sum(1 for r in WITHDRAWN.values() if r["legal_tender_end"])
        h_day = sum(1 for r in HISTORICAL.values() if r["legal_tender_end"])
        mus = sum(1 for r in recs if r["minor_units_source"])
        return len(WITHDRAWN), len(HISTORICAL), w_day, h_day, mus, len(recs)

    def test_the_readme_counts_are_the_registrys(self):
        n_w, n_h, w_day, h_day, mus, n = self._counts()
        assert f"`legal_tender_end` (a sourced day on {w_day}, null on {n_w - w_day})" in README
        # 2.0.0 R1 (D3): the counts are the generated table's; the narrative is in docs/sourcing-log.md.
        assert f"| Last legal-tender day sourced | {w_day} of the {n_w} withdrawn records; {h_day} of the {n_h} " \
               "`historical_non_iso` records |" in README and h_day == 0
        assert f"on none of the {n_h} `historical_non_iso` records" in SOURCING_LOG
        # 2.0.0 C4 (owner decision A): a code that was never notes or coins has a null day and a source; it is counted
        # apart, and the null days that wait for a source are the rest.
        na = sum(1 for r in list(WITHDRAWN.values()) + list(HISTORICAL.values()) if r["legal_tender_applicable"] is False)
        # 2.0.0 C6 (decision D2): a renaming has no day either, but its source is set; it is not "unsourced".
        renamed = sum(1 for r in list(WITHDRAWN.values()) + list(HISTORICAL.values()) if r.get("succession") == "renaming")
        assert f"| Last day null and unsourced | {n - w_day - h_day - na - renamed} of the {n} |" in README
        assert f"| Not applicable (`legal_tender_applicable` false: never notes or coins) | {na} of the {n} |" in README
        assert f"| Minor unit sourced (`minor_units_source`) | {mus} of the {n} |" in README
        assert "each with a `recheck_date` (2027-06-30 or 2028-06-30, by what blocks it" in SOURCING_LOG  # R1 (D1)
        assert f"Set on {mus} of the {n} records" in README

    def test_provenance_claims_no_unrecorded_rate_cross_check(self):
        assert "ECB Council Regulation" not in PROVENANCE
        assert "Cross-checked against each member state's central bank announcement" not in PROVENANCE
        assert "`tests/test_c1_sources.py` holds the twelve 2002 rates to Article 1" in PROVENANCE
