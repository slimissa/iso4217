"""
2.0.0 C2, C3: every toolchain version in every workflow file is exact (x.y.z), Rust included.

A version spec such as `python-version: '3.12'`, `node-version: '20'` or Rust's `stable` resolves to whatever is newest
the day CI runs, so a security fix (or a regression) reaches CI without a commit. C1's run showed it: govulncheck found
GO-2026-7038 in the Go that `1.27` resolved to, and the fix was one commit pinning 1.27.5 (ac9b82d). Each pin here is
the version the last green Validate run (49184104437) installed. A security fix is applied the same way: one commit that
bumps the pin (CONTRIBUTING.md, "Toolchain pins").

Rust was C2's one dated exception (`stable`, until 2027-01-31). C3 pins it to 1.100.1, the version the last green
Validate run (49414096516) printed: "rustc 1.100.1 (20ddd0171 2026-11-25)", "cargo 1.100.1 (3acc79c0c 2026-11-05)".
There is no exception left. Both Rust jobs keep printing `rustc --version` and `cargo --version`, so the log shows the
pin took effect.
"""

from __future__ import annotations

import datetime
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))

EXACT = re.compile(r"\d+\.\d+\.\d+")
# action prefix -> the input that names its toolchain version
VERSION_INPUTS = {
    "actions/setup-python@": "python-version",
    "actions/setup-node@": "node-version",
    "actions/setup-go@": "go-version",
    "dtolnay/rust-toolchain@": "toolchain",
}
PRINT_RUST = "run: rustc --version && cargo --version"
RUST = "1.100.1"


def _steps(text: str) -> list[str]:
    """Every list item of the file (`- ...` and the lines indented under it), as text."""
    lines = text.splitlines()
    items, i = [], 0
    while i < len(lines):
        match = re.match(r"^(\s*)- ", lines[i])
        if not match:
            i += 1
            continue
        indent, block = len(match.group(1)), [lines[i]]
        i += 1
        while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > indent):
            block.append(lines[i])
            i += 1
        items.append("\n".join(block).rstrip())
    return items


def problems(text: str, name: str, today: datetime.date) -> tuple[list[str], int]:
    """(problems, number of toolchain steps checked) for one workflow file."""
    found, checked = [], 0
    steps = _steps(text)
    for index, step in enumerate(steps):
        for action, key in VERSION_INPUTS.items():
            if not re.search(r"\buses:\s*" + re.escape(action), step):
                continue
            checked += 1
            values = re.findall(r"^\s+" + key + r":\s*['\"]?([^'\"\s#]+)['\"]?", step, re.M)
            if len(values) != 1:
                found.append(f"{name}: a {action} step with no `{key}:` input (it falls back to a moving default)")
                continue
            value = values[0]
            if not EXACT.fullmatch(value):
                found.append(f"{name}: {key}: {value} is not an exact x.y.z version")
            if action == "dtolnay/rust-toolchain@" and not (index + 1 < len(steps) and PRINT_RUST in steps[index + 1]):
                found.append(f"{name}: Rust {value} is not followed by a step that prints the installed version")
    return found, checked


def _all(today: datetime.date) -> tuple[list[str], int]:
    found, checked = [], 0
    for path in WORKFLOWS:
        more, count = problems(path.read_text(encoding="utf-8"), path.name, today)
        found += more
        checked += count
    return found, checked


class TestTheWorkflows:
    def test_every_toolchain_version_is_exact(self):
        found, checked = _all(datetime.date.today())
        # 36 Python, 2 Node, 2 Go, 2 Rust setups in the three files
        assert checked >= 42, f"only {checked} toolchain steps found; the test is not reading the workflows"
        assert not found, "\n".join(found)

    def test_all_three_workflow_files_are_read(self):
        assert {p.name for p in WORKFLOWS} >= {"validate.yml", "version-and-hygiene.yml", "monitor-amendments.yml"}

    def test_the_pins_are_the_last_green_runs_versions(self):
        # S4 of C2: Validate 49184104437 set up CPython 3.12.16, node v20.20.2 and go 1.27.5.
        text = "\n".join(p.read_text(encoding="utf-8") for p in WORKFLOWS)
        # Python: 3.12.16 on Linux; 3.12.10 on Windows, the newest 3.12 that actions/python-versions builds for
        # win32-x64 (3.12.11+ are source-only security releases). Run 49408373989 failed on 3.12.16 for Windows 2025.
        for path in WORKFLOWS:
            body = path.read_text(encoding="utf-8")
            starts = [m.start() for m in re.finditer(r"(?m)^  [\w-]+:\s*$", body)] + [len(body)]
            for a, b in zip(starts, starts[1:]):
                job = body[a:b]
                pins = set(re.findall(r"python-version:\s*['\"]?([\w.]+)", job))
                if not pins:
                    continue
                want = {"3.12.10"} if re.search(r"runs-on:\s*windows", job) else {"3.12.16"}
                assert pins == want, f"{path.name}: {job.splitlines()[0].strip()} pins {pins}, expected {want}"
        assert set(re.findall(r"python-version:\s*['\"]?([\w.]+)", text)) == {"3.12.16", "3.12.10"}
        # Node (2.0.1 M1): 26.15.1, the newest 26.x Node.js marks LTS ('Lithium', end of life 2029-04-30). 20.20.2
        # reached end of life on 2026-04-30. Source: nodejs/node doc/changelogs/CHANGELOG_V26.md, "## 2026-12-17,
        # Version 26.15.1 'Lithium' (LTS)", and the build actions/setup-node downloads, actions/node-versions tag
        # 26.15.1-50210310702. The first green Validate run after the change is the run that proves it.
        assert set(re.findall(r"node-version:\s*['\"]?([\w.]+)", text)) == {"26.15.1"}
        assert set(re.findall(r"go-version:\s*['\"]?([\w.]+)", text)) == {"1.27.5"}
        assert set(re.findall(r"^\s+toolchain:\s*['\"]?([\w.]+)", text, re.M)) == {RUST}

    def test_both_rust_jobs_print_the_installed_version(self):
        text = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        assert text.count("dtolnay/rust-toolchain@") == 2
        assert text.count(PRINT_RUST) == 2

    def test_the_pins_are_written_down(self):
        contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        section = contributing.split("## Toolchain pins", 1)[1].split("\n## ", 1)[0]
        assert f"Rust `{RUST}`" in section and "rustc --version" in section
        assert "exception" not in section.lower() and "2027-01-31" not in section


class TestTheCheckItself:
    """The checker against small workflows, with the date fixed."""

    DAY = datetime.date(2027, 1, 31)

    def _wf(self, body: str) -> str:
        return "jobs:\n  a:\n    steps:\n" + body

    def test_a_minor_only_version_is_refused(self):
        text = self._wf("      - uses: actions/setup-python@x # v\n        with:\n          python-version: '3.12'\n")
        found, checked = problems(text, "t.yml", self.DAY)
        assert checked == 1 and found and "not an exact" in found[0]

    def test_a_major_only_node_and_a_go_range_are_refused(self):
        text = self._wf(
            "      - uses: actions/setup-node@x # v\n        with:\n          node-version: '20'\n"
            "      - uses: actions/setup-go@x # v\n        with:\n          go-version: '1.27.x'\n"
        )
        found, _ = problems(text, "t.yml", self.DAY)
        assert len(found) == 2

    def test_a_missing_version_input_is_refused(self):
        text = self._wf("      - uses: actions/setup-go@x # v\n        with:\n          cache: true\n")
        found, _ = problems(text, "t.yml", self.DAY)
        assert found and "no `go-version:`" in found[0]

    def test_an_exact_version_passes(self):
        text = self._wf("      - uses: actions/setup-python@x # v\n        with:\n          python-version: \"3.12.16\"\n")
        assert problems(text, "t.yml", self.DAY) == ([], 1)

    def test_rust_stable_is_refused_on_any_day(self):
        # C2 allowed `stable` until 2027-01-31; C3 removed the exception, so it is refused before that day too.
        text = self._wf(
            "      - uses: dtolnay/rust-toolchain@x # stable\n        with:\n          toolchain: stable\n"
            "      - name: Print\n        run: rustc --version && cargo --version\n"
        )
        for day in (datetime.date(2026, 12, 15), self.DAY, self.DAY + datetime.timedelta(days=1)):
            found, _ = problems(text, "t.yml", day)
            assert len(found) == 1 and "toolchain: stable is not an exact" in found[0], day

    def test_rust_without_the_print_step_is_refused(self):
        text = self._wf("      - uses: dtolnay/rust-toolchain@x # v\n        with:\n          toolchain: 1.100.1\n")
        found, _ = problems(text, "t.yml", self.DAY)
        assert found == ["t.yml: Rust 1.100.1 is not followed by a step that prints the installed version"]

    def test_rust_minor_only_and_nightly_are_refused(self):
        for value in ("1.100", "nightly", "stable 2 months ago"):
            text = self._wf(
                f"      - uses: dtolnay/rust-toolchain@x # v\n        with:\n          toolchain: {value}\n"
                "      - run: rustc --version && cargo --version\n"
            )
            found, _ = problems(text, "t.yml", self.DAY)
            assert found and "not an exact" in found[0], value

    def test_an_exact_rust_with_its_print_step_passes(self):
        text = self._wf(
            "      - uses: dtolnay/rust-toolchain@x # v\n        with:\n          toolchain: 1.100.1\n"
            "      - name: Print\n        run: rustc --version && cargo --version\n"
        )
        assert problems(text, "t.yml", self.DAY) == ([], 1)
