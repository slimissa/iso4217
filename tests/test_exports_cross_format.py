"""v2.0.0 (ADR 0018 "Exports"; ADR 0002 Amendment 1): every export says the same thing, nulls included.

The SQL (read through SQLite), the four CSV/TSV dialects and the Parquet file hold the same rows, in the same order, with
the same value in every shared column. A null is SQL NULL, an empty CSV field and a Parquet null, and it is a null in all
of them or in none. The registry is the reference: row counts per status, and the null cases ADR 0018 names (AYM's
minor_units, replaced_by and conversion_rate; MXN_OLD's missing ISO list; an active row's empty ADR 0018 columns).

tools/check_sql_dialects.py runs the SQL files through real PostgreSQL and MySQL in CI (job check-sql-dialects); here the
SQLite leg of the same tool runs in the suite.
"""
from __future__ import annotations

import csv
import datetime
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

import pyarrow.parquet as pq
import pytest

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
SQL_COLUMNS = ("code", "numeric_code", "name", "minor_units", "symbol", "entity", "status",
               "iso_withdrawn_text", "iso_withdrawn_from", "iso_withdrawn_to", "legal_tender_end",
               "legal_tender_end_source", "recheck_date", "code_lifetime_to", "replaced_by",
               "conversion_rate", "iso_name", "conversion_rate_source",  # 2.0.0 C3
               "legal_tender_applicable",  # 2.0.0 C4
               "succession")  # 2.0.0 C6: the last column
ADR0018 = SQL_COLUMNS[7:16]  # 2.0.0: nine; withdrawn_date (the alias) removed
# symbol: v2.0.0 B (schema 1.8.0), null where no source states one; iso_name: B, null on historical_non_iso rows
NULLABLE = set(ADR0018) | {"minor_units", "symbol", "iso_name", "numeric_code",  # numeric_code: 2.0.0 C0, XFU
                           "conversion_rate_source", "legal_tender_applicable",  # 2.0.0 C3, C4 (null on active rows)
                           "succession"}  # 2.0.0 C6 (null on active rows and where not established)
CSV_FILES = {"iso4217.csv": ",", "iso4217.excel.csv": ",", "iso4217.european.csv": ";", "iso4217.tsv": "\t"}
STATUS_COUNTS = {
    "active": len(REGISTRY["currencies"]["active"]),
    "withdrawn": len(REGISTRY["currencies"]["withdrawn"]),
    "historical_non_iso": len(REGISTRY["historical_non_iso"]),
}


def _sql_rows() -> list[dict]:
    con = sqlite3.connect(":memory:")
    con.executescript((ROOT / "iso4217.sqlite.sql").read_text(encoding="utf-8"))
    rows = [dict(zip(SQL_COLUMNS, r)) for r in con.execute(f"SELECT {', '.join(SQL_COLUMNS)} FROM currencies")]
    for r in rows:  # 2.0.0 C4: SQLite's STRICT table stores the boolean as 1/0
        assert r["legal_tender_applicable"] in (None, 0, 1), r
        r["legal_tender_applicable"] = None if r["legal_tender_applicable"] is None else bool(r["legal_tender_applicable"])
    return rows


def _sql_file_order() -> list[str]:
    text = (ROOT / "iso4217.sqlite.sql").read_text(encoding="utf-8")
    return re.findall(r"^INSERT INTO currencies \([^)]*\) VALUES \('([^']+)'", text, re.M)


def _typed_csv(row: dict) -> dict:
    out = {}
    for c in SQL_COLUMNS:
        v = row[c]
        if c in NULLABLE and v == "":
            v = None
        elif c == "minor_units":
            v = int(v)
        elif c == "conversion_rate":
            v = float(v)
        elif c == "legal_tender_applicable":
            v = {"true": True, "false": False}[v]  # 2.0.0 C4: anything else is a KeyError
        out[c] = v
    return out


def _csv_rows(name: str) -> list[dict]:
    text = (ROOT / name).read_text(encoding="utf-8").lstrip("﻿")
    return [_typed_csv(r) for r in csv.DictReader(text.splitlines(), delimiter=CSV_FILES[name])]


def _parquet_rows() -> list[dict]:
    rows = pq.read_table(ROOT / "iso4217.parquet").to_pylist()
    return [{c: (v.isoformat() if isinstance(v, datetime.date) else v) for c, v in r.items() if c in SQL_COLUMNS}
            for r in rows]


SQL = _sql_rows()
PARQUET = _parquet_rows()
CSVS = {name: _csv_rows(name) for name in CSV_FILES}
ALL = {"sql": SQL, "parquet": PARQUET, **CSVS}
BY_CODE = {fmt: {r["code"]: r for r in rows} for fmt, rows in ALL.items()}


class TestTheRows:
    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_each_format_has_the_registrys_rows_per_status(self, fmt):
        counts = {s: sum(1 for r in ALL[fmt] if r["status"] == s) for s in STATUS_COUNTS}
        assert counts == STATUS_COUNTS, fmt
        assert len(ALL[fmt]) == sum(STATUS_COUNTS.values())

    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_the_order_is_the_same_everywhere(self, fmt):
        assert [r["code"] for r in ALL[fmt]] == _sql_file_order(), fmt

    def test_historical_non_iso_rows_are_back(self):
        # A2 dropped them from the exports; A3 brings them back in the same table, status historical_non_iso.
        want = sorted(h["code"] for h in REGISTRY["historical_non_iso"])
        for fmt, rows in ALL.items():
            assert sorted(r["code"] for r in rows if r["status"] == "historical_non_iso") == want, fmt


class TestEveryValueAgrees:
    @pytest.mark.parametrize("fmt", sorted(set(ALL) - {"sql"}))
    def test_with_sql_in_every_column(self, fmt):
        for code, sql_row in BY_CODE["sql"].items():
            other = BY_CODE[fmt][code]
            for c in SQL_COLUMNS:
                assert other[c] == sql_row[c], (fmt, code, c, other[c], sql_row[c])

    def test_a_null_is_null_in_every_format_or_in_none(self):
        for code in BY_CODE["sql"]:
            for c in NULLABLE:
                nulls = {fmt: BY_CODE[fmt][code][c] is None for fmt in ALL}
                assert len(set(nulls.values())) == 1, (code, c, nulls)


class TestTheNullCases:
    """The cases ADR 0018 names, read from every format."""

    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_aym_carries_list_threes_facts_and_nulls(self, fmt):
        aym = BY_CODE[fmt]["AYM"]
        assert (aym["status"], aym["iso_withdrawn_text"], aym["code_lifetime_to"]) == ("withdrawn", "2005-10", "2005-10")
        for c in ("minor_units", "replaced_by", "conversion_rate", "legal_tender_end", "legal_tender_end_source"):
            assert aym[c] is None, (fmt, c)

    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_mxn_old_has_no_iso_list_and_no_lifetime_end(self, fmt):
        m = BY_CODE[fmt]["MXN_OLD"]
        assert m["status"] == "historical_non_iso"
        assert (m["iso_withdrawn_text"], m["iso_withdrawn_from"], m["iso_withdrawn_to"], m["code_lifetime_to"]) == (
            None, None, None, None)
        assert (m["replaced_by"], m["conversion_rate"]) == ("MXN", 1000.0)

    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_an_active_row_has_every_adr_0018_column_null(self, fmt):
        for r in ALL[fmt]:
            if r["status"] == "active":
                assert all(r[c] is None for c in ADR0018), (fmt, r["code"])

    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_iso_name_is_the_registrys_and_null_only_on_historical_rows(self, fmt):
        # v2.0.0 B (brief D4): ISO's name on every active and withdrawn row, exactly as iso4217.json holds it.
        want = {r["code"]: r["iso_name"] for s in ("active", "withdrawn") for r in REGISTRY["currencies"][s]}
        want.update({h["code"]: None for h in REGISTRY["historical_non_iso"]})
        assert {r["code"]: r["iso_name"] for r in ALL[fmt]} == want, fmt
        assert BY_CODE[fmt]["JPY"]["iso_name"] == "Yen" and BY_CODE[fmt]["KMF"]["iso_name"] == "Comorian Franc"

    @pytest.mark.parametrize("fmt", sorted(ALL))
    def test_a_sourced_day_and_its_rate_survive(self, fmt):
        cuc = BY_CODE[fmt]["CUC"]
        # 2.0.0 C1 (owner decision P4): CUC's minor unit has no source yet, so it keeps a recheck date beside its day;
        # USS has both, but (2.0.0 C3, owner decision P4) its rate has no source, so it keeps a recheck date too.
        assert (cuc["legal_tender_end"], cuc["recheck_date"]) == ("2021-06-30", "2028-06-30")  # 2.0.0 R1 (D1): no-text-found
        uss = BY_CODE[fmt]["USS"]
        # 2.0.0 C4 (owner decision A): USS was a funds code, never notes or coins: no day, a source, false everywhere.
        assert (uss["legal_tender_end"], uss["recheck_date"]) == (None, "2028-06-30")  # 2.0.0 R1 (D1): no-text-found
        assert uss["legal_tender_applicable"] is False and uss["legal_tender_end_source"].endswith("amendment_158.pdf")
        assert cuc["legal_tender_applicable"] is True
        assert cuc["conversion_rate_source"].endswith("/goc-2020-ex73.pdf") and uss["conversion_rate_source"] is None
        assert "withdrawn_date" not in cuc  # 2.0.0: the column is gone from every format; read legal_tender_end
        # 2.0.0 C6 (decision D1): amendment 178 paraphrases; the day stands on Decreto-Ley 37/2021 (the Gaceta).
        assert cuc["legal_tender_end_source"].endswith("/goc-2021-ex51.pdf")
        assert cuc["conversion_rate"] == 1 / 24  # bit-exact: repr() in text formats, float64 in Parquet

    def test_the_null_counts_are_the_registrys(self):
        recs = REGISTRY["currencies"]["withdrawn"] + REGISTRY["historical_non_iso"]
        want = {
            "legal_tender_end": STATUS_COUNTS["active"] + sum(1 for r in recs if r["legal_tender_end"] is None),
            "conversion_rate": STATUS_COUNTS["active"] + sum(1 for r in recs if r["conversion_rate"] is None),
            # v2.0.0 B: plus the active X-codes List One gives "N.A." for
            "minor_units": sum(1 for r in recs + REGISTRY["currencies"]["active"] if r["minor_units"] is None),
        }
        for fmt, rows in ALL.items():
            got = {c: sum(1 for r in rows if r[c] is None) for c in want}
            assert got == want, fmt


class TestTheRealDatabaseCheck:
    def test_the_sqlite_leg_passes_here(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_sql_dialects.py")], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stdout + r.stderr
        assert "SQLite iso4217.sqlite.sql, SQLite iso4217.sql" in r.stdout

    def test_a_required_database_that_is_not_given_fails(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_sql_dialects.py"), "--require",
                            "postgres,mysql"], cwd=ROOT, capture_output=True, text=True, timeout=120)
        assert r.returncode == 2 and "required but not given: mysql, postgres" in r.stdout

    def test_it_catches_a_wrong_value(self, tmp_path):
        for name in ("iso4217.json", "iso4217.sqlite.sql", "iso4217.sql"):
            (tmp_path / name).write_bytes((ROOT / name).read_bytes())
        p = tmp_path / "iso4217.sqlite.sql"
        p.write_text(p.read_text(encoding="utf-8").replace("'CUP', 0.041666666666666664", "'CUP', 0.0416666"),
                     encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_sql_dialects.py"), "--root",
                            str(tmp_path)], capture_output=True, text=True, timeout=120)
        assert r.returncode == 1 and "row CUC reads back" in r.stdout

    def test_ci_runs_it_against_postgresql_and_mysql(self):
        wf = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        job = wf[wf.index("  check-sql-dialects:"):wf.index("  # --- Job 2b")]
        assert "image: postgres:16" in job and "image: mysql:8.0" in job
        assert "python3 tools/check_sql_dialects.py --require postgres,mysql" in job
