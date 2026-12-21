#!/usr/bin/env python3
"""
CSV/TSV export generator for the ISO 4217 Currency Registry.

Generates four dialect-specific flat files at the repository root:
    iso4217.csv              — RFC 4180 comma-separated (universal default)
    iso4217.excel.csv        — Excel-compatible (UTF-8 BOM), comma-separated
    iso4217.european.csv     — Semicolon-delimited (European Excel locales)
    iso4217.tsv              — Tab-separated (clipboard and terminal)

Design invariants
-----------------
- **Every row is sorted by currency code, ascending.** Active rows first,
  then withdrawn, then (v2.0.0) historical_non_iso. Determinism is required so that CI diffing (--check mode)
  has no false positives.

- **Non-ISO instruments are excluded.** Active + withdrawn ISO 4217 and
  (v2.0.0) the historical_non_iso codes.
  Crypto, stablecoins, commodities, and special-purpose codes belong in a
  future `non_iso_instruments` export (v1.6.0+), not in this seed.

- **Generated files are committed.** Regeneration is manual (or run under
  --check in CI to detect drift).

- **Atomic writes.** Each file is written to a temporary sibling and then
  renamed into place, so a crash mid-write never leaves a partial file.

- **No timestamps in output.** Nothing derived from the current wall-clock
  time appears in any file. The registry's own `meta.updated` is not even
  emitted — CSV has no comment syntax — so output is deterministic forever.

- **LF line endings in all four files.** RFC 4180 specifies CRLF, but every
  modern parser (Python csv, Go encoding/csv, Rust csv, JS csv-parse,
  pandas, Excel 2016+) accepts LF. CRLF would produce noisy diffs and
  break --check on Windows checkouts where git rewrote line endings. The
  repository's .gitattributes enforces LF as a second line of defense.

- **Quote-when-needed.** Quoting is delegated to Python's csv module with
  QUOTE_MINIMAL. A field is quoted if and only if it contains the dialect's
  delimiter, a double quote, CR, or LF. Fields are never quoted
  unnecessarily — that keeps diffs minimal and stable across regeneration.

Schema
------
Twenty-one columns, all dialects, same names, same order. The first eleven
(v1.9):

    code            ISO 4217 alphabetic code (e.g. USD)
    numeric_code    ISO 4217 numeric code as text (preserves leading zeros); empty (null) where a primary source
                    shows the code had none (2.0.0 C0: XFU)
    name            English name
    minor_units     Decimal places, 0..18
    symbol          Display symbol; empty where no source states one (null)
    entity          Issuing entity (may be empty)
    status          'active' or 'withdrawn'
    is_independent  'true' or 'false'; empty (null) on List One's X-codes, where it does not apply (v2.0.0)
    pegged_to       Anchor currency code, basket description, or empty
    peg_type        'single', 'basket', 'undisclosed', or empty
    peg_rate        Anchor rate, or empty for basket/undisclosed pegs

Then the nine ADR 0018 columns (v2.0.0; withdrawn_date, the tenth, removed in 2.0.0), empty (null) on active rows and
wherever the registry has no value; never a placeholder:

    iso_withdrawn_text       List Three's WthdrwlDt, exactly (withdrawn rows)
    iso_withdrawn_from       First month it covers, YYYY-MM
    iso_withdrawn_to         Last month it covers, YYYY-MM
    legal_tender_end         Last legal-tender day, YYYY-MM-DD, issuer-sourced
    legal_tender_end_source  The issuer document's URL
    recheck_date             When a record's null source fields are looked at again
    code_lifetime_to         End of the code's lifetime (ADR 0006): YYYY-MM
    replaced_by              Code of the replacement currency
    conversion_rate          Units of this currency per unit of replaced_by

Then (v2.0.0 B) iso_name: ISO's name for the code, List One's CcyNm (active)
or the latest List Three row's (withdrawn), exactly as SIX writes it; empty
(null) on historical_non_iso rows, which ISO does not name.

Then (2.0.0 C3) conversion_rate_source: the URL of the text that fixes
conversion_rate; empty (null) on active rows and wherever the registry has none.

Then (2.0.0 C4) legal_tender_applicable: 'true' or 'false' on withdrawn and
historical_non_iso rows ('false': never notes or coins, so legal_tender_end is
empty because there is no such day); empty (null) on active rows.

Then (2.0.0 C6) succession: 'replacement', 'renaming' or empty (null: not
established) on withdrawn and historical_non_iso rows; empty on active rows.

Rows: active, then withdrawn, then (v2.0.0) historical_non_iso, each
sorted by code. CSV cannot tell an empty string from a null. Since v2.0.0
(schema 1.8.0) the registry has no empty symbol, so an empty `symbol` field is
null; an empty `entity` is "", and every empty ADR 0018 field is null.

The first seven columns have the same names as the SQL export's columns, so
a join between the two exports is a straight comparison on `code`. The CSV
export adds the four peg columns SQL deliberately omits; both carry the
same nine ADR 0018 columns (v2.0.0; 2.0.0 removed withdrawn_date).

Deliberately excluded: countries, central banks, notes, iso_entries,
historical_non_iso's origin, and non-ISO instruments.

BOM policy
----------
Only iso4217.excel.csv carries a UTF-8 BOM (EF BB BF at the start of file).
Excel on Windows uses the BOM to auto-detect UTF-8 and render symbols like
¥, €, and د.ك correctly; without it, Excel guesses the code page and shows
mojibake. Every other consumer treats a leading BOM as a phantom first
field and would produce a spurious header column, so only this dialect
carries one. The BOM is emitted as Unicode codepoint U+FEFF at the start
of the string; writing with encoding='utf-8' turns it into the three bytes
on disk.

Usage
-----
    # Regenerate all four files (default)
    python3 tools/export_csv.py

    # Regenerate one dialect
    python3 tools/export_csv.py --dialect european

    # Print one dialect to stdout
    python3 tools/export_csv.py --dialect tsv --stdout

    # CI check — exit 0 if all committed files match, 1 if any differ,
    # 3 if any are missing
    python3 tools/export_csv.py --check

Exit codes
----------
    0 — Success (files written, or --check passed)
    1 — --check mismatch
    2 — Fatal error (missing registry, invalid JSON, write failure)
    3 — --check found one or more missing files
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
REGISTRY_PATH: Path = PROJECT_ROOT / "iso4217.json"

REPOSITORY_URL: str = "https://github.com/slimissa/iso4217"
LICENSE_NAME: str = "Apache 2.0"

# Dialect name → output filename
DIALECT_FILES: dict[str, str] = {
    "rfc": "iso4217.csv",
    "excel": "iso4217.excel.csv",
    "european": "iso4217.european.csv",
    "tsv": "iso4217.tsv",
}

# Dialect name → field delimiter
DIALECT_DELIMITERS: dict[str, str] = {
    "rfc": ",",
    "excel": ",",
    "european": ";",
    "tsv": "\t",
}

# Dialect name → whether to prefix the file with a UTF-8 BOM.
# Only the Excel dialect needs it; every other parser treats a leading
# BOM as a phantom first field and would produce a spurious header column.
DIALECT_BOM: dict[str, bool] = {
    "rfc": False,
    "excel": True,
    "european": False,
    "tsv": False,
}

# Dialect name → human-readable label (parallel to export_sql.py's labels;
# used in error messages and future log lines).
DIALECT_LABELS: dict[str, str] = {
    "rfc": "RFC 4180 comma-separated",
    "excel": "Excel-compatible (UTF-8 BOM), comma-separated",
    "european": "Semicolon-delimited (European locales)",
    "tsv": "Tab-separated",
}

# Column names, in output order. Identical for all four dialects. The
# first seven match the SQL export's column names exactly, so joining
# the two exports on `code` is straightforward.
COLUMNS: tuple[str, ...] = (
    "code",
    "numeric_code",
    "name",
    "minor_units",
    "symbol",
    "entity",
    "status",
    "is_independent",
    "pegged_to",
    "peg_type",
    "peg_rate",
    # v2.0.0 (ADR 0018), appended so positional readers of the first eleven keep working:
    "iso_withdrawn_text",
    "iso_withdrawn_from",
    "iso_withdrawn_to",
    "legal_tender_end",
    "legal_tender_end_source",
    "recheck_date",
    "code_lifetime_to",
    "replaced_by",
    "conversion_rate",
    # v2.0.0 B: ISO's name, appended so positional readers of the first twenty-one (twenty since 2.0.0) keep working.
    "iso_name",
    # 2.0.0 C3 (ADR 0018, 2026-12-15): the rate's source, appended so no earlier column moves.
    "conversion_rate_source",
    # 2.0.0 C4 (ADR 0018, 2026-12-15, decision A): 'false' for a code that was never cash; appended, so no column moves.
    "legal_tender_applicable",
    # 2.0.0 C6 (ADR 0018, 2026-12-21, decision D2): how the code ended; appended, so no column moves.
    "succession",
)

# Exit codes (aligned with export_sql.py, refresh_market_caps.py, and
# sync_wrappers.py).
EXIT_OK: int = 0
EXIT_MISMATCH: int = 1
EXIT_FATAL: int = 2
EXIT_MISSING: int = 3


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CurrencyRow:
    """
    A single currency as it will appear in every CSV/TSV file.

    Every field is a string because CSV has no type system. Numeric fields
    (minor_units, peg_rate) are pre-formatted here so the renderer stays a
    pure stringification pass. `repr()` of a Python float gives the
    shortest representation that round-trips back to the same value, so
    "3.6725" stays "3.6725" and never becomes "3.6725000000000003".

    Frozen so rows can be put in sets or dicts without surprises.
    `status` is "active", "withdrawn" or (v2.0.0) "historical_non_iso".
    """
    code: str
    numeric_code: str
    name: str
    minor_units: str
    symbol: str
    entity: str
    status: str
    is_independent: str
    pegged_to: str
    peg_type: str
    peg_rate: str
    # ADR 0018 (v2.0.0), in ADR0018_COLUMNS order; "" is the null.
    iso_withdrawn_text: str = ""
    iso_withdrawn_from: str = ""
    iso_withdrawn_to: str = ""
    legal_tender_end: str = ""
    legal_tender_end_source: str = ""
    recheck_date: str = ""
    code_lifetime_to: str = ""
    replaced_by: str = ""
    conversion_rate: str = ""
    iso_name: str = ""  # v2.0.0 B; empty (null) on historical_non_iso rows
    conversion_rate_source: str = ""  # 2.0.0 C3; empty (null) on active rows and where the registry has none
    legal_tender_applicable: str = ""  # 2.0.0 C4; 'true'/'false', empty (null) on active rows
    succession: str = ""  # 2.0.0 C6; 'replacement'/'renaming', empty (null) where not established and on active rows

    def as_tuple(self) -> tuple[str, ...]:
        """Return the row as a tuple in COLUMNS order."""
        return (
            self.code,
            self.numeric_code,
            self.name,
            self.minor_units,
            self.symbol,
            self.entity,
            self.status,
            self.is_independent,
            self.pegged_to,
            self.peg_type,
            self.peg_rate,
            *(getattr(self, c) for c in ADR0018_COLUMNS),
            self.iso_name,
            self.conversion_rate_source,
            self.legal_tender_applicable,
            self.succession,
        )


@dataclass
class Registry:
    """
    The parsed registry, reduced to exactly what the exporter needs.
    Keeping only the header-relevant metadata plus the two currency arrays
    means the export logic never has to touch anything else in the JSON.
    """
    version: str
    updated: str
    amendment: int
    rows: list[CurrencyRow]

    @property
    def active_count(self) -> int:
        return sum(1 for r in self.rows if r.status == "active")

    @property
    def withdrawn_count(self) -> int:
        return sum(1 for r in self.rows if r.status == "withdrawn")

    @property
    def historical_count(self) -> int:
        return sum(1 for r in self.rows if r.status == "historical_non_iso")

    @property
    def total_count(self) -> int:
        return len(self.rows)


# ---------------------------------------------------------------------------
# Registry I/O
# ---------------------------------------------------------------------------

def _fatal(msg: str) -> None:
    print(f"FATAL: {msg}", file=sys.stderr)
    sys.exit(EXIT_FATAL)


# ---------------------------------------------------------------------------
# ADR 0018 columns (v2.0.0)
# ---------------------------------------------------------------------------
# The same nine columns, in the same order, in every export: SQL, CSV/TSV and Parquet. This function is duplicated in
# tools/export_sql.py, tools/export_csv.py and tools/export_parquet.py on purpose (the exporters share no code; see
# load_registry), and tests/test_exports_cross_format.py proves the three agree on every row, nulls included.
# Values are native here: None is the null (SQL NULL, an empty CSV field, a Parquet null).

ADR0018_COLUMNS: tuple[str, ...] = (
    "iso_withdrawn_text",
    "iso_withdrawn_from",
    "iso_withdrawn_to",
    "legal_tender_end",
    "legal_tender_end_source",
    "recheck_date",
    "code_lifetime_to",
    "replaced_by",
    "conversion_rate",
)

# Row status per registry section, in output order.
SECTION_STATUS: tuple[tuple[str, str], ...] = (
    ("active", "active"),
    ("withdrawn", "withdrawn"),
    ("historical_non_iso", "historical_non_iso"),
)

_DAY = re.compile(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])")
_MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


def _iso_name(entry: dict, status: str, code: str) -> Optional[str]:
    """v2.0.0 B: ISO's name (tools/fill_iso_name.py writes it); a historical_non_iso entry has none."""
    value = entry.get("iso_name")
    if value is not None and not (isinstance(value, str) and value):
        _fatal(f"Invalid 'iso_name' for {code}: {value!r}")
    if value is not None and status == "historical_non_iso":
        _fatal(f"{code} is historical_non_iso and has an iso_name: ISO does not name it")
    return value


def _conversion_rate_source(entry: dict, status: str, code: str) -> Optional[str]:
    """2.0.0 C3 (ADR 0018, amendment of 2026-12-15): the URL of the text that fixes conversion_rate, appended after
    iso_name so no earlier column moves. None on active rows, and wherever the registry has none."""
    if status == "active":
        return None
    value = entry.get("conversion_rate_source")
    if value is not None and not (isinstance(value, str) and value.startswith(("http://", "https://"))):
        _fatal(f"Invalid 'conversion_rate_source' for {code}: {value!r}")
    if value is not None and entry.get("conversion_rate") is None:
        _fatal(f"{code} has a conversion_rate_source but no conversion_rate (ADR 0018, 2026-12-15)")
    return value


def _legal_tender_applicable(entry: dict, status: str, code: str) -> Optional[bool]:
    """2.0.0 C4 (ADR 0018, amendment of 2026-12-15, decision A): False for a code that was never notes or coins,
    appended after conversion_rate_source so no earlier column moves. None on active rows, which have no such field,
    and where the key is absent (schema.json requires it on every withdrawn and historical_non_iso record)."""
    if status == "active":
        return None
    value = entry.get("legal_tender_applicable")
    if value is not None and not isinstance(value, bool):
        _fatal(f"Invalid 'legal_tender_applicable' for {code}: {value!r}")
    if value is False and entry.get("legal_tender_end") is not None:
        _fatal(f"{code} is not applicable for legal tender but has a legal_tender_end (ADR 0018, decision A)")
    return value


def _succession(entry: dict, status: str, code: str) -> Optional[str]:
    """2.0.0 C6 (ADR 0018, amendment of 2026-12-21, decision D2): "replacement", "renaming" or None, appended after
    legal_tender_applicable so no earlier column moves. None on active rows, which have no such field."""
    if status == "active":
        return None
    value = entry.get("succession")
    if value not in (None, "replacement", "renaming"):
        _fatal(f"Invalid 'succession' for {code}: {value!r}")
    if value == "renaming" and entry.get("legal_tender_end") is not None:
        _fatal(f"{code} is a renaming but has a legal_tender_end (ADR 0018, decision D2)")
    return value


def _adr0018_values(entry: dict, status: str, code: str) -> dict:
    """The nine ADR 0018 values of one entry. All None for an active row; never a placeholder."""
    out = dict.fromkeys(ADR0018_COLUMNS)
    if status == "active":
        return out

    def day(field: str) -> Optional[str]:
        v = entry.get(field)
        if v is not None and not (isinstance(v, str) and _DAY.fullmatch(v)):
            _fatal(f"Invalid '{field}' for {code}: {v!r}")
        return v

    iso = entry.get("iso_withdrawn")
    if status == "historical_non_iso" and iso is not None:
        _fatal(f"{code} is in historical_non_iso but carries iso_withdrawn")
    # A missing iso_withdrawn exports as nulls (the schema, not the exporter, requires it on a withdrawn record).
    if status == "withdrawn" and iso is not None:
        if not isinstance(iso, dict) or not all(isinstance(iso.get(k), str) for k in ("text", "from", "to")):
            _fatal(f"Invalid 'iso_withdrawn' for {code}: {iso!r}")
        if not (_MONTH.fullmatch(iso["from"]) and _MONTH.fullmatch(iso["to"])):
            _fatal(f"Invalid 'iso_withdrawn' months for {code}: {iso!r}")
        out["iso_withdrawn_text"], out["iso_withdrawn_from"], out["iso_withdrawn_to"] = iso["text"], iso["from"], iso["to"]
    out["legal_tender_end"] = day("legal_tender_end")
    source = entry.get("legal_tender_end_source")
    if source is not None and not (isinstance(source, str) and source.startswith(("http://", "https://"))):
        _fatal(f"Invalid 'legal_tender_end_source' for {code}: {source!r}")
    out["legal_tender_end_source"] = source
    out["recheck_date"] = day("recheck_date")
    lifetime = entry.get("code_lifetime")
    to = lifetime.get("to") if isinstance(lifetime, dict) else None
    if to is not None and not (isinstance(to, str) and (_DAY.fullmatch(to) or _MONTH.fullmatch(to))):
        _fatal(f"Invalid 'code_lifetime.to' for {code}: {to!r}")
    out["code_lifetime_to"] = to
    replaced_by = entry.get("replaced_by")
    if replaced_by is not None and not (isinstance(replaced_by, str) and 3 <= len(replaced_by) <= 7):
        _fatal(f"Invalid 'replaced_by' for {code}: {replaced_by!r}")
    out["replaced_by"] = replaced_by
    rate = entry.get("conversion_rate")
    if rate is not None:
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not rate > 0:
            _fatal(f"Invalid 'conversion_rate' for {code}: {rate!r}")
        rate = float(rate)
    out["conversion_rate"] = rate
    return out


def load_registry(path: Path) -> Registry:
    """
    Load, validate, and reduce the registry to a `Registry` object.

    Any structural problem exits with EXIT_FATAL and a message that names
    the specific code or field at fault, so a maintainer can jump straight
    to the offending entry.

    The loading logic is intentionally parallel to tools/export_sql.py's
    loader — same validation, same error messages, same sort order. The
    two loaders are deliberately duplicated rather than shared, because a
    shared loader that drifts is worse than two loaders that must be kept
    in sync by a test. If you change one, change both.
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        _fatal(f"Registry not found: {path}")
    except json.JSONDecodeError as e:
        _fatal(f"Invalid JSON in {path}: {e}")

    # Metadata
    meta = data.get("meta")
    if not isinstance(meta, dict):
        _fatal("Registry is missing 'meta' object")

    version = meta.get("version")
    updated = meta.get("updated")
    if not isinstance(version, str) or not version:
        _fatal("meta.version is missing or not a string")
    if not isinstance(updated, str) or not updated:
        _fatal("meta.updated is missing or not a string")

    source = data.get("source", {})
    amendment = source.get("last_amendment_applied")
    if not isinstance(amendment, int):
        _fatal("source.last_amendment_applied is missing or not an integer")

    # Currencies
    currencies = data.get("currencies")
    if not isinstance(currencies, dict):
        _fatal("Registry is missing 'currencies' object")

    rows: list[CurrencyRow] = []
    for status_key, status_value in SECTION_STATUS:
        # historical_non_iso is a top-level list (ADR 0018), beside `currencies`; the other two are inside it.
        entries = data.get(status_key, []) if status_key == "historical_non_iso" else currencies.get(status_key, [])
        if not isinstance(entries, list):
            _fatal(f"{status_key} is not an array")
        for entry in entries:
            rows.append(_row_from_entry(entry, status_value))

    # Deterministic ordering: sort by code, ascending. Active rows first,
    # then withdrawn. Identical to tools/export_sql.py's ordering, so a
    # row-by-row join between the two exports is a straight comparison.
    # v2.0.0: historical_non_iso rows follow, in the same table, sorted by code too.
    active_rows = sorted((r for r in rows if r.status == "active"), key=lambda r: r.code)
    withdrawn_rows = sorted((r for r in rows if r.status == "withdrawn"), key=lambda r: r.code)
    historical_rows = sorted((r for r in rows if r.status == "historical_non_iso"), key=lambda r: r.code)
    ordered = active_rows + withdrawn_rows + historical_rows

    return Registry(
        version=version,
        updated=updated,
        amendment=amendment,
        rows=ordered,
    )


def _row_from_entry(entry: dict, status: str) -> CurrencyRow:
    """
    Convert one registry entry into a CurrencyRow.

    Missing optional fields (symbol, entity) default to empty strings
    rather than failing, because both are optional in the schema.

    Peg fields default to empty strings for the same reason: withdrawn
    currencies never carry peg metadata, and independent currencies
    deliberately leave it absent. An empty CSV field between two
    delimiters is the correct representation of "not applicable".

    `is_independent` defaults to "false" when the field is absent, which
    is the conservative choice. Silently reporting a pegged currency as
    independent is a correctness bug no downstream consumer would notice;
    reporting an independent currency as not-independent is visible in
    any filter and easy to correct.
    """
    code = entry.get("code")
    # Active codes are always exactly 3 uppercase letters. Withdrawn codes
    # may be up to 7 chars (schema pattern: ^[A-Z][A-Z0-9_]{2,6}$) to
    # accommodate revaluation cases like MXN_OLD.
    if (
        not isinstance(code, str)
        or len(code) < 3
        or len(code) > 7
        or not code[0].isupper()
        or not all(c.isupper() or c.isdigit() or c == "_" for c in code)
    ):
        _fatal(f"Invalid or missing 'code' in {status} entry: {entry!r}")

    numeric = entry.get("numeric")
    # 2.0.0 C0: a withdrawn or historical code may have no numeric where a primary source shows none (XFU, SIX
    # amendment 157). An active code always has one: List One gives it.
    if numeric is None and status != "active":
        pass
    elif not isinstance(numeric, str) or len(numeric) != 3 or not numeric.isdigit():
        _fatal(f"Invalid or missing 'numeric' for {code}: {numeric!r}")

    name = entry.get("name")
    if not isinstance(name, str) or not name:
        _fatal(f"Invalid or missing 'name' for {code}")

    minor_units = entry.get("minor_units")
    # v2.0.0: a withdrawn record may have minor_units null (no source gives it, AYM); it exports as a null.
    # v2.0.0 B: also an active X-code, for which List One gives "N.A." (ADR 0018 decision 1); never a currency of a country.
    if minor_units is None and "minor_units" in entry and (
            status != "active" or (isinstance(entry.get("classification"), str)
                                   and entry["classification"] not in ("circulating", "indexation", "settlement"))):
        pass
    elif not isinstance(minor_units, int) or minor_units < 0 or minor_units > 18:
        _fatal(f"Invalid or missing 'minor_units' for {code}: {minor_units!r}")

    # Optional text fields — absent and empty are equivalent, both render
    # as a zero-length field between two delimiters.
    symbol = _csv_cell(entry.get("symbol"))  # v2.0.0: null (no source states one) is an empty field
    entity = entry.get("entity") or ""
    pegged_to = entry.get("pegged_to") or ""
    peg_type = entry.get("peg_type") or ""

    # is_independent — conservative default of "false" on absent field.
    # See the docstring above for rationale.
    is_independent_raw = entry.get("is_independent")
    if isinstance(is_independent_raw, bool):
        is_independent = "true" if is_independent_raw else "false"
    elif is_independent_raw is None and "is_independent" in entry:
        is_independent = ""  # v2.0.0 B: an explicit null (an X-code: not applicable, not stated) is an empty field
    elif is_independent_raw is None:
        is_independent = "false"
    else:
        _fatal(f"Invalid 'is_independent' for {code}: {is_independent_raw!r}")

    # peg_rate — absent means "not applicable" for basket/undisclosed pegs
    # and for any currency not pegged at all. repr() of a float gives the
    # shortest round-trippable decimal representation, which keeps the
    # output stable and lets float(cell) recover the exact original value.
    peg_rate_raw = entry.get("peg_rate")
    if peg_rate_raw is None:
        peg_rate = ""
    elif isinstance(peg_rate_raw, (int, float)) and not isinstance(peg_rate_raw, bool):
        peg_rate = repr(float(peg_rate_raw))
    else:
        _fatal(f"Invalid 'peg_rate' for {code}: {peg_rate_raw!r}")

    return CurrencyRow(
        code=code,
        numeric_code=numeric if numeric is not None else "",  # 2.0.0 C0: an empty field where the code had none (XFU)
        name=name,
        minor_units="" if minor_units is None else str(minor_units),
        symbol=symbol,
        entity=entity,
        status=status,
        is_independent=is_independent,
        pegged_to=pegged_to,
        peg_type=peg_type,
        peg_rate=peg_rate,
        **{c: _csv_cell(v) for c, v in _adr0018_values(entry, status, code).items()},
        iso_name=_csv_cell(_iso_name(entry, status, code)),
        conversion_rate_source=_csv_cell(_conversion_rate_source(entry, status, code)),
        legal_tender_applicable=_csv_bool(_legal_tender_applicable(entry, status, code)),
        succession=_csv_cell(_succession(entry, status, code)),
    )


def _csv_bool(value: Optional[bool]) -> str:
    """2.0.0 C4: a boolean as is_independent writes it, 'true' or 'false'; "" for null."""
    return "" if value is None else ("true" if value else "false")


def _csv_cell(value) -> str:
    """An ADR 0018 value as a CSV field: "" for null, repr() for a float (shortest round-trip), the text otherwise."""
    if value is None:
        return ""
    if isinstance(value, float):
        return repr(value)
    return value


# ---------------------------------------------------------------------------
# CSV rendering
# ---------------------------------------------------------------------------

def _render(registry: Registry, dialect: str) -> str:
    """
    Render one dialect's complete file content as a string.

    Quoting is delegated to Python's csv module with QUOTE_MINIMAL: a
    field is quoted if and only if it contains the delimiter, a double
    quote, CR, or LF, and embedded quotes are doubled. Fields are never
    quoted unnecessarily — that keeps diffs minimal and stable across
    regeneration. Hand-rolling this logic is the classic way to end up
    with a CSV parser that eventually meets a field containing "\\r\\n"
    and mangles it.

    lineterminator is LF, not the csv module's CRLF default. RFC 4180
    specifies CRLF, but every modern parser accepts LF, and CRLF would
    make --check fail on Windows checkouts where git rewrote line
    endings. .gitattributes is a second line of defense.

    The BOM, when enabled for this dialect, is prepended as the Unicode
    codepoint U+FEFF. When the string is written with encoding='utf-8',
    that becomes the three bytes EF BB BF on disk. Writing with
    encoding='utf-8-sig' would also work, but would also strip any BOM
    appearing mid-content — an unlikely but real hazard if a future
    currency name ever began with U+FEFF.
    """
    if dialect not in DIALECT_FILES:
        _fatal(f"Unknown dialect: {dialect}")

    delimiter = DIALECT_DELIMITERS[dialect]
    buffer = io.StringIO()

    writer = csv.writer(
        buffer,
        delimiter=delimiter,
        quotechar='"',
        quoting=csv.QUOTE_MINIMAL,
        doublequote=True,
        lineterminator="\n",
    )

    writer.writerow(COLUMNS)
    for row in registry.rows:
        writer.writerow(row.as_tuple())

    content = buffer.getvalue()

    if DIALECT_BOM[dialect]:
        content = "\ufeff" + content

    return content


def render_rfc(registry: Registry) -> str:
    """
    RFC 4180 comma-separated export.

    Universal default: every CSV parser accepts it, whether that's Python's
    csv module, Go's encoding/csv, Rust's csv crate, JavaScript's csv-parse,
    pandas, or any spreadsheet application.
    """
    return _render(registry, "rfc")


def render_excel(registry: Registry) -> str:
    """
    Excel-compatible comma-separated export.

    Identical to the RFC 4180 dialect except for a leading UTF-8 BOM
    (EF BB BF). Excel on Windows uses the BOM to auto-detect UTF-8 and
    correctly render symbols like ¥, €, and د.ك. Without it, Excel guesses
    the code page and shows mojibake for every non-ASCII symbol.
    """
    return _render(registry, "excel")


def render_european(registry: Registry) -> str:
    """
    Semicolon-delimited export for European Excel locales.

    In French, German, Spanish, Italian, and most other European locales
    the comma is the decimal separator. Excel in those locales treats a
    comma-delimited file as a single column unless the user runs an import
    wizard. Semicolon-delimited files open directly, which is why ISO 4217
    ships one.
    """
    return _render(registry, "european")


def render_tsv(registry: Registry) -> str:
    """
    Tab-separated export.

    Tabs are the paste delimiter for Google Sheets, most SQL clients, and
    every terminal. A TSV file pastes with columns aligned and needs no
    escaping for values that legitimately contain commas.
    """
    return _render(registry, "tsv")


# Dialect name → render function
RENDERERS: dict[str, Callable[[Registry], str]] = {
    "rfc": render_rfc,
    "excel": render_excel,
    "european": render_european,
    "tsv": render_tsv,
}


# ---------------------------------------------------------------------------
# File I/O
# ---------------------------------------------------------------------------

def _atomic_write(path: Path, content: str) -> None:
    """
    Write `content` to `path` atomically.

    Writes to a temporary sibling file first, then renames. On POSIX the
    rename is atomic on the same filesystem, so a reader never sees a
    partially written file.

    `newline=""` disables Python's automatic line-ending translation, so
    the exact LF bytes we produced are what land on disk. Without it,
    Windows would rewrite every LF as CRLF, and --check would then fail
    on Windows for a file whose intended content is LF. Note: unlike
    Path.write_text, this uses open() directly so the newline parameter
    is honoured on every supported Python version.
    """
    tmp_path = path.parent / (path.name + ".tmp")
    try:
        with open(tmp_path, "w", encoding="utf-8", newline="") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except OSError as e:
        # Clean up the temp file if the write or rename failed.
        try:
            tmp_path.unlink()
        except OSError:
            pass
        _fatal(f"Failed to write {path}: {e}")


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def generate_all(registry: Registry) -> dict[str, Path]:
    """
    Render and write all four dialect files.

    Returns a mapping of dialect name → written path.
    """
    written: dict[str, Path] = {}
    for dialect, filename in DIALECT_FILES.items():
        content = RENDERERS[dialect](registry)
        path = PROJECT_ROOT / filename
        _atomic_write(path, content)
        written[dialect] = path
    return written


def generate_one(registry: Registry, dialect: str) -> str:
    """Render one dialect's content as a string (no file write)."""
    if dialect not in RENDERERS:
        _fatal(f"Unknown dialect: {dialect}")
    return RENDERERS[dialect](registry)


def check_all(registry: Registry) -> int:
    """
    --check mode: regenerate each dialect in memory, compare against the
    committed file. Returns the exit code.

    Missing files → EXIT_MISSING (3).
    Any mismatch → EXIT_MISMATCH (1).
    All match → EXIT_OK (0).

    Multiple problems are all reported; the exit code reflects the most
    severe (missing > mismatch).

    Note on BOM comparison: read_text(encoding="utf-8") preserves a
    leading BOM as U+FEFF in the returned string, exactly as the renderer
    emits it. So the comparison is byte-faithful including the BOM, and a
    file whose BOM has been stripped by an editor will register as a
    mismatch — which is the correct behavior.
    """
    missing: list[str] = []
    mismatched: list[str] = []

    for dialect, filename in DIALECT_FILES.items():
        path = PROJECT_ROOT / filename
        if not path.exists():
            missing.append(filename)
            continue
        expected = RENDERERS[dialect](registry)
        actual = path.read_text(encoding="utf-8")
        if actual != expected:
            mismatched.append(filename)

    if mismatched:
        print("Mismatched CSV/TSV files:", file=sys.stderr)
        for name in mismatched:
            print(f"  ✗ {name}", file=sys.stderr)
        print(
            "Run 'python3 tools/export_csv.py' to regenerate.",
            file=sys.stderr,
        )

    if missing:
        print("Missing CSV/TSV files:", file=sys.stderr)
        for name in missing:
            print(f"  ✗ {name}", file=sys.stderr)
        print(
            "Run 'python3 tools/export_csv.py' to create them.",
            file=sys.stderr,
        )

    if missing:
        return EXIT_MISSING
    if mismatched:
        return EXIT_MISMATCH

    print("All four CSV/TSV files match the registry.")
    return EXIT_OK


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate CSV/TSV exports from iso4217.json.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                                  Regenerate all four files
  %(prog)s --dialect european               Regenerate one file
  %(prog)s --dialect tsv --stdout           Print one dialect to stdout
  %(prog)s --check                          CI: exit 1 if any file is stale
  %(prog)s --registry /tmp/test.json        Use an alternate registry
        """,
    )
    parser.add_argument(
        "--dialect", "-d",
        choices=sorted(DIALECT_FILES.keys()),
        default=None,
        help="Limit to one dialect (default: all four)",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Write CSV/TSV to stdout instead of a file (requires --dialect)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 if committed files match, 1 if any differ, 3 if any missing",
    )
    parser.add_argument(
        "--registry", "-r",
        type=Path,
        default=REGISTRY_PATH,
        help=f"Path to iso4217.json (default: {REGISTRY_PATH})",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)

    # --stdout requires --dialect
    if args.stdout and not args.dialect:
        print(
            "ERROR: --stdout requires --dialect",
            file=sys.stderr,
        )
        return EXIT_FATAL

    # --check and --stdout are mutually exclusive
    if args.check and args.stdout:
        print(
            "ERROR: --check and --stdout are mutually exclusive",
            file=sys.stderr,
        )
        return EXIT_FATAL

    registry = load_registry(args.registry)

    # --check mode
    if args.check:
        if args.dialect:
            # Check a single dialect
            path = PROJECT_ROOT / DIALECT_FILES[args.dialect]
            if not path.exists():
                print(f"  ✗ Missing: {path.name}", file=sys.stderr)
                return EXIT_MISSING
            expected = RENDERERS[args.dialect](registry)
            actual = path.read_text(encoding="utf-8")
            if actual != expected:
                print(f"  ✗ Mismatched: {path.name}", file=sys.stderr)
                print(
                    "Run 'python3 tools/export_csv.py' to regenerate.",
                    file=sys.stderr,
                )
                return EXIT_MISMATCH
            print(f"{path.name} matches the registry.")
            return EXIT_OK
        return check_all(registry)

    # --stdout mode. sys.stdout.write is used directly (not print) so the
    # exact content is emitted without an added trailing newline and with
    # the BOM, if any, preserved as the first codepoint.
    if args.stdout:
        content = generate_one(registry, args.dialect)
        sys.stdout.write(content)
        return EXIT_OK

    # Single dialect
    if args.dialect:
        content = generate_one(registry, args.dialect)
        path = PROJECT_ROOT / DIALECT_FILES[args.dialect]
        _atomic_write(path, content)
        print(
            f"Wrote {path.name} "
            f"({registry.active_count} active + "
            f"{registry.withdrawn_count} withdrawn + "
            f"{registry.historical_count} historical_non_iso = "
            f"{registry.total_count} rows)",
            file=sys.stderr,
        )
        return EXIT_OK

    # All dialects
    written = generate_all(registry)
    for dialect, path in sorted(written.items()):
        print(
            f"Wrote {path.name} "
            f"({registry.active_count} active + "
            f"{registry.withdrawn_count} withdrawn + "
            f"{registry.historical_count} historical_non_iso = "
            f"{registry.total_count} rows)",
            file=sys.stderr,
        )
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())