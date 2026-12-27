"""Vendoring metadata of the ISO 3166 snapshot (qlf-sentinel client contract CC-2, iso4217 2.0.1).

tools/iso3166_snapshot.meta.json carries, in its "meta" object, source, source_version, vendored_at, refresh_cadence
and review_by: (a) the five keys and their types; (b) refresh_cadence is one of tools/cadence.py's CADENCE_MONTHS
(monthly, quarterly, yearly); (c) review_by is vendored_at plus one cadence period, same day, clamped to the target
month's last day; (d) every key present both at the top level and in "meta" has the same value in both; (e) the
source_version is the snapshot's own meta.version (the snapshot is a byte-for-byte copy of iso3166.json, so it has no
vendoring meta of its own to compare with). Every tools/*.meta.json follows (b) and (c).

Modelled on tests/test_snapshot_meta.py of slimissa/iso10383 at tag v1.1.9 (857cc31), through its port in
slimissa/iso3166 at tag v1.15.10 (39241a9). Rule (e) here compares with the snapshot's meta.version, where the
iso3166 copy compares with an extract's embedded meta; iso3166's rule (g) (top-level upstream pins) has no counterpart
here beyond snapshot_sha256, which the vendoring tool's check verifies.

The mutants of 2.0.1 M2 (M-a to M-g) are the parametrized cases of test_each_mutant_is_killed: each breaks one rule
on a copy of the committed files and must be reported.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))
from cadence import CADENCE_MONTHS, add_months, review_by  # noqa: E402

META = "iso3166_snapshot.meta.json"
SNAPSHOT = "iso3166_snapshot.json"
FIVE = ("source", "source_version", "vendored_at", "refresh_cadence", "review_by")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def _iso_date(v):
    if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


def cadence_problems(meta: dict) -> list[str]:
    """Rules (b) and (c): the cadence word and the review_by date."""
    out = []
    cad = meta.get("refresh_cadence")
    if "refresh_cadence" in meta and cad not in CADENCE_MONTHS:
        out.append(f"meta.refresh_cadence {cad!r} not in {sorted(CADENCE_MONTHS)}")
    va, rb = _iso_date(meta.get("vendored_at")), _iso_date(meta.get("review_by"))
    if va and rb and cad in CADENCE_MONTHS:
        want = add_months(va, CADENCE_MONTHS[cad])
        if rb != want:
            out.append(f"meta.review_by {rb} != vendored_at + 1 {cad} period ({want})")
    return out


def problems(meta_path: Path, snapshot_path: Path) -> list[str]:
    """Every rule the sibling meta file breaks; empty when it is valid."""
    doc = json.loads(meta_path.read_text(encoding="utf-8"))
    meta = doc.get("meta")
    if not isinstance(meta, dict):
        return ["no meta object"]
    out = []
    # (a) the five keys and their types
    for k in FIVE:
        if k not in meta:
            out.append(f"meta lacks {k}")
    if "source" in meta and not isinstance(meta["source"], str):
        out.append("meta.source is not a string")
    if "source_version" in meta and not (isinstance(meta["source_version"], str)
                                         and SEMVER.match(meta["source_version"])):
        out.append("meta.source_version is not SemVer")
    for k in ("vendored_at", "review_by"):
        if k in meta and _iso_date(meta[k]) is None:
            out.append(f"meta.{k} is not a YYYY-MM-DD date")
    # (b) cadence vocabulary, (c) review_by = vendored_at + 1 period
    out += cadence_problems(meta)
    # (d) top-level and "meta" copies agree
    for k in sorted(set(meta) & (set(doc) - {"meta"})):
        if doc[k] != meta[k]:
            out.append(f"{k}: top level {doc[k]!r} != meta {meta[k]!r}")
    # (e) the sibling names the version the snapshot itself carries
    own = json.loads(snapshot_path.read_text(encoding="utf-8")).get("meta", {}).get("version")
    if meta.get("source_version") != own:
        out.append(f"meta.source_version {meta.get('source_version')!r} != the snapshot's meta.version {own!r}")
    return out


def test_the_sibling_meta_satisfies_cc2_and_the_cadence_rule():
    assert problems(TOOLS / META, TOOLS / SNAPSHOT) == []


def test_the_sibling_meta_values():
    # The two dates are the day the owner vendored (2.0.1 M2 apply.sh 02 writes them from the meta file it produced).
    meta = json.loads((TOOLS / META).read_text(encoding="utf-8"))["meta"]
    assert (meta["source"], meta["source_version"], meta["refresh_cadence"]) == ("iso3166", "1.15.10", "yearly")
    assert (meta["vendored_at"], meta["review_by"]) == ("2026-12-27", "2027-12-27")


ALL_META = sorted(p.name for p in TOOLS.glob("*.meta.json"))


def test_every_sibling_meta_file_is_found():
    assert ALL_META == [META]


@pytest.mark.parametrize("name", ALL_META)
def test_every_sibling_meta_file_follows_the_cadence_rule(name):
    """One vocabulary for every tools/*.meta.json, and review_by = vendored_at + 1 period."""
    meta = json.loads((TOOLS / name).read_text(encoding="utf-8"))["meta"]
    for k in ("vendored_at", "review_by", "refresh_cadence"):
        assert k in meta, f"{name}: meta lacks {k}"
    assert cadence_problems(meta) == [], name


@pytest.mark.parametrize("start, n, end", [
    ("2026-11-21", 3, "2027-02-21"),
    ("2026-11-23", 12, "2027-11-23"),
    ("2026-11-30", 3, "2027-02-28"),   # clamped
    ("2027-11-30", 3, "2028-02-29"),   # clamped, leap year
    ("2026-01-31", 1, "2026-02-28"),   # clamped
    ("2026-12-15", 1, "2027-01-15"),   # year rollover
    ("2028-02-29", 12, "2029-02-28"),  # yearly from a leap day, clamped
])
def test_add_months(start, n, end):
    assert add_months(date.fromisoformat(start), n) == date.fromisoformat(end)


def test_review_by_refuses_a_word_outside_the_vocabulary():
    assert review_by("2026-11-21", "yearly") == "2027-11-21"
    for word in ("rare", "annual"):
        with pytest.raises(ValueError, match="not in"):
            review_by("2026-11-21", word)


def test_the_vendoring_tool_writes_review_by_with_the_same_rule():
    from tools import vendor_iso3166 as v  # noqa: PLC0415
    assert Path(v.cadence_review_by.__code__.co_filename).resolve() == (TOOLS / "cadence.py").resolve()
    assert v.CADENCE_MONTHS == CADENCE_MONTHS


# --- the mutants (M-a to M-g): each rule on a broken copy of the real files -------------------------------------------

def _copy(tmp_path):
    m, s = tmp_path / META, tmp_path / SNAPSHOT
    shutil.copy2(TOOLS / META, m)
    shutil.copy2(TOOLS / SNAPSHOT, s)
    return m, s


def _edit(path, change):
    doc = json.loads(path.read_text(encoding="utf-8"))
    change(doc)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")


def test_unbroken_copy_passes(tmp_path):
    assert problems(*_copy(tmp_path)) == []


def _day_later(d):
    d["meta"]["review_by"] = (date.fromisoformat(d["meta"]["review_by"]) + timedelta(days=1)).isoformat()


def _snapshot_version(change_to):
    def change(d):
        d["meta"]["version"] = change_to
    return change


@pytest.mark.parametrize("target, change, expect", [
    ("meta", lambda d: d["meta"].update(refresh_cadence="rare"), "meta.refresh_cadence 'rare' not in"),
    ("meta", lambda d: d["meta"].update(refresh_cadence="annual"), "meta.refresh_cadence 'annual' not in"),
    ("meta", _day_later, "!= vendored_at + 1 yearly period"),
    ("meta", lambda d: d["meta"].update(source_version="1.14.0"), "source_version: top level"),
    ("meta", lambda d: d["meta"].update(vendored_at="2026-01-01"), "vendored_at: top level"),
    ("meta", lambda d: d["meta"].update(source="iso3166-fork"), "source: top level"),
    ("snapshot", _snapshot_version("0.0.1"), "!= the snapshot's meta.version '0.0.1'"),
], ids=["M-a-rare", "M-b-annual", "M-c-review-by-a-day-late", "M-d-source-version-drift", "M-e-vendored-at-drift",
        "M-f-source-drift", "M-g-not-the-snapshots-version"])
def test_each_mutant_is_killed(tmp_path, target, change, expect):
    m, s = _copy(tmp_path)
    _edit(m if target == "meta" else s, change)
    found = problems(m, s)
    assert any(expect in p for p in found), found


@pytest.mark.parametrize("change, expect", [
    (lambda d: d.pop("meta"), "no meta object"),
    (lambda d: d["meta"].pop("review_by"), "meta lacks review_by"),
    (lambda d: d["meta"].update(source=7), "meta.source is not a string"),
    (lambda d: d["meta"].update(source_version="1.14"), "meta.source_version is not SemVer"),
    (lambda d: d["meta"].update(review_by="2027-02-30"), "meta.review_by is not a YYYY-MM-DD date"),
], ids=["a-no-meta", "a-missing-key", "a-source-type", "a-semver", "a-date"])
def test_each_shape_rule_is_enforced(tmp_path, change, expect):
    m, s = _copy(tmp_path)
    _edit(m, change)
    found = problems(m, s)
    assert any(expect in p for p in found), found
