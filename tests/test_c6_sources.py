"""
2.0.0 session C6: "Meaning lives in fields, not in sentences."

One section per patch:

  01  Owner decision D1 (ADR 0018, amendment of 2026-12-21): a SIX amendment sources a legal-tender day only where it
      quotes the issuer's text with that day. validate.py checks the two dated markers both ways. CUC's amendment 178
      paraphrases, so it no longer sources the day; the Gaceta Oficial's own copy of Decreto-Ley 37/2021 (No. 51
      Extraordinaria, 21 June 2021, Artículo 2) does. SLL's notice is the issuer's text that SIX hosts.
  02  TMM: ISO 4217 amendment 142 quotes, in quotation marks, the transition rules of the Central Bank of Turkmenistan
      ("will cease to be legal tender after 31 December 2009"): legal_tender_end 2009-12-31, source the amendment.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
WITHDRAWN = {r["code"]: r for r in REGISTRY["currencies"]["withdrawn"]}
HISTORICAL = {r["code"]: r for r in REGISTRY["historical_non_iso"]}
ADR = (ROOT / "docs" / "decisions" / "withdrawal-dates.md").read_text(encoding="utf-8")
ADR_FLAT = " ".join(ADR.split())
RECHECK = "2027-06-30"
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402

SIX_AMENDMENTS = "https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/"
A178 = SIX_AMENDMENTS + "dl-currency-iso-amendment-178.pdf"
GO51 = "https://www.gacetaoficial.gob.cu/sites/default/files/goc-2021-ex51.pdf"


def _codes(registry, check):
    return sorted({e.code for e in check(registry)})


def _with(code, **changes):
    reg = copy.deepcopy(REGISTRY)
    rec = next(r for r in reg["currencies"]["withdrawn"] if r["code"] == code)
    rec.update(changes)
    return reg


# --- 01: D1, SIX sources a day only by quoting the issuer --------------------------------------------------------------

class TestTheAdrRule:
    def test_the_amendment_quotes_the_old_wording_and_states_the_rule(self):
        assert "## Amendment (2026-12-21): SIX sources a day only by quoting the issuer" in ADR
        assert '"The issuer: a central bank, an official gazette, or a SIX amendment that states a day"' in ADR_FLAT
        assert "only where it quotes the issuer's own text that states that day" in ADR_FLAT
        assert "\"Issuer's text, as SIX quotes it (2.0.0 C6):\"" in ADR_FLAT
        assert "\"Issuer's text, as SIX hosts it (2.0.0 C6):\"" in ADR_FLAT

    def test_the_old_table_row_is_kept_as_approved(self):
        assert "| The issuer: a central bank, an official gazette, or a SIX amendment that states a day |" in ADR

    def test_line_46_is_corrected_with_its_old_wording_quoted(self):
        assert 'CUC 2021-06-30 (as written on 2026-11-29: "SIX amendment 178, which states the day"; corrected on ' \
               '2026-12-21' in ADR_FLAT
        assert "CUC 2021-06-30 (SIX amendment 178, which states the day;" not in ADR


class TestTheValidatorBothWays:
    def test_the_registry_passes(self):
        assert validate.validate_six_legal_tender_day(REGISTRY) == []

    def test_a_day_from_an_amendment_without_the_marker_fails(self):
        note = WITHDRAWN["CUC"]["note"]
        reg = _with("CUC", legal_tender_end_source=A178)
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["SIX_DAY_NOT_ISSUER_QUOTED"]
        assert "Issuer's text, as SIX quotes it" not in note

    def test_the_marker_needs_a_quotation_after_it(self):
        reg = _with("CUC", legal_tender_end_source=A178,
                    note="Issuer's text, as SIX quotes it (2.0.0 C6): the amendment says it ended in June.")
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["SIX_DAY_NOT_ISSUER_QUOTED"]
        reg = _with("CUC", legal_tender_end_source=A178,
                    note="Issuer's text, as SIX quotes it (2.0.0 C6): \"the last day is 30 June 2021\".")
        assert _codes(reg, validate.validate_six_legal_tender_day) == []

    def test_a_hosted_document_needs_its_marker(self):
        sll = WITHDRAWN["SLL"]
        reg = _with("SLL", note=sll["note"].split(" Issuer's text, as SIX hosts it")[0])
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["SIX_HOSTED_TEXT_NOT_NAMED"]

    def test_a_marker_without_a_six_day_fails(self):
        reg = _with("SLL", legal_tender_end_source="https://bsl.gov.sl/notice.pdf")
        assert _codes(reg, validate.validate_six_legal_tender_day) == ["ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY"]
        reg = _with("SLL", legal_tender_end=None)
        assert "ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY" in _codes(reg, validate.validate_six_legal_tender_day)

    def test_a_six_source_without_a_day_is_not_this_rule(self):
        # USS, XFU, XRE, CHC, ESB: legal_tender_applicable false, a SIX list or amendment, no day.
        for code in ("USS", "XFU", "XRE", "CHC", "ESB"):
            r = WITHDRAWN[code]
            assert r["legal_tender_end"] is None and "six-group.com" in r["legal_tender_end_source"]

    def test_the_main_validation_runs_the_check(self):
        src = (ROOT / "tools" / "validate.py").read_text(encoding="utf-8")
        assert "result.errors.extend(validate_six_legal_tender_day(registry))" in src


class TestCucUnderTheSixRule:
    def test_the_day_stands_on_the_gacetas_own_copy(self):
        r = WITHDRAWN["CUC"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == ("2021-06-30", GO51, RECHECK)

    def test_the_note_keeps_isos_description_and_quotes_both_decrees(self):
        note = WITHDRAWN["CUC"]["note"]
        assert "amendment 178 (SIX, 4 February 2025) moved CUC to List Three" in note
        assert "the amendment-178 sentence above is ISO's description in SIX's own words" in note
        assert '"en el plazo de ciento ochenta (180) días, contados" from 1 January 2021' in note
        assert "day 180 is 29 or 30 June by counting" in note
        assert '"A partir del día primero de julio de 2021, el peso convertible deja de tener aceptación en las ' \
               'tiendas"' in note
        assert "so the last day is 30 June 2021" in note
        assert "read on a university mirror, not on the Gaceta's own copy" in note

    def test_the_rate_keeps_its_source(self):
        r = WITHDRAWN["CUC"]
        assert r["conversion_rate_source"].endswith("/goc-2020-ex73.pdf")


class TestSllIsTheIssuersText:
    def test_the_source_is_the_notice_six_hosts_and_the_note_says_so(self):
        r = WITHDRAWN["SLL"]
        assert r["legal_tender_end"] == "2023-12-31"
        assert r["legal_tender_end_source"].startswith("https://www.six-group.com/dam/download/banking-services/")
        assert "Issuer's text, as SIX hosts it (2.0.0 C6): the notice quoted above is the Bank of Sierra Leone's own " \
               "text" in r["note"]


def test_every_day_sourced_on_six_was_checked():
    six_days = sorted(c for c, r in {**WITHDRAWN, **HISTORICAL}.items()
                      if r.get("legal_tender_end") and "six-group.com" in (r.get("legal_tender_end_source") or ""))
    assert six_days == ["SLL", "TMM"]


# --- 02: TMM under the SIX rule ------------------------------------------------------------------------------------------

A142 = SIX_AMENDMENTS + "dl_currency_iso_amendment_142.pdf"


class TestTmmUnderTheSixRule:
    def test_the_day_from_amendment_142(self):
        r = WITHDRAWN["TMM"]
        assert (r["legal_tender_end"], r["legal_tender_end_source"], r["recheck_date"]) == ("2009-12-31", A142, RECHECK)

    def test_the_note_quotes_the_issuer_under_the_marker_and_names_it(self):
        note = WITHDRAWN["TMM"]["note"]
        assert "Issuer's text, as SIX quotes it (2.0.0 C6): ISO 4217 amendment 142 (SIX, 27 October 2008)" in note
        assert '"Banknotes of the outstanding currency will continue to be the legal tender in parallel with the new ' \
               'series currency until 31 December 2009. The outstanding banknotes and coins will cease to be legal ' \
               'tender after 31 December 2009"' in note
        assert "without naming whose text it is" in note and "the Central Bank of Turkmenistan" in note
        assert "found, it replaces the amendment as the source" in note

    def test_without_the_marker_the_validator_refuses_it(self):
        note = WITHDRAWN["TMM"]["note"].split(" Issuer's text, as SIX quotes it")[0]
        assert _codes(_with("TMM", note=note), validate.validate_six_legal_tender_day) == ["SIX_DAY_NOT_ISSUER_QUOTED"]

    def test_the_counts_follow(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        days = [r for r in WITHDRAWN.values() if r["legal_tender_end"] is not None]
        assert len(days) == 30 and f"sourced on {len(days)} of the 129 withdrawn records" in readme
        assert "since 2.0.0 C6 TMM, from ISO 4217 amendment 142" in readme
