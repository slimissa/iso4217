"""2.0.0 session C12: "the last batch leaves a map, not a guess". Legal-tender batch C12 (Asia, the Middle East, Iceland,
Malta, Monaco, Timor). Each value C12 sets, keeps or removes, held to the text that states it (SPEC.md of the C12 patch
set lists the documents, their URLs and the map of what is still open).

  01  Batch C12: no day; a dated "Legal tender (2.0.0 C12):" passage on each of the 11 records; ISJ's re-read named.
  02  Batch C12: ILP, ILR, ISJ rates sourced (replacements); MTP a renaming (Act No. XIII of 1983); others unchanged.
  03  The batch notes open with List Three's facts; the unsourced openings (and MCF's peg) are quoted.
  04  The README records C12.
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
README = (ROOT / "README.md").read_text(encoding="utf-8")
RECHECK = "2027-06-30"

IS35 = "https://www.althingi.is/lagasafn/pdf/122b/1979035.pdf"
BOI_SYS = "https://boi.org.il/en/economic-roles/coins/currency-system/"
BOI_NIS = "https://boi.org.il/en/economic-roles/notes/first-series-of-the-new-sheqel"
MT83 = ("https://parlament.mt/api/v1/media/2337691d-1f33-4c10-b70c-c2e714c19906/"
        "act-13-of-1983-central-bank-of-malta-amendment-act.pdf")
BATCH = ["LAJ", "ILP", "ILR", "MTP", "BUK", "VNC", "ISJ", "MVQ", "YDD", "TPE", "MCF"]
# 2.0.0 R1 (P1): ISJ's day is sourced from the enacted 7. gr., read in full (tests/test_r1_sources.py).
NO_DAY = [c for c in BATCH if c != "ISJ"]


# --- 01: legal tender ----------------------------------------------------------------------------------------------------

class TestLegalTender:
    @pytest.mark.parametrize("code", NO_DAY)
    def test_no_day_and_a_dated_passage(self, code):
        r = ALL[code]
        assert r["legal_tender_end"] is None and r["legal_tender_applicable"] is True and r["recheck_date"] == recheck(r["code"])
        assert r["note"].count("Legal tender (2.0.0 C12):") == 1
        if code != "MTP":
            assert r["legal_tender_end_source"] is None
            assert "legal_tender_end is null" in r["note"].split("Legal tender (2.0.0 C12):", 1)[1]

    def test_isj_names_the_reading_that_would_settle_it(self):
        n = WITHDRAWN["ISJ"]["note"]
        assert '"hætta að vera lögmætur gjaldmiðill í lögskiptum manna"' in n
        # 2.0.0 R1 (P1): the reading C12 named was taken; the day is the one it said it would give.
        assert "the day on which they cease, 1 July 1981, was returned only in paraphrase" not in n
        assert '"Frá og með 1. júlí 1981 skulu seðlar þeir og mynt, sem út var gefin fyrir 1. janúar 1981, hætta að ' in n
        r = WITHDRAWN["ISJ"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == ("1981-06-30", IS35)
        assert r["note"].count("Legal tender (2.0.0 C12):") == 1 and r["note"].count("Legal tender (2.0.0 R1):") == 1

    def test_first_days_are_not_last_days(self):
        assert '"On February 22, 1980 the sheqel was declared legal tender' in WITHDRAWN["ILP"]["note"]
        assert "That is the sheqel's first day" in WITHDRAWN["ILP"]["note"]
        assert "That is the new sheqel's first day" in WITHDRAWN["ILR"]["note"]
        assert "it entered into force on 24 January 2000" in WITHDRAWN["TPE"]["note"]
        assert "but not the escudo" in WITHDRAWN["TPE"]["note"]

    def test_the_french_franc_is_not_monaco_s(self):
        assert "The French franc's end (2002-02-17, Council Regulation and the ECB) is France's, not Monaco's" in \
            HISTORICAL["MCF"]["note"]


# --- 02: rates, successors, succession -----------------------------------------------------------------------------------

SOURCED = {"ILP": ("ILR", 10.0, BOI_SYS, '"From February 24, 1980: One Sheqel (IS) = 10 Israeli pounds"'),
           "ILR": ("ILS", 1000.0, BOI_NIS, '"equal to 1,000 old sheqalim"'),
           "ISJ": ("ISK", 100.0, IS35, '"Frá og með 1. janúar 1981 hundraðfaldast verðgildi krónunnar. Jafngildir þá '
                                       'ein ný króna eitt hundrað gömlum krónum, og á sama hátt jafngildir einn eyrir '
                                       'nýrrar krónu einni gamalli krónu."')}  # 2.0.0 R1 (P2): the full sentence
UNSOURCED = {"LAJ": ("LAK", 100.0), "YDD": ("YER", 26.0)}
NO_RATE = {"BUK": "MMK", "VNC": "VND", "MVQ": "MVR", "TPE": "USD", "MCF": "EUR"}


class TestSuccessors:
    @pytest.mark.parametrize("code", sorted(SOURCED))
    def test_sourced_replacements(self, code):
        r = ALL[code]
        succ, rate, src, quote = SOURCED[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == (
            succ, rate, src, "replacement")
        assert quote in r["note"] and r["note"].count("Conversion rate (2.0.0 C12):") == 1

    def test_mtp_is_a_renaming(self):
        r = WITHDRAWN["MTP"]
        assert (r["succession"], r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"],
                r["legal_tender_end_source"], r["legal_tender_end"]) == ("renaming", "MTL", 1.0, MT83, MT83, None)
        assert '"shall have effect only as a change in the English name of the said currency"' in r["note"]
        assert '"The unit of currency in Malta shall be the Maltese lira"' in r["note"]
        assert "MTL" in WITHDRAWN

    @pytest.mark.parametrize("code", sorted(UNSOURCED))
    def test_unsourced_values_unchanged(self, code):
        r = ALL[code]
        assert (r["replaced_by"], r["conversion_rate"]) == UNSOURCED[code]
        assert r["conversion_rate_source"] is None and r["succession"] is None and r["recheck_date"] == recheck(r["code"])

    @pytest.mark.parametrize("code", sorted(NO_RATE))
    def test_no_rate(self, code):
        r = ALL[code]
        assert r["replaced_by"] == NO_RATE[code] and r["conversion_rate"] is None and r["succession"] is None

    def test_each_successor_exists_and_no_chain_loops(self):
        for code in BATCH:
            seen, c = set(), code
            while c is not None and c in ALL:
                assert c not in seen, f"{code}: the chain loops at {c}"
                seen.add(c)
                c = ALL[c]["replaced_by"]
            assert c is None or c in ACTIVE, (code, c)
        assert WITHDRAWN["ILP"]["replaced_by"] == "ILR"


# --- 03: notes -----------------------------------------------------------------------------------------------------------

OLD_OPENINGS = {
    "LAJ": "Revalued at 100:1 into the Lao Kip (LAK) on 1980-01-01.",
    "ILP": "Revalued at 10:1 into the Israeli Shekel (ILR) on 1980-02-24.",
    "ILR": "Revalued at 1000:1 into the Israeli New Shekel (ILS) on 1986-01-01.",
    "MTP": "Replaced at 1:1 by the Maltese Lira (MTL) on 1972-05-31.",
    "BUK": "Renamed at 1:1 to the Myanmar Kyat (MMK) on 1989-06-18 when Burma was renamed Myanmar.",
    "VNC": "Replaced at 1:1 by the Vietnamese Dong (VND) on 1978-05-03 after the reunification of Vietnam.",
    "ISJ": "Replaced at 1:1 by the Icelandic Króna (ISK) on 1981-01-01.",
    "MVQ": "Replaced at 1:1 by the Maldivian Rufiyaa (MVR) on 1981-02-01.",
    "YDD": "Replaced at 26:1 by the Yemeni Rial (YER) on 1990-05-22",
    "TPE": "Replaced by the US Dollar on 2002-01-01 after East Timor's independence.",
}


class TestNotes:
    @pytest.mark.parametrize("code", sorted(OLD_OPENINGS))
    def test_the_opening_is_list_three_and_the_old_one_is_quoted(self, code):
        n = WITHDRAWN[code]["note"]
        assert n.startswith(f'ISO List Three (SIX, published 2026-01-01) names it "{WITHDRAWN[code]["iso_name"]}", ')
        assert f'Until 2.0.0 C12 this note began "{OLD_OPENINGS[code]}' in n

    def test_mcf_peg_quoted_not_stated(self):
        n = HISTORICAL["MCF"]["note"]
        assert n.startswith("No conversion rate (2.0.0 C2, owner decision P2):")
        assert n.count("Pegged 1:1 to FRF.") == 1 and 'this note said "Pegged 1:1 to FRF.", a peg no Monegasque' in n


# --- 04: the docs --------------------------------------------------------------------------------------------------------

class TestTheDocsRecordC12:
    def test_the_readme(self):
        assert ("Batch C12, the last legal-tender batch (Asia, the Middle East, Iceland, Malta, Monaco and Timor: LAJ, ILP, "
                "ILR, MTP, BUK, VNC, ISJ, MVQ, YDD, TPE, MCF), sourced no last day and four rates") in SOURCING_LOG
        assert "MTP, a renaming (Malta's Act No. XIII of 1983" in SOURCING_LOG
