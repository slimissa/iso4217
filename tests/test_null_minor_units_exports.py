"""v1.10.0 (schema 1.7.0): a withdrawn record may have minor_units null, when no source gives it (AYM).

Every export carries that null as a null: SQL NULL (the column is nullable in all four dialects), an empty CSV field and
a Parquet null. A null on an active row, or a missing key on any row, is still fatal.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tools.export_csv as export_csv  # noqa: E402
import tools.export_parquet as export_parquet  # noqa: E402
import tools.export_sql as export_sql  # noqa: E402

EXPORTERS = (export_sql, export_csv, export_parquet)
ENTRY = {"code": "ZZZ", "numeric": "999", "name": "Unknown Unit", "minor_units": None, "symbol": "", "entity": "X"}


@pytest.mark.parametrize("mod", EXPORTERS, ids=lambda m: m.__name__)
def test_a_withdrawn_null_is_kept_as_a_null(mod):
    row = mod._row_from_entry(dict(ENTRY), "withdrawn")
    assert row.minor_units in (None, "")


@pytest.mark.parametrize("mod", EXPORTERS, ids=lambda m: m.__name__)
def test_an_active_null_is_fatal(mod):
    with pytest.raises(SystemExit):
        mod._row_from_entry(dict(ENTRY), "active")


@pytest.mark.parametrize("mod", EXPORTERS, ids=lambda m: m.__name__)
def test_a_missing_key_is_fatal_even_when_withdrawn(mod):
    entry = {k: v for k, v in ENTRY.items() if k != "minor_units"}
    with pytest.raises(SystemExit):
        mod._row_from_entry(entry, "withdrawn")


def test_sql_writes_null_and_every_dialect_allows_it():
    row = export_sql._row_from_entry(dict(ENTRY), "withdrawn")
    assert "'Unknown Unit', NULL, ''" in export_sql._row_to_insert(row)
    for path in ("iso4217.sql", "iso4217.postgresql.sql", "iso4217.mysql.sql", "iso4217.sqlite.sql"):
        ddl = (Path(__file__).resolve().parent.parent / path).read_text(encoding="utf-8")
        line = next(ln for ln in ddl.splitlines() if ln.strip().startswith("minor_units "))
        assert "NOT NULL" not in line, (path, line)
        assert "CHECK (minor_units BETWEEN 0 AND 18)" in ddl, path


def test_sql_null_loads_into_sqlite():
    import sqlite3
    root = Path(__file__).resolve().parent.parent
    con = sqlite3.connect(":memory:")
    con.executescript((root / "iso4217.sqlite.sql").read_text(encoding="utf-8"))
    row = export_sql._row_from_entry(dict(ENTRY), "withdrawn")
    con.execute(export_sql._row_to_insert(row))
    assert con.execute("SELECT minor_units FROM currencies WHERE code = 'ZZZ'").fetchone() == (None,)


def test_parquet_writes_a_null():
    import pyarrow as pa
    row = export_parquet._row_from_entry(dict(ENTRY), "withdrawn")
    arr = pa.array([row.minor_units], type=pa.int8())
    assert arr.null_count == 1
