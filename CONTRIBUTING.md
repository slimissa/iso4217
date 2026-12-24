# Contributing to the ISO 4217 Currency Registry

Thank you for helping keep this registry accurate, complete, and useful. This document explains how to contribute — whether you're fixing a typo, adding a currency, porting a wrapper to a new language, or improving the tooling.

---

## Code of Conduct

- Be respectful. Assume good faith.
- Cite your sources. Every currency data change must reference an authoritative source.
- One logical change per pull request. Don't bundle a currency correction with a wrapper rewrite.
- Keep discussions focused on data accuracy and code quality.

---

## What to Contribute

### 1. Currency Data (`iso4217.json`)

**Corrections to existing currencies:**

If you find incorrect data — wrong minor units, missing countries, incorrect peg rates — open an issue with the title `Correction: USD minor_units` and provide:

- The exact field(s) that need changing
- The correct value(s)
- A link to an official source, one the repository checks against (2.0.0: `source.verified_against` and
  [docs/PROVENANCE.md](./docs/PROVENANCE.md) list them):
  - SIX ISO 4217 List One (active codes: numeric, minor unit, fund status, ISO's name)
  - SIX ISO 4217 List Three (withdrawn codes: ISO's month and name)
  - The SIX ISO 4217 amendment (PDF) that made the change
  - For a last legal-tender day (`legal_tender_end`) or a withdrawn minor unit (`minor_units_source`): the issuer's
    own document, a central bank or an official gazette. Never iso.org

**Adding new active currencies:**

Active ISO 4217 currencies must be listed in the current ISO 4217 standard. Provide the ISO amendment number or official source confirming the addition.

**Adding withdrawn currencies:**

Withdrawn currencies must have been valid ISO 4217 codes. Include:
- `legal_tender_end` and `legal_tender_end_source`: the last legal-tender day and the issuer document that states it, or
  both null with a `recheck_date` (`withdrawn_date`, its alias, was removed in 2.0.0)
- `replaced_by`: The ISO 4217 code of the replacement
- `conversion_rate`: The official conversion rate (units of old currency per 1 unit of replacement)
- `legal_tender_applicable` (since 2.0.0 C4): `false` only for a code that was never notes or coins (a funds code,
  an account, a unit of account), with `legal_tender_end` null and `legal_tender_end_source` the quoted text that
  shows what it is (ADR 0018, amendment of 2026-12-15, decision A); `true` otherwise
- `succession` (since 2.0.0 C6): `"renaming"` only with a text that shows the same currency under a new code and no
  exchange of notes and coins (then `replaced_by`, `conversion_rate` 1 with its source, `legal_tender_end` null,
  `legal_tender_end_source` that text, and a dated "Renamed (2.0.0 C6):" passage); `"replacement"` (a change of monetary unit
  at a ratio, whether the old notes and coins were exchanged or carried on at the new value) only where the note quotes
  the text that fixes the ratio (`conversion_rate_source`); null otherwise, never `"replacement"` by default (ADR 0018,
  amendments of 2026-12-21, decision D2, and 2026-12-22, decision P2)
- `conversion_rate_source` (since 2.0.0 C3): the URL of the text that fixes that rate (EUR-Lex for an EU regulation,
  else the gazette or the central bank), quoted in the note's dated "Conversion rate (" passage; null where the rate
  is null, or with a `recheck_date` while no text is quoted (ADR 0018, amendment of 2026-12-15)

**Adding non-ISO currencies:**

Non-ISO currencies are accepted under these guidelines:

| Category | Inclusion Threshold | Required Fields |
|----------|-------------------|-----------------|
| Cryptocurrencies | Top 10 by market cap (CoinGecko) | `type: "cryptocurrency"`, `market_cap_rank`, `introduced`, `is_independent`, `note` |
| Stablecoins | Top 10 by market cap | `type: "stablecoin"`, `pegged_to`, `peg_mechanism`, `is_independent`, `note` |
| Special purpose | IMF units, offshore variants | `type` explaining the category, `iso_status`, `note` explaining ISO relationship |

All non-ISO currencies must have a `note` field clearly stating they are not ISO 4217 codes.

### 2. Schema (`schema.json`)

Schema changes must be backward-compatible. Adding new optional fields is fine. Removing or renaming required fields requires a major version bump and coordination across all wrappers. Discuss schema changes in an issue before submitting a PR.

### 3. Wrappers (Python, JavaScript, Rust, Go)

**Bug fixes and performance improvements** to existing wrappers are welcome. Each wrapper's API is idiomatic to its language but must maintain behavioral consistency with the other wrappers. All wrappers must pass the cross-language consistency tests in `tests/cross_language_consistency.json`.

**New language wrappers** are encouraged. A new wrapper must:

1. Load `iso4217.json` (embedded at compile time preferred, file discovery at runtime acceptable)
2. Implement the full API surface: `Currency` with all properties, `CurrencyRegistry` with all lookup/filter/summary methods
3. Pass all assertions in `tests/cross_language_consistency.json`
4. Include a `README.md` following the same structure as existing wrappers
5. Include comprehensive tests

Open an issue with the title `New wrapper: [Language]` before starting work to coordinate and avoid duplication.

### 4. Command-Line Interface (`wrappers/python/iso4217_cli.py`)

The CLI is a presentation layer over the Python wrapper. It must never re-implement query logic — every lookup and filter delegates to `CurrencyRegistry`. If you add a filter to the CLI, add the corresponding method to the wrapper first, and cross-check the two in `wrappers/python/tests/test_cli.py`.

Changes to the CLI are welcome under these constraints:

1. Every subcommand's `--help` must continue to show a worked example and the four-line exit-code table.
2. Machine output modes (`--json`, `--jsonl`, `--tsv`, `--csv`, `--raw`) must remain mutually exclusive; passing two is a usage error (exit 2).
3. No ANSI escapes may leak into piped output or machine modes. Tests assert on the absence of `\x1b[` — do not weaken this.
4. The four exit codes are part of the public contract:
   - **0** — success
   - **1** — code not found in the registry
   - **2** — usage error (bad flag, missing argument, mutually exclusive flags)
   - **3** — data error (registry file missing or invalid)
5. Adding a new subcommand requires a matching test class, an `_add_epilog` call for its `--help`, and an entry in `SUBCOMMANDS`.

### 5. Export Generators (`tools/export_sql.py`, `tools/export_csv.py`)

The export generators are the mechanism by which the JSON registry becomes usable in databases and spreadsheets. Both follow identical discipline:

- **Deterministic** — the same registry produces byte-identical output on every run. Nothing derived from the wall clock, the filesystem, or the environment may appear in the output.
- **Committed artifacts** — the four SQL files and the four CSV/TSV files live in the repo root, and CI verifies they match what the generator would produce. `--check` mode is the enforcement mechanism.
- **Atomic writes** — output is written to a temporary sibling and renamed into place. A crash mid-write never leaves partial output.
- **Aligned exit codes** — 0 success; 1 mismatch; 2 fatal error; 3 missing files.

Any change to a generator must keep `--check` passing against the committed files. If a change alters the output format, regenerate the artifacts in the same commit and explain the diff in the PR description.

### 6. Tools (`tools/validate.py`, `tools/sync_wrappers.py`, `tools/refresh_market_caps.py`, `tools/check_amendments.py`, `tools/update_from_iso.py`, `tools/parse_source.py`)

Improvements to any of the tools are welcome. The validation tool in particular should catch every class of data error before it reaches users. New validation rules must:

1. Be documented in `tools/validate.py`'s module docstring
2. Have a corresponding test in `tests/test_validate_schema.py`
3. Fire on a synthetic failure fixture, not just on the current registry

### 7. Documentation

Fixes to READMEs, API reference corrections, additional examples, and typo fixes are always appreciated. The project's README is a contract: if it says a command produces a specific output, that command must produce that output on the current registry.

---

## Development Setup

```bash
git clone https://github.com/slimissa/iso4217.git
cd "iso4217 registry"

# Python tooling — a virtual environment is required on Debian/Ubuntu
# and recommended everywhere (PEP 668 refuses system-wide pip installs).
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip

# Install the wrapper editable, with its dev extras
pip install -e "wrappers/python[dev]"

# The dev extras include: pytest, pytest-cov, mypy, jsonschema
# After this, the `iso4217` command is available on your PATH.

# JavaScript wrapper
cd wrappers/javascript
npm install
cd ../..

# Rust wrapper
cd wrappers/rust
cargo build
cd ../..

# Go wrapper
cd wrappers/go
go build ./...
cd ../..
```

---

## Making Changes

### For Data Changes (`iso4217.json`)

Every derived artifact must be regenerated in the same commit. CI rejects PRs where any derived file is stale — the three `check-*` export jobs run in parallel and all must pass before the slower wrapper matrix starts.

1. Edit `iso4217.json`
2. Run `python3 tools/validate.py` — must pass with 0 errors
3. Regenerate every derived artifact:
   ```bash
   python3 tools/export_sql.py                # four SQL files
   python3 tools/export_csv.py                # four CSV/TSV files
   python3 tools/export_parquet.py            # one Parquet file
   python3 tools/export_countries_parquet.py  # one Parquet file (country rows)
   python3 tools/export_aggregated.py         # three Parquet files
   python3 tools/sync_wrappers.py             # Go and Rust embedded copies
   ```
   Run them in this order: `export_aggregated.py` reads `iso4217.parquet` and `iso4217.countries.parquet`, so it must run after both. This is the order `scripts/release.sh` uses.
   `sync_wrappers.py` copies the root `iso4217.json` into `wrappers/go/iso4217.json` and `wrappers/rust/iso4217.json`, which are compiled into those wrappers at build time (`go:embed`, `include_str!`) and do **not** update on their own. Skipping this step leaves Go and Rust silently running against stale data. CI will fail the build if these copies aren't in sync with root, but running it locally first saves you a failed PR.
4. Run the full test suite:
   ```bash
   python3 -m pytest tests/ wrappers/python/tests/ -q --fail-on-skip
   ```
   Every test must pass and none may be skipped (a skipped test verified nothing). The suite's size is not written here: pytest prints it, and a number in a document goes stale with the next test (this one said 768 from v1.5.0 to v1.9.6).
   No test needs the network. Without it, prefix the run with `ISO4217_OFFLINE=1`: cargo, go and npm then use their local caches (`tests/conftest.py`). The Rust mutants need crates already fetched once (`cargo fetch --manifest-path wrappers/rust/Cargo.toml`); with a cold cache they fail with cargo's own message. CI runs online.
5. Confirm the CLI resolves against the updated registry:
   ```bash
   pytest wrappers/python/tests/test_cli.py -q
   ```
6. Update `CHANGELOG.md` under `[Unreleased]`
7. If applying an ISO amendment, move all five fields together: `meta.amendment`, `meta.amendment_date`, `source.last_amendment_applied`, `source.last_amendment_date` (the date printed on the amendment's PDF, not an effective date) and `source.last_verified` (the UTC date you last read the PDF)
8. Commit `iso4217.json`, the eight flat-file artifacts (`iso4217.sql`, `iso4217.postgresql.sql`, `iso4217.mysql.sql`, `iso4217.sqlite.sql`, `iso4217.csv`, `iso4217.excel.csv`, `iso4217.european.csv`, `iso4217.tsv`), and the regenerated `wrappers/go/iso4217.json` and `wrappers/rust/iso4217.json` in the same commit
9. Commit with a descriptive message: `Add AFN, ALL, AMD to active currencies (ISO amendment 179)`

Any tool that writes to `iso4217.json` must be listed in the write-capable tools table in `docs/LAYERS.md`. Adding a new write path without adding it to that table is a review blocker.

### For Wrapper Changes

1. Make your changes to the wrapper code
2. Run the wrapper's test suite
3. Run the cross-language consistency tests: `python3 -m pytest tests/test_wrappers.py -v`
4. Update the wrapper's README if the API surface changed
5. If the change affects all wrappers (new API method, changed behavior), open an issue to coordinate updates across languages
6. If the change affects the Python wrapper's `Currency` class, run `pytest wrappers/python/tests/test_cli.py -q` to confirm the CLI still resolves — the CLI is a thin presentation layer over the wrapper, and a wrapper regression will surface there first

### For CLI Changes

1. Make your changes to `wrappers/python/iso4217_cli.py`
2. Run the CLI test suite: `pytest wrappers/python/tests/test_cli.py -q`
3. Verify the four smoke tests from the CI job pass locally:
   ```bash
   iso4217 lookup USD --json | python3 -c "import sys, json; d = json.load(sys.stdin); assert d['code'] == 'USD', d"
   iso4217 validate USD XYZ; [ $? -eq 1 ] && echo "exit 1 OK"
   iso4217 list --pegged-to USD --raw code | wc -l
   ```
4. If you added a subcommand, update `SUBCOMMANDS`, add an `_add_epilog` call for its `--help`, add a test class in `test_cli.py`, and update the README's Command-line interface section
5. If you added an output mode, update `_add_output_flags` and add an assertion to `TestOutputFormats::test_mutually_exclusive_flags_exit_2`

### For Export Generator Changes

1. Make your changes to `tools/export_sql.py` or `tools/export_csv.py`
2. Run the generator's test suite: `pytest tests/test_export_sql.py -q` or `pytest tests/test_export_csv.py -q`
3. Regenerate the corresponding artifacts and confirm `--check` passes:
   ```bash
   python3 tools/export_sql.py && python3 tools/export_sql.py --check
   python3 tools/export_csv.py && python3 tools/export_csv.py --check
   ```
4. If the change alters the output format, update the generator's module docstring, the `DIALECT_FILES` / `DIALECT_LABELS` constants if applicable, and any related tests
5. Commit the generator, its tests, and the regenerated artifacts together

### For Tooling Changes

1. Make your changes
2. Run the full test suite: `python3 -m pytest tests/ wrappers/python/tests/ -q`
3. Run the validator on the registry: `python3 tools/validate.py`
4. Add tests for new functionality

---

## Pull Request Process

1. Fork the repository
2. Create a feature branch: `git checkout -b correction/usd-minor-units`
3. Make your changes
4. Run every gate before submitting:
   ```bash
   # Validator — 0 errors expected
   python3 tools/validate.py

   # Full test suite
   python3 -m pytest tests/ wrappers/python/tests/ -q

   # Export drift checks
   python3 tools/export_sql.py --check
   python3 tools/export_csv.py --check
   ```
   **PRs with failing tests, stale export artifacts, or `wrappers/go/iso4217.json` / `wrappers/rust/iso4217.json` out of sync with root will not be reviewed.**
5. Update `CHANGELOG.md` under `[Unreleased]`
6. Submit a PR with a clear description:
   - What changed
   - Why it changed (link to source/issue)
   - How you verified the change (test output, validation output)
   - If the change touches `iso4217.json`, list every regenerated artifact in the PR description

---

## Commit Messages

Use descriptive, imperative-mood commit messages:

```
Add BGN to active currencies with EUR peg
Fix KWD minor_units from 2 to 3
Correct DEM conversion rate to match irrevocable EUR fixing rate
Add missing issuing country for CHF
Fix Python wrapper format() thousands separator for 0-decimal currencies
Add --registry flag to iso4217 CLI
Fix CLI --raw flag placement in argv normalization
Regenerate SQL and CSV exports after adding AFN
```

Conventional Commit prefixes (`feat:`, `fix:`, `ci:`, `test:`, `docs:`, `chore:`) are used in the repository's history for the larger changes but are not required. What matters is that the message is clear, imperative, and specific enough to be found later by `git log --grep`.

---

## Versioning

This project follows [Semantic Versioning](https://semver.org/):

| Change | Version Bump |
|--------|-------------|
| Breaking schema changes (removed/renamed required fields) | Major (`1.0.0` → `2.0.0`) |
| New currencies added or new optional fields | Minor (`1.0.0` → `1.1.0`) |
| Data corrections (no structural changes) | Patch (`1.0.0` → `1.0.1`) |
| An ISO amendment that changes which currencies are active (a code added, or moved from active to withdrawn) | Minor (`1.7.0` → `1.8.0`), not Patch: a consumer looking a code up in `active` sees it change. An amendment that only corrects an attribute of a currency that stays active is a data correction (Patch). |
| New export format (SQL, CSV, CLI, or a new dialect) | Minor for the registry |
| Wrapper bug fixes | Patch for that wrapper |
| New wrapper language | Minor for the project |
| CLI-only change (new subcommand, new output mode) | Minor for the Python package |

The **registry data version** is in `iso4217.json` → `meta.version`. Each **wrapper's version** is independent and lives in its own package manifest (`wrappers/python/setup.py`, `wrappers/javascript/package.json`, `wrappers/rust/Cargo.toml`, `wrappers/go/go.mod`). A wrapper-only release does not require a registry bump and vice versa — the two versions track different things.

As of v1.8.4: registry is `1.8.4`, Python package is `1.8.4`.

---

## Review Priorities

When reviewing PRs, maintainers will check, in order:

1. **Data accuracy** — is every currency fact backed by an authoritative source?
2. **Schema compliance** — does `iso4217.json` validate against `schema.json`?
3. **Test coverage** — does the whole suite pass with `--fail-on-skip`? Are new tests added for new functionality?
4. **Cross-wrapper consistency** — does the change maintain API parity across wrappers?
5. **Export drift** — do `export_sql.py --check` and `export_csv.py --check` both exit 0?
6. **CLI behavior** — do all 171 CLI tests pass? Do the three CI smoke tests pass locally?
7. **Documentation** — is `CHANGELOG.md` updated? Is the README accurate if the public surface changed?

A PR that touches `iso4217.json` but doesn't regenerate the eight flat-file artifacts will fail CI at the `check-sql-export`, `check-csv-export`, or `check-cli` job. A PR that touches the Python wrapper but doesn't update the CLI's behavior when relevant will fail at `check-cli`. These gates exist so a maintainer can review the logic without also having to verify that nothing else broke.

---

## Toolchain pins

Every toolchain in the three workflow files is pinned to an exact version (2.0.0): Python `3.12.16` (Linux) and `3.12.10` (Windows: the newest 3.12 that
actions/python-versions builds for win32-x64; 3.12.11 and later are source-only), Node `20.20.2`, Go `1.27.5`,
Rust `1.100.1` (the `toolchain` input of dtolnay/rust-toolchain), the versions the last green runs installed. Both jobs
that install Rust then run `rustc --version && cargo --version`, so each log shows the pin took effect. A spec such as
`'3.12'` or `'20'` resolves to the newest release on the day CI runs, so CI would change without a commit. `tests/test_ci_toolchain_pins.py` fails on any
version that is not `x.y.z`.

**A pin must exist for every OS its job runs on.** Check the setup action's version manifest for each `runs-on` before
pinning: CPython 3.12.16 has no win32-x64 build, which is why the Windows jobs pin 3.12.10.

**A pinned commit must stay on a branch or tag.** A SHA pin is only as durable as the ref that keeps it: GitHub may
collect a commit no branch or tag contains. dtolnay/rust-toolchain publishes no release tags, and its `stable` branch was
force-moved off the commit pinned in 2.0.0 C3 (686976e); since 2.0.0 C11 both Rust steps pin d915a31, the head of
`master` on 2026-12-23, and keep `toolchain: 1.100.1` (action.yml at d915a31: `toolchain`, `required: true`).
`tests/test_ci_supply_chain.py` (`EXPECTED_BRANCH`) records the branch each third-party SHA is expected on and fails if a
step leaves it; it reads no network, so re-check by hand before bumping, and after any report that a branch moved:

```
gh api repos/dtolnay/rust-toolchain/branches/master --jq .commit.sha
gh api repos/dtolnay/rust-toolchain/branches/stable --jq .commit.sha
gh api repos/dtolnay/rust-toolchain/compare/686976e191b89faba57d3206551f0f330d8cb249...stable --jq '.status, .behind_by'
gh api repos/dtolnay/rust-toolchain/compare/d915a31d3cb64096b97269d1c7dd6373c82e7d31...master --jq '.status, .behind_by'
```

The pinned SHA must be `identical` to, or `behind` (an ancestor of), the branch the record names. On 2026-12-23 the
first printed d915a31d3cb64096b97269d1c7dd6373c82e7d31, the second e3de266d830a87de7ef0d2a8fd0427848d6e58f1, and the
third `diverged`, `1`.

**Go needs no `check-latest`.** `go-version: '1.27.5'` names one patch release, so actions/setup-go cannot fall back to an
older patch release from the runner's tool cache; iso10383's advice to add `check-latest: true` applies to a minor-only
spec such as `'1.27'`, which this repository refuses.

**Applying a security fix to a toolchain** (for example a Go advisory that govulncheck reports in the standard library):
one commit that bumps the pin, in every workflow file that names it, and nothing else, as ac9b82d did for
GO-2026-7038 (Go 1.27.4 → 1.27.5). Its message names the advisory. Do not widen a pin back to a minor version to pick up
the fix.

---

## The CI Job Map

Six top-level jobs run on every push and PR. Understanding what each one protects makes it obvious when a change needs more than a code edit:

| Job | What it protects | What makes it fail |
|-----|------------------|---------------------|
| `check-wrapper-sync` | Go and Rust wrappers running against stale data | Editing root `iso4217.json` without running `sync_wrappers.py` |
| `check-sql-export` | The four committed SQL files staying in sync with the registry | Editing `iso4217.json` without running `export_sql.py` |
| `check-csv-export` | The four committed CSV/TSV files staying in sync with the registry | Editing `iso4217.json` without running `export_csv.py` |
| `check-cli` | The CLI resolving correctly against the installed wrapper | A wrapper regression, a broken `setup.py` entry point, or a CLI test failure |
| `validate-json` | The registry's structural and business-logic integrity | Any validation error from `tools/validate.py` or a pytest failure |
| `validate-wrappers` (×4) | Cross-language API parity | Any wrapper diverging from the cross-language consistency vectors |

The first four jobs run in parallel. All four must pass before `validate-json` and `validate-wrappers` start.

---

## Getting Help

- **Questions?** Open an issue with the `question` label
- **Not sure if something is correct?** Open an issue with the `discussion` label
- **Found a bug but can't fix it?** Open an issue with the `bug` label and as much detail as possible
- **Not sure whether a change belongs in the registry, a wrapper, a generator, or the CLI?** Open an issue first — it's cheaper than a rejected PR

---

## License

By contributing, you agree that your contributions will be licensed under the Apache 2.0 License, the same as this project. All currency data in this registry is factual information and not subject to copyright, but the compilation, schema, tooling, and wrappers are licensed works.