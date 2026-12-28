"""check_consumers_current.py: the lag of each consumer, from served metadata.

The consumers' metadata is a directory of files read through file:// URLs,
laid out the way raw.githubusercontent.com serves it: <repo>/main/<path>.

Ported in iso4217 2.0.2 (M3) from slimissa/iso3166 tag v1.15.10 (39241a9),
tests/test_check_consumers_current.py: the snapshot file name and the versions
are iso4217's; the last two tests cover the fallback to the snapshot's
meta.version (a consumer that keeps a full copy and no .meta.json).
"""
import json
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "check_consumers_current.py"


def serve(tmp_path, metas, snapshots=None):
    """metas: {repo: json}; snapshots: {repo: json}, served as the snapshot. Returns (consumers.json path, base url)."""
    consumers = []
    for repo, meta in metas.items():
        d = tmp_path / "served" / repo / "main" / "tools"
        d.mkdir(parents=True)
        if meta is not None:
            (d / "iso4217_snapshot.meta.json").write_text(json.dumps(meta))
        if snapshots and repo in snapshots:
            (d / "iso4217_snapshot.json").write_text(json.dumps(snapshots[repo]))
        consumers.append({"name": repo.split("/")[1], "repo": repo,
                          "snapshot_path": "tools/iso4217_snapshot.json",
                          "fields_read": ["currencies.active[].code"]})
    cfile = tmp_path / "consumers.json"
    cfile.write_text(json.dumps({"consumers": consumers}))
    return cfile, (tmp_path / "served").as_uri()


def run(cfile, base, *flags):
    return subprocess.run(
        [sys.executable, str(TOOL), "--consumers", str(cfile),
         "--base-url", base, "--version", "2.12.3", *flags],
        capture_output=True, text=True)


def test_consumers_within_the_limit_exit_zero(tmp_path):
    cfile, base = serve(tmp_path, {"o/a": {"source_version": "2.8.0"},
                                   "o/b": {"source_version": "2.12.0"}})
    r = run(cfile, base)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "4 minor(s) behind" in r.stdout


def test_a_consumer_five_minors_behind_exits_one_and_is_named(tmp_path):
    cfile, base = serve(tmp_path, {"o/a": {"source_version": "2.7.0"},
                                   "o/b": {"source_version": "2.12.0"}})
    r = run(cfile, base)
    assert r.returncode == 1
    assert "[BEHIND] a:" in r.stdout and "[OK    ] b:" in r.stdout


def test_nested_meta_is_read_as_fin_conventions_writes_it(tmp_path):
    cfile, base = serve(tmp_path, {"o/ec": {"meta": {"source_version": "2.5.2"}}})
    r = run(cfile, base)
    assert r.returncode == 1
    assert "vendors 2.5.2, 7 minor(s) behind" in r.stdout


def test_unreadable_metadata_is_exit_two_not_a_pass(tmp_path):
    cfile, base = serve(tmp_path, {"o/a": {"source_version": "2.12.0"},
                                   "o/gone": None})
    r = run(cfile, base)
    assert r.returncode == 2
    assert "[ERR ] gone" in r.stdout


def test_missing_consumers_file_is_exit_two(tmp_path):
    r = run(tmp_path / "nope.json", (tmp_path).as_uri())
    assert r.returncode == 2
    assert "cannot read" in r.stderr


def test_the_limit_is_adjustable(tmp_path):
    cfile, base = serve(tmp_path, {"o/a": {"source_version": "2.10.0"}})
    assert run(cfile, base, "--limit", "3").returncode == 0
    assert run(cfile, base, "--limit", "2").returncode == 1


def test_no_meta_file_reads_the_snapshots_meta_version(tmp_path):
    cfile, base = serve(tmp_path, {"o/ca": None}, snapshots={"o/ca": {"meta": {"version": "1.9.7"}}})
    r = run(cfile, base)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "[BEHIND] ca: vendors 1.9.7, a major version behind" in r.stdout


def test_no_meta_file_and_no_version_in_the_snapshot_is_exit_two(tmp_path):
    cfile, base = serve(tmp_path, {"o/ca": None}, snapshots={"o/ca": {"meta": {}}})
    r = run(cfile, base)
    assert r.returncode == 2
    assert "[ERR ] ca: no source_version in" in r.stdout and "iso4217_snapshot.json" in r.stdout
