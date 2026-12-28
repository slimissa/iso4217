"""2.0.3 D1 ("a retry is evidence too: record it, never round it up"): what session D1 read and what it changed.

01 GWP and MLF from the BCEAO's texts (b43, b44, b56), with the recheck dates of owner decision D2; 02 DDM from
Drucksache 11/7171 (b51); 03 ECS from the Libro auténtico (b53, scanned). Each changed value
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


# --- D2: the recheck after a retry -------------------------------------------------------------------------------------

D1_CATEGORIES = {
    "GWP": ("no-text-found",),
    "MLF": ("no-text-found",),
    "DDM": ("retry-source", "two-readings", "no-text-found"),
    "ECS": ("no-text-found",),
}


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
