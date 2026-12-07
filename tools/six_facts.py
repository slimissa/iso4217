#!/usr/bin/env python3
"""
tools/six_facts.py

Derive the facts of SIX's ISO 4217 List One (one row per alphabetic code: code, numeric code, minor units, and the list's
publication date) and write them to tests/fixtures/six_list_one_facts.json, the fixture tests/test_six_list_one_parity.py
holds the registry's `active` section to.

v1.9.7: the registry claimed amendment 180 while List One no longer listed CUC, USS or ANG and listed XCG; the amendment
monitor compared only the amendment number. The parity test compares the codes themselves. Facts only: the XML is not
committed (its redistribution terms are undecided), so this tool is run by hand on a downloaded copy, and `--check` says
whether the committed fixture is what that copy gives.

Read from each <CcyNtry>: <Ccy>, <CcyNbr>, <CcyMnrUnts>, and (v1.10.0 B) the IsFund attribute of <CcyNm> as `is_fund`
(true only where it says "true"; ADR 0003 Amendment 1) and <CcyNm> as `name`, trailing spaces trimmed (brief D4). List
Three rows gain `name` too. An entry without <Ccy> ("No universal currency") is skipped; a code
listed for several entities is one row, and the rows must agree (else exit 1). "N.A." minor units is written as null.

v1.10.0 (ADR 0018) adds a List Three mode, `--list three`, writing tests/fixtures/six_list_three_facts.json for
tests/test_six_list_three_parity.py and tools/fill_iso_withdrawn.py. List Three is kept row by row, in the list's order,
because a code can have several rows (FRF has ten): from each <HstrcCcyNtry>, <Ccy> as `code`, <CcyNbr> as `numeric` (null
where the row has none: XFO, XFU, XRE), <CtryNm> as `entity` and <WthdrwlDt> as `text`, exactly as written ("1989 to 1990",
"1990-07 to 1990-09", "1989-1990") but for trailing whitespace, which is trimmed (List Three writes "BURMA" with a trailing
no-break space). Nothing is parsed here; the dates stay text.

Usage:
  python3 tools/six_facts.py list-one.xml                         # write the List One fixture
  python3 tools/six_facts.py list-one.xml --check                 # compare with the committed fixture, write nothing
  python3 tools/six_facts.py list-three.xml --list three          # write the List Three fixture
  python3 tools/six_facts.py list-three.xml --list three --check
  python3 tools/six_facts.py XML [--list one|three] --out PATH    # write elsewhere

Exit codes (the convention in RELEASE_PATTERN.md):
  0  written, or --check: the committed fixture is what the XML gives
  1  --check: the fixture differs (or is missing); or the XML contradicts itself for one code
  2  usage error: the XML is missing, not the list asked for, or not readable
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

EXIT_OK, EXIT_DIFF, EXIT_USAGE = 0, 1, 2
ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "six_list_one_facts.json"
FIXTURE_THREE = ROOT / "tests" / "fixtures" / "six_list_three_facts.json"


class ListError(Exception):
    pass


def facts(xml_path: Path) -> dict:
    """The fixture's content, from one List One XML file."""
    try:
        root = ET.parse(xml_path).getroot()
    except (ET.ParseError, OSError) as e:
        raise ListError(f"cannot read {xml_path}: {e}") from e
    published = root.get("Pblshd")
    if root.tag != "ISO_4217" or root.find("CcyTbl") is None or not published:
        raise ListError(f"{xml_path} is not SIX List One (no <ISO_4217 Pblshd=...><CcyTbl>)")
    rows: dict[str, dict] = {}
    for entry in root.iter("CcyNtry"):
        code = (entry.findtext("Ccy") or "").strip()
        if not code:
            continue
        minor = (entry.findtext("CcyMnrUnts") or "").strip()
        row = {
            "code": code,
            "numeric": (entry.findtext("CcyNbr") or "").strip() or None,
            "minor_units": None if minor in ("", "N.A.") else int(minor),
            "is_fund": (entry.find("CcyNm").get("IsFund") if entry.find("CcyNm") is not None else None) == "true",
            # v1.10.0 B (brief D4): CcyNm exactly as written, trailing spaces trimmed ("Comorian Franc " -> "Comorian
            # Franc"). A code named two ways across its entities fails below: the name is not picked, it is reported.
            "name": (entry.findtext("CcyNm") or "").rstrip(" ") or None,
        }
        if code in rows and rows[code] != row:
            raise ValueError(f"List One gives {code} two ways: {rows[code]} and {row}")
        rows[code] = row
    return {
        "description": "Facts derived from SIX's ISO 4217 List One by tools/six_facts.py: one row per alphabetic code. "
                       "The XML itself is not committed. Regenerate with the tool when SIX publishes a new list.",
        "source": "SIX ISO 4217 List One (List One: Current Currency & Funds), XML",
        "published": published,
        "code_count": len(rows),
        "codes": [rows[c] for c in sorted(rows)],
    }


def facts_three(xml_path: Path) -> dict:
    """The List Three fixture's content: one row per <HstrcCcyNtry>, in the list's order."""
    try:
        root = ET.parse(xml_path).getroot()
    except (ET.ParseError, OSError) as e:
        raise ListError(f"cannot read {xml_path}: {e}") from e
    published = root.get("Pblshd")
    if root.tag != "ISO_4217" or root.find("HstrcCcyTbl") is None or not published:
        raise ListError(f"{xml_path} is not SIX List Three (no <ISO_4217 Pblshd=...><HstrcCcyTbl>)")
    rows = []
    for entry in root.iter("HstrcCcyNtry"):
        def text(tag: str) -> str | None:
            value = entry.findtext(tag)
            return None if value is None else value.rstrip()
        code, withdrawn = text("Ccy"), text("WthdrwlDt")
        if not code or not withdrawn:
            raise ValueError(f"a List Three row has no code or no WthdrwlDt: entity {text('CtryNm')!r}, code {code!r}")
        name = entry.findtext("CcyNm")
        rows.append({"code": code, "numeric": text("CcyNbr") or None, "entity": text("CtryNm"), "text": withdrawn,
                     # v1.10.0 B (brief D4): CcyNm exactly as written, trailing spaces trimmed ("Nuevo Sol " -> "Nuevo Sol")
                     "name": None if name is None else (name.rstrip(" ") or None)})
    return {
        "description": "Facts derived from SIX's ISO 4217 List Three by tools/six_facts.py --list three: one row per "
                       "List Three entry, in the list's order, WthdrwlDt copied as text (trailing whitespace trimmed). "
                       "The XML itself is not committed. Regenerate with the tool when SIX publishes a new list.",
        "source": "SIX ISO 4217 List Three (List Three: Historic Denominations), XML",
        "published": published,
        "row_count": len(rows),
        "code_count": len({r["code"] for r in rows}),
        "rows": rows,
    }


def render(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="six_facts.py", description="derive the List One facts fixture")
    p.add_argument("xml", help="a downloaded copy of SIX's list-one.xml (or list-three.xml with --list three)")
    p.add_argument("--list", choices=("one", "three"), default="one", help="which list the XML is (default one)")
    p.add_argument("--check", action="store_true", help="compare with the committed fixture; write nothing")
    p.add_argument("--out", help=f"where to write (default {FIXTURE.relative_to(ROOT)}, or "
                                 f"{FIXTURE_THREE.relative_to(ROOT)} with --list three)")
    args = p.parse_args(argv)
    if args.out is None:
        args.out = str(FIXTURE_THREE if args.list == "three" else FIXTURE)

    try:
        text = render((facts_three if args.list == "three" else facts)(Path(args.xml)))
    except ListError as e:
        print(f"FATAL: {e}", file=sys.stderr)
        return EXIT_USAGE
    except ValueError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return EXIT_DIFF
    out = Path(args.out)
    if args.check:
        if not out.is_file():
            print(f"FAIL: {out} does not exist; run without --check to write it")
            return EXIT_DIFF
        if out.read_text(encoding="utf-8") != text:
            print(f"FAIL: {out} is not what {args.xml} gives; run without --check to rewrite it")
            return EXIT_DIFF
        print(f"OK: {out.name} matches {Path(args.xml).name} (published {json.loads(text)['published']})")
        return EXIT_OK
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    data = json.loads(text)
    rows = f"{data['row_count']} rows, " if "row_count" in data else ""
    print(f"wrote {out} ({rows}{data['code_count']} codes, published {data['published']})")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
