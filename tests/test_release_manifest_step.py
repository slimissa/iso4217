"""release.sh regenerates registry_release.json after the bump and the other artifacts (iso4217 2.0.2 M3).

A dry run of the real release steps on a copy of the project: bump_all_sites and regenerate_artifacts, extracted from
scripts/release.sh, run for a version the copy does not have yet; then the gate's own manifest step
(`gen_registry_release.py --check --release --version`) and an independent hash of every listed file. The twin with
the manifest line taken out of regenerate_artifacts must fail that gate step: the order is what makes the manifest
describe the tree that is tagged.

The release harness tests (tests/test_release_harness.py) stub every tool; this one runs the real generators, so it
takes the time of one regeneration. Ported in spirit from slimissa/iso3166 tag v1.15.10 (39241a9), whose release.sh
regenerates the manifest in its step 2 and gates it with --check --release.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from test_gate_mutations import pristine  # noqa: F401  (fixture: a copy of the project without build trees)

ROOT = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash")
TARGET = "9.9.9"
TODAY = "2099-01-02"
MANIFEST_LINE = re.compile(r"(?m)^\s*python3 tools/gen_registry_release\.py >/dev/null .*\n\s*info \"✓ Release manifest \(1 file\)\"\n")

pytestmark = pytest.mark.skipif(sys.platform == "win32" or not BASH, reason="bash")


def _release_text() -> str:
    # A mutation sweep points RH_RELEASE_SH at a mutated copy (see tests/test_release_hygiene.py).
    source = os.environ.get("RH_RELEASE_SH")
    return Path(source).read_text(encoding="utf-8") if source else (ROOT / "scripts" / "release.sh").read_text(encoding="utf-8")


def _function(text: str, name: str) -> str:
    match = re.search(rf"^{name}\(\) \{{\n.*?^\}}\n", text, re.S | re.M)
    assert match, f"{name}() not found in scripts/release.sh"
    return match.group(0)


def _prepare(pristine: Path, tmp_path: Path) -> Path:  # noqa: F811
    work = tmp_path / "w"
    shutil.copytree(pristine, work)
    version = (work / "VERSION").read_text(encoding="utf-8").strip()
    claims_path = work / "tools" / "release_claims.json"
    claims = json.loads(claims_path.read_text(encoding="utf-8"))
    claims[TARGET] = claims[version]
    claims_path.write_text(json.dumps(claims, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    changelog = work / "CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8")
    first = re.search(r"(?m)^## \[", text)
    changelog.write_text(text[:first.start()] + f"## [{TARGET}] — Unreleased\n\n- test.\n\n" + text[first.start():],
                         encoding="utf-8")
    return work


def _run_steps(work: Path, regenerate: str) -> subprocess.CompletedProcess:
    text = _release_text()
    funcs = "\n".join([_function(text, "bump_site"), _function(text, "bump_all_sites"), regenerate])
    harness = work / "steps.sh"
    harness.write_text(
        "set -euo pipefail\n"
        "EXIT_PRECOND=1\nEXIT_GATE=4\nCHANGELOG=CHANGELOG.md\nBUMP_SCRIPT=scripts/bump_version.py\n"
        f"CURRENT_VERSION=\"$(cat VERSION)\"\nVERSION={TARGET}\nTODAY={TODAY}\n"
        "info()  { printf '  %s\\n' \"$*\"; }\n"
        "step()  { printf '\\n== %s ==\\n' \"$*\"; }\n"
        "fail_code() { local code=\"$1\"; shift; printf 'FAIL: %s\\n' \"$*\" >&2; exit \"$code\"; }\n"
        "mutated_hint() { echo 'restore it with: git checkout -- .'; }\n"
        + funcs + "\nbump_all_sites\nregenerate_artifacts\n",
        encoding="utf-8")
    return subprocess.run([BASH, str(harness)], cwd=work, capture_output=True, text=True, timeout=600)


def _gate_step(work: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "tools/gen_registry_release.py", "--check", "--release", "--version", TARGET],
                          cwd=work, capture_output=True, text=True, timeout=120)


def test_the_dry_run_manifest_is_the_released_tree(pristine, tmp_path):  # noqa: F811
    work = _prepare(pristine, tmp_path)
    before = json.loads((work / "registry_release.json").read_text(encoding="utf-8"))
    r = _run_steps(work, _function(_release_text(), "regenerate_artifacts"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "✓ Release manifest (1 file)" in r.stdout
    gate = _gate_step(work)
    assert gate.returncode == 0, gate.stdout + gate.stderr
    doc = json.loads((work / "registry_release.json").read_text(encoding="utf-8"))
    assert doc["version"] == TARGET == (work / "VERSION").read_text(encoding="utf-8").strip()
    assert doc["tag"] == f"v{TARGET}" and doc["released"] == TODAY and doc["released_at"] is None
    for f in doc["files"]:
        data = (work / f["path"]).read_bytes()
        assert (f["sha256"], f["bytes"]) == (hashlib.sha256(data).hexdigest(), len(data)), f["path"]
    # The bump changed listed files (iso4217.json's meta, the exports built from it), so this is a new manifest,
    # not the committed one passing by chance.
    assert doc["files"] != before["files"]


def test_without_the_manifest_step_the_gate_step_fails(pristine, tmp_path):  # noqa: F811
    work = _prepare(pristine, tmp_path)
    regenerate = _function(_release_text(), "regenerate_artifacts")
    assert MANIFEST_LINE.search(regenerate), "regenerate_artifacts no longer has the manifest line this twin removes"
    r = _run_steps(work, MANIFEST_LINE.sub("", regenerate))
    assert r.returncode == 0, r.stdout + r.stderr
    gate = _gate_step(work)
    assert gate.returncode == 1 and "DRIFT" in gate.stderr, gate.stdout + gate.stderr


# --- write_verification_doc stamps released_at in its own commit ------------------------------------------------------

def _run_doc_step(tmp_path: Path, *, stamp_fails: bool) -> tuple[subprocess.CompletedProcess, list[str], list[str]]:
    """write_verification_doc, extracted, with a git that logs its calls and a generator stub that logs its own."""
    work = tmp_path / "work"
    for d in ("bin", "tools", "docs"):
        (work / d).mkdir(parents=True)
    (work / "VERSION").write_text("1.9.4\n", encoding="utf-8")
    (work / "registry_release.json").write_text("{}\n", encoding="utf-8")
    (work / "bin" / "git").write_text("#!/bin/sh\necho \"$*\" >> git.log\nexit 0\n", encoding="utf-8")
    (work / "bin" / "git").chmod(0o755)
    (work / "tools" / "check_verification_doc.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (work / "tools" / "gen_registry_release.py").write_text(
        "import sys\nfrom pathlib import Path\n"
        "with open('gen.log', 'a') as fh:\n    fh.write(' '.join(sys.argv[1:]) + '\\n')\n"
        f"sys.exit(1 if {stamp_fails} and '--stamp-released-at' in sys.argv else 0)\n", encoding="utf-8")
    text = _release_text()
    harness = work / "harness.sh"
    harness.write_text(
        "set -euo pipefail\n"
        "EXIT_PRECOND=1\nEXIT_COULD_NOT=3\nEXIT_GATE=4\nEXIT_PUSH=5\nEXIT_CI=6\nEXIT_TAG=7\nEXIT_DOC=8\n"
        "DRY_RUN=false\nRECREATE_TAG=false\nTAG=v1.9.4\nVERSION=1.9.4\nTODAY=2026-10-28\n"
        "GATE_PASSED=0\nGATE_STEPS=0\nGATE_LOG_FILE=''\nCI_RUN_LINES=''\n"
        "info()  { printf '  %s\\n' \"$*\"; }\n"
        "step()  { printf '\\n== %s ==\\n' \"$*\"; }\n"
        "fail_code() { local code=\"$1\"; shift; printf 'FAIL: %s\\n' \"$*\" >&2; exit \"$code\"; }\n"
        "fail()  { fail_code \"$EXIT_PRECOND\" \"$@\"; }\n"
        "mutated_hint() { echo 'restore it with: git checkout -- .'; }\n"
        + _function(text, "render_verification_doc") + "\n" + _function(text, "write_verification_doc")
        + "\nwrite_verification_doc\necho REACHED_END\n", encoding="utf-8")
    env = {**os.environ, "PATH": f"{work / 'bin'}{os.pathsep}{os.environ['PATH']}"}
    r = subprocess.run([BASH, str(harness)], cwd=work, capture_output=True, text=True, env=env, timeout=60)
    read = lambda name: (work / name).read_text(encoding="utf-8").splitlines() if (work / name).exists() else []  # noqa: E731
    return r, read("git.log"), read("gen.log")


def test_the_doc_commit_stamps_released_at_then_checks_and_adds_the_manifest(tmp_path):
    r, git, gen = _run_doc_step(tmp_path, stamp_fails=False)
    assert r.returncode == 0 and "REACHED_END" in r.stdout, r.stdout + r.stderr
    assert gen == ["--stamp-released-at 2026-10-28", "--check --version 1.9.4"]
    assert "add docs/v1.9.4-verification.md registry_release.json" in git
    assert git.index("add docs/v1.9.4-verification.md registry_release.json") < next(
        i for i, line in enumerate(git) if line.startswith("commit"))


def test_a_failed_stamp_is_exit_8_and_nothing_is_committed(tmp_path):
    r, git, gen = _run_doc_step(tmp_path, stamp_fails=True)
    assert r.returncode == 8, r.stdout + r.stderr
    assert "could not stamp released_at" in r.stderr and "REACHED_END" not in r.stdout
    assert not any(line.startswith(("add", "commit", "push")) for line in git)
    assert not (tmp_path / "work" / "docs" / "v1.9.4-verification.md").exists()
