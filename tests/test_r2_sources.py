"""2.0.0 R2 ("nothing ships that says it is unchecked"): what session R2 read and what it changed.

s01 USDP's symbol (a formula's code), s02 the non_iso to-dos and the rule against them, s03 the six documents of HRD,
MKN, ILP, ILR, MTP and XEU read in full, s04 DDM from Article 10 of the Staatsvertrag and the 1991 coin notice, s05
ALK's booklet read in full (its rate kept null), s06 BAD and TPE, s07 the docs. Each class is the guard its mutants in
tests/test_v200_mutations.py are run against.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))

import validate  # noqa: E402
from recheck_reasons import RECHECK_REASONS, recheck  # noqa: E402

REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
ACTIVE = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
NON_ISO = {r["code"]: r for group in REGISTRY["non_iso"].values() for r in group}
OLD = WITHDRAWN | HISTORICAL
README = (ROOT / "README.md").read_text(encoding="utf-8")
LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")
CONTRIBUTING = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")


def passage(note, tag):
    """The dated passage of a note that starts with tag, up to the next dated passage."""
    start = note.index(tag)
    nxt = re.search(r" [A-Z][a-z]+(?: [a-z]+)* \(2\.0\.0 [A-Z]+\d+(?:, owner decision [A-Z]\d+)?\):", note[start + len(tag):])
    return note[start:start + len(tag) + nxt.start()] if nxt else note[start:]


# --- 01: USDP's symbol ----------------------------------------------------------------------------------------------

class TestUsdp:
    def test_symbol_is_null(self):
        assert NON_ISO["USDP"]["symbol"] is None

    def test_the_note_says_why(self):
        p = passage(NON_ISO["USDP"]["note"], "Symbol (2.0.0 R2):")
        assert 'until 2.0.0 R2 symbol was "USDP", the code itself' in p
        assert '"1 USDP = 1 USD" is a conversion formula: it writes two codes, not a sign' in p
        assert "(1 USDP = 1 USD)" in p and "format prints the code in its place" in p

    def test_the_five_that_keep_their_code(self):
        kept = {"CHF": ACTIVE["CHF"]["symbol"]} | {c: NON_ISO[c]["symbol"] for c in ("XRP", "SOL", "BNB", "ADA")}
        assert kept == {c: c for c in ("CHF", "XRP", "SOL", "BNB", "ADA")}

    def test_provenance_counts_the_symbol(self):
        prov = (ROOT / "docs" / "PROVENANCE.md").read_text(encoding="utf-8")
        assert "USDP" in prov


# --- 02: the to-dos ---------------------------------------------------------------------------------------------------

SEVEN = ["XRP", "SOL", "BNB", "ADA", "DOGE", "FRAX", "TUSD"]


class TestTheToDos:
    def test_no_note_carries_one(self):
        assert validate.validate_note_todos(REGISTRY) == []

    @pytest.mark.parametrize("code", SEVEN)
    def test_each_rank_says_it_is_a_snapshot(self, code):
        p = passage(NON_ISO[code]["note"], "Market cap rank (2.0.0 R2):")
        assert p.startswith(f"Market cap rank (2.0.0 R2): {NON_ISO[code]['market_cap_rank']} is the snapshot")
        assert "tools/refresh_market_caps.py" in p and "not a check" in p

    @pytest.mark.parametrize("code, day, quote", [
        ("SOL", "2020-03-16", "the proper infrastructure to launch Mainnet Beta on March 16th"),
        ("ADA", "2017-09-29", "Cardano's genesis launched the Byron era on September 29, 2017"),
        ("DOGE", "2013-12-06", "On December 6th, 2013, Dogecoin was launched"),
    ])
    def test_introduced_quoted(self, code, day, quote):
        assert NON_ISO[code]["introduced"] == day
        assert quote in passage(NON_ISO[code]["note"], "Introduced (2.0.0 R2):")

    def test_xrps_day_is_a_placeholder_and_says_so(self):
        p = passage(NON_ISO["XRP"]["note"], "Introduced (2.0.0 R2):")
        assert NON_ISO["XRP"]["introduced"] == "2012-06-01" and "The XRP Ledger first launched in June 2012." in p

    def test_tusds_entity_is_its_sites(self):
        r = NON_ISO["TUSD"]
        assert r["entity"] == "TrueUSD"
        p = passage(r["note"], "Entity (2.0.0 R2):")
        assert 'until 2.0.0 R2 entity was "Archblock (formerly TrustToken)"' in p and "© 2026 TrueUSD." in p

    def test_contributing_states_the_rule(self):
        assert "VERIFY, TODO, FIXME or TBD" in CONTRIBUTING and "NOTE_HAS_TODO" in CONTRIBUTING


# --- 03: HRD, MKN, ILP, ILR, MTP, XEU -----------------------------------------------------------------------------

class TestReadInFull:
    @pytest.mark.parametrize("code, cats", [
        ("HRD", ("two-readings", "no-text-found")),
        ("MKN", ("two-readings", "no-text-found")),
        ("ILR", ("no-text-found",)),
        ("ILP", ("no-text-found",)),  # 2.0.3 D1: its page read in full (tests/test_d1_sources.py)
    ])
    def test_the_recheck_reasons(self, code, cats):
        r = OLD[code]
        assert RECHECK_REASONS[code] == cats
        tag = "2.0.3 D1" if code == "ILP" else "2.0.0 R2"  # 2.0.3 D1 (owner decision D2)
        assert f"Recheck ({tag}): {', '.join(cats)}." in r["note"]
        assert r["recheck_date"] == recheck(code)

    @pytest.mark.parametrize("code, rate", [("HRD", 1000.0), ("MKN", 100.0), ("ILP", 10.0), ("ILR", 1000.0)])
    def test_no_rate_moved(self, code, rate):
        r = OLD[code]
        assert r["conversion_rate"] == rate and r["conversion_rate_source"] is not None
        assert r["legal_tender_end"] is None

    def test_hrd_point_vi(self):
        n = OLD["HRD"]["note"]
        assert '"Posebnim odlukama Narodne banke Hrvatske odredit će se' in n
        p = passage(n, "Reading (2.0.0 R2):")
        assert "items 665 and 682, read in full" in p and '"od vibnja 1994.' in p

    def test_ilps_ratio_is_only_implied_by_the_page_read(self):
        p = passage(OLD["ILP"]["note"], "Reading (2.0.0 R2):")
        assert "dropping one zero from the denominations of the pound series" in p
        assert "implies 10 to 1 but does not say it" in p and "still read only in a reading tool's fragments" in p

    def test_mtp_from_the_page_images(self):
        n = OLD["MTP"]["note"]
        assert "section 5(2), which the text layer garbles, on the page images, pages A 122 and A 123" in n
        assert '"shall have effect only as a change in the English name of the said currency"' in n

    def test_xeu_read_in_full(self):
        assert "read in full in 2.0.0 R2 from a copy of the EUR-Lex text saved on 2026-12-25" in OLD["XEU"]["note"]
        assert OLD["XEU"]["conversion_rate"] == 1.0


# --- 04: DDM ----------------------------------------------------------------------------------------------------------

class TestDdm:
    N = WITHDRAWN["DDM"]["note"]

    def test_article_10_5_as_printed(self):
        assert ("auf Deutsche Mark oder Pfennig lautenden Bundesmünzen sind vom 1. Juli 1990 an alleiniges gesetzliches "
                "Zahlungsmittel.") in self.N
        assert "im Verhältnis 1 zu 1 umgestellt." in self.N and "im Verhältnis 2 zu 1 auf Deutsche Mark umgestellt." in self.N
        assert "paraphrase" not in self.N.split("Reading (2.0.0 R2):", 1)[0]

    def test_the_coin_notice_names_its_article(self):
        assert '"Gemäß Artikel 1 Abs. 4 der Anlage I"' in self.N and "1, 5, 10, 20 and 50 Pfennig" in self.N

    def test_both_days_held(self):
        r = WITHDRAWN["DDM"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["conversion_rate"]) == (None, None, None)
        assert "both readings (1990-06-30, 1991-06-30)" in self.N and '"(nicht mehr anzuwenden)"' in self.N

    def test_the_recheck(self):
        assert RECHECK_REASONS["DDM"] == ("retry-source", "two-readings", "no-text-found")
        # 2.0.3 D1 (owner decision D2): re-checked with a dated attempt on BGBl. 1990 II S. 537; the passage and the
        # date move (tests/test_d1_sources.py).
        assert "Recheck (2.0.3 D1): retry-source, two-readings, no-text-found." in self.N
        assert WITHDRAWN["DDM"]["recheck_date"] == "2027-12-31"


# --- 05: ALK ----------------------------------------------------------------------------------------------------------

class TestAlk:
    def test_the_whole_sentence(self):
        assert ('divided by 10 Lek (issues of 1947, 1957) = 1 Lek (1964 and following)."'
                in WITHDRAWN["ALK"]["note"])

    def test_the_rate_stays_null(self):
        r = WITHDRAWN["ALK"]
        assert (r["conversion_rate"], r["conversion_rate_source"], r["replaced_by"]) == (None, None, "ALL")
        assert r["iso_name"] == "Old Lek" and r["iso_withdrawn"]["text"] == "1989-12"
        assert "conversion_rate stays null until a text ties ALK to one of them" in r["note"]

    def test_the_recheck(self):
        assert RECHECK_REASONS["ALK"] == ("no-text-found",) and WITHDRAWN["ALK"]["recheck_date"] == "2028-06-30"
        assert "Recheck (2.0.0 R2): no-text-found." in WITHDRAWN["ALK"]["note"]


# --- 06: BAD and TPE --------------------------------------------------------------------------------------------------

class TestBadAndTpe:
    @pytest.mark.parametrize("code", ["BAD", "TPE"])
    def test_no_text_found_only(self, code):
        r = WITHDRAWN[code]
        assert RECHECK_REASONS[code] == ("no-text-found",) and r["recheck_date"] == "2028-06-30"
        assert "Recheck (2.0.0 R2): no-text-found." in r["note"] and "Reading (2.0.0 R1):" not in r["note"]

    def test_bad_read_in_full(self):
        r = WITHDRAWN["BAD"]
        assert '"by the end of 1999, it became one and only legal tender"' in r["note"]
        assert "a year, not a day, and it does not name the dinar" in r["note"]
        assert r["conversion_rate"] == 100.0 and r["conversion_rate_source"] is None and r["legal_tender_end"] is None

    def test_tpe_answers_404(self):
        assert '"not found" (HTTP 404)' in WITHDRAWN["TPE"]["note"]

    def test_the_counts(self):
        open_ = [r["recheck_date"] for g in ("withdrawn",) for r in REGISTRY["currencies"][g] if r["recheck_date"]]
        open_ += [r["recheck_date"] for r in REGISTRY["historical_non_iso"] if r["recheck_date"]]
        # 2.0.3 D1: GWP and MLF move to 2028-06-30 (no-text-found only); the counts follow (tests/test_d1_sources.py).
        assert (open_.count("2027-06-30"), open_.count("2027-12-31"), open_.count("2028-06-30")) == (0, 7, 119)  # 2.0.3 D1: all eleven re-checked
        assert sum("retry-source" in v for v in RECHECK_REASONS.values()) == 4  # 2.0.3 D1: GWP, MLF, ILP


# --- 07: the docs -----------------------------------------------------------------------------------------------------

class TestTheDocs:
    def test_the_log(self):
        assert "## 2.0.0 R2: nothing ships that says it is unchecked" in LOG
        assert "13 are null and 5 keep it (CHF, XRP, SOL, BNB, ADA)" in LOG

    def test_the_readme_row(self):
        assert re.search(r"^\| R2 \| .* \| 0 \| 0 \| none \|$", README, re.M)

    def test_contributing_tag(self):
        assert '"Recheck (<version> <session>): <category>[, <category>...]."' in CONTRIBUTING
