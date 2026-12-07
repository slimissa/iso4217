#!/usr/bin/env python3
"""
tools/fill_iso_name.py

Write `iso_name`, ISO's own name for a code, into iso4217.json (v1.10.0 B, brief D4).

  - active records: List One's CcyNm for the code (tests/fixtures/six_list_one_facts.json, `name`);
  - withdrawn records: the CcyNm of the code's latest List Three row (tests/fixtures/six_list_three_facts.json): the row
    whose WthdrwlDt ends last, read as tools/fill_iso_withdrawn.py reads it (ADR 0018);
  - non_iso and historical_non_iso records: never (ISO does not name them).

The names are copied exactly as SIX writes them, trailing spaces trimmed (tools/six_facts.py trims them). `name` keeps the
registry's common English name; `iso_name` is ISO's. Where they differ, both stay.

The field is written on the line after the record's `"name"` line, by a text splice, so nothing else in the file moves. A
List One code that SIX names two ways across its entities never reaches here: tools/six_facts.py refuses to write the
fixture. A withdrawn code whose latest List Three rows give two names is fatal here.

Usage:
  python3 tools/fill_iso_name.py            # write iso4217.json
  python3 tools/fill_iso_name.py --check    # compare, write nothing

Exit codes (the convention in RELEASE_PATTERN.md):
  0  written, or --check: iso4217.json is what the fixtures give
  1  --check: it differs
  2  fatal: unreadable input, an ambiguous name, a record with no name line, an active code List One does not list,
     or a withdrawn code List Three does not list
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fill_iso_withdrawn import parse_withdrawn  # noqa: E402  (the one reading of a WthdrwlDt, ADR 0018)

EXIT_OK, EXIT_DIFF, EXIT_FATAL = 0, 1, 2
ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "iso4217.json"
LIST_ONE = ROOT / "tests" / "fixtures" / "six_list_one_facts.json"
LIST_THREE = ROOT / "tests" / "fixtures" / "six_list_three_facts.json"


class Fatal(Exception):
    pass


def names_one(facts: dict) -> dict[str, str]:
    """code -> List One's CcyNm."""
    out = {}
    for row in facts["codes"]:
        if not row.get("name"):
            raise Fatal(f"{row['code']}: List One's fixture row has no name (regenerate it with tools/six_facts.py)")
        out[row["code"]] = row["name"]
    return out


def names_three(facts: dict) -> dict[str, str]:
    """code -> the CcyNm of the code's latest List Three row."""
    rows_by_code: dict[str, list[dict]] = {}
    for row in facts["rows"]:
        rows_by_code.setdefault(row["code"], []).append(row)
    out = {}
    for code, rows in rows_by_code.items():
        latest_to = max(parse_withdrawn(r["text"])[1] for r in rows)
        names = {r.get("name") for r in rows if parse_withdrawn(r["text"])[1] == latest_to}
        if None in names:
            raise Fatal(f"{code}: a List Three fixture row has no name (regenerate it with tools/six_facts.py)")
        if len(names) != 1:
            raise Fatal(f"{code}: its latest List Three rows (ending {latest_to}) give {sorted(names)}: not picked")
        out[code] = names.pop()
    return out


_RECORD = re.compile(r'      \{\n        "code": "([A-Z][A-Z0-9_]{2,6})",\n.*?\n      \}', re.S)
_NAME = re.compile(r'(?m)^(        "name": "(?:[^"\\]|\\.)*",\n)(        "iso_name": "(?:[^"\\]|\\.)*",\n)?')


def _fill_section(text: str, section: str, names: dict[str, str], source: str) -> str:
    start = text.index(f'"{section}": [')
    end = text.index('\n    ]', start)
    part = text[start:end]

    def one(m: re.Match) -> str:
        code, record = m.group(1), m.group(0)
        if code not in names:
            raise Fatal(f"{section} {code}: {source} does not list it")
        found = list(_NAME.finditer(record))
        if len(found) != 1:
            raise Fatal(f"{section} {code}: expected one top-level \"name\" line, found {len(found)}")
        line = f'        "iso_name": {json.dumps(names[code], ensure_ascii=False)},\n'
        n = found[0]
        return record[:n.start()] + n.group(1) + line + record[n.end():]

    return text[:start] + _RECORD.sub(one, part) + text[end:]


def fill(text: str, one: dict[str, str], three: dict[str, str]) -> str:
    """iso4217.json's text with iso_name (re)written on every active and withdrawn record."""
    text = _fill_section(text, "active", one, "List One")
    return _fill_section(text, "withdrawn", three, "List Three")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="fill_iso_name.py", description="fill iso_name from List One and List Three")
    p.add_argument("--check", action="store_true", help="compare only; exit 1 if iso4217.json differs")
    p.add_argument("--registry", type=Path, default=REGISTRY)
    args = p.parse_args(argv)
    try:
        text = args.registry.read_text(encoding="utf-8")
        one = names_one(json.loads(LIST_ONE.read_text(encoding="utf-8")))
        three = names_three(json.loads(LIST_THREE.read_text(encoding="utf-8")))
        new = fill(text, one, three)
        json.loads(new)
    except (OSError, ValueError, KeyError, Fatal) as e:
        print(f"fatal: {e}", file=sys.stderr)
        return EXIT_FATAL
    if args.check:
        if new != text:
            print(f"✗ iso_name in {args.registry.name} is not what List One and List Three give (edited by hand, or a "
                  f"fixture changed); run tools/fill_iso_name.py")
            return EXIT_DIFF
        print(f"✓ iso_name matches List One ({len(one)} codes) and List Three ({len(three)} codes)")
        return EXIT_OK
    args.registry.write_text(new, encoding="utf-8")
    print(f"wrote iso_name into {args.registry.name}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
