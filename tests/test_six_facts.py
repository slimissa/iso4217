"""
tools/six_facts.py (v1.9.7): List One XML -> the facts fixture read by tests/test_six_list_one_parity.py.

SIX's XML is not committed, so these tests build small List One and List Three files of the same shape.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TOOL = PROJECT_ROOT / "tools" / "six_facts.py"

ENTRY = "<CcyNtry><CtryNm>{c}</CtryNm><CcyNm>x</CcyNm><Ccy>{a}</Ccy><CcyNbr>{n}</CcyNbr><CcyMnrUnts>{m}</CcyMnrUnts></CcyNtry>"


def list_one(tmp_path: Path, entries: list[tuple], published: str = "2026-09-17", name: str = "one.xml") -> Path:
    body = "".join(ENTRY.format(c=c, a=a, n=n, m=m) for c, a, n, m in entries)
    body += "<CcyNtry><CtryNm>ANTARCTICA</CtryNm><CcyNm>No universal currency</CcyNm></CcyNtry>"
    p = tmp_path / name
    p.write_text(f'<?xml version="1.0" encoding="UTF-8"?><ISO_4217 Pblshd="{published}"><CcyTbl>{body}</CcyTbl></ISO_4217>',
                 encoding="utf-8")
    return p


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(TOOL), *map(str, args)], capture_output=True, text=True, timeout=60)


SAMPLE = [("FRANCE", "EUR", "978", "2"), ("SPAIN", "EUR", "978", "2"), ("IMF", "XDR", "960", "N.A."), ("JAPAN", "JPY", "392", "0")]


def test_it_writes_one_row_per_code_sorted_with_the_publication_date(tmp_path):
    out = tmp_path / "facts.json"
    r = run(list_one(tmp_path, SAMPLE), "--out", out)
    assert r.returncode == 0, r.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["published"] == "2026-09-17" and data["code_count"] == 3
    # v1.10.0 B: each row also carries CcyNm as `name` (the sample writes "x" for every entry).
    assert data["codes"] == [{"code": "EUR", "numeric": "978", "minor_units": 2, "is_fund": False, "name": "x"},
                             {"code": "JPY", "numeric": "392", "minor_units": 0, "is_fund": False, "name": "x"},
                             {"code": "XDR", "numeric": "960", "minor_units": None, "is_fund": False, "name": "x"}]


def test_is_fund_is_list_ones_isfund_attribute(tmp_path):
    # v1.10.0 B (ADR 0003 Amendment 1): true only where <CcyNm IsFund="true">; absent or any other value is false.
    xml = list_one(tmp_path, [("BOLIVIA", "BOV", "984", "2"), ("ARAB MONETARY FUND", "XAD", "396", "2"),
                              ("BOLIVIA", "BOB", "068", "2")])
    text = xml.read_text(encoding="utf-8")
    text = text.replace("<CcyNm>x</CcyNm><Ccy>BOV", '<CcyNm IsFund="true">x</CcyNm><Ccy>BOV')
    text = text.replace("<CcyNm>x</CcyNm><Ccy>XAD", '<CcyNm IsFund="true">x</CcyNm><Ccy>XAD')
    text = text.replace("<CcyNm>x</CcyNm><Ccy>BOB", '<CcyNm IsFund="false">x</CcyNm><Ccy>BOB')
    xml.write_text(text, encoding="utf-8")
    out = tmp_path / "facts.json"
    assert run(xml, "--out", out).returncode == 0
    funds = {r["code"]: r["is_fund"] for r in json.loads(out.read_text(encoding="utf-8"))["codes"]}
    assert funds == {"BOB": False, "BOV": True, "XAD": True}


def test_check_passes_on_what_it_wrote_and_fails_on_any_difference(tmp_path):
    out = tmp_path / "facts.json"
    xml = list_one(tmp_path, SAMPLE)
    assert run(xml, "--out", out).returncode == 0
    assert run(xml, "--check", "--out", out).returncode == 0
    changed = list_one(tmp_path, SAMPLE[:-1] + [("JAPAN", "JPY", "392", "2")], name="changed.xml")
    r = run(changed, "--check", "--out", out)
    assert r.returncode == 1 and "is not what" in r.stdout
    assert run(xml, "--check", "--out", tmp_path / "absent.json").returncode == 1


def test_a_code_the_list_gives_two_ways_is_refused(tmp_path):
    r = run(list_one(tmp_path, [("A", "EUR", "978", "2"), ("B", "EUR", "978", "3")]), "--out", tmp_path / "f.json")
    assert r.returncode == 1 and "two ways" in r.stderr


@pytest.mark.parametrize("text", [
    '<ISO_4217 Pblshd="2026-01-01"><HstrcCcyTbl></HstrcCcyTbl></ISO_4217>',   # List Three
    '<ISO_4217><CcyTbl></CcyTbl></ISO_4217>',                                # no publication date
    "not xml",
])
def test_anything_but_list_one_is_a_usage_error(tmp_path, text):
    p = tmp_path / "x.xml"
    p.write_text(text, encoding="utf-8")
    r = run(p, "--out", tmp_path / "f.json")
    assert r.returncode == 2 and "FATAL" in r.stderr
    assert not (tmp_path / "f.json").exists()


def test_the_committed_fixture_has_the_shape_the_tool_writes():
    data = json.loads((PROJECT_ROOT / "tests" / "fixtures" / "six_list_one_facts.json").read_text(encoding="utf-8"))
    assert list(data) == ["description", "source", "published", "code_count", "codes"]


# ---------------------------------------------------------------------------
# v1.10.0 (ADR 0018): the List Three mode, `--list three`
# ---------------------------------------------------------------------------

HSTRC = "<HstrcCcyNtry><CtryNm>{c}</CtryNm><CcyNm>x</CcyNm><Ccy>{a}</Ccy>{n}<WthdrwlDt>{w}</WthdrwlDt></HstrcCcyNtry>"


def list_three(tmp_path: Path, entries: list[tuple], published: str = "2026-01-01", name: str = "three.xml") -> Path:
    body = "".join(HSTRC.format(c=c, a=a, n="" if n is None else f"<CcyNbr>{n}</CcyNbr>", w=w) for c, a, n, w in entries)
    p = tmp_path / name
    p.write_text(f'<?xml version="1.0" encoding="UTF-8"?><ISO_4217 Pblshd="{published}"><HstrcCcyTbl>{body}'
                 f'</HstrcCcyTbl></ISO_4217>', encoding="utf-8")
    return p


SAMPLE_THREE = [
    ("FRANCE", "FRF", "250", "2002-03"),
    ("ANDORRA", "FRF", "250", "2002-03"),
    ("BURMA ", "BUK", "104", "1990-02"),
    ("UZBEKISTAN", "SUR", "810", "1990-07 to 1990-09"),
    ("YEMEN", "YDD", "720", "1989 to 1990"),
    ("SOUTHERN RHODESIA", "RHD", "716", "1978 to 1981"),
    ("TURKMENISTAN", "RUR", "810", "1989-1990   "),
    ("ZZ09_Gold-Franc", "XFO", None, "2006-10"),
]


def test_three_keeps_every_row_in_the_lists_order_with_the_text_exact(tmp_path):
    out = tmp_path / "three.json"
    r = run(list_three(tmp_path, SAMPLE_THREE), "--list", "three", "--out", out)
    assert r.returncode == 0, r.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert list(data) == ["description", "source", "published", "row_count", "code_count", "rows"]
    assert (data["published"], data["row_count"], data["code_count"]) == ("2026-01-01", 8, 7)
    assert [r["code"] for r in data["rows"]] == ["FRF", "FRF", "BUK", "SUR", "YDD", "RHD", "RUR", "XFO"]
    texts = {r["code"] + r["entity"]: r["text"] for r in data["rows"]}
    assert texts["SURUZBEKISTAN"] == "1990-07 to 1990-09" and texts["YDDYEMEN"] == "1989 to 1990"
    assert texts["RURTURKMENISTAN"] == "1989-1990"  # trailing spaces trimmed, nothing else


def test_three_trims_trailing_whitespace_only_and_writes_a_missing_numeric_as_null(tmp_path):
    out = tmp_path / "three.json"
    run(list_three(tmp_path, SAMPLE_THREE), "--list", "three", "--out", out)
    rows = json.loads(out.read_text(encoding="utf-8"))["rows"]
    assert rows[2]["entity"] == "BURMA"  # List Three writes a trailing no-break space
    assert rows[-1] == {"code": "XFO", "numeric": None, "entity": "ZZ09_Gold-Franc", "text": "2006-10", "name": "x"}


def test_three_check_passes_on_what_it_wrote_and_fails_on_any_difference(tmp_path):
    out = tmp_path / "three.json"
    xml = list_three(tmp_path, SAMPLE_THREE)
    assert run(xml, "--list", "three", "--out", out).returncode == 0
    assert run(xml, "--list", "three", "--check", "--out", out).returncode == 0
    changed = list_three(tmp_path, SAMPLE_THREE[:-1] + [("ZZ09_Gold-Franc", "XFO", None, "2006-11")], name="c.xml")
    r = run(changed, "--list", "three", "--check", "--out", out)
    assert r.returncode == 1 and "is not what" in r.stdout
    reordered = list_three(tmp_path, [SAMPLE_THREE[1], SAMPLE_THREE[0]] + SAMPLE_THREE[2:], name="r.xml")
    assert run(reordered, "--list", "three", "--check", "--out", out).returncode == 1  # order is a fact too


@pytest.mark.parametrize("text", [
    '<ISO_4217 Pblshd="2026-09-17"><CcyTbl></CcyTbl></ISO_4217>',            # List One
    '<ISO_4217><HstrcCcyTbl></HstrcCcyTbl></ISO_4217>',                      # no publication date
    "not xml",
])
def test_anything_but_list_three_is_a_usage_error_in_three_mode(tmp_path, text):
    p = tmp_path / "x.xml"
    p.write_text(text, encoding="utf-8")
    r = run(p, "--list", "three", "--out", tmp_path / "f.json")
    assert r.returncode == 2 and "FATAL" in r.stderr
    assert not (tmp_path / "f.json").exists()


def test_a_list_three_row_without_a_date_is_refused(tmp_path):
    p = list_three(tmp_path, [("FRANCE", "FRF", "250", "")])
    r = run(p, "--list", "three", "--out", tmp_path / "f.json")
    assert r.returncode == 1 and "no code or no WthdrwlDt" in r.stderr


def test_the_committed_list_three_fixture_has_the_shape_the_tool_writes():
    data = json.loads((PROJECT_ROOT / "tests" / "fixtures" / "six_list_three_facts.json").read_text(encoding="utf-8"))
    assert list(data) == ["description", "source", "published", "row_count", "code_count", "rows"]
    assert data["published"] == "2026-01-01" and data["row_count"] == len(data["rows"])
    assert data["code_count"] == len({r["code"] for r in data["rows"]})
    assert all(list(r) == ["code", "numeric", "entity", "text", "name"] for r in data["rows"])  # name: v1.10.0 B
    assert all(r["text"] == r["text"].rstrip() and r["entity"] == r["entity"].rstrip() for r in data["rows"])
    assert all(isinstance(r["name"], str) and r["name"] == r["name"].rstrip(" ") for r in data["rows"])


def test_name_is_ccynm_with_trailing_spaces_trimmed_only(tmp_path):
    # v1.10.0 B (brief D4): "Comorian Franc " loses its trailing space and nothing else.
    xml = list_one(tmp_path, [("COMOROS (THE)", "KMF", "174", "0")])
    xml.write_text(xml.read_text(encoding="utf-8").replace(
        "<CcyNm>x</CcyNm><Ccy>KMF", "<CcyNm>Comorian Franc </CcyNm><Ccy>KMF"), encoding="utf-8")
    out = tmp_path / "facts.json"
    assert run(xml, "--out", out).returncode == 0
    assert json.loads(out.read_text(encoding="utf-8"))["codes"][0]["name"] == "Comorian Franc"


def test_a_code_list_one_names_two_ways_is_not_picked(tmp_path):
    # v1.10.0 B (brief D4: "STOP for that code and report"): the tool refuses to write the fixture.
    xml = list_one(tmp_path, [("A", "ABC", "001", "2"), ("B", "ABC", "001", "2")])
    text = xml.read_text(encoding="utf-8")
    first = text.index("<CcyNm>x</CcyNm><Ccy>ABC")
    xml.write_text(text[:first] + "<CcyNm>Abc One</CcyNm><Ccy>ABC" + text[first + len("<CcyNm>x</CcyNm><Ccy>ABC"):],
                   encoding="utf-8")
    out = tmp_path / "facts.json"
    r = run(xml, "--out", out)
    assert r.returncode != 0 and "ABC" in (r.stdout + r.stderr)
    assert not out.exists()
