# Tool audit: reachability of every tool in `tools/`

`RELEASE_PATTERN.md` operator-hygiene rule 8 says a tool with no `--check` or smoke invocation in CI may have
unreachable code paths. This file is the table behind that rule: every tool in `tools/`, whether it declares a
`--check` mode, which workflow runs it, and whether `scripts/release.sh` runs it in the gate. A dash means none.

How to read the columns:

- **`--check`**: the tool declares a `--check` option (an `argparse` declaration, not a mention in prose).
- **CI**: the workflow file(s) under `.github/workflows/` with a `run:` line that invokes the tool.
- **Gate**: `run_gate()` in `scripts/release.sh` invokes the tool. "yes (N steps)" means N separate gate steps.

The table is written by hand and checked by machine: `tools/check_audit_table.py` derives each column from the tree and
fails the gate and CI when a row disagrees (v1.9.1). If a row and the tree disagree, the tree is right.

## Category A: committed-artifact producers

Tools whose output is a committed file. Rule 8 applies in full: each runs in CI and in the gate.

| Tool | `--check` | CI | Gate |
|------|-----------|----|------|
| `export_sql.py` | `--check` | validate.yml | yes |
| `export_csv.py` | `--check` | validate.yml | yes |
| `export_parquet.py` | `--check` | validate.yml | yes |
| `export_countries_parquet.py` | `--check` | version-and-hygiene.yml | yes |
| `export_aggregated.py` | `--check` | version-and-hygiene.yml | yes |
| `sync_wrappers.py` | `--check` | validate.yml, version-and-hygiene.yml | yes |
| `vendor_iso3166.py` | `--check` | version-and-hygiene.yml | yes |
| `gen_registry_release.py` | `--check` | version-and-hygiene.yml | yes |

`gen_registry_release.py` (2.0.2) writes `registry_release.json`, the release manifest of QLF Sentinel's CC-1: every
published artifact with its size and SHA-256, the registry's counts and the vendored ISO 3166 snapshot. Its `--check`
rebuilds the manifest from the tree with no network, git or clock, and prints the diff when the committed file differs.

## Category B: validators

Tools that read the tree and report. Rule 8 does not require them to have a `--check` mode (they are the check), but a
validator that runs nowhere validates nothing. One exception to "read and report": `check_country_codes.py
--refresh-from <path>` writes the vendored ISO 3166 snapshot; the plain invocation does not.

| Tool | `--check` | CI | Gate |
|------|-----------|----|------|
| `validate.py` | — | validate.yml | yes |
| `check_version_consistency.py` | — | version-and-hygiene.yml | yes |
| `check_mojibake.py` | — | version-and-hygiene.yml | yes |
| `check_line_endings.py` | — | version-and-hygiene.yml | yes |
| `check_snapshot_freshness.py` | — | version-and-hygiene.yml | yes |
| `check_registry_freshness.py` | — | version-and-hygiene.yml | yes |
| `check_country_codes.py` | — | version-and-hygiene.yml | yes (2 steps) |
| `check_readme_drift.py` | — | version-and-hygiene.yml | yes |
| `check_provenance.py` | — | version-and-hygiene.yml | yes |
| `check_verification_doc.py` | — | version-and-hygiene.yml | yes |
| `check_audit_table.py` | — | version-and-hygiene.yml | yes |
| `check_doc_paths.py` | — | version-and-hygiene.yml | yes |
| `check_rules_refs.py` | — | version-and-hygiene.yml | yes |
| `check_amendments.py` | — | monitor-amendments.yml | — |
| `check_consumers_current.py` | — | monitor-amendments.yml | — |
| `check_cross_language.sh` | — | validate.yml | yes |
| `check_sql_dialects.py` | — | validate.yml | — |
| `check_release_claims.py` | — | version-and-hygiene.yml | yes |
| `check_js_lint.sh` | — | validate.yml | yes |
| `check_formatting.sh` | — | validate.yml | yes |

## Category C: enrichment

Tools that edit, or propose edits to, `iso4217.json` (RAW). They are run by hand; the generators in category A are
re-run afterwards.

| Tool | `--check` | CI | Gate |
|------|-----------|----|------|
| `enrich_field.py` | `--check` | version-and-hygiene.yml | yes (4 steps) |
| `fill_iso_withdrawn.py` | `--check` | version-and-hygiene.yml | yes |
| `fill_iso_name.py` | `--check` | version-and-hygiene.yml | yes |
| `update_from_iso.py` | `--check` | — | — |
| `refresh_market_caps.py` | `--check` | — | — |

Category C tools are manual and network-dependent. `update_from_iso.py` and `refresh_market_caps.py` are excluded from CI
and the gate by design, not by omission. `enrich_field.py` is the exception within the category: it runs in both, and so
does `fill_iso_withdrawn.py` (v2.0.0), which writes `iso_withdrawn` and `iso_entries` from the committed List Three facts
fixture, needs no network, and per ADR 0018 must fail the gate on any hand edit; and so does `fill_iso_name.py` (v2.0.0 B),
which writes `iso_name` from the committed List One and List Three facts fixtures on the same terms.

## Outside the three categories

| Tool | `--check` | CI | Gate |
|------|-----------|----|------|
| `cadence.py` | — | — | — |
| `http_retry.py` | — | — | — |
| `parse_source.py` | — | — | — |
| `six_facts.py` | `--check` | — | — |
| `sourcing_progress.py` | `--check` | — | — |

`http_retry.py` (2.0.2) is a module, not a command: the retry policy of the ISO 3166 source fetch (429, 5xx, timeouts
and connection errors retried with backoff and jitter within about two minutes; a 404 at once). `vendor_iso3166.py`
imports it, so it runs wherever that tool's `--check` does.
`cadence.py` (2.0.1) is a module, not a command: the review_by rule of QLF Sentinel's CC-2, ported from ISO 3166.
`vendor_iso3166.py` imports it to write review_by, and `tests/test_snapshot_meta.py` to check it, so it runs wherever
they do.
`parse_source.py` is the source-table classifier, run by hand; unlike the category C tools, no decision records why it
runs nowhere. `six_facts.py` (v1.9.7) derives `tests/fixtures/six_list_one_facts.json` from a downloaded copy of SIX's
List One XML, which is not committed, so neither CI nor the gate can run it; the fixture it writes is what both check,
through `tests/test_six_list_one_parity.py`.
`sourcing_progress.py` (2.0.0 R1, owner decision D3) writes the README's sourcing counters from `iso4217.json`; no
workflow and no gate step names it, because `check_readme_drift.py` (CI and gate) imports it and runs the same
comparison as its `--check` (the drift check's `progress` step).

## Gaps in this table as of v1.8.4

Producers and enrichment tools missing from CI or the gate (rule 8 scope):

- `update_from_iso.py`: not in CI and not in the gate (by design; see the note under category C)
- `refresh_market_caps.py`: not in CI and not in the gate (by design; see the note under category C)

Validators missing from CI or the gate:

- `check_amendments.py`: not in the gate
- `check_consumers_current.py`: not in the gate (2.0.2): it reads the consumers' repositories on GitHub, weekly in the
  `consumers-current` job of monitor-amendments.yml; a consumer's lag is advisory (QLF Sentinel CC-5)
- `check_sql_dialects.py`: not in the gate (v2.0.0): it needs PostgreSQL and MySQL servers, which the `check-sql-dialects`
  job of validate.yml starts; its SQLite leg runs in the gate through `tests/test_exports_cross_format.py`
- `check_cross_language.sh`: not in CI (in CI since v1.9.7: the `cross-language` job of validate.yml)
- `check_release_claims.py`: in CI (the Windows job of version-and-hygiene.yml); since v2.0.0 a released version's claims
  are checked at its tag, so later trees do not turn that job red

Tools outside the three categories missing from CI or the gate:

- `parse_source.py`: not in CI and not in the gate

These are recorded, not fixed: v1.8.4 documents reachability, it does not change which tools run where.
