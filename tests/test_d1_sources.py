"""2.0.3 D1 ("a retry is evidence too: record it, never round it up"): what session D1 read and what it changed.

01 GWP and MLF from the BCEAO's texts (b43, b44, b56), with the recheck dates of owner decision D2; 02 DDM from
Drucksache 11/7171 (b51); 03 ECS from the Libro auténtico (b53, scanned); 04 CSK and ILP read in full (b45, b54; b46,
b57 to b60 are index pages), BOP, MGF, BYB, SUR and ZRN re-checked with logged attempts; 05 VED's classification
against ADR 0003 with amendment 170 (b55); 06 the Python wrapper's dev extra aligned with CI (owner decision D4). Each changed value
is pinned to its quote in the note and to the file it comes from: the file's SHA-256, URL and page in
docs/sourcing-log.md. Each class is the guard its mutants in tests/test_v200_mutations.py are run against.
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
from recheck_reasons import CATEGORY_DATE_AFTER_RETRY, RECHECK_REASONS, RECHECKED_IN_D1, recheck  # noqa: E402

REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
ACTIVE = {r["code"]: r for r in REGISTRY["currencies"]["active"]}
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
LOG = (ROOT / "docs" / "sourcing-log.md").read_text(encoding="utf-8")
D1_LOG = LOG.split("## 2.0.3 D1: a retry is evidence too", 1)[-1]

# The owner's files (saved in Firefox on 2026-12-28): SHA-256 and URL, as docs/sourcing-log.md lists them.
FILES = {
    "b43": ("0e94d273462c5e7177452a9f2eb9c69f0d48bd877759d361b99a98031631c34b",
            "https://www.bceao.int/sites/default/files/2026-10/Rapport_annuel_de_la_BCEAO_1997.pdf"),
    "b44": ("c41e601970e7b13d25eb61427aa570910d2ba282c09b9963c88f038e6d18b4a2",
            "https://www.bceao.int/sites/default/files/2026-08/Rapport%20d_activit%C3%A9%20de%20la%20BCEAO_1984.pdf"),
    "b56": ("046ae7163a0d00a1f43e55459819cd35ee18e75ee3105e5daa689afc13038f96",
            "https://www.bceao.int/sites/default/files/inline-files/TOME-II_Histoire_de_l-UMOA.pdf"),
    "b51": ("34f3ad46e838081bd570894e5ee7428a35238e6191fe069565c48b91ce4f60e8",
            "https://dserver.bundestag.de/btd/11/071/1107171.pdf"),
    "b53": ("aaddf1027e824e1a9b22aa6a24f56033b2b29a16769c8a05eed34f7b10adb154",
            "https://natlex.ilo.org/dyn/natlex2/r/natlex/fe/details?p3_isn=56066"),
    "b45": ("d6bb1f7a1bf04079d911529e21448ce2df2f5b762396539be81c58645d111d05",
            "https://www.cnb.cz/cs/verejnost/servis-pro-media/autorske-clanky-rozhovory-s-predstaviteli-cnb/"
            "Male-vyroci-velke-udalosti-00001"),
    "b46": ("cb021a2870b68c1d369a87e28440cba23e944cb57278d1b420fcba2ea123fcdd", "https://psp.cz/sqw/sbirka.sqw?cz=60&r=1993"),
    "b57": ("a0dc2b51518a2b9d13e3a1ce838c23a120f5ce33d7a256be11e0a57baad769b2", "https://psp.cz/sqw/sbirka.sqw?cz=62&r=1993"),
    "b58": ("51311cd2f43ad5c2be056e081e2376485db69bbee3cfec5aeed6c931e77c73fc", "https://psp.cz/sqw/sbirka.sqw?cz=112&r=1993"),
    "b59": ("a3dcd4115068212cdc376a36a2cf886a82f90290062b4c49e28132100185f24b", "https://psp.cz/sqw/sbirka.sqw?cz=158&r=1993"),
    "b60": ("e5325cb5bdc6ffe23ffc20f9b4d0a76910bec1f339c3a3c580eb03eb7ae852eb", "https://psp.cz/sqw/sbirka.sqw?cz=159&r=1993"),
    "b54": ("637c8752ad9752cda452de6d22540deaea6d4f2b1fe4c567e4ea123266cc2078",
            "https://boi.org.il/en/economic-roles/coins/currency-system/"),
    # The brief gave no URL for amendment 170; the log says so.
    "b55": ("a4d89c7c0c5cc042146bc19b197beb8e4f3a179484a8135db6ddee2ba5b7e1ca", "not given in the session's brief"),
}
B56 = FILES["b56"][1]

# Each value D1 changed: (code, field, value, file, the quote the note gives, under 30 words).
CHANGED = [
    ("MLF", "legal_tender_end", "1984-05-31", "b56",
     "pour compter du 1er juin 1984, le franc malien émis par la Banque Centrale du Mali est démonétisé"),
    ("MLF", "conversion_rate_source", B56, "b56", "l'échange se fera à la parité suivante : 2 FM = 1 F CFA"),
    ("GWP", "conversion_rate_source", B56, "b56", "le taux de 1 F CFA égal à 65 pesos est fixé pour l'échange"),
    ("ECS", "conversion_rate_source", "https://natlex.ilo.org/dyn/natlex2/r/natlex/fe/details?p3_isn=56066", "b53",
     "canjeará los sucres en circulación por dólares de los Estados Unidos de América a una relación fija e inalterable "
     "de veinticinco mil sucres por cada dólar"),
]


def passage(note, tag):
    """The dated passage of a note that starts with tag, up to the next dated passage."""
    start = note.index(tag)
    nxt = re.search(r" [A-Z][a-z]+(?: [a-z]+)* \(\d\.\d\.\d [A-Z]+\d+(?:, owner decision [A-Z]\d+)?\):",
                    note[start + len(tag):])
    return note[start:start + len(tag) + nxt.start()] if nxt else note[start:]


# --- the files and the quotes ------------------------------------------------------------------------------------------

class TestTheFiles:
    @pytest.mark.parametrize("name", sorted(FILES))
    def test_the_log_lists_each_file_with_its_hash_and_url(self, name):
        sha, url = FILES[name]
        row = next(l for l in D1_LOG.splitlines() if l.startswith(f"| {name} |"))
        assert f"`{sha}`" in row and url in row

    @pytest.mark.parametrize("code, field, value, name, quote", CHANGED)
    def test_each_changed_value_is_its_files_quote(self, code, field, value, name, quote):
        r = WITHDRAWN[code]
        assert r[field] == value
        assert f'"{quote}"' in r["note"]
        assert len(quote.split()) < 30
        if field.endswith("_source"):
            assert value == FILES[name][1]

    @pytest.mark.parametrize("code", sorted({c for c, *_ in CHANGED}))
    def test_no_url_in_the_note(self, code):
        assert "http" not in WITHDRAWN[code]["note"]


# --- 01: GWP and MLF ---------------------------------------------------------------------------------------------------

class TestMlf:
    R = WITHDRAWN["MLF"]

    def test_the_day_and_its_source(self):
        assert (self.R["legal_tender_end"], self.R["legal_tender_end_source"], self.R["legal_tender_applicable"]) == (
            "1984-05-31", B56, True)

    def test_the_first_day_without_and_the_exchange_window(self):
        p = passage(self.R["note"], "Legal tender (2.0.3 D1):")
        assert '"Pour compter du" names the first day on which the Mali franc is demonetised' in p
        assert "p. 535, defines demonetisation as the end of the national currency's legal tender" in p
        assert "31 May 1984" in p and "are an end of exchange, not of legal tender" in p

    def test_the_rate_and_the_succession(self):
        assert (self.R["replaced_by"], self.R["conversion_rate"], self.R["conversion_rate_source"],
                self.R["succession"]) == ("XOF", 2.0, B56, "replacement")
        assert "Conversion rate (2.0.3 D1): the same communiqué:" in self.R["note"]


class TestGwp:
    R = WITHDRAWN["GWP"]

    def test_no_day(self):
        assert (self.R["legal_tender_end"], self.R["legal_tender_end_source"]) == (None, None)
        p = passage(self.R["note"], "Legal tender (2.0.3 D1):")
        assert "two BCEAO texts read in full" in p and "from 2 May to 31 July 1997" in p
        assert "an exchange window, not legal tender" in p and "So legal_tender_end stays null." in p

    def test_the_rate_and_the_succession(self):
        assert (self.R["replaced_by"], self.R["conversion_rate"], self.R["conversion_rate_source"],
                self.R["succession"]) == ("XOF", 65.0, B56, "replacement")
        p = passage(self.R["note"], "Conversion rate (2.0.3 D1):")
        assert '"à compter de fin décembre 1997"' in p and "p. 556 dates the fixing of the rate to December 1996" in p


# --- 02: DDM ----------------------------------------------------------------------------------------------------------

class TestDdm:
    R = WITHDRAWN["DDM"]

    def test_still_two_readings_and_no_day(self):
        assert (self.R["legal_tender_end"], self.R["legal_tender_end_source"], self.R["conversion_rate"]) == (
            None, None, None)
        p = passage(self.R["note"], "Legal tender (2.0.3 D1):")
        assert ('"solange gesetzliches Zahlungsmittel, bis sie durch entsprechende Bundesmünzen ersetzt werden '
                'können"') in p
        assert "the Mark der DDR ended on 30 June 1990 and the coins carried on as Pfennig" in p
        assert "so to 30 June 1991. legal_tender_end stays null." in p

    def test_the_drucksache_is_not_the_enacted_text(self):
        p = passage(self.R["note"], "Reading (2.0.3 D1):")
        assert "Drucksache 11/7171 of 18 May 1990" in p and "not the Bundesgesetzblatt" in p
        assert "so the enacted text is still BGBl. 1990 II S. 537" in p
        assert "The quotes above from Article 6 of Anlage I stand as printed there." in p

    def test_the_failed_attempt_is_logged(self):
        assert "BGBl. 1990 II S. 537" in D1_LOG and "only the empty frame" in D1_LOG


# --- 03: ECS ----------------------------------------------------------------------------------------------------------

class TestEcs:
    R = WITHDRAWN["ECS"]

    def test_the_rate_and_the_succession(self):
        assert (self.R["replaced_by"], self.R["conversion_rate"], self.R["conversion_rate_source"],
                self.R["succession"]) == ("USD", 25000.0, FILES["b53"][1], "replacement")
        p = passage(self.R["note"], "Conversion rate (2.0.3 D1):")
        assert "read in full on the page images" in p and "(page 2)" in p
        assert "the enacted text as its legislature certified it, not a publisher's copy" in p

    def test_no_day(self):
        assert (self.R["legal_tender_end"], self.R["legal_tender_end_source"]) == (None, None)
        p = passage(self.R["note"], "Legal tender (2.0.3 D1):")
        assert "180 days" in p and "(page 48)" in p and "an exchange window, not legal tender" in p
        assert "legal_tender_end stays null." in p


# --- 04: the logged rechecks -------------------------------------------------------------------------------------------

class TestCskAndIlpReadInFull:
    def test_csk_still_a_year(self):
        r = WITHDRAWN["CSK"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"]) == (None, None)
        p = passage(r["note"], "Reading (2.0.3 D1):")
        assert "read in full from the copy the owner saved on 2026-12-28" in p and "the year 1993, not a day" in p
        assert "they are not the texts" in p and "reset the" in p
        assert "Platnost federálních bankovek nižších hodnot" in r["note"]

    def test_ilp_rate_off_fragments_and_no_day(self):
        r = WITHDRAWN["ILP"]
        assert (r["conversion_rate"], r["conversion_rate_source"], r["succession"], r["legal_tender_end"]) == (
            10.0, FILES["b54"][1], "replacement", None)
        p = passage(r["note"], "Reading (2.0.3 D1):")
        assert "the ratio quoted above stands as printed, so conversion_rate 10 no longer rests on fragments" in p
        assert "gives no last day of the pound" in p
        assert '"From February 24, 1980: One Sheqel (IS) = 10 Israeli pounds"' in r["note"]


LOGGED = {  # each re-checked record without a new value: the attempt the sourcing log records
    "BOP": ("gacetaoficialdebolivia.gob.bo/normas/verGratis/8562", "404"),
    "MGF": ("assemblee-nationale.mg", "403 Forbidden"),
    "BYB": ("29-5-10/534", "only on mirrors"),
    "SUR": ("consultant.ru", "Russian Federation only"),
    "ZRN": ("droitcongolais.info", "only on"),
    "CSK": ("e-sbirka.cz/sb/1993/62", "connection reset"),
    "DDM": ("bgbl.de archive viewer", "empty frame"),
}


class TestTheLoggedRechecks:
    @pytest.mark.parametrize("code", sorted(LOGGED))
    def test_the_log_records_the_attempt(self, code):
        where, result = LOGGED[code]
        assert where in D1_LOG and result in " ".join(D1_LOG.split())

    @pytest.mark.parametrize("code", ["BOP", "MGF", "BYB", "SUR", "ZRN"])
    def test_no_new_value(self, code):
        r = WITHDRAWN[code]
        assert r["legal_tender_end"] is None and r["legal_tender_end_source"] is None
        assert "re-checked on 2026-12-28" in passage(r["note"], "Legal tender (2.0.3 D1):")

    def test_sur_names_the_federation(self):
        assert "Telegram No. 131-93 covers the Russian Federation only." in WITHDRAWN["SUR"]["note"]


# --- 05: VED --------------------------------------------------------------------------------------------------------

CLASSES = {"circulating", "fund", "settlement", "indexation", "precious_metal", "supranational_unit", "bond_market_unit",
           "testing", "no_currency"}


class TestVed:
    R = ACTIVE["VED"]

    def test_still_indexation(self):
        assert self.R["classification"] == "indexation"

    def test_the_note_quotes_the_amendment_and_names_it(self):
        p = passage(self.R["note"], "Classification (2.0.3 D1):")
        quote = ("is introduced on 1 October 2021 for any internal needs during the redenomination process, but is not "
                 "replacing VES as the official currency code")
        assert f'"{quote}"' in p and len(quote.split()) < 30
        assert p.startswith("Classification (2.0.3 D1): ISO 4217 amendment 170 (SIX, 1 October 2021)")
        for c in ("not circulating", "not fund", "not settlement", "classification stays indexation"):
            assert c in p

    def test_the_enum_keeps_every_value(self):
        schema = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
        assert set(schema["definitions"]["activeCurrency"]["properties"]["classification"]["enum"]) == CLASSES
        # settlement keeps its place with no code (ADR 0003 Amendment 1: "defined and unused").
        assert {r["classification"] for r in ACTIVE.values()} == CLASSES - {"settlement"}


# --- 06: the Python wrapper's dev extra ---------------------------------------------------------------------------------

def _dev_extra():
    text = (ROOT / "wrappers" / "python" / "setup.py").read_text(encoding="utf-8")
    block = text.split('"dev": [', 1)[1].split("]", 1)[0]
    return re.findall(r'^\s*"([^"]+)",', block, re.M)


class TestTheDevExtra:
    def test_pytest_is_cis_floor(self):
        ci = (ROOT / "requirements-ci.txt").read_text(encoding="utf-8")
        assert "pytest>=9.2.0,<10" in ci.splitlines()
        assert "pytest>=9.2.0,<10" in _dev_extra()

    def test_pytest_cov_is_the_first_release_for_pytest_8_4_and_later(self):
        assert "pytest-cov>=6.2.0,<8" in _dev_extra()
        text = (ROOT / "wrappers" / "python" / "setup.py").read_text(encoding="utf-8")
        assert "This fixes most of the bad interactions" in text

    def test_nothing_else_moved(self):
        assert _dev_extra() == ["pytest>=9.2.0,<10", "pytest-cov>=6.2.0,<8", "mypy>=1.0,<2", "jsonschema>=4.0,<5"]


# --- D2: the recheck after a retry -------------------------------------------------------------------------------------

D1_CATEGORIES = {
    "GWP": ("no-text-found",),
    "MLF": ("no-text-found",),
    "DDM": ("retry-source", "two-readings", "no-text-found"),
    "ECS": ("no-text-found",),
    "CSK": ("retry-source", "no-text-found"),
    "ILP": ("no-text-found",),
    "BOP": ("retry-source", "mirror-only", "two-readings", "no-text-found"),
    "MGF": ("retry-source", "no-text-found"),
    "BYB": ("mirror-only", "no-text-found"),
    "SUR": ("mirror-only", "no-text-found"),
    "ZRN": ("mirror-only", "no-text-found"),
}


def test_none_is_left_at_2027_06_30():
    assert not [c for c, r in WITHDRAWN.items() if r["recheck_date"] == "2027-06-30"]


class TestTheRecheck:
    def test_the_validator_passes_the_registry(self):
        assert validate.validate_recheck_reason(REGISTRY) == []

    def test_the_rechecked_records(self):
        assert RECHECKED_IN_D1 == set(D1_CATEGORIES)

    @pytest.mark.parametrize("code", sorted(D1_CATEGORIES))
    def test_each_passage_and_date(self, code):
        r = WITHDRAWN[code]
        cats = D1_CATEGORIES[code]
        assert RECHECK_REASONS[code] == cats
        assert r["note"].count("Recheck (") == 1 and r["note"].endswith(f"Recheck (2.0.3 D1): {', '.join(cats)}.")
        assert r["recheck_date"] == recheck(code) == min(CATEGORY_DATE_AFTER_RETRY[c] for c in cats)
        assert "Recheck (2.0.0 R" not in r["note"]
