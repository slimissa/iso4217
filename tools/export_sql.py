#!/usr/bin/env python3
"""
SQL export generator for the ISO 4217 Currency Registry.

Generates four dialect-specific SQL files at the repository root:
    iso4217.sql              — ANSI SQL-92 portable
    iso4217.postgresql.sql   — PostgreSQL 12+
    iso4217.mysql.sql        — MySQL 8+ / MariaDB 10.4+
    iso4217.sqlite.sql       — SQLite 3.37+

Design invariants
-----------------
- **Every INSERT is sorted by currency code, ascending.** Determinism is
  required so that CI diffing (--check mode) has no false positives.
- **Non-ISO instruments are excluded.** Active + withdrawn ISO 4217, and
  (v2.0.0) the historical_non_iso codes ISO never listed, in the same
  table. Crypto, stablecoins, commodities, and special-purpose codes belong
  in a future `non_iso_instruments` table, not in this seed.
- **Generated files are committed.** Regeneration is manual (or run under
  --check in CI to detect drift).
- **Atomic writes.** Each file is written to a temporary sibling and then
  renamed into place, so a crash mid-write never leaves a partial file.
- **No timestamps in output.** The header records the registry's
  `meta.updated`, not the current wall-clock time — otherwise every run
  would produce a different file and defeat --check.

Schema
------
One table, `currencies`, with seventeen columns:

    code          ISO 4217 alphabetic code (primary key)
    numeric_code  ISO 4217 numeric code as text (preserves leading zeros); NULL where a primary source shows the
                  code had none (2.0.0 C0: XFU)
    name          English name
    minor_units   Decimal places, 0..18; NULL where no source gives it (AYM)
    symbol        Display symbol; NULL where no source states one (v2.0.0)
    entity        Issuing entity (may be empty)
    status        'active', 'withdrawn' or (v2.0.0) 'historical_non_iso'

then ADR 0018's nine (v2.0.0, less withdrawn_date, removed in 2.0.0; see ADR0018_COLUMNS and ADR 0018 "Exports"),
NULL on every active row and wherever the registry has null:
iso_withdrawn_text, iso_withdrawn_from, iso_withdrawn_to, legal_tender_end,
legal_tender_end_source, recheck_date, code_lifetime_to,
replaced_by, conversion_rate; then (v2.0.0 B) iso_name, ISO's name (List
One's / List Three's CcyNm), NULL on historical_non_iso rows; then (2.0.0 C3)
conversion_rate_source, the URL of the text that fixes the rate, NULL where none;
then (2.0.0 C4) legal_tender_applicable, a boolean (TRUE/FALSE; SQLite's STRICT
table stores 1/0), FALSE for a code that was never notes or coins, NULL on active rows;
then (2.0.0 C6) succession, 'replacement' or 'renaming', NULL where not established
and on active rows.

The PostgreSQL, MySQL and SQLite files wrap the INSERTs in one transaction.
tools/check_sql_dialects.py loads them into real databases.

Deliberately excluded: pegs, countries, central banks, notes, non-ISO
instruments.

Escaping
--------
Only the single-quote character needs escaping (doubled: `''`). The current
registry contains no backslashes; if that ever changes, MySQL's default
escape-processing would need attention (see the MySQL header in generated
output).

Usage
-----
    # Regenerate all four files (default)
    python3 tools/export_sql.py

    # Regenerate one dialect
    python3 tools/export_sql.py --dialect postgresql

    # Print one dialect to stdout
    python3 tools/export_sql.py --dialect sqlite --stdout

    # CI check — exit 0 if all committed files match, 1 if any differ,
    # 3 if any are missing
    python3 tools/export_sql.py --check

Exit codes
----------
    0 — Success (files written, or --check passed)
    1 — --check mismatch
    2 — Fatal error (missing registry, invalid JSON, write failure)
    3 — --check found one or more missing files
"""

from __future__ import annotations

import argparse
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
    "ansi": "iso4217.sql",
    "postgresql": "iso4217.postgresql.sql",
    "mysql": "iso4217.mysql.sql",
    "sqlite": "iso4217.sqlite.sql",
}

# Dialect name → human-readable label (for header comments)
DIALECT_LABELS: dict[str, str] = {
    "ansi": "ANSI SQL-92 (portable)",
    "postgresql": "PostgreSQL 12+",
    "mysql": "MySQL 8+ / MariaDB 10.4+",
    "sqlite": "SQLite 3.37+",
}

# Exit codes
EXIT_OK: int = 0
EXIT_MISMATCH: int = 1
EXIT_FATAL: int = 2
EXIT_MISSING: int = 3

# SQL identifiers used in every dialect
TABLE_NAME: str = "currencies"

# Columns of every INSERT, in table order: the seven v1.9 columns, then ADR 0018's nine (v2.0.0; 2.0.0 removed withdrawn_date), then iso_name (v2.0.0
# B, last so no earlier column moves), then conversion_rate_source (2.0.0 C3, ADR 0018 amendment of 2026-12-15, after
# iso_name for the same reason), then legal_tender_applicable (2.0.0 C4, decision A, appended likewise), then
# succession (2.0.0 C6, decision D2, appended likewise).
INSERT_COLUMNS: tuple[str, ...] = (
    "code", "numeric_code", "name", "minor_units", "symbol", "entity", "status",
    "iso_withdrawn_text", "iso_withdrawn_from", "iso_withdrawn_to", "legal_tender_end", "legal_tender_end_source",
    "recheck_date", "code_lifetime_to", "replaced_by", "conversion_rate", "iso_name", "conversion_rate_source",
    "legal_tender_applicable", "succession",
)
INDEX_NAME: str = "idx_currencies_status"


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CurrencyRow:
    """
    A single currency as it will appear in the SQL table.

    Frozen so rows can be put in sets or dicts without surprises.
    `status` is "active", "withdrawn" or (v2.0.0) "historical_non_iso".
    """
    code: str
    numeric_code: Optional[str]
    name: str
    minor_units: Optional[int]
    symbol: Optional[str]
    entity: str
    status: str
    # ADR 0018 (v2.0.0), in ADR0018_COLUMNS order; None is SQL NULL.
    iso_withdrawn_text: Optional[str] = None
    iso_withdrawn_from: Optional[str] = None
    iso_withdrawn_to: Optional[str] = None
    legal_tender_end: Optional[str] = None
    legal_tender_end_source: Optional[str] = None
    recheck_date: Optional[str] = None
    code_lifetime_to: Optional[str] = None
    replaced_by: Optional[str] = None
    conversion_rate: Optional[float] = None
    # v2.0.0 B: ISO's name (List One / List Three CcyNm); NULL on historical_non_iso rows, which ISO does not name.
    iso_name: Optional[str] = None
    # 2.0.0 C3: the URL of the text that fixes conversion_rate; NULL on active rows and where the registry has none.
    conversion_rate_source: Optional[str] = None
    # 2.0.0 C4: False for a code that was never notes or coins; NULL on active rows.
    legal_tender_applicable: Optional[bool] = None
    # 2.0.0 C6: "replacement" or "renaming"; NULL where not established and on active rows.
    succession: Optional[str] = None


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
    """v2.0.0 B: ISO's name, required on active and withdrawn entries (tools/fill_iso_name.py writes it); a
    historical_non_iso entry has none. An absent field is None, so an older registry still exports."""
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

    # Deterministic ordering: sort by code, ascending. The two status
    # groups are already separated by the loop above; sorting the combined
    # list keeps active rows before withdrawn rows only if code order
    # happens to align, so we sort within each group and concatenate.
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

    Missing optional fields (symbol, entity) default to empty strings rather
    than failing, because both are optional in the schema.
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

    symbol = entry.get("symbol")  # v2.0.0 (schema 1.8.0): None where no source states one; exported as NULL
    entity = entry.get("entity") or ""

    return CurrencyRow(
        code=code,
        numeric_code=numeric,
        name=name,
        minor_units=minor_units,
        symbol=symbol,
        entity=entity,
        status=status,
        **_adr0018_values(entry, status, code),
        iso_name=_iso_name(entry, status, code),
        conversion_rate_source=_conversion_rate_source(entry, status, code),
        legal_tender_applicable=_legal_tender_applicable(entry, status, code),
        succession=_succession(entry, status, code),
    )


# ---------------------------------------------------------------------------
# SQL escaping and formatting
# ---------------------------------------------------------------------------

def sql_escape_standard(value: str) -> str:
    """
    Escape a Python string for ANSI, PostgreSQL, or SQLite string literals.

    Only the single quote needs doubling in these three dialects.
    """
    return value.replace("'", "''")


def sql_escape_mysql(value: str) -> str:
    """
    Escape a Python string for a MySQL/MariaDB string literal.

    MySQL treats backslash as an escape character by default, so both
    single quotes and backslashes are doubled here. This is correct
    regardless of whether the current sql_mode is strict or permissive,
    and produces identical results to sql_escape_standard for any input
    that contains no backslashes (which is every entry today).
    """
    return value.replace("\\", "\\\\").replace("'", "''")


def sql_escape(value: str, dialect: str = "standard") -> str:
    """Dispatch to the correct escaper. Kept for backward compatibility."""
    if dialect == "mysql":
        return sql_escape_mysql(value)
    return sql_escape_standard(value)


def _row_to_insert(row: CurrencyRow, dialect: str = "standard") -> str:
    """
    Render one `INSERT` statement. The column list is fixed so every
    generated file has the same INSERT shape, regardless of dialect.

    `dialect` selects the escaper: "mysql" for MySQL/MariaDB (backslashes
    and quotes doubled), "standard" for ANSI/PostgreSQL/SQLite (quotes
    doubled only).
    """
    esc = (lambda v: sql_escape_mysql(v)) if dialect == "mysql" else (lambda v: sql_escape_standard(v))

    def text(v: Optional[str]) -> str:
        return "NULL" if v is None else f"'{esc(v)}'"

    def boolean(v: Optional[bool]) -> str:
        # 2.0.0 C4: TRUE/FALSE in every dialect (SQLite reads them as 1/0, its STRICT INTEGER column).
        return "NULL" if v is None else ("TRUE" if v else "FALSE")

    def number(v) -> str:
        # repr() of a float is the shortest literal that reads back as the same double, in every dialect.
        return "NULL" if v is None else repr(v)

    extra = [text(getattr(row, c)) for c in ADR0018_COLUMNS[:-1]] + [number(row.conversion_rate), text(row.iso_name),
                                                                    text(row.conversion_rate_source),
                                                                    boolean(row.legal_tender_applicable),
                                                                    text(row.succession)]
    return (
        f"INSERT INTO {TABLE_NAME} "
        f"({', '.join(INSERT_COLUMNS)}) "
        f"VALUES ("
        f"'{esc(row.code)}', "
        f"{text(row.numeric_code)}, "
        f"'{esc(row.name)}', "
        f"{number(row.minor_units)}, "
        f"{text(row.symbol)}, "
        f"'{esc(row.entity)}', "
        f"'{esc(row.status)}', "
        + ", ".join(extra) +
        f");"
    )


def _render_header(dialect: str, registry: Registry) -> str:
    """
    Header comment block common to all dialects.

    Deliberately contains no timestamp of the current run — only the
    registry's own `meta.updated`. This keeps output deterministic.
    """
    label = DIALECT_LABELS[dialect]
    lines = [
        f"-- ISO 4217 Currency Registry — SQL Export ({label})",
        f"-- Source:      iso4217.json v{registry.version}",
        f"-- Updated:     {registry.updated}",
        f"-- Amendment:   {registry.amendment}",
        f"-- Repository:  {REPOSITORY_URL}",
        f"-- License:     {LICENSE_NAME}",
        f"--",
        f"-- Contents:    {registry.active_count} active + "
        f"{registry.withdrawn_count} withdrawn + {registry.historical_count} historical_non_iso = "
        f"{registry.total_count} rows",
        f"--",
        f"-- Note:        Active and withdrawn codes are 3 chars (e.g., USD). A",
        f"--              historical_non_iso code may be up to 7 chars (e.g., MXN_OLD).",
        f"--              NULL means unknown or not applicable (ADR 0018): never a",
        f"--              placeholder. Active rows have NULL in the ADR 0018 columns.",
        f"-- Excludes:    non-ISO instruments (crypto, stablecoins, commodities),",
        f"--              peg information, country relationships, central banks",
        f"--",
        f"-- Regenerate:  python3 tools/export_sql.py",
        f"--",
        f"",
    ]
    return "\n".join(lines)


def _render_footer(registry: Registry) -> str:
    """Trailing comment block common to all dialects."""
    return (
        f"\n-- End of export\n"
        f"-- Active rows:    {registry.active_count}\n"
        f"-- Withdrawn rows: {registry.withdrawn_count}\n"
        f"-- Historical non-ISO rows: {registry.historical_count}\n"
        f"-- Total rows:     {registry.total_count}\n"
    )


# ---------------------------------------------------------------------------
# Dialect renderers
# ---------------------------------------------------------------------------

# The statements that open and close the INSERT block, per dialect (v2.0.0): every row loads, or none does. ANSI has
# none: the files it targets disagree on the syntax (BEGIN, START TRANSACTION, BEGIN TRANSACTION, implicit in Oracle),
# so a portable file leaves the transaction to the client.
TRANSACTIONS: dict[str, tuple[str, str]] = {
    "postgresql": ("BEGIN;", "COMMIT;"),
    "mysql": ("START TRANSACTION;", "COMMIT;"),
    "sqlite": ("BEGIN TRANSACTION;", "COMMIT;"),
}


def _render_body(registry: Registry, dialect: str = "standard", transaction: Optional[str] = None) -> str:
    """
    The INSERT block. Structure is identical across dialects; the escape
    function used differs (see _row_to_insert). `transaction` names the
    dialect whose BEGIN/COMMIT statements wrap the block (none for ANSI).
    """
    lines = ["-- Data", ""]
    if transaction is not None:
        lines.append(TRANSACTIONS[transaction][0])
    for row in registry.rows:
        lines.append(_row_to_insert(row, dialect))
    if transaction is not None:
        lines.append(TRANSACTIONS[transaction][1])
    return "\n".join(lines)


def render_ansi(registry: Registry) -> str:
    """
    ANSI SQL-92 portable export.

    Uses only standard types and syntax. Works on PostgreSQL, MySQL 8+,
    MariaDB 10.4+, SQLite 3.37+, SQL Server 2016+, Oracle 12c+, IBM Db2.
    """
    parts = [
        _render_header("ansi", registry),
        "DROP TABLE IF EXISTS currencies;",
        "",
        "CREATE TABLE currencies (",
        "  code          VARCHAR(7)    NOT NULL,",
        "  numeric_code  CHAR(3)           NULL,",
        "  name          VARCHAR(100)  NOT NULL,",
        "  minor_units   SMALLINT,",
        "  symbol        VARCHAR(20)   NULL,",
        "  entity        VARCHAR(100)  NULL,",
        "  status        VARCHAR(20)   NOT NULL,",
        "  iso_withdrawn_text       VARCHAR(30)       NULL,",
        "  iso_withdrawn_from       CHAR(7)           NULL,",
        "  iso_withdrawn_to         CHAR(7)           NULL,",
        "  legal_tender_end         DATE              NULL,",
        "  legal_tender_end_source  VARCHAR(500)      NULL,",
        "  recheck_date             DATE              NULL,",
        "  code_lifetime_to         VARCHAR(10)       NULL,",
        "  replaced_by              VARCHAR(7)        NULL,",
        "  conversion_rate          DOUBLE PRECISION  NULL,",
        "  iso_name                 VARCHAR(200)      NULL,",
        "  conversion_rate_source   VARCHAR(500)      NULL,",
        "  legal_tender_applicable  BOOLEAN           NULL,",
        "  succession               VARCHAR(20)       NULL,",
        "  PRIMARY KEY (code),",
        "  CONSTRAINT chk_currencies_code_length CHECK (LENGTH(code) BETWEEN 3 AND 7),",
        "  CONSTRAINT chk_currencies_minor_units CHECK (minor_units BETWEEN 0 AND 18),",
        "  CONSTRAINT chk_currencies_status CHECK (status IN ('active', 'withdrawn', 'historical_non_iso')),",
        "  CONSTRAINT chk_currencies_conversion_rate CHECK (conversion_rate > 0)",
        ");",
        "",
        "CREATE INDEX idx_currencies_status ON currencies (status);",
        "",
        "-- No transaction statement: their syntax differs across the databases this",
        "-- file targets. Run it inside your client's transaction if you need one.",
        "",
        _render_body(registry, "standard"),
        _render_footer(registry),
    ]
    return "\n".join(parts)


def render_postgresql(registry: Registry) -> str:
    """
    PostgreSQL 12+ export.

    Same schema as ANSI, plus a commented alternative that demonstrates an
    append-only import (INSERT ... ON CONFLICT DO NOTHING) for users who
    do not want to drop the table on every re-import.
    """
    parts = [
        _render_header("postgresql", registry),
        "DROP TABLE IF EXISTS currencies;",
        "",
        "CREATE TABLE currencies (",
        "  code          VARCHAR(7)    NOT NULL,",
        "  numeric_code  CHAR(3)           NULL,",
        "  name          VARCHAR(100)  NOT NULL,",
        "  minor_units   SMALLINT,",
        "  symbol        VARCHAR(20)   NULL,",
        "  entity        VARCHAR(100)  NULL,",
        "  status        VARCHAR(20)   NOT NULL,",
        "  iso_withdrawn_text       VARCHAR(30)       NULL,",
        "  iso_withdrawn_from       CHAR(7)           NULL,",
        "  iso_withdrawn_to         CHAR(7)           NULL,",
        "  legal_tender_end         DATE              NULL,",
        "  legal_tender_end_source  VARCHAR(500)      NULL,",
        "  recheck_date             DATE              NULL,",
        "  code_lifetime_to         VARCHAR(10)       NULL,",
        "  replaced_by              VARCHAR(7)        NULL,",
        "  conversion_rate          DOUBLE PRECISION  NULL,",
        "  iso_name                 VARCHAR(200)      NULL,",
        "  conversion_rate_source   VARCHAR(500)      NULL,",
        "  legal_tender_applicable  BOOLEAN           NULL,",
        "  succession               VARCHAR(20)       NULL,",
        "  PRIMARY KEY (code),",
        "  CONSTRAINT chk_currencies_code_length CHECK (LENGTH(code) BETWEEN 3 AND 7),",
        "  CONSTRAINT chk_currencies_minor_units CHECK (minor_units BETWEEN 0 AND 18),",
        "  CONSTRAINT chk_currencies_status CHECK (status IN ('active', 'withdrawn', 'historical_non_iso')),",
        "  CONSTRAINT chk_currencies_conversion_rate CHECK (conversion_rate > 0)",
        ");",
        "",
        "CREATE INDEX idx_currencies_status ON currencies (status);",
        "",
        "-- Alternative for append-only imports (do not DROP first):",
        "--   Replace the INSERT below with:",
        "--     INSERT INTO currencies (...) VALUES (...) ON CONFLICT (code) DO NOTHING;",
        "",
        _render_body(registry, "standard", "postgresql"),
        _render_footer(registry),
    ]
    return "\n".join(parts)


def render_mysql(registry: Registry) -> str:
    """
    MySQL 8+ / MariaDB 10.4+ export.

    Uses ENGINE=InnoDB and utf8mb4 for full Unicode support. minor_units is
    TINYINT UNSIGNED rather than SMALLINT, matching MySQL's smallest
    integer type that comfortably fits 0..18.
    """
    parts = [
        _render_header("mysql", registry),
        "DROP TABLE IF EXISTS currencies;",
        "",
        "CREATE TABLE currencies (",
        "  code          VARCHAR(7)       NOT NULL,",
        "  numeric_code  CHAR(3)              NULL,",
        "  name          VARCHAR(100)     NOT NULL,",
        "  minor_units   TINYINT UNSIGNED,",
        "  symbol        VARCHAR(20)      NULL,",
        "  entity        VARCHAR(100)     NULL,",
        "  status        VARCHAR(20)      NOT NULL,",
        "  iso_withdrawn_text       VARCHAR(30)   NULL,",
        "  iso_withdrawn_from       CHAR(7)       NULL,",
        "  iso_withdrawn_to         CHAR(7)       NULL,",
        "  legal_tender_end         DATE          NULL,",
        "  legal_tender_end_source  VARCHAR(500)  NULL,",
        "  recheck_date             DATE          NULL,",
        "  code_lifetime_to         VARCHAR(10)   NULL,",
        "  replaced_by              VARCHAR(7)    NULL,",
        "  conversion_rate          DOUBLE        NULL,",
        "  iso_name                 VARCHAR(200)  NULL,",
        "  conversion_rate_source   VARCHAR(500)  NULL,",
        "  legal_tender_applicable  BOOLEAN       NULL,",
        "  succession               VARCHAR(20)   NULL,",
        "  PRIMARY KEY (code),",
        "  CONSTRAINT chk_currencies_code_length CHECK (LENGTH(code) BETWEEN 3 AND 7),",
        "  CONSTRAINT chk_currencies_minor_units CHECK (minor_units BETWEEN 0 AND 18),",
        "  CONSTRAINT chk_currencies_status CHECK (status IN ('active', 'withdrawn', 'historical_non_iso')),",
        "  CONSTRAINT chk_currencies_conversion_rate CHECK (conversion_rate > 0)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE INDEX idx_currencies_status ON currencies (status);",
        "",
        _render_body(registry, "mysql", "mysql"),
        _render_footer(registry),
    ]
    return "\n".join(parts)


def render_sqlite(registry: Registry) -> str:
    """
    SQLite 3.37+ export.

    Uses a STRICT table so SQLite actually enforces column types — otherwise
    SQLite accepts any value in any column, which defeats the CHECK constraints'
    intent. STRICT tables require declared types to be one of: INT, INTEGER,
    REAL, TEXT, BLOB, ANY.
    """
    parts = [
        _render_header("sqlite", registry),
        "DROP TABLE IF EXISTS currencies;",
        "",
        "CREATE TABLE currencies (",
        "  code          TEXT     NOT NULL,  -- active and withdrawn: 3 chars; historical_non_iso: up to 7",
        "  numeric_code  TEXT         NULL,",
        "  name          TEXT     NOT NULL,",
        "  minor_units   INTEGER,",
        "  symbol        TEXT     NULL,",
        "  entity        TEXT     NULL,",
        "  status        TEXT     NOT NULL,",
        "  iso_withdrawn_text       TEXT  NULL,",
        "  iso_withdrawn_from       TEXT  NULL,",
        "  iso_withdrawn_to         TEXT  NULL,",
        "  legal_tender_end         TEXT  NULL,  -- YYYY-MM-DD",
        "  legal_tender_end_source  TEXT  NULL,",
        "  recheck_date             TEXT  NULL,  -- YYYY-MM-DD",
        "  code_lifetime_to         TEXT  NULL,  -- YYYY-MM or YYYY-MM-DD",
        "  replaced_by              TEXT  NULL,",
        "  conversion_rate          REAL  NULL,",
        "  iso_name                 TEXT  NULL,",
        "  conversion_rate_source   TEXT  NULL,",
        "  legal_tender_applicable  INTEGER  NULL CHECK (legal_tender_applicable IN (0, 1)),",
        "  succession               TEXT  NULL CHECK (succession IN ('replacement', 'renaming')),",
        "  PRIMARY KEY (code),",
        "  CONSTRAINT chk_currencies_code_length CHECK (LENGTH(code) BETWEEN 3 AND 7),",
        "  CONSTRAINT chk_currencies_minor_units CHECK (minor_units BETWEEN 0 AND 18),",
        "  CONSTRAINT chk_currencies_status CHECK (status IN ('active', 'withdrawn', 'historical_non_iso')),",
        "  CONSTRAINT chk_currencies_conversion_rate CHECK (conversion_rate > 0)",
        ") STRICT;",
        "",
        "CREATE INDEX idx_currencies_status ON currencies (status);",
        "",
        _render_body(registry, "standard", "sqlite"),
        _render_footer(registry),
    ]
    return "\n".join(parts)


# Dialect name → render function
RENDERERS: dict[str, Callable[[Registry], str]] = {
    "ansi": render_ansi,
    "postgresql": render_postgresql,
    "mysql": render_mysql,
    "sqlite": render_sqlite,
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
    """
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    try:
        tmp_path.write_text(content, encoding="utf-8")
        os.replace(tmp_path, path)
    except OSError as e:
        # Clean up the temp file if the rename failed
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
        print("Mismatched SQL files:", file=sys.stderr)
        for name in mismatched:
            print(f"  ✗ {name}", file=sys.stderr)
        print(
            "Run 'python3 tools/export_sql.py' to regenerate.",
            file=sys.stderr,
        )

    if missing:
        print("Missing SQL files:", file=sys.stderr)
        for name in missing:
            print(f"  ✗ {name}", file=sys.stderr)
        print(
            "Run 'python3 tools/export_sql.py' to create them.",
            file=sys.stderr,
        )

    if missing:
        return EXIT_MISSING
    if mismatched:
        return EXIT_MISMATCH

    print("All four SQL files match the registry.")
    return EXIT_OK


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate SQL exports from iso4217.json.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                                  Regenerate all four files
  %(prog)s --dialect postgresql             Regenerate one file
  %(prog)s --dialect sqlite --stdout        Print one dialect to stdout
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
        help="Write SQL to stdout instead of a file (requires --dialect)",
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
                    "Run 'python3 tools/export_sql.py' to regenerate.",
                    file=sys.stderr,
                )
                return EXIT_MISMATCH
            print(f"{path.name} matches the registry.")
            return EXIT_OK
        return check_all(registry)

    # --stdout mode
    if args.stdout:
        content = generate_one(registry, args.dialect)
        print(content, end="")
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