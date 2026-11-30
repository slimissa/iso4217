#!/usr/bin/env python3
"""
tools/fill_iso_withdrawn.py

Fill every withdrawn record's `iso_withdrawn` and `iso_entries` from SIX's ISO 4217 List Three, as ADR 0018 (Accepted
2026-11-29) specifies, and prove they were not edited by hand.

The source is tests/fixtures/six_list_three_facts.json, written by `tools/six_facts.py --list three` from SIX's XML (the XML
is not committed). For each record in `currencies.withdrawn` whose code List Three lists:

  iso_entries    every List Three row for the code, in List Three's order: {"entity", "numeric", "text"}. A code with one
                 row gets a one-entry list.
  iso_withdrawn  the code's latest row (greatest `to`): {"text", "from", "to", "list_published"}. `text` is WthdrwlDt as
                 List Three writes it; `from` and `to` are months (YYYY-MM):
                     "2002-03"             from 2002-03, to 2002-03
                     "1990-07 to 1990-09"  from 1990-07, to 1990-09
                     "1989 to 1990"        from 1989-01, to 1990-12 (a year range covers January of the first year to
                     "1989-1990"           December of the last; List Three writes it both ways)
                 Any other form is refused: a new form needs a rule here first. If two rows share the greatest `to` with
                 different texts, the latest row is ambiguous and the tool refuses.

A record whose code List Three does not list (the ADR's 11: ADF, MCF, SML, VAL, ARL, ARM, MKN, YUG, YUO, YUR, MXN_OLD) gets
neither field; v1.10.0 moves those records to `historical_non_iso`. Codes List Three lists that are active in the registry
(old denominations or entities of a current code: EUR, IDR, ...) and codes the registry lacks (AYM) are not touched here;
tests/test_six_list_three_parity.py names them.

Nothing else changes. The file is not re-serialised: the two fields are written as text right after each record's
`withdrawn_date` line, in the file's own style (`iso_withdrawn` on one line, like `code_lifetime`; one line per entry), and
any earlier copy of them is replaced. `--check` builds the same text and compares it byte for byte, so a hand edit of either
field, or of the fixture without a re-fill, fails.

Usage:
  python3 tools/fill_iso_withdrawn.py            # write iso4217.json
  python3 tools/fill_iso_withdrawn.py --check    # compare, write nothing

Exit codes (the convention in RELEASE_PATTERN.md):
  0  written, or --check: iso4217.json is what the fixture gives
  1  --check: it differs
  2  fatal: unreadable input, a WthdrwlDt form with no rule, an ambiguous latest row, or a record laid out unexpectedly
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EXIT_OK, EXIT_DIFF, EXIT_FATAL = 0, 1, 2
ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "iso4217.json"
FACTS = ROOT / "tests" / "fixtures" / "six_list_three_facts.json"
FIELDS = ("iso_withdrawn", "iso_entries")

_MONTH = re.compile(r"(\d{4})-(0[1-9]|1[0-2])")
_RANGE_MONTHS = re.compile(r"(\d{4}-(?:0[1-9]|1[0-2])) to (\d{4}-(?:0[1-9]|1[0-2]))")
_RANGE_YEARS = re.compile(r"(\d{4})(?: to |-)(\d{4})")


class Fatal(Exception):
    pass


def parse_withdrawn(text: str) -> tuple[str, str]:
    """(from, to) as YYYY-MM for a List Three WthdrwlDt, per ADR 0018."""
    if _MONTH.fullmatch(text):
        start = end = text
    elif m := _RANGE_MONTHS.fullmatch(text):
        start, end = m.group(1), m.group(2)
    elif m := _RANGE_YEARS.fullmatch(text):
        start, end = f"{m.group(1)}-01", f"{m.group(2)}-12"
    else:
        raise Fatal(f"WthdrwlDt {text!r} has no parsing rule (ADR 0018 covers YYYY-MM, 'YYYY-MM to YYYY-MM', "
                    f"'YYYY to YYYY' and 'YYYY-YYYY')")
    if start > end:
        raise Fatal(f"WthdrwlDt {text!r} ends before it starts")
    return start, end


def derive(facts: dict) -> dict[str, dict]:
    """code -> {"iso_withdrawn": {...}, "iso_entries": [...]} for every code in List Three."""
    published = facts["published"]
    rows_by_code: dict[str, list[dict]] = {}
    for row in facts["rows"]:
        rows_by_code.setdefault(row["code"], []).append(row)
    out: dict[str, dict] = {}
    for code, rows in rows_by_code.items():
        parsed = [(parse_withdrawn(r["text"]), r) for r in rows]
        latest_to = max(span[1] for span, _ in parsed)
        texts = {r["text"] for span, r in parsed if span[1] == latest_to}
        if len(texts) != 1:
            raise Fatal(f"{code}: the latest List Three row is ambiguous: {sorted(texts)} all end {latest_to}")
        text = texts.pop()
        start, end = parse_withdrawn(text)
        out[code] = {
            "iso_withdrawn": {"text": text, "from": start, "to": end, "list_published": published},
            "iso_entries": [{"entity": r["entity"], "numeric": r["numeric"], "text": r["text"]} for r in rows],
        }
    return out


def _dump(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_fields(fields: dict) -> str:
    """The lines inserted after `withdrawn_date`, each ending in ',\\n' (withdrawn_date is never a record's last key)."""
    entries = ",\n".join("          " + _dump(e) for e in fields["iso_entries"])
    return (f'        "iso_withdrawn": {_dump(fields["iso_withdrawn"])},\n'
            f'        "iso_entries": [\n{entries}\n        ],\n')


_RECORD = re.compile(r'      \{\n        "code": "([A-Z][A-Z0-9_]{2,6})",\n.*?\n      \}', re.S)
_OLD_FIELDS = re.compile(r'        "iso_withdrawn": \{[^\n]*\},\n|        "iso_entries": \[\n(?:          \{[^\n]*\},?\n)*        \],\n')


def fill(text: str, derived: dict[str, dict]) -> str:
    """iso4217.json's text with both fields (re)written for every withdrawn record List Three lists."""
    start = text.index('"withdrawn": [')
    end = text.index('\n    ]', start)
    section = text[start:end]
    registry_codes = set()

    def one(m: re.Match) -> str:
        code, block = m.group(1), _OLD_FIELDS.sub("", m.group(0))
        registry_codes.add(code)
        if code not in derived:
            return block
        anchor = re.search(r'        "withdrawn_date": (?:"[^"\n]*"|null),\n', block)
        if anchor is None:
            raise Fatal(f"{code}: no '\"withdrawn_date\": \"...\",' line to write after")
        return block[:anchor.end()] + render_fields(derived[code]) + block[anchor.end():]

    new_section = _RECORD.sub(one, section)
    expected = {c["code"] for c in json.loads(text)["currencies"]["withdrawn"]}
    if registry_codes != expected:
        raise Fatal(f"the withdrawn section is laid out unexpectedly: {sorted(expected ^ registry_codes)}")
    return text[:start] + new_section + text[end:]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="fill_iso_withdrawn.py", description="fill iso_withdrawn/iso_entries from List Three")
    p.add_argument("--check", action="store_true", help="compare with iso4217.json; write nothing")
    p.add_argument("--registry", default=str(REGISTRY), help=argparse.SUPPRESS)
    p.add_argument("--facts", default=str(FACTS), help=argparse.SUPPRESS)
    args = p.parse_args(argv)
    registry, facts_path = Path(args.registry), Path(args.facts)
    try:
        text = registry.read_text(encoding="utf-8")
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        new = fill(text, derive(facts))
        json.loads(new)
    except (OSError, ValueError, KeyError, Fatal) as e:
        print(f"FATAL: {e}", file=sys.stderr)
        return EXIT_FATAL
    filled = sum(1 for c in json.loads(new)["currencies"]["withdrawn"] if "iso_withdrawn" in c)
    if args.check:
        if new != text:
            print(f"FAIL: {registry.name}'s iso_withdrawn/iso_entries are not what {facts_path.name} gives "
                  f"(edited by hand, or the fixture changed); run tools/fill_iso_withdrawn.py")
            return EXIT_DIFF
        print(f"OK: {filled} withdrawn records carry List Three's values (published {facts['published']})")
        return EXIT_OK
    registry.write_text(new, encoding="utf-8")
    print(f"wrote {registry.name}: {filled} withdrawn records filled from List Three (published {facts['published']})")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
