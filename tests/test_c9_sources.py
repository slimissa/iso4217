"""2.0.0 session C9: "two codes for one currency get one story". The owner's decisions P1 to P4 of 2026-12-22 and
legal-tender batch C9 (Africa). Each value C9 sets, keeps or removes, held to the text that states it (SPEC.md of the
C9 patch set lists the documents and URLs).

  01  P1: MGF keeps succession null; Loi n° 2003-004, which holds the 2005 change of unit, was not read.
  02  P2: PES and PEH share one story: replaced_by PEI, an unsourced 1000, succession null, one Successor passage.
  03  P3: MXP and MXN_OLD share one story: minor_units and symbol null on both, no text read stating them.
  04  P4: no name calls a code an alternative; GNS and UGW take List Three's names.
  05  Batch C9: no last day, each note says why.
  06  Batch C9: no successor, rate or succession changed (no text read gives a ratio); the patch is empty. The values
      that stay are pinned here.
  07  The batch notes open with List Three's facts; GNS/GNE and UGS/UGW carry one Successor passage per pair; the
      unsourced openings are quoted, not stated.
  08  The README and PROVENANCE record C9.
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
BATCH = ["ZRZ", "ZRN", "GWE", "GWP", "MZE", "MLF", "GQE", "GNS", "GNE", "LSM", "UGS", "UGW"]
PAIRS = [("PES", "PEH"), ("GNS", "GNE"), ("UGS", "UGW")]
RECHECK = "2027-06-30"
# 2.0.0 C10 (owner decision P1): GNS and GNE are replacements at 1 with a C10 Legal tender passage.
C10_GN = {"GNS", "GNE"}


def lt_head(code):
    return "Legal tender (2.0.0 C10" if code in C10_GN else "Legal tender (2.0.0 C9"

MG94 = ("https://www.assemblee-nationale.mg/wp-content/uploads/2020/11/"
        "Loi-n°-94-004-PORTANT-STATUTS-DE-LA-BANQUE-CENTRALE-DE-MADAGASCAR.pdf")
BANXICO = "https://www.banxico.org.mx/billetes-y-monedas/d/%7BDCC42A73-34E2-0488-6A0E-008B43768CA9%7D.pdf"


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def stated(code):
    """The note without the quoted history at its end."""
    note = ALL[code]["note"]
    for marker in ("Until 2.0.0 C10 this", "Until 2.0.0 C9 this", "Until 2.0.0 C8 this", "Until 2.0.0 C7 this"):
        note = note.split(marker)[0]
    return note


def passage(code, head):
    note = ALL[code]["note"]
    start = note.index(head)
    marks = (" Until 2.0.0 C9 this note", " Until 2.0.0 C9 this record", " Until 2.0.0 C8", " Until 2.0.0 C7",
             " Conversion rate (2.0.0 C8):")  # 2.0.0 C10: not " Until 2.0.0 C10", which a shared passage quotes
    ends = [i for i in (note.find(m, start) for m in marks) if i != -1]
    return note[start:min(ends)] if ends else note[start:]


# --- 01: P1, MGF ---------------------------------------------------------------------------------------------------------

class TestMgf:
    def test_succession_stays_null_with_its_rate(self):
        r = WITHDRAWN["MGF"]
        assert (r["succession"], r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"]) == \
            (None, "MGA", 5.0, MG94)

    def test_the_note_says_the_2005_change_was_not_read(self):
        note = WITHDRAWN["MGF"]["note"]
        assert ("Replacement (2.0.0 C9, owner decision P1): Loi n° 94-004, Article 7, admits the ariary as a denomination "
                "worth five francs; the 2005 change of monetary unit is in Loi n° 2003-004, which was not read") in note
        assert ('so no text read states the change of unit that "replacement" requires (ADR 0018, amendment of '
                '2026-12-22), and succession stays null.') in note
        assert "so neither does a replacement" not in note


# --- 02: P2, PES and PEH -------------------------------------------------------------------------------------------------

class TestPesAndPeh:
    HEAD = "Successor (2.0.0 C9, owner decision P2; PES and PEH carry the same passage)"

    @pytest.mark.parametrize("code", ["PES", "PEH"])
    def test_the_fields(self, code):
        r = WITHDRAWN[code]
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"],
                r["legal_tender_end"], r["recheck_date"]) == ("PEI", 1000.0, None, None, None, recheck(r["code"]))

    def test_one_passage(self):
        a, b = passage("PES", self.HEAD), passage("PEH", self.HEAD)
        assert a == b
        assert "so the regulation cannot tell PES from PEH" in a
        assert "replaced_by is not chosen by List Three's months." in a
        assert '"la nueva unidad monetaria Inti a establecerse a partir del 1o. de febrero de 1985"' in a

    def test_pehs_c7_argument_is_withdrawn_and_quoted(self):
        assert "nothing read ties peh to the inti" not in stated("PEH").lower()
        assert 'on the argument "PES\'s withdrawal follows the inti by a year, and nothing read ties PEH to the inti"' \
            in WITHDRAWN["PEH"]["note"]

    def test_pei_existed_when_both_ended(self):
        assert WITHDRAWN["PEI"]["code_lifetime"]["to"] >= max(WITHDRAWN[c]["code_lifetime"]["to"] for c in ("PES", "PEH"))


# --- 03: P3, MXP and MXN_OLD ---------------------------------------------------------------------------------------------

class TestMxpAndMxnOld:
    HEAD = ("Minor unit and symbol (2.0.0 C9, owner decision P3, the symbol amended in 2.0.0 C10, owner decision P2; "
            "MXP and MXN_OLD carry the same passage)")
    # The fields ADR 0001 and ADR 0006 make differ: the code, ISO's listing (MXN_OLD has none), the synthetic marker.
    ALLOWED = {"code", "code_lifetime", "iso_entries", "iso_equivalent", "iso_name", "iso_withdrawn", "origin",
               "source_url", "synthetic", "note"}

    @pytest.mark.parametrize("code", ["MXP", "MXN_OLD"])
    def test_null_with_the_reason(self, code):
        r = ALL[code]
        # 2.0.0 C10 (owner decision P2): the symbol is "$" on both; the minor unit stays null.
        assert (r["minor_units"], r["minor_units_source"], r["symbol"]) == (None, None, "$")
        assert "no text read states the old peso's minor unit." in r["note"]
        assert 'se divide' not in r["note"] and 'dividirá en cien "centavos"."' in r["note"]
        assert "So minor_units is null." in r["note"]

    def test_one_passage_and_no_other_difference(self):
        a, b = WITHDRAWN["MXP"], HISTORICAL["MXN_OLD"]
        pa, pb = passage("MXP", self.HEAD), passage("MXN_OLD", self.HEAD)
        assert pa.split("Until 2.0.0 C9")[0] == pb.split("Until 2.0.0 C9")[0]
        differ = {k for k in set(a) | set(b) if a.get(k) != b.get(k) or type(a.get(k)) is not type(b.get(k))}
        assert differ == self.ALLOWED

    def test_the_old_values_are_quoted(self):
        assert 'this record had minor_units 0 and symbol "$", with no source' in WITHDRAWN["MXP"]["note"]
        assert 'this record had minor_units 2 and symbol "MXP", with no source' in HISTORICAL["MXN_OLD"]["note"]


# --- 04: P4, names -------------------------------------------------------------------------------------------------------

class TestNames:
    def test_no_name_calls_a_code_an_alternative(self):
        recs = list(ACTIVE.values()) + list(WITHDRAWN.values()) + list(HISTORICAL.values())
        assert [r["code"] for r in recs if "alternative" in r["name"].lower()] == []
        for path in ("iso4217.csv", "iso4217.sql", "iso4217.tsv"):
            assert "alternative code)" not in text(path) and "(old, alternative)" not in text(path)

    @pytest.mark.parametrize("code, name", [("GNS", "Syli"), ("UGW", "Old Shilling")])
    def test_list_threes_names(self, code, name):
        assert WITHDRAWN[code]["name"] == WITHDRAWN[code]["iso_name"] == name


# --- 05: batch C9, legal tender ------------------------------------------------------------------------------------------

class TestLegalTender:
    @pytest.mark.parametrize("code", BATCH)
    def test_no_day_and_a_reason(self, code):
        r = WITHDRAWN[code]
        if code in D1_SOURCED:  # 2.0.3 D1: the BCEAO's communiqué (tests/test_d1_sources.py)
            assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == (*D1_SOURCED[code], recheck(code))
            assert lt_head(code) in r["note"] and "legal_tender_end is null" in passage(code, lt_head(code))
            return
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["legal_tender_applicable"], r["recheck_date"]) == \
            (None, None, True, recheck(code))  # 2.0.0 R1 (D1)
        assert lt_head(code) in r["note"] and "legal_tender_end is null" in passage(code, lt_head(code))

    def test_the_quotes(self):
        assert '"Le 1er janvier 1985, la République de Guinée Équatoriale adhère aux Accords de Brazzaville" (p. 17)' \
            in WITHDRAWN["GQE"]["note"]
        assert '"The Metical was created by Law No. 2/80, of June 16, to replace the Portuguese Escudo"' \
            in WITHDRAWN["MZE"]["note"]
        assert '"1985 - 1986 Le nouveau franc guinéen remplace le Syli"' in WITHDRAWN["GNE"]["note"]
        assert "names notes by denomination without saying which shilling" in WITHDRAWN["UGS"]["note"]
        for code, page in (("GWP", "p. 554"), ("MLF", "p. 537")):
            assert "could not be read to that page" in WITHDRAWN[code]["note"] and page in WITHDRAWN[code]["note"]
        assert "that copy is a private mirror, not an official one" in WITHDRAWN["ZRN"]["note"]

    @pytest.mark.parametrize("a, b", [("GNS", "GNE"), ("UGS", "UGW")])
    def test_a_pair_carries_one_passage(self, a, b):
        assert passage(a, lt_head(a)) == passage(b, lt_head(b))


# --- 06: batch C9, what stays --------------------------------------------------------------------------------------------

KEPT = {  # replaced_by, conversion_rate, conversion_rate_source, succession: no text read gives a ratio
    "ZRZ": ("ZRN", 3000000.0), "ZRN": ("CDF", 100000.0), "GWE": ("GWP", None), "GWP": ("XOF", 65.0),
    "MZE": ("MZM", None), "MLF": ("XOF", 2.0), "GQE": ("XAF", 4.0), "GNS": ("GNF", None), "GNE": ("GNF", None),
    "LSM": ("LSL", None), "UGS": ("UGX", 100.0), "UGW": ("UGX", 100.0),
}
# 2.0.3 D1: what the BCEAO's history of the UMOA, Tome II, read in full, sourced (tests/test_d1_sources.py).
D1_B56 = "https://www.bceao.int/sites/default/files/inline-files/TOME-II_Histoire_de_l-UMOA.pdf"
D1_SOURCED = {"MLF": ("1984-05-31", D1_B56)}
D1_RATES = {"GWP": D1_B56, "MLF": D1_B56}
S4 = "https://www.bcrg-guinee.org/wp-content/uploads/2023/02/DIgital_Revue-Monnaie_BCRG_23-04-2022-4-2.pdf"


class TestSuccessors:
    @pytest.mark.parametrize("code", BATCH)
    def test_kept_unsourced(self, code):
        r = WITHDRAWN[code]
        if code in D1_RATES:  # 2.0.3 D1: the BCEAO's history of the UMOA, Tome II (tests/test_d1_sources.py)
            assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
                (*KEPT[code], D1_RATES[code], "replacement")
            return
        if code in C10_GN:  # 2.0.0 C10 (owner decision P1)
            assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
                ("GNF", 1.0, S4, "replacement")
            return
        assert (r["replaced_by"], r["conversion_rate"], r["conversion_rate_source"], r["succession"]) == \
            (*KEPT[code], None, None)

    @pytest.mark.parametrize("code", BATCH)
    def test_the_successor_existed_and_does_not_loop(self, code):
        succ = WITHDRAWN[code]["replaced_by"]
        seen = {code}
        while succ is not None and succ not in ACTIVE:
            assert succ not in seen, f"{code}: loop at {succ}"
            seen.add(succ)
            assert ALL[succ]["code_lifetime"]["to"] >= ALL[code]["code_lifetime"]["to"], (code, succ)
            succ = ALL[succ]["replaced_by"]

    @pytest.mark.parametrize("a, b", PAIRS)
    def test_two_codes_for_one_currency_agree(self, a, b):
        fields = ("replaced_by", "conversion_rate", "conversion_rate_source", "succession", "legal_tender_end",
                  "legal_tender_end_source", "numeric", "iso_name", "legal_tender_applicable")
        same = [f for f in fields if WITHDRAWN[a][f] == WITHDRAWN[b][f]]
        # UGS and UGW: List Three names them "Uganda Shilling" and "Old Shilling".
        assert set(fields) - set(same) == ({"iso_name"} if a == "UGS" else set())


# --- 07: batch C9, the notes ---------------------------------------------------------------------------------------------

class TestNotes:
    @pytest.mark.parametrize("code", BATCH)
    def test_opens_with_list_three(self, code):
        r = WITHDRAWN[code]
        assert r["note"].startswith(f'ISO List Three (SIX, published 2026-01-01) names it "{r["iso_name"]}", entity ')

    @pytest.mark.parametrize("code", BATCH)
    def test_the_old_opening_is_quoted_not_stated(self, code):
        note = WITHDRAWN[code]["note"]
        assert 'Until 2.0.0 C9 this note began "' in note
        s = stated(code)
        for claim in ("Revalued at", "Replaced at", "Alternative", "Same revaluation event", "rejoined",
                      "No source in the registry states"):
            assert claim not in s, (code, claim)
        assert "Successor (2.0.0 C9" in s

    @pytest.mark.parametrize("a, b", [("GNS", "GNE"), ("UGS", "UGW")])
    def test_a_pair_carries_one_successor_passage(self, a, b):
        pa = passage(a, "Successor (2.0.0 C9")
        assert pa == passage(b, "Successor (2.0.0 C9")
        assert f"so it cannot tell {b} from {a}" in pa or f"so it cannot tell {a} from {b}" in pa
        assert "neither List Three month decides" in pa

    def test_gqe_names_the_bipkwele(self):
        assert "nothing read says whether GQE stood for the ekuele or the bipkwele" in WITHDRAWN["GQE"]["note"]

    @pytest.mark.parametrize("code", ["GWE", "MZE", "LSM"])  # GNS, GNE: rated in C10 (P1)
    def test_a_null_rate_says_why(self, code):
        assert "conversion_rate is null" in stated(code)


# --- 08: the docs record C9 ----------------------------------------------------------------------------------------------

class TestTheDocsRecordC9:
    README = text("README.md")
    PROV = text("docs/PROVENANCE.md")

    def test_the_readme(self):
        assert "Session C9 applied four owner decisions: MGF's `succession` stays null" in SOURCING_LOG
        assert ("Batch C9 (Africa: ZRZ, ZRN, GWE, GWP, MZE, MLF, GQE, GNS, GNE, LSM, UGS, UGW) found no last day and no "
                "rate") in SOURCING_LOG
        assert "GNS and GNE, and UGS and UGW, two codes for one currency each, carry one story." in SOURCING_LOG

    def test_provenance(self):
        assert "(AYM since v2.0.0; MXP and MXN_OLD since 2.0.0 C9, owner decision P3)" in self.PROV
        assert "unknown is null; MXP and MXN_OLD were null from 2.0.0 C9 to C10" in self.PROV  # C10: P2
