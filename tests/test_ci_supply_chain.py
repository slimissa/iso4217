"""
Tests for the CI supply-chain pins (v1.7.15, finding F7).

A workflow action referenced by a movable tag, or a pip install that resolves
to whatever is newest today, changes what CI does without a commit. These
tests read the workflow files as text and fail if a tag, an unpinned install,
or a missing Dependabot ecosystem comes back.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))


def _lines():
    for path in WORKFLOWS:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            yield path.name, number, line


class TestActionsArePinned:
    def test_every_remote_action_is_a_full_sha_with_a_version_comment(self):
        bad, seen = [], 0
        for name, number, line in _lines():
            match = re.search(r"\buses:\s*(\S+)(.*)$", line)
            if not match or "@" not in match.group(1):
                continue
            seen += 1
            ref, rest = match.groups()
            if not re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", ref) or not re.fullmatch(r"\s+# \S.*", rest):
                bad.append(f"{name}:{number}: {line.strip()}")
        assert seen >= 30, f"only {seen} `uses:` lines found; the test is not reading the workflows"
        assert not bad, "unpinned or uncommented actions:\n" + "\n".join(bad)

    def test_no_third_party_action_is_referenced_by_a_branch(self):
        for name, number, line in _lines():
            assert not re.search(r"uses:\s*\S+@(stable|main|master|latest)\b", line), f"{name}:{number}"



# 2.0.0 C11: a pinned commit must be the head or an ancestor of a branch or tag that keeps it. dtolnay/rust-toolchain
# was pinned to 686976e, then the head of its `stable` branch; `stable` was force-moved, and
# `compare/686976e...stable` reports "diverged" (behind_by 1), so no branch keeps 686976e and GitHub may collect it.
# The record below names, for each third-party action whose branch was checked, the SHA and the branch it is expected
# on, and when (the maintainer's `gh api` output of 2026-12-23, C11's S4). No network: CONTRIBUTING.md, "Toolchain
# pins", gives the commands that re-check it by hand.
EXPECTED_BRANCH = {
    "dtolnay/rust-toolchain": ("d915a31d3cb64096b97269d1c7dd6373c82e7d31", "master", "2026-12-23"),
}
RUST_TOOLCHAIN_SHA = EXPECTED_BRANCH["dtolnay/rust-toolchain"][0]


def _rust():
    """RUST, as tests/test_ci_toolchain_pins.py records it (one place for the version)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("_toolchain_pins", ROOT / "tests" / "test_ci_toolchain_pins.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.RUST


def rust_toolchain_problems(text: str, name: str, rust: str) -> tuple[list[str], int]:
    """(problems, steps checked): every rust-toolchain step uses the recorded SHA, says `# master`, pins `rust`."""
    found, checked = [], 0
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = re.search(r"\buses:\s*dtolnay/rust-toolchain@(\S+)(.*)$", line)
        if not match:
            continue
        checked += 1
        sha, rest = match.groups()
        if sha != RUST_TOOLCHAIN_SHA:
            found.append(f"{name}:{index + 1}: dtolnay/rust-toolchain@{sha} is not {RUST_TOOLCHAIN_SHA}")
        if rest.strip() != "# " + EXPECTED_BRANCH["dtolnay/rust-toolchain"][1]:
            found.append(f"{name}:{index + 1}: the comment is {rest.strip()!r}, not '# master'")
        indent = len(line) - len(line.lstrip())
        if line.lstrip().startswith("- "):
            indent += 2
        values = []
        for later in lines[index + 1 :]:
            if later.strip() and len(later) - len(later.lstrip()) < indent:
                break
            if later.strip().startswith("- ") and len(later) - len(later.lstrip()) <= indent:
                break
            m = re.match(r"^\s+toolchain:\s*['\"]?([^'\"\s#]+)", later)
            if m:
                values.append(m.group(1))
        if values != [rust]:
            found.append(f"{name}:{index + 1}: toolchain inputs {values}, expected [{rust!r}]")
    return found, checked


class TestPinnedCommitsStayOnABranch:
    def test_the_record_names_the_rust_toolchain_branch(self):
        assert EXPECTED_BRANCH["dtolnay/rust-toolchain"] == (
            "d915a31d3cb64096b97269d1c7dd6373c82e7d31",
            "master",
            "2026-12-23",
        )

    def test_every_rust_toolchain_step_uses_the_master_head_and_rust(self):
        rust, found, checked = _rust(), [], 0
        for path in WORKFLOWS:
            more, count = rust_toolchain_problems(path.read_text(encoding="utf-8"), path.name, rust)
            found += more
            checked += count
        assert checked == 2, f"{checked} rust-toolchain steps found, expected 2 (validate.yml)"
        assert not found, "\n".join(found)

    def test_the_old_stable_sha_is_gone(self):
        text = "\n".join(p.read_text(encoding="utf-8") for p in WORKFLOWS)
        assert "686976e191b89faba57d3206551f0f330d8cb249" not in text

    def test_the_manual_check_is_written_down(self):
        contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        section = contributing.split("## Toolchain pins", 1)[1].split("\n## ", 1)[0]
        for command in (
            "gh api repos/dtolnay/rust-toolchain/branches/master --jq .commit.sha",
            "gh api repos/dtolnay/rust-toolchain/branches/stable --jq .commit.sha",
            "gh api repos/dtolnay/rust-toolchain/compare/686976e191b89faba57d3206551f0f330d8cb249...stable",
        ):
            assert command in section, command

    def test_the_checker_refuses_each_regression(self):
        good = (
            "      - uses: dtolnay/rust-toolchain@d915a31d3cb64096b97269d1c7dd6373c82e7d31 # master\n"
            "        with:\n          toolchain: 1.100.1\n      - run: rustc --version\n"
        )
        assert rust_toolchain_problems(good, "t.yml", "1.100.1") == ([], 1)
        bad = {
            "old SHA": good.replace("d915a31d3cb64096b97269d1c7dd6373c82e7d31", "686976e191b89faba57d3206551f0f330d8cb249"),
            "# stable": good.replace("# master", "# stable"),
            "no toolchain": good.replace("        with:\n          toolchain: 1.100.1\n", ""),
            "toolchain stable": good.replace("toolchain: 1.100.1", "toolchain: stable"),
            "another version": good.replace("toolchain: 1.100.1", "toolchain: 1.99.0"),
        }
        for label, text in bad.items():
            found, checked = rust_toolchain_problems(text, "t.yml", "1.100.1")
            assert checked == 1 and found, label

class TestInstallsArePinned:
    def test_pip_never_upgrades_itself(self):
        for name, number, line in _lines():
            assert "--upgrade pip" not in line, f"{name}:{number}"

    def test_every_pip_install_reads_the_requirements_file_or_the_local_wrapper(self):
        allowed = re.compile(r'pip install\s+(?:-r requirements-ci\.txt|-e "wrappers/python\[dev\]")')
        bad = [
            f"{name}:{number}: {line.strip()}"
            for name, number, line in _lines()
            if "pip install" in line and not allowed.search(line)
        ]
        assert not bad, "unpinned pip installs:\n" + "\n".join(bad)

    def test_npm_is_not_installing_anything(self):
        # v1.8.4 (H9a): `npm audit` needs a lockfile and package-lock.json is gitignored, so the audit job writes one with
        # `npm install --package-lock-only --ignore-scripts`, which installs nothing. Any other `npm install` still fails.
        for name, number, line in _lines():
            stripped = line.replace("npm install --package-lock-only --ignore-scripts", "")
            assert "npm install" not in stripped, f"{name}:{number}"


class TestAuditsRun:
    """v1.8.4 (H9a): every wrapper ecosystem is audited in the validate-wrappers job."""

    def test_the_four_audits_are_in_validate_yml(self):
        text = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        for needle in ("cargo audit", "npm audit --audit-level=high", "pip-audit -r requirements-ci.txt", "govulncheck ./..."):
            assert needle in text, needle


class TestRequirementsFile:
    def _requirements(self):
        text = (ROOT / "requirements-ci.txt").read_text(encoding="utf-8")
        return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]

    def test_the_expected_packages_are_listed(self):
        """The exact package list, so a new dependency is a decision, not an accident.

        build/setuptools/wheel are here because tests/test_wheel_contents.py
        builds a real wheel with `pip wheel --no-build-isolation`; the build
        backend must be installed in CI (v1.9.2, P5-01).
        """
        names = sorted(re.split(r"[=<>~!]", req, maxsplit=1)[0] for req in self._requirements())
        assert names == [
            "build",
            "duckdb",
            "jsonschema",
            "pandas",
            "pyarrow",
            "pytest",
            "setuptools",
            "wheel",
        ]

    def test_duckdb_is_pinned_exactly(self):
        assert any(re.fullmatch(r"duckdb==\d+(\.\d+)+", req) for req in self._requirements())

    def test_every_other_package_has_a_lower_and_an_upper_bound(self):
        for req in self._requirements():
            if req.startswith(("duckdb", "pyarrow")):
                continue
            assert ">=" in req and "<" in req, req

    def test_pyarrow_is_pinned_exactly(self):
        # pyarrow writes the five byte-comparable Parquet exports. A range
        # would let a different pyarrow produce different bytes for the same
        # logical content, and the --check modes would fail on the next
        # machine that made the other choice. ISO 3166 Item 5 is the case.
        reqs = list(self._requirements())
        pinned = [r for r in reqs if r.startswith("pyarrow==")]
        assert pinned, "pyarrow must be pinned exactly, not with a range"
        assert pinned[0] == "pyarrow==26.0.0", pinned[0]


class TestDependabot:
    def _config(self) -> str:
        return (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")

    def test_the_four_ecosystems_are_configured(self):
        ecosystems = re.findall(r"(?m)^\s*-\s*package-ecosystem:\s*(\S+)", self._config())
        assert sorted(ecosystems) == ["cargo", "github-actions", "gomod", "pip"]

    def test_each_ecosystem_points_at_a_directory_and_runs_weekly(self):
        config = self._config()
        assert config.count("interval: weekly") == 4
        for directory in ("directory: /\n", "directory: /wrappers/go\n", "directory: /wrappers/rust\n"):
            assert directory in config
