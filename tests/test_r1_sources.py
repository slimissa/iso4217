"""2.0.0 R1 ("release what is proven; date what is not"): what each patch of the session changed, held to the registry.

  01  P1: ISJ's last day, 1981-06-30, from Lög nr. 35/1979, 7. gr., read in full (Alþingi's Lagasafn, text layer).
  02  P2: the 18 quotes C12 listed as fragments or paraphrase, re-read: (a) ISJ's three in full, (b) DDM's Article 10(5)
      quoted, (c) ten records' quotes still fragments, each note saying so in a dated "Reading (2.0.0 R1)" passage.
  03  P3: the eleven codes no batch covered: XEU a replacement at 1 (Council Regulation (EC) No 1103/97); ADP, SDP, ECV,
      AYM notes; no last day and no rule A on any of the eleven.
  04  D1: ADR 0018, amendment of 2026-12-24, and validate_recheck_reason (tests/test_recheck_reason.py).
  05  D1: one "Recheck (2.0.0 R1):" passage on every record with a recheck_date, its categories those of
      tests/recheck_reasons.py and its date their earliest.
  06  D2: active and non_iso symbols that were their own code: 12 null, 6 kept with the issuer's or project's quote.
  07  D2: the active_non_iso_format fixture group (tests/test_wrapper_adr0018_fields.py).
  08  D3: README counters generated, the narrative in docs/sourcing-log.md (tests/test_sourcing_progress.py).
  09  The docs record R1.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
ALL = {**WITHDRAWN, **HISTORICAL}
ACTIVE = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
NON_ISO = {r["code"]: r for v in REGISTRY["non_iso"].values() for r in v}
LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")
CONTRIBUTING = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402
from recheck_reasons import CATEGORY_DATE, CATEGORY_DATE_AFTER_RETRY, RECHECK_REASONS, RECHECKED_IN_D1, recheck  # noqa: E402

IS35 = "https://www.althingi.is/lagasafn/pdf/122b/1979035.pdf"
EL1103 = "https://eur-lex.europa.eu/eli/reg/1997/1103/oj"


# --- 01: P1 --------------------------------------------------------------------------------------------------------------

class TestIsj:
    def test_the_day_and_its_source(self):
        r = WITHDRAWN["ISJ"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["legal_tender_applicable"]) == (
            "1981-06-30", IS35, True)

    def test_the_enacted_sentence_is_quoted_in_full(self):
        n = WITHDRAWN["ISJ"]["note"]
        assert ('"Frá og með 1. júlí 1981 skulu seðlar þeir og mynt, sem út var gefin fyrir 1. janúar 1981, hætta að vera '
                'lögmætur gjaldmiðill í lögskiptum manna."') in n
        assert "an end of exchange, not of legal tender" in n
        assert n.count("Legal tender (2.0.0 R1):") == 1

    def test_c12s_paraphrase_sentences_are_gone(self):
        n = WITHDRAWN["ISJ"]["note"]
        assert "the day on which they cease, 1 July 1981, was returned only in paraphrase" not in n
        assert "Until the enacted 7. gr. is read in full, legal_tender_end is null" not in n
        assert "Both phrases were read as fragments returned by reading tools" not in n


# --- 02: P2 --------------------------------------------------------------------------------------------------------------

STILL_FRAGMENTS = ["HRD", "MKN", "BAD", "ALK", "DDM", "CSK", "MTP", "TPE", "ILP", "ILR"]
# 2.0.0 R2: the records whose R1 "Reading" passage became an R2 one: their saved documents were read in full,
# except TPE's, whose copy answers 404 (tests/test_r2_sources.py says what each found).
READ_IN_R2 = {"ALK", "BAD", "DDM", "HRD", "ILP", "ILR", "MKN", "MTP", "TPE"}


class TestTheFragments:
    def test_isj_is_read_in_full(self):
        n = WITHDRAWN["ISJ"]["note"]
        assert ("eitt hundrað gömlum krónum, og á sama hátt jafngildir einn eyrir nýrrar krónu einni gamalli krónu.\" "
                "(from and including") in n
        assert "search extract" not in n and "read in full from the PDF's text layer in 2.0.0 R1" in n

    def test_ddm_quotes_article_10_5(self):
        n = WITHDRAWN["DDM"]["note"]
        assert ('Article 10(5): "Mit Wirkung vom 1. Juli 1990 wird die Deutsche Mark als Währung in der Deutschen '
                'Demokratischen Republik eingeführt.') in n
        # 2.0.0 R2: the paraphrased rest of the paragraph is now quoted as printed (tests/test_r2_sources.py).
        assert "was returned only in a reading tool's paraphrase" not in n
        assert "alleiniges gesetzliches Zahlungsmittel." in n
        assert "Article 10(5), makes the Deutsche Mark legal tender" not in n
        assert WITHDRAWN["DDM"]["legal_tender_end"] is None and WITHDRAWN["DDM"]["conversion_rate"] is None

    def test_exactly_ten_records_still_rest_on_fragments(self):
        marked = sorted(c for c, r in ALL.items() if "Reading (2.0.0 R1):" in (r["note"] or ""))
        assert marked == sorted(set(STILL_FRAGMENTS) - READ_IN_R2)
        r2 = sorted(c for c, r in ALL.items() if "Reading (2.0.0 R2):" in (r["note"] or ""))
        assert r2 == sorted(READ_IN_R2)

    @pytest.mark.parametrize("code", STILL_FRAGMENTS)
    def test_each_says_its_quotes_are_fragments(self, code):
        n = ALL[code]["note"]
        if code in READ_IN_R2:
            assert n.count("Reading (2.0.0 R2):") == 1 and "Reading (2.0.0 R1):" not in n
            return
        assert n.count("Reading (2.0.0 R1): the quotes above from ") == 1
        assert "are fragments returned by a reading tool; a second reading in 2.0.0 R1 returned the same words" in n

    def test_the_values_they_support_stand_on_the_issuers_own_document(self):
        assert WITHDRAWN["HRD"]["conversion_rate_source"].startswith("https://narodne-novine.nn.hr/")
        assert HISTORICAL["MKN"]["conversion_rate_source"].startswith("https://www.nbrm.mk/")
        assert WITHDRAWN["ILP"]["conversion_rate_source"].startswith("https://boi.org.il/")
        assert WITHDRAWN["ILR"]["conversion_rate_source"].startswith("https://boi.org.il/")
        assert WITHDRAWN["MTP"]["conversion_rate_source"].startswith("https://parlament.mt/")


# --- 03: P3 --------------------------------------------------------------------------------------------------------------

ELEVEN = ["BEC", "BEL", "LUC", "LUL", "ESA", "SDP", "ADP", "ECV", "XEU", "XFO", "AYM"]


class TestTheEleven:
    def test_xeu_is_a_replacement_at_one(self):
        x = WITHDRAWN["XEU"]
        assert (x["replaced_by"], x["conversion_rate"], x["conversion_rate_source"], x["succession"]) == (
            "EUR", 1.0, EL1103, "replacement")
        assert '[...] shall be replaced by a reference to the euro at a rate of one euro to one ECU."' in x["note"]
        assert "Council Regulation (EC) No 1103/97" in x["note"] and "Conversion rate (2.0.0 R1):" in x["note"]

    def test_adp_no_longer_cites_a_regulation_that_does_not_fix_its_rate(self):
        n = WITHDRAWN["ADP"]["note"]
        assert n.startswith('ISO List Three (SIX, published 2026-01-01) names it "Andorran Peseta"')
        assert "names no Andorran peseta" in n and WITHDRAWN["ADP"]["conversion_rate_source"] is None

    def test_sdp_and_ecv_quote_their_former_openings(self):
        assert 'Until 2.0.0 R1 this note began "Replaced at 10:1 by the Sudanese Dinar (SDD) on 1992-01-09.' in \
            WITHDRAWN["SDP"]["note"]
        assert 'Until 2.0.0 R1 this note read "Indexation unit maintained by the Banco Central del Ecuador' in \
            WITHDRAWN["ECV"]["note"]

    def test_ayms_list_three_entry_decides_what_it_was(self):
        n = WITHDRAWN["AYM"]["note"]
        assert 'that name is the one ISO List One gives AZN (944, "Azerbaijan Manat")' in n
        assert WITHDRAWN["AYM"]["replaced_by"] is None and ACTIVE["AZN"]["iso_name"] == "Azerbaijan Manat"

    @pytest.mark.parametrize("code", ELEVEN)
    def test_no_day_and_no_rule_a(self, code):
        r = WITHDRAWN[code]
        assert (r["legal_tender_end"], r["legal_tender_applicable"]) == (None, True)

    @pytest.mark.parametrize("code", ["BEC", "BEL", "LUC", "LUL", "ESA", "XFO", "ADP", "XEU", "AYM"])
    def test_each_says_why(self, code):
        assert "Legal tender (2.0.0 R1): no issuer or gazette text was found" in WITHDRAWN[code]["note"]


# --- 05: D1 --------------------------------------------------------------------------------------------------------------

class TestTheRecheckReasons:
    OPEN = {c: r for c, r in ALL.items() if r["recheck_date"] is not None}

    def test_the_validator_passes_the_registry(self):
        assert validate.validate_recheck_reason(REGISTRY) == []

    def test_the_table_covers_exactly_the_open_records(self):
        assert set(RECHECK_REASONS) == set(self.OPEN)

    @pytest.mark.parametrize("code", sorted(RECHECK_REASONS))
    def test_the_passage_names_the_tables_categories(self, code):
        r = ALL[code]
        # 2.0.0 R2: a later session rewrites the passage under its own tag (ADR 0018, amendment of 2026-12-24, point 6).
        # 2.0.3 D1 (owner decision D2): a record re-checked with a dated attempt carries a "2.0.3 D1" passage and
        # answers to the after-retry table (tests/test_d1_sources.py).
        tag = r"2\.0\.3 D1" if code in RECHECKED_IN_D1 else r"2\.0\.0 R[12]"
        assert re.search(r"Recheck \(" + tag + r"\): " + re.escape(", ".join(RECHECK_REASONS[code])) + r"\.",
                         r["note"])
        dates = CATEGORY_DATE_AFTER_RETRY if code in RECHECKED_IN_D1 else CATEGORY_DATE
        assert r["recheck_date"] == recheck(code) == min(dates[c] for c in RECHECK_REASONS[code])

    def test_the_counts(self):
        dates = [r["recheck_date"] for r in self.OPEN.values()]
        assert (len(dates), dates.count("2027-06-30"), dates.count("2027-12-31"), dates.count("2028-06-30")) == (126, 0, 7, 119)  # 2.0.3 D1: GWP, MLF, ECS, ILP; seven at 2027-12-31; 2.0.0 R2: HRD, MKN, ILR, ALK, BAD, TPE
        cats = [c for v in RECHECK_REASONS.values() for c in v]
        assert {k: cats.count(k) for k in CATEGORY_DATE} == {
            "retry-source": 4, "mirror-only": 4, "two-readings": 7, "no-text-found": 126}  # 2.0.3 D1: GWP, MLF, ILP; ECS


# --- 06: D2 --------------------------------------------------------------------------------------------------------------

NULLED = ["BOV", "CHE", "CHW", "CLF", "COU", "MXV", "USN", "UYI", "UYW", "VED", "FRAX", "TUSD"]
# 2.0.0 R2 (P1): USDP left KEPT: "1 USDP = 1 USD" is a formula of codes, not a sign (tests/test_r2_sources.py).
KEPT = {"CHF": '"The Swiss National Bank reports a profit of CHF 26.1 billion for 2025"',
        "XRP": '"Base reserve: 1 XRP"',
        "SOL": '"Every transaction pays a base fee of 0.000005 SOL (5,000 lamports)."',
        "BNB": '"becoming a validator on the BSC requires a minimum self-delegation of 2000 BNB"',
        "ADA": '"This costs a deposit (currently 2 ADA on mainnet, returned when you deregister)"'}


class TestTheSymbols:
    BOTH = {**ACTIVE, **NON_ISO}

    def test_only_the_quoted_codes_are_their_own_symbol(self):
        assert {c for c, r in self.BOTH.items() if r.get("symbol") == c} == set(KEPT)

    @pytest.mark.parametrize("code", NULLED)
    def test_the_nulled(self, code):
        r = self.BOTH[code]
        assert r["symbol"] is None
        assert f'Symbol (2.0.0 R1, owner decision D2): until 2.0.0 R1 symbol was "{code}", the code itself;' in r["note"]

    @pytest.mark.parametrize("code", sorted(KEPT))
    def test_the_kept_quote_their_writer(self, code):
        r = self.BOTH[code]
        assert r["symbol"] == code
        assert f'Symbol (2.0.0 R1, owner decision D2): "{code}", the code, kept:' in r["note"] and KEPT[code] in r["note"]


# --- 09: the docs --------------------------------------------------------------------------------------------------------

class TestTheDocs:
    def test_the_log_records_r1(self):
        r1 = LOG.split("## 2.0.0 R1: release what is proven, date what is not", 1)[1]
        for s in ("ISJ's last day** is 1981-06-30", "Owner decision D1", "Owner decision D2", "Owner decision D3",
                  "XEU is a replacement at\n  1, from Council Regulation (EC) No 1103/97"):
            assert s in r1, s

    def test_contributing_states_the_recheck_passage_and_the_generator(self):
        # 2.0.0 R2: the tag names the session that last wrote the passage (ADR 0018, amendment of 2026-12-24).
        assert '"Recheck (<version> <session>): <category>[, <category>...]."' in CONTRIBUTING
        assert "python3 tools/sourcing_progress.py --write" in CONTRIBUTING
