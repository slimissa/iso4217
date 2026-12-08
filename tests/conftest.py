"""pytest options for the suite. --fail-on-skip was added in v1.7.14 (RELEASE_PATTERN.md, hygiene rule 7).

Offline runs (2.0.0 C0, D7). No test needs the network: the ISO 3166 snapshot is checked with
`vendor_iso3166.py --check --offline`, and every fetch a test exercises goes through a stand-in for urlopen.
The toolchains are the exception: the Rust mutants build the wrapper with crates from crates.io. CI runs online.
With ISO4217_OFFLINE=1 the suite tells cargo, go and npm to use their local caches only (OFFLINE_TOOLCHAIN_ENV);
a cold cargo cache then fails with cargo's own "--offline was specified" message, never a skip. Warm it once
online with `cargo fetch --manifest-path wrappers/rust/Cargo.toml`.
"""

import os

import pytest

OFFLINE_ENV = "ISO4217_OFFLINE"
OFFLINE_TOOLCHAIN_ENV = {
    "CARGO_NET_OFFLINE": "true",
    "GOPROXY": "off",
    "GOTOOLCHAIN": "local",
    "npm_config_offline": "true",
}


def pytest_configure(config):
    if os.environ.get(OFFLINE_ENV) == "1":
        for key, value in OFFLINE_TOOLCHAIN_ENV.items():
            os.environ.setdefault(key, value)


def pytest_addoption(parser):
    parser.addoption(
        "--fail-on-skip",
        action="store_true",
        default=False,
        help=(
            "exit non-zero if any test was skipped; a skipped test verifies "
            "nothing (CI and the release gate pass this; the allowed number is 0)"
        ),
    )


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if not session.config.getoption("--fail-on-skip"):
        return
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    skipped = reporter.stats.get("skipped", []) if reporter is not None else []
    if not skipped:
        return

    reporter.write_sep("=", "fail-on-skip")
    reporter.write_line(
        f"FAIL-ON-SKIP: {len(skipped)} test(s) were skipped; a skipped test "
        "verified nothing. Install the missing dependency or remove the skip."
    )
    for report in skipped[:50]:
        longrepr = report.longrepr
        reason = longrepr[2] if isinstance(longrepr, tuple) and len(longrepr) == 3 else str(longrepr)
        reporter.write_line(f"  {report.nodeid}: {reason}")
    if len(skipped) > 50:
        reporter.write_line(f"  ... and {len(skipped) - 50} more")

    # Keep any other non-zero status (failures, usage errors); only a clean
    # run is turned into a failure.
    if int(session.exitstatus) == 0:
        session.exitstatus = 1
