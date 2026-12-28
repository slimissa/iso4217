"""registry_release.json: the release manifest, QLF Sentinel's client contract CC-1 (iso4217 2.0.2 M3).

Ported from slimissa/iso3166 tag v1.15.10 (39241a9): tests/test_gen_registry_release.py,
test_registry_release_released_at.py, test_registry_release_schema_check.py and
test_registry_release_tagged_null.py, gathered here; cross-checked against slimissa/iso10383 tag v1.1.9 (857cc31).
They hold on main and on every release tree (scripts/release.sh regenerates the manifest after the bump and its
gate runs this file).

The mutants of 2.0.2 M3 for the manifest are the parametrized cases of test_each_mutant_is_killed (one byte of a
listed hash, version != VERSION, a file dropped from "files", a vendor value retyped) and X03 in
tests/test_v200_mutations.py (a file dropped from the generator's FILES).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_registry_release as g  # noqa: E402

GEN = ROOT / "tools" / "gen_registry_release.py"
RELEASE = ROOT / "registry_release.json"
SCHEMA = json.loads((ROOT / "registry_release.schema.json").read_text(encoding="utf-8"))
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
KEYS = ["registry", "version", "format_version", "schema_version", "released", "released_at", "commit", "tag",
        "tag_object", "distribution", "source", "files", "counts", "vendors"]

# Every file a consumer can download from the tag, found by pattern, so a new export cannot be left out of
# FILES silently. The ones that are not artifacts, each with its reason (the 2.0.2 M3 SPEC lists them too):
EXCLUDED = {
    "axes.json": "the version-axes contract of the repository's tooling (check_version_consistency.py), not registry data",
    "registry_release.json": "the manifest itself: it cannot list its own hash",
    "registry_release.schema.json": "the manifest's contract, not an artifact of the registry",
    "wrappers/javascript/package.json": "the npm manifest of the wrapper, not a copy of the data",
}
# Written by a local `npm install`, never committed (.gitignore); ignored if present.
LOCAL_ONLY = {"wrappers/javascript/package-lock.json"}
TOP_LEVEL = (".json", ".sql", ".csv", ".tsv", ".parquet")


def load():
    return json.loads(RELEASE.read_text(encoding="utf-8"))


def gen(*args, root=None):
    cmd = [sys.executable, str(GEN), *args] + (["--root", str(root)] if root is not None else [])
    return subprocess.run(cmd, capture_output=True, text=True)


def published_artifacts():
    """Read from the file system, not git: the mutation harness and a source tarball have no .git."""
    top = [p.name for p in ROOT.iterdir() if p.is_file() and p.name.endswith(TOP_LEVEL)]
    bundled = [p.relative_to(ROOT).as_posix() for p in ROOT.glob("wrappers/*/*.json")]
    return sorted(set(top + bundled) - set(EXCLUDED) - set(LOCAL_ONLY))


INPUTS = ["VERSION", "scripts/release.sh", "tools/release_claims.json", "tools/iso3166_snapshot.json",
          "tools/iso3166_snapshot.meta.json", "tests/fixtures/six_list_one_facts.json", "registry_release.schema.json",
          "registry_release.json", *[p for p, _ in g.FILES]]


def copy_tree(tmp_path: Path) -> Path:
    for rel in INPUTS:
        dst = tmp_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
    return tmp_path


# --- the committed manifest -------------------------------------------------------------------------------------------

def test_the_manifest_matches_the_tree():
    r = gen("--check", "--version", VERSION)
    assert r.returncode == 0, r.stdout + r.stderr


def test_the_schema_is_valid_and_the_manifest_follows_it():
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    assert SCHEMA["additionalProperties"] is False
    assert sorted(SCHEMA["properties"]) == sorted(KEYS) == sorted(SCHEMA["required"])
    assert list(load()) == KEYS
    assert g.schema_problems(ROOT, load()) == []


def test_cc1_required_fields():
    doc = load()
    assert doc["registry"] == "iso4217" and doc["version"] == VERSION and doc["tag"] == f"v{VERSION}"
    assert all({"path", "sha256", "bytes"} <= set(f) for f in doc["files"])


def test_every_listed_file_exists_and_its_hash_and_size_match():
    for f in load()["files"]:
        data = (ROOT / f["path"]).read_bytes()
        assert f["sha256"] == hashlib.sha256(data).hexdigest(), f["path"]
        assert f["bytes"] == len(data), f["path"]


def test_no_published_artifact_is_missing_from_files():
    listed = [f["path"] for f in load()["files"]]
    assert listed == [p for p, _ in g.FILES]
    assert sorted(listed) == published_artifacts()
    assert len(listed) == 19


def test_layers_are_this_registrys_docs_layers_md():
    by_layer: dict[str, set[str]] = {}
    for path, layer in g.FILES:
        by_layer.setdefault(layer, set()).add(path)
    assert by_layer["raw"] == {"iso4217.json", "schema.json"}
    assert by_layer["aggregated"] == {"currencies_by_region.parquet", "pegs_summary.parquet", "coverage_timeline.parquet"}
    assert set(by_layer) == {"raw", "curated", "aggregated"}
    layers_md = (ROOT / "docs" / "LAYERS.md").read_text(encoding="utf-8")
    assert "| **RAW** |" in layers_md and "| **CURATED** | SQL, CSV, TSV, Parquet exports; wrapper copies;" in layers_md


def test_version_is_the_version_file():
    assert load()["version"] == VERSION


def test_vendors_are_the_meta_file():
    meta = json.loads((ROOT / "tools/iso3166_snapshot.meta.json").read_text(encoding="utf-8"))
    snapshot = (ROOT / "tools/iso3166_snapshot.json").read_bytes()
    assert load()["vendors"] == [{
        "name": "iso3166", "version": meta["source_version"], "review_by": meta["meta"]["review_by"],
        "source": meta["source"], "path": "tools/iso3166_snapshot.json", "sha256": meta["snapshot_sha256"]}]
    assert meta["snapshot_sha256"] == hashlib.sha256(snapshot).hexdigest()


def test_counts_are_the_registrys():
    reg = json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))
    sh = (ROOT / "scripts/release.sh").read_text(encoding="utf-8")
    c = load()["counts"]
    assert (c["active"], c["withdrawn"], c["historical_non_iso"]) == (
        len(reg["currencies"]["active"]), len(reg["currencies"]["withdrawn"]), len(reg["historical_non_iso"]))
    assert c["non_iso"] == {k: len(v) for k, v in reg["non_iso"].items()}
    assert c["gates"] == sh.count('\n    run_gate_step "') >= 30
    assert c["claims"] == len(json.loads((ROOT / "tools/release_claims.json").read_text(encoding="utf-8"))[VERSION])


def test_released_is_the_data_date_and_the_tag_fields_are_null():
    doc, meta = load(), json.loads((ROOT / "iso4217.json").read_text(encoding="utf-8"))["meta"]
    assert doc["released"] == meta["updated"]
    assert doc["commit"] is None and doc["tag_object"] is None
    assert doc["released_at"] is None or g.valid_date(doc["released_at"])


# --- determinism and --check -------------------------------------------------------------------------------------------

def test_the_generator_is_a_pure_function_of_the_tree(tmp_path):
    root = copy_tree(tmp_path)
    assert gen(root=root).returncode == 0
    first = (root / "registry_release.json").read_bytes()
    assert gen(root=root).returncode == 0
    assert (root / "registry_release.json").read_bytes() == first
    src = GEN.read_text(encoding="utf-8")
    for banned in ("date.today(", "datetime.now(", "time.time(", "subprocess", "urllib", "import random", "os.environ"):
        assert banned not in src, banned


def test_check_reports_drift_with_a_diff(tmp_path):
    root = copy_tree(tmp_path)
    assert gen("--check", root=root).returncode == 0
    with open(root / "iso4217.csv", "ab") as fh:
        fh.write(b"x")
    r = gen("--check", root=root)
    assert r.returncode == 1 and "DRIFT" in r.stderr
    assert "--- registry_release.json (committed)" in r.stderr and "+++ registry_release.json (the tree)" in r.stderr
    assert '-      "bytes":' in r.stderr and '+      "bytes":' in r.stderr


def test_usage_and_missing_input_exit_two(tmp_path):
    assert gen("--check", "--version", "0.0.1").returncode == 2
    assert gen("--release").returncode == 2
    root = copy_tree(tmp_path)
    (root / "registry_release.json").unlink()
    assert gen("--check", root=root).returncode == 2
    (root / "iso4217.tsv").unlink()
    r = gen("--version", VERSION, root=root)
    assert r.returncode == 2 and "iso4217.tsv" in r.stderr


def test_a_snapshot_that_is_not_its_pinned_hash_is_drift(tmp_path):
    root = copy_tree(tmp_path)
    with open(root / "tools/iso3166_snapshot.json", "ab") as fh:
        fh.write(b"\n")
    r = gen("--check", root=root)
    assert r.returncode == 1 and "DRIFT: tools/iso3166_snapshot.meta.json: snapshot_sha256" in r.stderr


# --- released_at: null in the tagged tree, stamped after the tag -------------------------------------------------------

def test_stamp_then_check_and_write_mode_keeps_the_stamp_for_the_same_version(tmp_path):
    root = copy_tree(tmp_path)
    assert gen("--stamp-released-at", "2027-01-05", root=root).returncode == 0
    assert json.loads((root / "registry_release.json").read_text())["released_at"] == "2027-01-05"
    assert gen("--check", root=root).returncode == 0
    r = gen("--check", "--release", root=root)
    assert r.returncode == 1 and "released_at is '2027-01-05'" in r.stderr
    assert gen(root=root).returncode == 0
    assert json.loads((root / "registry_release.json").read_text())["released_at"] == "2027-01-05"


def test_the_next_release_does_not_inherit_the_previous_stamp(tmp_path):
    root = copy_tree(tmp_path)
    gen("--stamp-released-at", "2027-01-05", root=root)
    (root / "VERSION").write_text("9.9.9\n", encoding="utf-8")
    claims = json.loads((root / "tools/release_claims.json").read_text(encoding="utf-8"))
    claims["9.9.9"] = claims[VERSION]
    (root / "tools/release_claims.json").write_text(json.dumps(claims), encoding="utf-8")
    assert gen(root=root).returncode == 0
    doc = json.loads((root / "registry_release.json").read_text())
    assert doc["version"] == "9.9.9" and doc["released_at"] is None
    assert gen("--check", "--release", "--version", "9.9.9", root=root).returncode == 0


def test_bad_stamps_are_usage_errors_and_a_malformed_released_at_is_drift(tmp_path):
    root = copy_tree(tmp_path)
    assert gen("--stamp-released-at", "2027-13-45", root=root).returncode == 2
    assert gen("--stamp-released-at", "2027-01-05", "--check", root=root).returncode == 2
    p = root / "registry_release.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    doc["released_at"] = "tomorrow"
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    assert gen("--check", root=root).returncode == 1


# --- the mutants -----------------------------------------------------------------------------------------------------

def _hash_byte(d):
    f = d["files"][1]
    f["sha256"] = ("0" if f["sha256"][0] != "0" else "1") + f["sha256"][1:]


@pytest.mark.parametrize("change, expect", [
    (_hash_byte, "DRIFT"),
    (lambda d: d.update(version="0.0.1"), "DRIFT"),
    (lambda d: d["files"].pop(), "DRIFT"),
    (lambda d: d["vendors"][0].update(review_by="2099-01-01"), "DRIFT"),
    (lambda d: d.update(registry="iso3166"), "SCHEMA"),
], ids=["hash-byte-changed", "version-not-VERSION", "file-dropped", "vendor-retyped", "registry-name"])
def test_each_mutant_is_killed(tmp_path, change, expect):
    root = copy_tree(tmp_path)
    p = root / "registry_release.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    change(doc)
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    r = gen("--check", root=root)
    assert r.returncode == 1 and expect in r.stderr, r.stderr
