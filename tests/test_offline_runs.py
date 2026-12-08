"""
An offline run of the suite (2.0.0 C0, D7).

On 2026-12-07 a mutant control that downloaded iso3166.json failed on the maintainer's machine during a DNS outage. The
suite now needs no network of its own (tests/test_vendor_iso3166.py pins the snapshot check), and ISO4217_OFFLINE=1
points the toolchains the mutants build with at their local caches (tests/conftest.py). CI runs online.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import conftest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_the_offline_toolchain_settings():
    assert conftest.OFFLINE_ENV == "ISO4217_OFFLINE"
    assert conftest.OFFLINE_TOOLCHAIN_ENV == {
        "CARGO_NET_OFFLINE": "true",
        "GOPROXY": "off",
        "GOTOOLCHAIN": "local",
        "npm_config_offline": "true",
    }


def test_probe_the_environment_of_this_run():
    # Run by the next test in a child pytest; in an ordinary run it asserts only what an offline run would set.
    if os.environ.get("ISO4217_OFFLINE") == "1":
        for key, value in conftest.OFFLINE_TOOLCHAIN_ENV.items():
            assert os.environ.get(key) == value, key


def test_an_offline_run_hands_the_settings_to_every_subprocess():
    env = {k: v for k, v in os.environ.items() if k not in conftest.OFFLINE_TOOLCHAIN_ENV}
    env["ISO4217_OFFLINE"] = "1"
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_offline_runs.py",
         "-k", "probe_the_environment"],
        cwd=PROJECT_ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stdout[-1500:] + done.stderr[-800:]
    assert "1 passed" in done.stdout


def test_without_the_switch_nothing_is_forced_offline():
    env = {k: v for k, v in os.environ.items() if k not in conftest.OFFLINE_TOOLCHAIN_ENV and k != "ISO4217_OFFLINE"}
    code = ("import os, sys; sys.path.insert(0, 'tests'); import conftest; conftest.pytest_configure(None); "
            "print(os.environ.get('CARGO_NET_OFFLINE'))")
    done = subprocess.run([sys.executable, "-c", code], cwd=PROJECT_ROOT, env=env, capture_output=True, text=True,
                          timeout=60)
    assert done.stdout.strip() == "None", done.stdout + done.stderr
