#!/usr/bin/env python3
"""
tools/check_sql_dialects.py

Load the committed SQL exports into real databases and check what comes out (v2.0.0, ADR 0018 "Exports").

`export_sql.py --check` proves the files are what the registry gives; it does not prove a database accepts them. This
tool does: it runs each file through the database's own client, then reads the table back and compares it with
iso4217.json.

  SQLite      always: iso4217.sqlite.sql and the ANSI iso4217.sql, through Python's sqlite3 (no server needed).
  PostgreSQL  with --postgres: iso4217.postgresql.sql and the ANSI iso4217.sql, through `psql`.
  MySQL 8     with --mysql: iso4217.mysql.sql and the ANSI iso4217.sql, through `mysql`.

What is checked in every database:
  - the row count per status: active, withdrawn, historical_non_iso, as iso4217.json has them;
  - every null of the ADR 0018 columns is SQL NULL where the registry has null (counted per column), and minor_units is
    NULL for AYM only;
  - three known rows read back exactly: CUC (a sourced day, its URL, the rate 1/24 as a double), AYM (List Three's
    facts, nulls elsewhere) and MXN_OLD (a historical_non_iso row with a 7-character code).
  - a failed INSERT leaves no row: the PostgreSQL, MySQL and SQLite files wrap the data in a transaction.

Usage:
  python3 tools/check_sql_dialects.py                                   # SQLite only
  python3 tools/check_sql_dialects.py --postgres "host=localhost user=postgres password=postgres dbname=iso4217" \\
                                      --mysql "127.0.0.1:3306:root:root:iso4217"
  --require postgres,mysql makes a missing option a failure (CI uses it, so a database that was not reached never
  passes silently).

Exit codes: 0 every check passed; 1 a check failed; 2 a database or client could not be reached.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXIT_OK, EXIT_FAIL, EXIT_UNREACHABLE = 0, 1, 2

# ADR 0018's export columns; withdrawn_date, the deprecated alias, was removed in 2.0.0 (owner decision O2).
ADR0018 = ("iso_withdrawn_text", "iso_withdrawn_from", "iso_withdrawn_to", "legal_tender_end",
           "legal_tender_end_source", "recheck_date", "code_lifetime_to", "replaced_by", "conversion_rate",
           "conversion_rate_source",  # 2.0.0 C3
           "legal_tender_applicable",  # 2.0.0 C4
           "succession")  # 2.0.0 C6: the table's last column
SAMPLES = ("CUC", "AYM", "MXN_OLD")
SAMPLE_COLUMNS = ("code", "minor_units", "status") + ADR0018


class Unreachable(Exception):
    pass


def expected(root: Path) -> dict:
    """What the table must hold, from iso4217.json."""
    data = json.loads((root / "iso4217.json").read_text(encoding="utf-8"))
    sections = {"active": data["currencies"]["active"], "withdrawn": data["currencies"]["withdrawn"],
                "historical_non_iso": data.get("historical_non_iso", [])}
    counts = {status: len(records) for status, records in sections.items()}

    def values(rec: dict, status: str) -> dict:
        iso = rec.get("iso_withdrawn") or {}
        lifetime = rec.get("code_lifetime") or {}
        out = {"code": rec["code"], "minor_units": rec["minor_units"], "status": status,
               "iso_withdrawn_text": iso.get("text"), "iso_withdrawn_from": iso.get("from"),
               "iso_withdrawn_to": iso.get("to"), "code_lifetime_to": lifetime.get("to")}
        for c in ("legal_tender_end", "legal_tender_end_source", "recheck_date", "replaced_by", "conversion_rate_source",
                  "legal_tender_applicable", "succession"):
            out[c] = rec.get(c)
        rate = rec.get("conversion_rate")
        out["conversion_rate"] = None if rate is None else float(rate)
        if status == "active":
            out.update(dict.fromkeys(ADR0018))
        return out

    rows = [values(r, s) for s, records in sections.items() for r in records]
    nulls = {c: sum(1 for r in rows if r[c] is None) for c in ADR0018 + ("minor_units",)}
    samples = {r["code"]: r for r in rows if r["code"] in SAMPLES}
    return {"counts": counts, "nulls": nulls, "samples": samples,
            "null_minor_units": sorted(r["code"] for r in rows if r["minor_units"] is None)}


def _normalise(row: dict) -> dict:
    """Database values as the registry's JSON types: days as YYYY-MM-DD text, numbers as int/float."""
    out = {}
    for k, v in row.items():
        if v is not None and k in ("legal_tender_end", "recheck_date"):
            v = str(v)[:10]
        elif v is not None and k == "minor_units":
            v = int(v)
        elif v is not None and k == "conversion_rate":
            v = float(v)
        elif v is not None and k == "legal_tender_applicable":
            v = bool(v)  # PostgreSQL returns a bool, MySQL and SQLite 1/0
        out[k] = v
    return out


def compare(label: str, want: dict, counts: dict, nulls: dict, samples: dict, null_minor: list) -> list[str]:
    errors = []
    if counts != want["counts"]:
        errors.append(f"{label}: rows per status {counts}, expected {want['counts']}")
    if nulls != want["nulls"]:
        diff = {c: (nulls.get(c), want["nulls"][c]) for c in want["nulls"] if nulls.get(c) != want["nulls"][c]}
        errors.append(f"{label}: NULL counts differ (got, expected): {diff}")
    if null_minor != want["null_minor_units"]:
        errors.append(f"{label}: minor_units is NULL for {null_minor}, expected {want['null_minor_units']}")
    for code in SAMPLES:
        got = _normalise(samples.get(code, {}))
        if got != want["samples"].get(code):
            errors.append(f"{label}: row {code} reads back {got}, expected {want['samples'].get(code)}")
    return errors


def _queries() -> dict[str, str]:
    cols = ", ".join(SAMPLE_COLUMNS)
    null_counts = ", ".join(f"SUM(CASE WHEN {c} IS NULL THEN 1 ELSE 0 END)" for c in ADR0018 + ("minor_units",))
    quoted = ", ".join(f"'{c}'" for c in SAMPLES)
    return {
        "counts": "SELECT status, COUNT(*) FROM currencies GROUP BY status ORDER BY status",
        "nulls": f"SELECT {null_counts} FROM currencies",
        "samples": f"SELECT {cols} FROM currencies WHERE code IN ({quoted}) ORDER BY code",
        "null_minor": "SELECT code FROM currencies WHERE minor_units IS NULL ORDER BY code",
    }


def _collect(rows_of) -> tuple[dict, dict, dict, list]:
    q = _queries()
    counts = {s: int(n) for s, n in rows_of(q["counts"])}
    nulls = dict(zip(ADR0018 + ("minor_units",), (int(n) for n in rows_of(q["nulls"])[0])))
    samples = {r[0]: dict(zip(SAMPLE_COLUMNS, r)) for r in rows_of(q["samples"])}
    null_minor = [r[0] for r in rows_of(q["null_minor"])]
    return counts, nulls, samples, null_minor


# --- SQLite -------------------------------------------------------------------------------------------------------

def check_sqlite(root: Path, filename: str, want: dict) -> list[str]:
    con = sqlite3.connect(":memory:")
    try:
        con.executescript((root / filename).read_text(encoding="utf-8"))
    except sqlite3.Error as e:
        return [f"SQLite: {filename} does not load: {e}"]
    errors = compare(f"SQLite {filename}", want, *_collect(lambda sql: con.execute(sql).fetchall()))
    if filename == "iso4217.sqlite.sql":
        errors += _sqlite_rolls_back(root)
    return errors


def _sqlite_rolls_back(root: Path) -> list[str]:
    """A file whose last INSERT fails leaves an empty table: the BEGIN/COMMIT wrap works."""
    text = (root / "iso4217.sqlite.sql").read_text(encoding="utf-8")
    last = text.rindex("INSERT INTO currencies")
    end = text.index("\n", last)
    broken = text[:end] + "\nINSERT INTO currencies (code) VALUES ('USD');" + text[end:]
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(broken)
        return ["SQLite: a failing INSERT did not stop the script"]
    except sqlite3.Error:
        con.rollback()
    n = con.execute("SELECT COUNT(*) FROM currencies").fetchone()[0]
    return [] if n == 0 else [f"SQLite: {n} rows stayed after a failed INSERT; the data is not in one transaction"]


# --- PostgreSQL ---------------------------------------------------------------------------------------------------

def _run(cmd: list[str], stdin: str | None = None, env: dict | None = None) -> str:
    try:
        r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=300, env=env)
    except FileNotFoundError as e:
        raise Unreachable(f"{cmd[0]} is not installed: {e}") from e
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    return r.stdout


def check_postgres(root: Path, dsn: str, filename: str, want: dict) -> list[str]:
    base = ["psql", dsn, "-v", "ON_ERROR_STOP=1", "-X", "-q"]
    try:
        _run(base + ["-c", "SELECT 1"])
    except RuntimeError as e:
        raise Unreachable(f"PostgreSQL: {e}") from e
    try:
        _run(base + ["-f", str(root / filename)])
    except RuntimeError as e:
        return [f"PostgreSQL: {filename} does not load: {e}"]

    def rows_of(sql: str) -> list[tuple]:
        out = _run(base + ["-A", "-t", "-F", "\x1f", "-c", sql])
        return [tuple(None if c == "" else c for c in line.split("\x1f")) for line in out.splitlines() if line]

    # psql prints text; an empty field is a NULL here (no exported text column holds "" in these columns but
    # symbol, which the samples do not read).
    return compare(f"PostgreSQL {filename}", want, *_collect(rows_of))


# --- MySQL --------------------------------------------------------------------------------------------------------

def check_mysql(root: Path, spec: str, filename: str, want: dict) -> list[str]:
    try:
        host, port, user, password, db = spec.split(":", 4)
    except ValueError as e:
        raise Unreachable(f"--mysql must be host:port:user:password:database, got {spec!r}") from e
    env = dict(os.environ, MYSQL_PWD=password)
    base = ["mysql", "--protocol=TCP", "-h", host, "-P", port, "-u", user, "--default-character-set=utf8mb4"]
    try:
        _run(base + ["-e", f"CREATE DATABASE IF NOT EXISTS `{db}`"], env=env)
    except RuntimeError as e:
        raise Unreachable(f"MySQL: {e}") from e
    try:
        _run(base + [db], stdin=(root / filename).read_text(encoding="utf-8"), env=env)
    except RuntimeError as e:
        return [f"MySQL: {filename} does not load: {e}"]

    def rows_of(sql: str) -> list[tuple]:
        out = _run(base + ["--batch", "--skip-column-names", "--raw", db, "-e", sql], env=env)
        return [tuple(None if c == "NULL" else c for c in line.split("\t")) for line in out.splitlines() if line]

    return compare(f"MySQL {filename}", want, *_collect(rows_of))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="check_sql_dialects.py", description=__doc__.split("\n\n")[1])
    p.add_argument("--postgres", help="a libpq connection string for psql")
    p.add_argument("--mysql", help="host:port:user:password:database")
    p.add_argument("--require", default="", help="comma-separated: postgres, mysql")
    p.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = p.parse_args(argv)
    root = Path(args.root)
    want = expected(root)
    required = {r for r in args.require.split(",") if r}
    for name in required - {"postgres", "mysql"}:
        print(f"FATAL: --require knows postgres and mysql, not {name!r}", file=sys.stderr)
        return EXIT_UNREACHABLE
    missing = [n for n in sorted(required) if not getattr(args, n)]
    if missing:
        print(f"FAIL: required but not given: {', '.join(missing)}")
        return EXIT_UNREACHABLE

    errors, done = [], []
    try:
        for f in ("iso4217.sqlite.sql", "iso4217.sql"):
            errors += check_sqlite(root, f, want)
            done.append(f"SQLite {f}")
        if args.postgres:
            for f in ("iso4217.postgresql.sql", "iso4217.sql"):
                errors += check_postgres(root, args.postgres, f, want)
                done.append(f"PostgreSQL {f}")
        if args.mysql:
            for f in ("iso4217.mysql.sql", "iso4217.sql"):
                errors += check_mysql(root, args.mysql, f, want)
                done.append(f"MySQL {f}")
    except Unreachable as e:
        print(f"UNREACHABLE: {e}")
        return EXIT_UNREACHABLE
    for e in errors:
        print(f"FAIL: {e}")
    if errors:
        return EXIT_FAIL
    c = want["counts"]
    print(f"OK: {', '.join(done)}: {c['active']} active + {c['withdrawn']} withdrawn + "
          f"{c['historical_non_iso']} historical_non_iso rows, nulls and samples as in iso4217.json")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
