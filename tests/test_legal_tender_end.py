"""ADR 0018, v2.0.0 (A2 patch 03): legal_tender_end comes from an issuer document that states the day, or it is null.

Three records keep a day, each from a document that states that exact day (an issuer: a central bank, an official gazette,
or a SIX amendment, per ADR 0018's source table):

  CUC 2021-06-30  SIX ISO 4217 amendment 178 (4 February 2025): "The withdrawal process was completed within 180 days,
                  ending on June 30, 2021". Not the Gaceta (Resolución 177/2020), which gives a 180-day period from
                  1 January 2021 and no day; it stays the source of the rate.
  USS 2014-03-28  SIX ISO 4217 amendment 158, dated 28 March 2014: "With immediate effect, the following change is made".
                  Until 2.0.0 C4: USS was a funds code, never notes or coins (owner decision A), and that date is ISO's
                  removal of the code; its legal_tender_end is null and legal_tender_applicable false (NEVER below).
  ANG 2025-06-30  Centrale Bank van Curaçao en Sint Maarten: "you can make cash payments in NAf until June 30, 2025."

2.0.0 C1 sources twelve more, the currencies of the 2002 euro changeover, each from its issuer, its official gazette or
the ECB (owner's brief, Part 2): ATS, BEF, DEM, ESP, FIM, FRF, GRD, IEP, ITL, LUF, NLG, PTE.

Every other withdrawn record: legal_tender_end null, legal_tender_end_source null, recheck_date by what blocks it (2.0.0 R1, tests/recheck_reasons.py; the sourcing
batches' deadline). A sourced day keeps that recheck date while its minor unit has no source (2.0.0 C1, owner decision
P4: CUC, ANG); USS has both, so its recheck_date is null. withdrawn_date, its deprecated alias, is removed in 2.0.0
(owner decision O2): consumers read legal_tender_end.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from recheck_reasons import recheck  # noqa: E402  (2.0.0 R1, decision D1)

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {c["code"]: c for c in REGISTRY["currencies"]["withdrawn"]}

A158 = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl_currency_iso_amendment_158.pdf"
A178 = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-178.pdf"
CBCS = "https://www.caribbean-guilder.com/faq"
# 2.0.0 C6 (owner decision D1): amendment 178 paraphrases, so CUC's day stands on Decreto-Ley 37/2021, Artículo 2.
GO51 = "https://www.gacetaoficial.gob.cu/sites/default/files/goc-2021-ex51.pdf"
SOURCED = {"CUC": ("2021-06-30", GO51), "ANG": ("2025-06-30", CBCS)}  # USS: in NEVER since 2.0.0 C4
# 2.0.0 C1 (B1, B2): the twelve currencies of the 2002 euro changeover; each quote is in the record's note and
# in tests/test_c1_sources.py.
ECB_SPEECH = "https://www.ecb.europa.eu/press/key/date/2002/html/sp020228.en.html"
SOURCED.update({
    "ATS": ("2002-02-28", "https://www.ris.bka.gv.at/Dokumente/BgblPdf/2000_72_1/2000_72_1.pdf"),
    "BEF": ("2002-02-28", ECB_SPEECH),
    "DEM": ("2001-12-31", "https://www.bundesbank.de/de/aufgaben/bargeld/haeufig-gestellte-fragen-faq-/haeufig-gestellte-fragen-zu-dm-muenzen"),
    "ESP": ("2002-02-28", "https://www.bde.es/f/webbde/Secciones/SalaPrensa/NotasInformativas/01/Arc/Fic/pres293.pdf"),
    "FIM": ("2002-02-28", "https://suomenpankki.fi/globalassets/bof/fi/raha-ja-maksaminen/setelit-ja-kolikot/rahojen-aiheiden-kaytto---ohje-17.11.2023.pdf"),
    "FRF": ("2002-02-17", "https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000000409970"),
    "GRD": ("2002-02-28", ECB_SPEECH),
    "IEP": ("2002-02-09", "https://centralbank.ie/docs/default-source/consumer-hub-library/the-irish-pound-from-origins-to-emu.pdf?sfvrsn=2"),
    "ITL": ("2002-02-28", "https://www.bancaditalia.it/servizi-cittadino/servizi/cambio-banconote/cambio-lira-euro/"),
    "LUF": ("2002-02-28", "https://www.bcl.lu/en/publications/bulletins_bcl/Bull_2001_2/Bulletin_2001_2_chap_4.pdf"),
    "NLG": ("2002-01-27", "https://zoek.officielebekendmakingen.nl/stb-2001-652.pdf"),
    "PTE": ("2002-02-28", "https://www.bportugal.pt/sites/default/files/anexos/pdf-boletim/boletim_notas_e_moedas_2021_0.pdf"),
})
# 2.0.0 C2 (B1, B2): the nine later euro adopters; each quote is in the record's note and in tests/test_c2_sources.py.
ECB_CHANGEOVER = "https://www.ecb.europa.eu/euro/changeover/{}/html/index.en.html"
SOURCED.update({
    "SIT": ("2007-01-14", ECB_CHANGEOVER.format("slovenia")),
    "CYP": ("2008-01-31", ECB_CHANGEOVER.format("cyprus")),
    "MTL": ("2008-01-31", ECB_CHANGEOVER.format("malta")),
    "SKK": ("2009-01-16", ECB_CHANGEOVER.format("slovakia")),
    "EEK": ("2011-01-14", ECB_CHANGEOVER.format("estonia")),
    "LVL": ("2014-01-14", ECB_CHANGEOVER.format("latvia")),
    "LTL": ("2015-01-15", "https://e-seimas.lrs.lt/rs/legalact/TAD/c0c22033d44011e39bf688e133d06adf"),  # 2.0.0 C3: the law
    "HRK": ("2023-01-14", "https://narodne-novine.nn.hr/clanci/sluzbeni/2022_07_85_1302.html"),
    "BGN": ("2026-01-31", ECB_CHANGEOVER.format("bulgaria")),
})
# 2.0.0 C3 (batch 3, B1 and B2): four of the ten 2005-2023 redenominations; each quote is in the record's note and in
# tests/test_c3_sources.py. ROL, AZM, GHC, BYR, MRO and STD stay null (no document read; URLs listed in SPEC.md).
SOURCED.update({
    "TRL": ("2005-12-31", "https://www3.tcmb.gov.tr/ytlkampanya/ytlsitedokuman/tcmb/YTLHUKUKIBOYUTDokuman.pdf"),
    "MZM": ("2012-12-31", "https://www.bancomoc.mz/media/uz3lu15c/aviso_3_ggbm_2006.pdf"),
    "ZMK": ("2013-06-30", "https://www.parliament.gov.zm/node/3128"),  # 2.0.0 C4 (P2): the National Assembly
    "AZM": ("2006-12-31", "https://e-qanun.az/framework/7363"),  # 2.0.0 C4 (P3): Presidential Decree No. 189
    "RUR": ("1998-12-31", "https://www.cbr.ru/Collection/Collection/File/7815/ar_1998.pdf"),  # 2.0.0 C5: Bank of Russia
    # 2.0.0 C6 (owner decision D1): amendment 142 quotes the issuer's transition rules with the day.
    "TMM": ("2009-12-31", "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/"
                          "amendments/dl_currency_iso_amendment_142.pdf"),
    "SLL": ("2023-12-31", "https://www.six-group.com/dam/download/banking-services/interbank-clearing/en/news/"
                          "public-notice-redenomination-leone.pdf"),  # 2.0.0 C4 (P1): the BSL notice
})
# 2.0.0 C10 (batch C10): each quote is in the record's note and in tests/test_c10_sources.py.
SOURCED.update({
    "UAK": ("1996-09-16", "https://bank.gov.ua/en/archive-news/all/21195748-the-ukrainian-hryvnia-marks-its-19th-anniversary"),
    "LTT": ("1993-07-20", "https://www.lb.lt/lt/naujienos/litui-30-nacionalines-valiutos-ivedimo-istorija-ir-paslaptys"),
    "LVR": ("1993-10-17", "https://likumi.lv/ta/id/233443"),  # from 18 October 1993 no longer a means of payment
    "PLZ": ("1996-12-31", "https://eli.gov.pl/eli/DU/1994/386/ogl/pol/pdf"),
})
# 2.0.0 R1 (P1): Lög nr. 35/1979, 7. gr., read in full; the quote is in the note and in tests/test_r1_sources.py.
SOURCED["ISJ"] = ("1981-06-30", "https://www.althingi.is/lagasafn/pdf/122b/1979035.pdf")
# 2.0.3 D1: the BCEAO's communiqué of 1984, reproduced in its history of the UMOA, Tome II, p. 551 (tests/test_d1_sources.py).
SOURCED["MLF"] = ("1984-05-31", "https://www.bceao.int/sites/default/files/inline-files/TOME-II_Histoire_de_l-UMOA.pdf")
RECHECK = "2027-06-30"
# 2.0.0 C4 (owner decision A, ADR 0018 amendment of 2026-12-15): codes that were never notes or coins. No day, because
# there is none; legal_tender_end_source is the text that shows what each code is. USS's 2014-03-28 (amendment 158's
# date) was ISO's removal of the code, not a legal-tender day.
LIST_THREE = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/lists/list-three.xml"
SIX_AMENDMENTS = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
NEVER = {"USS": A158, "XRE": LIST_THREE, "XFU": LIST_THREE, "CHC": LIST_THREE, "ESB": LIST_THREE,
         "ZAL": "https://www.resbank.co.za/en/home/about-us/history"}


@pytest.mark.parametrize("code", sorted(SOURCED))
def test_a_sourced_day_is_kept_with_its_source(code):
    rec = WITHDRAWN[code]
    day, source = SOURCED[code]
    # 2.0.0 C1, owner decision P4; 2.0.0 C3, owner decision P4: a set rate needs its source too (USS's has none).
    rate_sourced = rec["conversion_rate"] is None or rec["conversion_rate_source"] is not None
    recheck_ = None if rec["minor_units_source"] is not None and rate_sourced else recheck(code)  # 2.0.0 R1 (D1)
    assert (rec["legal_tender_end"], rec["legal_tender_end_source"], rec["recheck_date"]) == (day, source, recheck_)


def test_cucs_day_cites_the_gaceta_not_amendment_178_and_its_rate_the_gaceta():
    cuc = WITHDRAWN["CUC"]
    # 2.0.0 C6 (decision D1): a SIX amendment sources a day only by quoting the issuer; 178 does not.
    assert cuc["legal_tender_end_source"] == GO51 != A178
    assert "amendment 178 (SIX, 4 February 2025)" in cuc["note"]  # kept as ISO's description
    assert cuc["source_url"].endswith("/goc-2020-ex73.pdf")  # the Gaceta: the rate, 1/24 (artículo TERCERO)


def test_no_other_record_has_a_day():
    sourced = {c for c, r in WITHDRAWN.items() if r.get("legal_tender_end") is not None}
    assert sourced == set(SOURCED)


@pytest.mark.parametrize("code", sorted(NEVER))
def test_a_code_that_was_never_cash_has_no_day_and_a_source(code):
    rec = WITHDRAWN[code]
    rate_sourced = rec["conversion_rate"] is None or rec["conversion_rate_source"] is not None
    recheck_ = None if rec["minor_units_source"] is not None and rate_sourced else recheck(code)  # 2.0.0 R1 (D1)
    assert (rec["legal_tender_applicable"], rec["legal_tender_end"], rec["legal_tender_end_source"],
            rec["recheck_date"]) == (False, None, NEVER[code], recheck_)


def test_every_other_record_was_cash():
    assert {c for c, r in WITHDRAWN.items() if r["legal_tender_applicable"] is False} == set(NEVER)


# 2.0.0 C6 (owner decision D2): renamings. No day, because the notes did not stop being legal tender; the source is the
# text that shows the renaming.
RENAMED = {"GHP": SIX_AMENDMENTS + "dl_currency_iso_amendment_139.pdf",
           "ZWN": SIX_AMENDMENTS + "dl_currency_iso_amendment_133.pdf",
           # 2.0.0 C7: Lei 8.024 and the Banco Central do Brasil's Resolução 1.689 (the notes carried on as cruzeiros).
           "BRN": "https://www.bcb.gov.br/pre/normativos/res/1990/pdf/res_1689_v2_l.pdf",
           # 2.0.0 C12: Malta's Act No. XIII of 1983, a change in the English name of the currency only.
           "MTP": ("https://parlament.mt/api/v1/media/2337691d-1f33-4c10-b70c-c2e714c19906/"
                   "act-13-of-1983-central-bank-of-malta-amendment-act.pdf")}


@pytest.mark.parametrize("code", sorted(RENAMED))
def test_a_renaming_has_no_day_and_a_source(code):
    rec = WITHDRAWN[code]
    assert (rec["succession"], rec["legal_tender_applicable"], rec["legal_tender_end"], rec["legal_tender_end_source"],
            rec["recheck_date"]) == ("renaming", True, None, RENAMED[code], recheck(rec["code"]))


def test_every_other_record_is_not_a_renaming():
    assert {c for c, r in WITHDRAWN.items() if r["succession"] == "renaming"} == set(RENAMED)


@pytest.mark.parametrize("code", sorted(set(WITHDRAWN) - set(SOURCED) - set(NEVER) - set(RENAMED)))
def test_an_unsourced_day_is_null_with_a_recheck_date(code):
    rec = WITHDRAWN[code]
    assert (rec["legal_tender_end"], rec["legal_tender_end_source"], rec["recheck_date"]) == (None, None, recheck(rec["code"]))


def test_the_alias_withdrawn_date_is_gone():
    # 2.0.0 C0 (owner decision O2): removed in the release that introduces legal_tender_end, not one release later.
    assert [c for c, r in WITHDRAWN.items() if "withdrawn_date" in r] == []
    assert [r["code"] for r in REGISTRY["historical_non_iso"] if "withdrawn_date" in r] == []


def test_every_record_has_the_three_keys():
    for code, rec in WITHDRAWN.items():
        assert {"legal_tender_end", "legal_tender_end_source", "recheck_date"} <= set(rec), code


def test_no_source_is_iso_org():
    assert not [c for c, r in WITHDRAWN.items() if "iso.org" in (r.get("legal_tender_end_source") or "")]


def test_code_lifetime_is_isos_and_independent_of_the_legal_tender_day():
    # ADR 0006 as amended in v2.0.0 (owner decision O2): `to` is ISO's month, iso_withdrawn.to, whatever the issuer's
    # day; it no longer mirrors withdrawn_date. ANG shows the two facts differ: ISO delisted it in 2025-03, and cash
    # payments in NAf were accepted until 2025-06-30.
    for code, rec in WITHDRAWN.items():
        assert rec["code_lifetime"]["to"] == rec["iso_withdrawn"]["to"], code
    assert WITHDRAWN["FRF"]["code_lifetime"]["to"] == "2002-03"
    assert (WITHDRAWN["ANG"]["code_lifetime"]["to"], WITHDRAWN["ANG"]["legal_tender_end"]) == ("2025-03", "2025-06-30")
