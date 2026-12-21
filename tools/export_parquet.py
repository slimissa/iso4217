#!/usr/bin/env python3
"""
Parquet export generator for the ISO 4217 Currency Registry.

Generates a single file at the repository root:

    iso4217.parquet     Parquet 2.0, snappy-compressed, one row group

Design invariants
-----------------
- **Eleven columns, identical to the CSV export.** Same names, same order,
  same semantics. A consumer choosing between CSV and Parquet chooses on
  format, not on schema.

- **Native types.** `minor_units` is `int8`, `is_independent` is `bool`,
  `peg_rate` is `float64`. The CSV export uses strings because CSV has no
  type system. Parquet does, and the export uses it.

- **Null, not empty string, for not-applicable values.** `pegged_to`,
  `peg_type`, and `peg_rate` are `null` for independent currencies, for
  basket/undisclosed pegs (rate only), and for all withdrawn currencies.
  A query like `WHERE pegged_to IS NOT NULL` correctly filters. The
  equivalent CSV query would need `WHERE pegged_to != ''`, an implicit
  convention the schema cannot enforce.

- **Deterministic row order.** Active currencies first, sorted by `code`
  ascending; withdrawn currencies after, sorted by `code` ascending; then
  (v2.0.0) historical_non_iso, sorted by `code`.
  Identical to the SQL and CSV exports. This is what makes the row-for-row
  cross-check in tests/test_export_parquet.py a straight comparison.

- **Three metadata keys, no more.** `iso4217.version`, `iso4217.updated`,
  `iso4217.amendment`. They make the file self-describing without turning
  the Parquet footer into a log.

- **Atomic write.** The file is written to a temporary sibling and renamed
  into place. A crash mid-write never leaves a partial file.

Comparison semantics differ from the other generators
-----------------------------------------------------
`export_sql.py --check` and `export_csv.py --check` compare bytes. Parquet
cannot be compared byte-for-byte: the format permits different row-group
sizes, dictionary-encoding decisions, compression block boundaries, and
metadata key ordering, all producing byte-different files with identical
logical content. A byte comparison would report "stale" on every run where
pyarrow made a different-but-valid layout choice.

This generator's `--check` mode compares *logical content*:

    1. Parse the committed file with pyarrow.parquet.read_table.
    2. Regenerate the table in memory from the current registry.
    3. Compare column names, count, and types.
    4. Compare every value.
    5. Compare the metadata key-value maps.

Slower than a byte comparison, but correct.

Schema
------
Twenty-four columns, declared once in PARQUET_SCHEMA below: the eleven of
v1.9, then the nine ADR 0018 columns of v2.0.0 less withdrawn_date (removed
in 2.0.0), null on active rows and wherever the registry has no value, then
iso_name, then (2.0.0 C3) conversion_rate_source, then (2.0.0 C4) legal_tender_applicable, a bool, then
(2.0.0 C6) succession, a string. Rows: active, withdrawn, then
historical_non_iso, each sorted by code. The full rationale
is in docs/decisions/parquet-schema.md.

Usage
-----
    # Regenerate the file (default)
    python3 tools/export_parquet.py

    # Print the Parquet bytes to stdout (binary)
    python3 tools/export_parquet.py --stdout

    # CI check — exit 0 if the committed file matches, 1 if it differs,
    # 3 if it is missing
    python3 tools/export_parquet.py --check

Exit codes
----------
    0  Success (file written, or --check passed)
    1  --check mismatch
    2  Fatal error (missing registry, invalid JSON, write failure)
    3  --check found the committed file missing

Dependency
----------
This tool requires pyarrow. It is a *build-time* dependency — pyarrow must
not appear in wrappers/python/setup.py's install_requires or extras_require.
The wrapper stays zero-dependency; only this generator imports pyarrow.
"""

from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError as e:
    print(f"FATAL: pyarrow is required for this tool: {e}", file=sys.stderr)
    print("Install with: pip install pyarrow", file=sys.stderr)
    sys.exit(2)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
REGISTRY_PATH: Path = PROJECT_ROOT / "iso4217.json"
PARQUET_PATH: Path = PROJECT_ROOT / "iso4217.parquet"

# Column names, in output order. Identical to the CSV export's COLUMNS.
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
    # v2.0.0 (ADR 0018; ADR 0002 Amendment 1), appended after the eleven v1.9 columns:
    "iso_withdrawn_text",
    "iso_withdrawn_from",
    "iso_withdrawn_to",
    "legal_tender_end",
    "legal_tender_end_source",
    "recheck_date",
    "code_lifetime_to",
    "replaced_by",
    "conversion_rate",
    "iso_name",  # v2.0.0 B: ISO's name, appended last
    "conversion_rate_source",  # 2.0.0 C3: after iso_name, so no earlier column moves
    "legal_tender_applicable",  # 2.0.0 C4: after conversion_rate_source, for the same reason
    "succession",  # 2.0.0 C6: after legal_tender_applicable, for the same reason
)

# The Parquet schema. Declared once, used by both the renderer and the
# comparison. Column order here must match COLUMNS.
PARQUET_SCHEMA: pa.Schema = pa.schema(
    [
        pa.field("code", pa.string(), nullable=False),
        pa.field("numeric_code", pa.string(), nullable=True),  # 2.0.0 C0: null where the code had none (XFU)
        pa.field("name", pa.string(), nullable=False),
        pa.field("minor_units", pa.int8(), nullable=True),
        pa.field("symbol", pa.string(), nullable=True),
        pa.field("entity", pa.string(), nullable=True),
        pa.field("status", pa.string(), nullable=False),
        pa.field("is_independent", pa.bool_(), nullable=True),  # v2.0.0 B: null on List One's X-codes
        pa.field("pegged_to", pa.string(), nullable=True),
        pa.field("peg_type", pa.string(), nullable=True),
        pa.field("peg_rate", pa.float64(), nullable=True),
        # ADR 0018 (v2.0.0). Days are date32; months and List Three's text stay strings (a month is not a day).
        pa.field("iso_withdrawn_text", pa.string(), nullable=True),
        pa.field("iso_withdrawn_from", pa.string(), nullable=True),
        pa.field("iso_withdrawn_to", pa.string(), nullable=True),
        pa.field("legal_tender_end", pa.date32(), nullable=True),
        pa.field("legal_tender_end_source", pa.string(), nullable=True),
        pa.field("recheck_date", pa.date32(), nullable=True),
        pa.field("code_lifetime_to", pa.string(), nullable=True),
        pa.field("replaced_by", pa.string(), nullable=True),
        pa.field("conversion_rate", pa.float64(), nullable=True),
        pa.field("iso_name", pa.string(), nullable=True),  # v2.0.0 B: null on historical_non_iso rows
        pa.field("conversion_rate_source", pa.string(), nullable=True),  # 2.0.0 C3
        pa.field("legal_tender_applicable", pa.bool_(), nullable=True),  # 2.0.0 C4: null on active rows
        pa.field("succession", pa.string(), nullable=True),  # 2.0.0 C6: null where not established, and on active rows
    ]
)

# Parquet footer metadata keys.
METADATA_VERSION_KEY: str = "iso4217.version"
METADATA_UPDATED_KEY: str = "iso4217.updated"
METADATA_AMENDMENT_KEY: str = "iso4217.amendment"

# Exit codes, aligned with export_sql.py and export_csv.py.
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
    A single currency, reduced to the eleven export columns with native
    Python types. The renderer converts these to Arrow arrays; the
    comparison converts the committed table back to this shape.

    `entity` defaults to empty string when absent — matching the CSV
    export. `symbol` is None where no source states one (v2.0.0). `pegged_to`, `peg_type`, and `peg_rate` are None when
    not applicable — this is the substantive difference from CSV.
    """

    code: str
    numeric_code: Optional[str]
    name: str
    minor_units: Optional[int]
    symbol: Optional[str]
    entity: str
    status: str
    is_independent: Optional[bool]
    pegged_to: Optional[str]
    peg_type: Optional[str]
    peg_rate: Optional[float]
    # ADR 0018 (v2.0.0), in ADR0018_COLUMNS order. Days are datetime.date (Parquet date32); None is the null.
    iso_withdrawn_text: Optional[str] = None
    iso_withdrawn_from: Optional[str] = None
    iso_withdrawn_to: Optional[str] = None
    legal_tender_end: Optional[datetime.date] = None
    legal_tender_end_source: Optional[str] = None
    recheck_date: Optional[datetime.date] = None
    code_lifetime_to: Optional[str] = None
    replaced_by: Optional[str] = None
    conversion_rate: Optional[float] = None
    iso_name: Optional[str] = None  # v2.0.0 B
    conversion_rate_source: Optional[str] = None  # 2.0.0 C3
    legal_tender_applicable: Optional[bool] = None  # 2.0.0 C4
    succession: Optional[str] = None  # 2.0.0 C6

    def as_dict(self) -> dict:
        """Return the row as a dict in COLUMNS order."""
        return {
            "code": self.code,
            "numeric_code": self.numeric_code,
            "name": self.name,
            "minor_units": self.minor_units,
            "symbol": self.symbol,
            "entity": self.entity,
            "status": self.status,
            "is_independent": self.is_independent,
            "pegged_to": self.pegged_to,
            "peg_type": self.peg_type,
            "peg_rate": self.peg_rate,
            **{c: getattr(self, c) for c in ADR0018_COLUMNS},
            "iso_name": self.iso_name,
            "conversion_rate_source": self.conversion_rate_source,
            "legal_tender_applicable": self.legal_tender_applicable,
            "succession": self.succession,
        }


@dataclass
class Registry:
    """The parsed registry reduced to exactly what the exporter needs."""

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
# Fatal error helper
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


# ---------------------------------------------------------------------------
# Registry loading
# ---------------------------------------------------------------------------

def load_registry(path: Path) -> Registry:
    """
    Load, validate, and reduce the registry to a Registry object.

    The validation logic mirrors export_csv.py exactly for the eleven
    export fields. Structural problems exit with EXIT_FATAL; the error
    message names the specific code or field at fault.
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

    # Deterministic ordering — active first, sorted by code; withdrawn
    # after, sorted by code. Identical to export_sql.py and export_csv.py.
    # v2.0.0: historical_non_iso rows follow, in the same table, sorted by code too.
    active_rows = sorted((r for r in rows if r.status == "active"), key=lambda r: r.code)
    withdrawn_rows = sorted((r for r in rows if r.status == "withdrawn"), key=lambda r: r.code)
    historical_rows = sorted((r for r in rows if r.status == "historical_non_iso"), key=lambda r: r.code)

    return Registry(
        version=version,
        updated=updated,
        amendment=amendment,
        rows=active_rows + withdrawn_rows + historical_rows,
    )


def _row_from_entry(entry: dict, status: str) -> CurrencyRow:
    """
    Convert one registry entry into a CurrencyRow with native types.

    Validation mirrors export_csv.py: same code/numeric/name/minor_units
    checks, same error messages. The difference is the value conversion:
    integers stay integers, booleans stay booleans, absent peg fields
    become None rather than empty string.
    """
    code = entry.get("code")
    # Active codes are 3 chars; withdrawn codes may be up to 7 (the
    # <STEM>_<OLD> synthetic identifier convention — see ADR 0001).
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

    # Optional text: absent becomes empty string, matching CSV.
    symbol = entry.get("symbol")  # v2.0.0 (schema 1.8.0): None where no source states one; a Parquet null
    entity = entry.get("entity") or ""

    # is_independent: conservative default of False on absent field,
    # matching the wrapper and the CSV export.
    is_independent_raw = entry.get("is_independent")
    if isinstance(is_independent_raw, bool):
        is_independent = is_independent_raw
    elif is_independent_raw is None and "is_independent" in entry:
        is_independent = None  # v2.0.0 B: an explicit null (an X-code: not applicable, not stated) stays null
    elif is_independent_raw is None:
        is_independent = False
    else:
        _fatal(f"Invalid 'is_independent' for {code}: {is_independent_raw!r}")

    # Peg columns: absent means "not applicable". None, not empty string.
    pegged_to = entry.get("pegged_to")
    if pegged_to is not None and not isinstance(pegged_to, str):
        _fatal(f"Invalid 'pegged_to' for {code}: {pegged_to!r}")

    peg_type = entry.get("peg_type")
    if peg_type is not None and not isinstance(peg_type, str):
        _fatal(f"Invalid 'peg_type' for {code}: {peg_type!r}")

    peg_rate_raw = entry.get("peg_rate")
    if peg_rate_raw is None:
        peg_rate = None
    elif isinstance(peg_rate_raw, (int, float)) and not isinstance(peg_rate_raw, bool):
        peg_rate = float(peg_rate_raw)
    else:
        _fatal(f"Invalid 'peg_rate' for {code}: {peg_rate_raw!r}")

    return CurrencyRow(
        code=code,
        numeric_code=numeric,
        name=name,
        minor_units=minor_units,
        symbol=symbol,
        entity=entity,
        status=status,
        is_independent=is_independent,
        pegged_to=pegged_to,
        peg_type=peg_type,
        peg_rate=peg_rate,
        **{c: (datetime.date.fromisoformat(v) if c in DATE_COLUMNS and v is not None else v)
           for c, v in _adr0018_values(entry, status, code).items()},
        iso_name=_iso_name(entry, status, code),
        conversion_rate_source=_conversion_rate_source(entry, status, code),
        legal_tender_applicable=_legal_tender_applicable(entry, status, code),
        succession=_succession(entry, status, code),
    )


# The ADR 0018 columns stored as Parquet date32 (full days); the others are strings or float64.
DATE_COLUMNS: frozenset[str] = frozenset({"legal_tender_end", "recheck_date"})


# ---------------------------------------------------------------------------
# Parquet rendering
# ---------------------------------------------------------------------------

def _build_metadata(registry: Registry) -> dict[bytes, bytes]:
    """
    Return the Parquet footer metadata as a bytes->bytes dict.

    pyarrow stores metadata keys and values as bytes. The comparison in
    check_parquet() works on this exact representation.
    """
    return {
        METADATA_VERSION_KEY.encode("utf-8"): registry.version.encode("utf-8"),
        METADATA_UPDATED_KEY.encode("utf-8"): registry.updated.encode("utf-8"),
        METADATA_AMENDMENT_KEY.encode("utf-8"): str(registry.amendment).encode("utf-8"),
    }


def _build_table(registry: Registry) -> pa.Table:
    """
    Build a pyarrow Table from the registry, with the exact schema in
    PARQUET_SCHEMA and the three metadata keys attached.

    The table is returned in memory; render_parquet() serializes it.
    """
    # Column-major dict: one list per column, in COLUMNS order.
    column_data: dict[str, list] = {col: [] for col in COLUMNS}
    for row in registry.rows:
        d = row.as_dict()
        for col in COLUMNS:
            column_data[col].append(d[col])

    # Attach metadata to the schema before creating the table, so the
    # metadata is written into the Parquet footer, not just the in-memory
    # schema.
    schema_with_metadata = PARQUET_SCHEMA.with_metadata(_build_metadata(registry))

    # Build the table with explicit types per column.
    arrays = [
        pa.array(column_data["code"], type=pa.string()),
        pa.array(column_data["numeric_code"], type=pa.string()),
        pa.array(column_data["name"], type=pa.string()),
        pa.array(column_data["minor_units"], type=pa.int8()),
        pa.array(column_data["symbol"], type=pa.string()),
        pa.array(column_data["entity"], type=pa.string()),
        pa.array(column_data["status"], type=pa.string()),
        pa.array(column_data["is_independent"], type=pa.bool_()),
        pa.array(column_data["pegged_to"], type=pa.string()),
        pa.array(column_data["peg_type"], type=pa.string()),
        pa.array(column_data["peg_rate"], type=pa.float64()),
        *(pa.array(column_data[c], type=PARQUET_SCHEMA.field(c).type) for c in ADR0018_COLUMNS),
        pa.array(column_data["iso_name"], type=pa.string()),  # v2.0.0 B
        pa.array(column_data["conversion_rate_source"], type=pa.string()),  # 2.0.0 C3
        pa.array(column_data["legal_tender_applicable"], type=pa.bool_()),  # 2.0.0 C4
        pa.array(column_data["succession"], type=pa.string()),  # 2.0.0 C6
    ]

    return pa.Table.from_arrays(arrays, schema=schema_with_metadata)


def render_parquet(registry: Registry) -> bytes:
    """
    Render the registry as a complete Parquet file and return the bytes.

    Uses snappy compression (pyarrow's default). One row group. No tuning.
    """
    table = _build_table(registry)
    buffer = io.BytesIO()
    pq.write_table(table, buffer, compression="snappy")
    return buffer.getvalue()


# ---------------------------------------------------------------------------
# Comparison (logical, not byte-for-byte)
# ---------------------------------------------------------------------------
# See A11 in RELEASE_PATTERN.md (CURATED vs AGGREGATED comparison). This file is the documented Parquet
# exception to "CURATED compares bytes": it compares logical content, on purpose.

def check_parquet(registry: Registry) -> int:
    """
    --check mode: compare the committed file against the regenerated
    table, logically. Returns the exit code.

    Byte comparison does not work for Parquet. See the module docstring.

    Missing file       -> EXIT_MISSING (3)
    Any mismatch       -> EXIT_MISMATCH (1)
    Identical content  -> EXIT_OK (0)
    """
    path = PARQUET_PATH

    if not path.exists():
        print(f"Missing: {path.name}", file=sys.stderr)
        print("Run 'python3 tools/export_parquet.py' to create it.", file=sys.stderr)
        return EXIT_MISSING

    try:
        committed = pq.read_table(path)
    except Exception as e:
        print(f"FATAL: cannot read {path}: {e}", file=sys.stderr)
        return EXIT_FATAL

    expected = _build_table(registry)

    # 1. Row count
    if committed.num_rows != expected.num_rows:
        print(
            f"Mismatch: {path.name} has {committed.num_rows} rows, "
            f"expected {expected.num_rows}.",
            file=sys.stderr,
        )
        return EXIT_MISMATCH

    # 2. Column names
    if committed.column_names != expected.column_names:
        print(
            f"Mismatch: column names differ.\n"
            f"  committed: {committed.column_names}\n"
            f"  expected:  {expected.column_names}",
            file=sys.stderr,
        )
        return EXIT_MISMATCH

    # 3. Column types
    for i, name in enumerate(committed.column_names):
        ctype = committed.schema.field(i).type
        etype = expected.schema.field(i).type
        if ctype != etype:
            print(
                f"Mismatch: column '{name}' has type {ctype}, expected {etype}.",
                file=sys.stderr,
            )
            return EXIT_MISMATCH

    # 4. Values, column by column
    committed_dict = committed.to_pydict()
    expected_dict = expected.to_pydict()
    for col in expected.column_names:
        c_col = committed_dict[col]
        e_col = expected_dict[col]
        if c_col != e_col:
            for i, (a, b) in enumerate(zip(c_col, e_col)):
                if a != b:
                    code = committed_dict["code"][i]
                    print(
                        f"Mismatch: row {i} ({code}), column '{col}': "
                        f"committed={a!r}, expected={b!r}.",
                        file=sys.stderr,
                    )
                    return EXIT_MISMATCH
            # Column lengths differ despite num_rows match — should not
            # happen, but fail cleanly rather than silently.
            print(f"Mismatch: column '{col}' has unexpected length.", file=sys.stderr)
            return EXIT_MISMATCH

    # 5. Metadata
    c_meta = committed.schema.metadata or {}
    e_meta = expected.schema.metadata or {}
    if c_meta != e_meta:
        # Report which keys differ
        c_keys = set(c_meta.keys())
        e_keys = set(e_meta.keys())
        missing = e_keys - c_keys
        extra = c_keys - e_keys
        if missing:
            print(f"Mismatch: metadata missing keys: {sorted(k.decode() for k in missing)}", file=sys.stderr)
        if extra:
            print(f"Mismatch: metadata has unexpected keys: {sorted(k.decode() for k in extra)}", file=sys.stderr)
        for k in c_keys & e_keys:
            if c_meta[k] != e_meta[k]:
                print(
                    f"Mismatch: metadata[{k.decode()!r}] = {c_meta[k]!r}, "
                    f"expected {e_meta[k]!r}.",
                    file=sys.stderr,
                )
        return EXIT_MISMATCH

    print(f"{path.name} matches the registry.")
    return EXIT_OK


# ---------------------------------------------------------------------------
# File I/O
# ---------------------------------------------------------------------------

def _atomic_write_binary(path: Path, content: bytes) -> None:
    """
    Write binary content to path atomically.

    Writes to a temporary sibling file first, then renames. On POSIX the
    rename is atomic on the same filesystem, so a reader never sees a
    partially written Parquet file.
    """
    tmp_path = path.parent / (path.name + ".tmp")
    try:
        with open(tmp_path, "wb") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except OSError as e:
        try:
            tmp_path.unlink()
        except OSError:
            pass
        _fatal(f"Failed to write {path}: {e}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the Parquet export from iso4217.json.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s              Regenerate iso4217.parquet
  %(prog)s --stdout     Print Parquet bytes to stdout (binary)
  %(prog)s --check      CI: exit 1 if the committed file is stale
  %(prog)s --registry /tmp/test.json
                        Use an alternate registry
        """,
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Write Parquet bytes to stdout instead of a file",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 if the committed file matches, 1 if it differs, 3 if missing",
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

    if args.stdout and args.check:
        print("ERROR: --stdout and --check are mutually exclusive", file=sys.stderr)
        return EXIT_FATAL

    registry = load_registry(args.registry)

    if args.check:
        return check_parquet(registry)

    if args.stdout:
        content = render_parquet(registry)
        sys.stdout.buffer.write(content)
        return EXIT_OK

    content = render_parquet(registry)
    _atomic_write_binary(PARQUET_PATH, content)
    print(
        f"Wrote {PARQUET_PATH.name} "
        f"({registry.active_count} active + "
        f"{registry.withdrawn_count} withdrawn + "
        f"{registry.historical_count} historical_non_iso = "
        f"{registry.total_count} rows, "
        f"{len(content)} bytes)",
        file=sys.stderr,
    )
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
