# Changelog

All notable changes to the ISO 4217 Currency Registry will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---
## [2.0.3] — 2026-12-28

Data session D1: the eleven records due 2027-06-30 (retry-source and mirror-only) re-checked against the documents the
owner saved on 2026-12-28, VED's classification re-checked, and the Python wrapper's dev extra aligned with CI. One last
day and three rates are sourced; no schema, export layout or wrapper code changes. Consumers: the values iso3166,
corporate-actions, fin-conventions and settlement-calendar read (`tools/consumers.json`) do not change.

- **MLF's last day is 1984-05-31** (the BCEAO's communiqué of 1984, reproduced in its history of the UMOA, Tome II,
  p. 551: the Mali franc demonetised "pour compter du 1er juin 1984"), and its rate, 2 Mali francs to 1 franc CFA, is
  sourced from the same communiqué. GWP's rate, 65 pesos to 1 franc CFA, is sourced from the same book, p. 559; no
  BCEAO text names the peso's last day. Both are `succession` "replacement".
- **DDM keeps two readings and a null day.** Drucksache 11/7171, the bill that approved the Staatsvertrag, prints
  Anlage I, Article 1: the Deutsche Mark sole legal tender from 1 July 1990, and the GDR's 1 to 50 Pfennig coins legal
  tender until federal coins replace them. The Drucksache is not the Bundesgesetzblatt, so the record still waits for
  BGBl. 1990 II S. 537.
- **ECS's rate is sourced**: the Congreso Nacional's certified copy of the Ley para la Transformación Económica del
  Ecuador, Artículo 1, 25,000 sucres for each dollar; `succession` "replacement". The law names no last day of legal
  tender (its 180 days are an exchange window).
- **Seven logged rechecks.** CSK's Česká národní banka article and ILP's Bank of Israel page were read in full (ILP's
  rate no longer rests on fragments); BOP, MGF, BYB, SUR and ZRN were re-checked against attempts that failed or found
  only mirrors, each recorded in `docs/sourcing-log.md` with its date, URL and result. No value changed.
- **`recheck_date` after a retry** (owner decision D2, ADR 0018 amendment of 2026-12-28): a record re-checked with a
  dated attempt carries a "Recheck (2.0.3 D1):" passage, and its retry-source and mirror-only categories wait until
  2027-12-31. `tools/validate.py` reads the date table from the passage's tag. No record is due 2027-06-30 any more:
  7 are due 2027-12-31 and 119 2028-06-30.
- **VED stays `indexation`** (owner decision D3): ISO 4217 amendment 170 says VED is introduced "for any internal needs
  during the redenomination process, but is not replacing VES"; no other class of ADR 0003 fits better. Its note now
  quotes the amendment.
- **The Python wrapper's dev extra** (owner decision D4) requires pytest>=9.2.0,<10, the CI floor since 2.0.1, and
  pytest-cov>=6.2.0,<8, the first release whose changelog addresses pytest 8.4 and later. A `pip install -e
  "wrappers/python[dev]"` no longer downgrades pytest.

## [2.0.2] — 2026-12-28

QLF Sentinel onboarding: a release now says what it contains (the release manifest, client contract CC-1) and the
registry says who reads it (the consumers, CC-5); plus one CI robustness fix. No registry data, schema, export or
wrapper code changes. The data work the 2.0.1 entry moved to 2.0.2 (the 11 retry-source and mirror-only records, VED's
classification, the `wrappers/python` dev extra's `pytest<9`) moves to the next release.

- **The ISO 3166 source fetch retries with backoff.** CI run 52147074836 failed on three 503 "Backend.max_conn reached"
  answers in 4 seconds. `tools/http_retry.py` retries 429, every 5xx, timeouts and connection errors: six attempts,
  exponential backoff with jitter, `Retry-After` honoured, about two minutes in all, each attempt logged. A 404, and any
  other 4xx, is not retried. `vendor_iso3166.py` keeps its exit codes: 3 when the source cannot be reached, 2 when the
  tag is not there, 1 when the snapshot differs. The comparison stays on every push (the owner's decision).
- **`registry_release.json`, the release manifest (CC-1).** `tools/gen_registry_release.py`, ported from ISO 3166
  v1.15.10 and checked against ISO 10383 v1.1.9, writes the registry, the version, the 19 published artifacts with their
  size and SHA-256, the registry's counts (active, withdrawn, historical_non_iso, non_iso by group), the gate and claim
  counts, and the vendored ISO 3166 snapshot read from its meta file. It is deterministic (no clock, network or git) and
  checked against `registry_release.schema.json`; `--check` runs on every push (a new version-and-hygiene.yml job) and
  in the release gate, and prints the diff when the committed file differs. The gate counts 34 steps.
- **The release manifest is regenerated and gated by `scripts/release.sh`**: written after the other artifacts, checked
  with `gen_registry_release.py --check --release`, and its `released_at` stamped in the verification-doc commit.
  RELEASE_PATTERN.md and CONTRIBUTING.md name it among the outputs.
- **`tools/consumers.json`, who reads iso4217 (CC-5).** ISO 3166, Corporate Actions, Financial Conventions and
  Settlement Calendar vendor a copy of `iso4217.json`, full or derived; each one's `fields_read` is taken from its own
  code and resolves in `schema.json`. `tools/check_consumers_current.py`, ported from ISO 3166 v1.15.10, reports how far
  behind each copy is, weekly in monitor-amendments.yml and never on push.

## [2.0.1] — 2026-12-27

CI maintenance after 2.0.0, and the ISO 3166 snapshot's vendoring metadata brought to QLF Sentinel's client contract
CC-2. No registry data, schema, export or wrapper code changes. The data work first planned after 2.0.0 (the 11
retry-source and mirror-only records, VED's classification, the `wrappers/python` dev extra's `pytest<9`) moves to
2.0.2.

- **Node 26.15.1 in CI** (was 20.20.2, past its end of life on 2026-04-30): the newest 26.x Node.js marks LTS
  ('Lithium', end of life 2029-04-30), pinned exactly in `validate.yml`, `tests/test_ci_toolchain_pins.py` and
  CONTRIBUTING.md. `wrappers/javascript/package.json` keeps `"engines": ">=12.0.0"`, the floor for the package's users.
- **Dependabot's action updates of 2026-12-21**: actions/setup-python v7.1.0, actions/setup-node v7.2.0,
  actions/setup-go v7.1.0, Swatinem/rust-cache v2.9.3, taiki-e/install-action v2.91.7 (v2.91.3 in that group, v2.91.7 in
  Dependabot's next run, PR 16), each SHA the commit of its tag. dtolnay/rust-toolchain stays at d915a31 (master) with
  Rust 1.100.1.
- **CI floors raised** in `requirements-ci.txt`: build >=1.6.1, pandas >=3.1.0, pytest >=9.2.0, wheel >=0.48.0 (no upper
  bound moves).
- **duckdb 1.5.6 -> 2.0.0 in CI** (Dependabot, 2026-10-26). duckdb is used only by the stores-200 demo
  (`examples/stores-200/analyze.py`) and its test, `tests/test_stores_200.py`; no export tool, wrapper or workflow
  imports it (the Parquet exports are written with pyarrow). The demo test's exact figures hold under 2.0.0, so the
  pin moves and stays exact.
- **One cadence rule, the ecosystem's** (QLF Sentinel CC-2). `tools/cadence.py` is the review_by rule, copied
  verbatim from slimissa/iso3166 v1.15.10, which ported it from iso10383 v1.1.9: `refresh_cadence` is monthly, quarterly
  or yearly, and `review_by` = `vendored_at` + 1 cadence period, same day, clamped to the target month's last day.
  `tools/vendor_iso3166.py` writes source, source_version and vendored_at both at the top level of
  `tools/iso3166_snapshot.meta.json` and in its `meta` object, from one value each, and writes `review_by` by the rule.
  A missing cadence, or one outside the vocabulary, is now an error (exit 2), not a silent `"rare"`; a first vendoring
  names one with `--refresh-cadence`. `tests/test_snapshot_meta.py` checks the contract on the committed files, with
  seven mutants, all killed.
- **The ISO 3166 snapshot is v1.15.10** (was v1.14.1), re-vendored byte for byte, with `refresh_cadence` "yearly" (was
  "rare") and `review_by` one year after the vendoring day. The fields this repository reads (status section, region,
  subregion, currency_codes) are the same in both releases, so `currencies_by_region.parquet` and the country-currency
  check are unchanged.

---
## [2.0.0] — 2026-12-25

2.0.0 breaks the 1.9.x data contract once, here, so that every date says where it comes from or says that it does
not know. ADR 0018 splits a withdrawn currency's `withdrawn_date` into ISO's month (`iso_withdrawn`, copied from SIX's List
Three) and the issuer's last legal-tender day (`legal_tender_end`, sourced or null, with a `recheck_date` while it is
null). The fourteen X-codes of SIX's List One are active ISO codes, so `currencies.active` is exactly List One. Every
export and every wrapper carries the new fields. The owner accepted on 2026-12-25 the decision records this release
rests on; ADR 0016 stays Proposed (see Known open items). The release was built in sessions A1 to C12, R1, R2 and R3
(`docs/sourcing-log.md`).

**For consumers.** `all_active()` has 178 entries, `all_withdrawn()` 129 and the new `historical_non_iso` list 6;
every export has 313 rows. `legal_tender_end` has a day on 35 of the 135 withdrawn and historical records and
is null on 100: 99 of them carry a `recheck_date`, and XFU, never notes or coins
(`legal_tender_applicable` false) and fully sourced, needs none. 103 carry a `conversion_rate`, 61 of them with the
`conversion_rate_source` that states it. Read Breaking changes before upgrading.

### Breaking changes

2.0.0 breaks the data contract of 1.9.x once, here, instead of across two releases (owner decisions O1 and O2,
2026-12-07). Each item says what to do instead.

- **`withdrawn_date` is removed** (C0, O2): from the schema, every withdrawn and `historical_non_iso` record, every
  export (the SQL, CSV/TSV and Parquet column) and all four wrappers (Python `withdrawn_date`, JavaScript
  `withdrawnDate`, Go `WithdrawnDate`, Rust `withdrawn_date`). ADR 0018 decision 3 planned it as an alias through a
  v1.10.x line; the amendment of 2026-12-07 removes it in the release that introduces `legal_tender_end`.
  **Migration:** read `legal_tender_end`, the last legal-tender day an issuer states, or null. It holds the same day
  the alias held (CUC 2021-06-30, ANG 2025-06-30; USS's 2014-03-28 until C4, which found USS was never cash) and
  null where the alias was null; `recheck_date`
  says when a null is checked again, and `iso_withdrawn` gives ISO's month. Positional readers of the CSV or Parquet:
  every column after `recheck_date` moves one place left.
- **`non_iso.commodities` is gone** (B, O1): XAU, XAG, XPT and XPD are active ISO codes, as List One lists them.
  `non_iso()`/`NonISO()`/`nonIso()` of an X-code returns nothing. **Migration:** look them up with `currency()` or
  `active()`; `classification` is `precious_metal` (`supranational_unit`, `bond_market_unit`, `testing`,
  `no_currency` for the other X-codes).
- **`symbol`, `central_bank` and `is_independent` may be null** (B, O1), and the Go and Rust types change:
  Go `Symbol *string`, `CentralBank *string`, `IsIndependent *bool`; Rust `Option<String>`, `Option<String>`,
  `Option<bool>`. Python returns None, JavaScript null. **Migration:** test for nil/None/null; call `format()` for
  display (it prints the code where there is no symbol, in all four wrappers).
- **Fourteen active codes have no country** (B, O1): the X-codes, `countries` `[]`. **Migration:** do not assume an
  active code maps to a country; check `classification` (only `circulating`, `indexation` and `settlement` codes
  must have one).
- **`minor_units` may be null** (A2/A3, B, C1): AYM and XFU (withdrawn) and thirteen X-codes. Go `MinorUnits *int`, Rust
  `Option<u8>`; conversions refuse instead of guessing a scale. **Migration:** handle the refusal or check for null.
- **`numeric` may be null on a withdrawn record, and `numeric_code` in the exports** (C0, O4; C1): XFU only, after SIX
  amendment 157 showed the UIC-Franc had no numeric code. SQL `numeric_code` drops `NOT NULL`; Parquet's field is
  nullable. In the wrappers (C1, owner decision of 2026-12-08): Python `numeric` returns None, JavaScript `numeric`
  null (`string | null` in index.d.ts), Go `Numeric *string` (was `string`), Rust `numeric: Option<String>` (was
  `String`). A non-ISO entry, which has no numeric, still reads `""` (Go and Rust: a pointer to, or `Some`, `""`).
  **Migration:** do not key withdrawn codes by numeric without a null check; Go `if c.Numeric != nil { n = *c.Numeric }`,
  Rust `c.numeric.as_deref().unwrap_or("")`.
- **The ADR 0018 export columns are nine** (C0): SQL 17 columns, CSV/TSV and Parquet 21 (1.9.7: 7 and 11; the A3 plan
  was 17/21 plus `withdrawn_date`); with `conversion_rate_source` (C3), SQL 18 and CSV/TSV and Parquet 22; with
  `legal_tender_applicable` (C4), SQL 19 and CSV/TSV and Parquet 23; with `succession` (C6), last, SQL 20 and CSV/TSV
  and Parquet 24.
  **Migration:** read by name.
- **Schema 2.0.0** (C0): `$id` `…/v2.0.0/schema.json`. Withdrawn and historical records are closed objects, so a
  record that still carries `withdrawn_date` is refused, and `minor_units_source` (and, since C3,
  `conversion_rate_source`; since C4, `legal_tender_applicable`; since C6, `succession`) is required on them.
- **New required keys** (schema 2.0.0, closed records): a withdrawn record must carry `conversion_rate_source`, `iso_entries`, `iso_name`, `iso_withdrawn`, `legal_tender_applicable`, `legal_tender_end`, `legal_tender_end_source`, `minor_units_source`, `recheck_date`, `succession`
  (and no longer `withdrawn_date`); a `historical_non_iso` record `code`, `code_lifetime`, `conversion_rate`, `conversion_rate_source`, `entity`, `iso_equivalent`, `legal_tender_applicable`, `legal_tender_end`, `legal_tender_end_source`, `minor_units`, `minor_units_source`, `name`, `numeric`, `origin`, `recheck_date`, `replaced_by`, `succession`, `symbol`, `synthetic`; an
  active record `iso_name`. **Migration:** a registry file written for 1.9.x does not validate
  against schema 2.0.0; regenerate it from this release.
- **Nullable types in the four wrappers**, in one list (each item above says why): `numeric`, `minor_units`, `symbol`,
  `central_bank`, `is_independent` and `code_lifetime.to`. Go: `*string`, `*int`, `*string`, `*string`, `*bool`,
  `*string`; Rust: `Option<String>`, `Option<u8>`, `Option<String>`, `Option<String>`, `Option<bool>`,
  `Option<String>`; Python: `Optional`, None; JavaScript: `null` (index.d.ts). The new fields (`iso_name`,
  `legal_tender_end`, `legal_tender_end_source`, `recheck_date`, `conversion_rate_source`, `legal_tender_applicable`,
  `succession`) are nullable in all four; `minor_units_source` is in the JSON only, not in the exports or the wrappers.
- **`symbol` is null where 1.9.7 gave the code itself** (53 records): BAD, BOV, CHC, CHE, CHW, CLF, COU, CSD, FRAX, GEK, GWE, HRD, ILP, LTT, LUC, LUL, LVR, MKN, MLF, MXV, MZE, PLZ, ROL, RUR, SDD, SDP, SRG, SUR, TJR, TUSD, UAK, UGS, UGW, USDP, USN, USS, UYI, UYN, UYP, UYW, VED, XAD, XAG, XAU, XDR, XFO, XFU, XPD, XPT, XRE, XSU, XUA, ZAL. A code is not a sign
  (C10, C11, R1, R2). **Migration:** call `format()`, which prints the code in the symbol's place.

### What consumers read

Every date says where it comes from, or says that it doesn't know, and nothing the registry knows is lost on the way
out. ADR 0018 (Accepted 2026-11-29) splits a withdrawn currency's single `withdrawn_date` into two fields:
- **what ISO says:** SIX's List Three, copied exactly (`iso_withdrawn`, `iso_entries`);
- **what the issuer says:** the last legal-tender day, sourced or null (`legal_tender_end`).

- `withdrawn_date` is removed (C0; see Breaking changes). `legal_tender_end` has a day on 35 records whose issuer
  states that day (listed under Changed, batch by batch) and is **null on the other 100**, 99 of them with a
  `recheck_date` (see Known open items). Read
  `iso_withdrawn` for ISO's month. Never treat a null as "still legal tender".
- **`code_lifetime.to` is ISO's month** (ADR 0006 Amendment 1): `iso_withdrawn.to`, as YYYY-MM, on every withdrawn
  record. **134 values change** (listed under Changed), e.g. FRF 1999-01-01 → 2002-03.
- **`minor_units` may be null** on a withdrawn record: AYM's is, because List Three gives none; XFU's (C1), because SIX
  amendment 157 gives "---". Conversions in every
  wrapper refuse instead of guessing a scale (see Changed for the Rust and Go type change).
- `replaced_by` and `conversion_rate` may be null: **32 rates are null**: 31 that 1.9.7 set (22 of them placeholders of 1.0) and AYM's, new in 2.0.0.
- **Six codes that ISO never listed leave `currencies.withdrawn`** for the new top-level `historical_non_iso` list:
  ARL, ARM, MCF, MKN, YUR (each citing Unicode CLDR release-49) and MXN_OLD (synthetic, ADR 0001).
- **Five codes are removed**: ADF, SML, VAL, YUG, YUO (see Removed).
- **AYM is added** to `currencies.withdrawn`, which has 129 records (was 139); all 129 carry `iso_withdrawn` and
  `iso_entries`.
- **The 14 X-codes of List One are active ISO codes** (B): XAU, XAG, XPT, XPD, XDR, XUA, XSU and XAD move from
  `non_iso` to `currencies.active`, and XBA, XBB, XBC, XBD, XTS and XXX are added. `currencies.active` has 178 records
  (was 164), exactly List One. `non_iso.commodities` is gone; `non_iso()`/`NonISO()` no longer finds XAU.
- **`symbol` may be null** (B, C1): never the empty string. AYM, USDC and DAI change from "" to null; XFU from its code,
  "XFU", to null (C1: amendment 157 states none); the 14 X-codes have
  none. `format()` prints the code in the symbol's place in all four wrappers ("XAD1,000.00").
- **`central_bank`, `is_independent` and `minor_units` may be null on an active record** (B), on the X-codes only.
  Rust and Go types change (see Changed).
- **`iso_name`** (B) is ISO's own name: List One's for active codes, List Three's latest for withdrawn ones. `name`
  stays the registry's common English name; the two differ on 179 records.
- **Every export carries the new fields and the historical rows.**
  - SQL (four dialects), CSV/TSV (four dialects) and Parquet: 313 rows (was 303), 178 active, 129 withdrawn and 6
    `historical_non_iso`.
  - Ten new columns: nine ADR 0018 columns and `iso_name` (A3 added ten, B `iso_name`, C0 removed `withdrawn_date`).
  - The PostgreSQL, MySQL and SQLite files run in a transaction.
- **Every wrapper** exposes the new fields, a `historical_non_iso` lookup and collection, and finds those codes through
  `currency()`; `all_currencies` lists them last.
- `meta.schema_version` is 2.0.0 (was 1.4.0).
- **`minor_units_source`** (C0) on every withdrawn and `historical_non_iso` record: where the minor unit comes from, or
  null for not yet sourced. Set on 14 (ARP, BGN, CYP, GNE, GNS, HRK, IEP, LTL, NLG, PEI, SIT, SKK, USS, XFU; each listed under Changed), null on 121. Active minor
  units are List One's.
- **`recheck_date` waits for every source field** (C1, owner decision P4; C2, owner decision P1 and ADR 0018 amendment
  of 2026-12-13): it is set exactly while `legal_tender_end_source`, `minor_units_source` or (where the record has one)
  `numeric_source` is null, and null once all are set: IEP, NLG and (C2) SIT, CYP, SKK, LTL, HRK, BGN. Since C3
  (owner decision P4, ADR 0018 amendment of 2026-12-15) `conversion_rate_source` counts too where the rate is set, so
  USS, whose rate of 1.0 no quoted text states, carries 2027-06-30 again. `validate.py` refuses either breach. CUC and ANG, whose day is sourced, carry 2027-06-30 for their unsourced minor
  unit; so do ten of the twelve 2002 euro currencies and MTL, EEK and LVL.
- **MCF has no conversion rate** (C2, owner decision P2): its 6.55957 was derived from the French franc's rate, and no
  regulation states one for Monaco. A conversion from MCF is refused, as for the other null rates.
- **XFU has no numeric, minor unit or symbol** (C0, C1): null, citing SIX amendment 157 in `numeric_source` and
  `minor_units_source`; every wrapper refuses a conversion in XFU, as for AYM. XFO (955) and XRE (957) keep theirs,
  marked unsourced. XBB's `numeric_reused` becomes false.

### Added

- **`iso_withdrawn` on every withdrawn record** (A1): `{"text", "from", "to", "list_published"}`.
  - `text` is List Three's WthdrwlDt for the code's latest entry, copied exactly.
  - `from` and `to` are the months it covers. "1989 to 1990" and "1989-1990" cover 1989-01 to 1990-12; "1990-07 to
    1990-09" covers those three months.
  - `list_published` is List Three's publication date, 2026-01-01.
  - It is not a legal-tender date.
- **`iso_entries` on the same records** (A1): every List Three entry for the code (entity, numeric, WthdrwlDt), in List
  Three's order.
  - Ten codes have several entries: FRF 12, RUR 11, ANG, ITL and VEF 3 each, ESP, FIM, HRK, ZAL and ZWD 2 each.
  - The numeric is null where List Three gives none (XFO, XFU, XRE).
- **`legal_tender_end`, `legal_tender_end_source` and `recheck_date` on every withdrawn record** (A2). A day only where
  an issuer document states that exact day:
  - CUC 2021-06-30, SIX amendment 178 (the Gaceta Oficial No. 73 Extraordinaria, Resolución 177/2020, stays the source
    of the 1/24 rate and gives no day);
  - USS 2014-03-28, SIX amendment 158 ("With immediate effect", 28 March 2014); C4 removed it: USS was a funds
    code, and that date is ISO's removal of the code (see C4 under Changed);
  - ANG 2025-06-30, the Centrale Bank van Curaçao en Sint Maarten's FAQ.
  Every other record: null, null, `recheck_date` 2027-06-30. No day is derived from ISO's month.
- **AYM** (A3, owner decision O1), from List Three:
  - 945, "Azerbaijan Manat", entity Azerbaijan, `iso_withdrawn` 2005-10;
  - `minor_units`, `replaced_by`, `conversion_rate` and `legal_tender_end` are null, with a note saying List Three
    gives no minor unit and no replacement.
  - The last List Three parity exception is gone: every List Three code is withdrawn or active.
- **The top-level `historical_non_iso` list** (A2, A3): 6 records, each with `synthetic`, `iso_equivalent` and `origin`
  and no iso.org URL.
  - MXN_OLD is synthetic (ADR 0001), with `iso_equivalent` "MXP".
  - ARL, ARM, MCF, MKN and YUR cite Unicode CLDR at the release-49 tag. `origin.source` is the code's line in
    `common/bcp47/currency.xml`. `origin.cldr` copies the description, region, from and to of its
    `supplementalData.xml` currencyData element, and links that line.
  - `code_lifetime.to` is CLDR's `to` for those five, and null for MXN_OLD.
- **Export columns** (A3, ADR 0002 Amendment 1 and ADR 0018 "Exports"):
  - SQL, CSV/TSV and Parquet gain ten columns, in this order: `iso_withdrawn_text`, `iso_withdrawn_from`,
    `iso_withdrawn_to`, `legal_tender_end`, `legal_tender_end_source`, `recheck_date`, `withdrawn_date`,
    `code_lifetime_to`, `replaced_by`, `conversion_rate`.
  - With `iso_name` (B) and without `withdrawn_date` (C0): SQL has 17 columns, CSV and Parquet 21; C3 appends
    `conversion_rate_source` after `iso_name`: 18 and 22; C4 appends `legal_tender_applicable` after it: 19 and 23; C6
    appends `succession` after that: 20 and 24.
  - A null is SQL NULL, an empty CSV field, or a Parquet null.
  - Parquet types the three days as `date32`; months and List Three's text stay strings.
  - `status` takes `historical_non_iso`.
- **Transactions in the SQL files** (A3): PostgreSQL `BEGIN;`/`COMMIT;`, MySQL `START TRANSACTION;`/`COMMIT;`, SQLite
  `BEGIN TRANSACTION;`/`COMMIT;`. The ANSI file has none, since no statement is portable.
- **`tools/check_sql_dialects.py`** (A3) loads every SQL file into SQLite and, with `--postgres`/`--mysql`, into
  PostgreSQL and MySQL, and reads the rows back. CI job `check-sql-dialects` runs it against postgres:16 and mysql:8.0
  with `--require postgres,mysql`.
- **`tests/test_exports_cross_format.py`** (A3): every export gives the same value or the same null for every row and
  column.
- **Wrapper API** (A3, ADR 0015 Amendment 2), in Python, JavaScript, Go and Rust:
  - accessors for `iso_withdrawn`, `iso_entries`, `legal_tender_end`, `legal_tender_end_source`, `recheck_date`,
    `synthetic`, `iso_equivalent` and `origin`;
  - a `historical_non_iso` lookup and collection;
  - `currency()` resolves active, withdrawn, non-ISO, then historical_non_iso (the earliest section wins);
  - `all_currencies` lists them in that order.
  - The CLI gains `--historical`; `--all` includes it.
  - A cross-language fixture group (`adr0018_fields`, 123 vectors: B's `iso_name` added five, C0's removal of
    `withdrawn_date` took five, C1's `numeric` field and XFU record added twenty-five) is run identically by all four.
- **Schema 1.5.0** (A1), **1.6.0** (A2) and **1.7.0** (A3), all minor:
  - the fields above;
  - `withdrawn_date`, `conversion_rate`, `minor_units` and `replaced_by` nullable on withdrawn records;
  - `iso_withdrawn`, `iso_entries`, `legal_tender_end`, `legal_tender_end_source` and `recheck_date` required on
    withdrawn records (the last three may be null);
  - `code_lifetime.to` a date or a month;
  - `historical_non_iso` at the top level, with `origin.cldr`.
- **`tools/six_facts.py --list three`** (A1) writes `tests/fixtures/six_list_three_facts.json`: 169 rows, 137 codes, from
  SIX's List Three XML, which is not committed. `--check` compares.
- **`tools/fill_iso_withdrawn.py`** (A1, A3) writes `iso_withdrawn`, `iso_entries` and (A3) `code_lifetime.to` from that
  fixture. `--check` fails on any hand edit. It runs in CI and in the release gate, which had 32 steps after A3 (33
  after B).
- **`tests/test_six_list_three_parity.py`** (A1 to A3):
  - Every withdrawn record carries List Three's values.
  - Every List Three code is either withdrawn or active.
  - Eight List Three codes are active, because List Three records an old denomination or an old entity of a current
    code: EUR, IDR, MWK, PEN, RON, SDG, SZL, TRY.
- **ADR 0018 enforcement** (A2, A3):
  - `check_provenance.py` requires a non-iso.org source for every `legal_tender_end`, and refuses iso.org in
    `historical_non_iso`.
  - It also requires every `historical_non_iso` record to have an `origin`. That origin cites CLDR at a release tag,
    never a branch, or, for a synthetic record, names a withdrawn ISO code.
  - `check_registry_freshness.py` fails the day after a `recheck_date`.
  - `enrich_field.py --check` re-derives values already set (`numeric_reused`, `code_lifetime.to`).
  - A test refuses a day on the first or last of ISO's month without an issuer source.
  - `validate.py` checks `historical_non_iso`.
- **401 mutants in `tests/test_v200_mutations.py`** (25 in A1, 20 in A2, 30 in A3, 28 in B, 25 in C0, 25 in C1, 27 in C2, 25 in C3, 32 in C4, 18 in C5, 34 in C6, 18 in C7, 17 in C8, 17 in C9, 17 in C10, 15 in C11, 7 in C12, 10 in R1, 11 in R2,
  including the Go and Rust wrappers), all killed. The file was `tests/test_v1100_mutations.py` until C0.

- **List One's fourteen X-codes in `currencies.active`** (B, brief D1), built from List One (published 2026-09-17)
  only:
  - XAU, XAG, XPT, XPD, XDR, XUA, XSU and XAD move from `non_iso` (`commodities`, `special_purpose`);
  - XBA, XBB, XBC, XBD, XTS and XXX are new to the registry.
  - `name` is List One's CcyNm, `numeric` its CcyNbr, `minor_units` its CcyMnrUnts (null for "N.A.", 2 for XAD),
    `entity` its CtryNm made readable; `symbol`, `central_bank`, `pegged_to` and `is_independent` are null and
    `countries` is empty, since List One states none of them. `note` quotes List One's entry.
  - The active set is exactly List One's 178 codes.
- **Five classification values** (B, brief D2; ADR 0003 Amendment 1, Accepted 2026-12-25): `precious_metal` (XAU, XAG, XPT, XPD),
  `supranational_unit` (XDR, XUA, XSU), `bond_market_unit` (XBA, XBB, XBC, XBD), `testing` (XTS), `no_currency` (XXX).
  XAD is `fund`, as List One's IsFund="true" says. Active: 154 circulating, 10 fund, 1 indexation, 4, 3, 4, 1 and 1.
- **`iso_name` on every active and withdrawn record** (B, brief D4): ISO's own name, trailing spaces trimmed.
  - Active: List One's CcyNm. Withdrawn: the CcyNm of the code's latest List Three row. Absent from `non_iso` and
    `historical_non_iso`.
  - 307 records; it differs from `name` on 185 (81 active, 104 withdrawn), e.g. JPY "Japanese Yen" / "Yen".
  - **`tools/fill_iso_name.py`** writes it from the List One and List Three fixtures; `--check` fails on a hand edit.
    CI job `check-iso-name` (in version-and-hygiene.yml, in parallel) and release-gate step 33 run it.
  - `tools/six_facts.py` records `name` (both lists) and `is_fund` (List One), and refuses to write a fixture in which a
    code has two names.
  - Export column `iso_name`, last (SQL 17 columns, CSV/TSV and Parquet 21 after C0); null on `historical_non_iso`
    rows.
  - Wrappers: Python `iso_name`, JavaScript `isoName`, Go `IsoName *string`, Rust `iso_name: Option<String>`; the
    CLI's lookup fields.
- **Cross-language fixture group `x_codes`** (B): 60 vectors on XAU, XTS, XXX and XAD (lookup, nine fields, `format`,
  refused conversions), run by all four wrappers. `test_vectors` gains a USDC `format` vector (null symbol).
- **Validation of the X-codes** (B): `validate.py` refuses a null `minor_units`, `central_bank` or `is_independent` on
  a circulating, indexation or settlement code (`NULL_ON_A_CURRENCY`), and still refuses an empty `countries` on one;
  the schema states all four with an `if`/`then`.
- **28 B mutants**, all killed (counted in the 289 above).
- **`minor_units_source`** (C0, owner decision O3): required on withdrawn and `historical_non_iso` records. A URL of the
  document that states the minor unit, or null for not yet sourced; sessions C fill it with each legal-tender day.
  `tools/check_provenance.py` refuses a non-URL or an iso.org source.
- **`numeric_source`** (C0, owner decision O4): on the three withdrawn records whose numeric List Three does not give.
  XFU cites SIX ISO 4217 amendment 157 (its numeric is null); XFO and XRE carry null (unsourced; each note names them
  candidate questions to the ISO 4217 Maintenance Agency). The schema requires a source for a null numeric.
- **`vendor_iso3166.py --check --offline`** (C0): checks the snapshot's SHA-256 against the meta file only, with no
  network. Every test and mutant control uses it; CI and the release gate run the full `--check`.
- **Offline runs** (C0): with `ISO4217_OFFLINE=1`, `tests/conftest.py` points cargo, go and npm at their local caches.
  No test needs the network; the Rust mutants need crates fetched once.
- **`workflow_dispatch` on Version and Hygiene** (C0): it can be re-run by hand, like Validate Registry. A push runs
  the same jobs as before; CI time per push is unchanged.
- **25 C0 mutants**, all killed (counted in the 289 above).

- **The first legal-tender sourcing batch** (C1, brief Part 2): the twelve currencies replaced by euro cash on
  1 January 2002 get `legal_tender_end` and `legal_tender_end_source`, each from the issuer's own publication, the gazette
  that published the law, or the ECB (in that order of preference); each note quotes the sentence. Values under Changed.
  MCF (`historical_non_iso`) stays null: no allowed source states Monaco's day.
- **`tests/test_c1_sources.py`** (C1): every value C1 sets is held to the document that states it (the twelve days and
  sources, the rates as Article 1 prints them, the minor-unit sources, XFU's and XFO's records), the rule that
  `recheck_date` is null only when day and minor unit are both sourced, and the README's sourcing counts, computed from
  `iso4217.json`.
- **A `numeric` field and an XFU record in the `adr0018_fields` fixture group** (C1): all four runners read XFU's null.
- **25 C1 mutants**, all killed (counted in the 289 above).
- **The second legal-tender sourcing batch** (C2, brief Part 2): the nine currencies replaced by the euro from 2007 to
  2026 (SIT, CYP, MTL, SKK, EEK, LVL, LTL, HRK, BGN) get `legal_tender_end` and `legal_tender_end_source`: eight from the
  ECB's changeover pages, HRK from Narodne novine 85/2022. Each note quotes the source, cites the Council Regulation that
  fixed the rate and, for six, the issuer's statement of the subdivision. Values under Changed.
- **`tests/test_c2_sources.py`** (C2): the recheck rule both ways, MCF, the re-read C1 quotes, and every value C2 sets,
  held to the document that states it.
- **`validate_recheck_date` in `tools/validate.py`** (C2): `RECHECK_WITHOUT_NULL_SOURCE` and
  `NULL_SOURCE_WITHOUT_RECHECK`.
- **Exact CI toolchain pins** (C2, P5; C3, P1): Python 3.12.16 and Node 20.20.2 in all three workflow files (were `3.12`
  and `20`), Go 1.27.5 kept, and (C3) Rust 1.100.1 in both Rust jobs, the version `stable` installed in Validate run
  49414096516, each followed by a step printing `rustc --version && cargo --version`; `tests/test_ci_toolchain_pins.py`
  fails on any other version spec (C2's dated Rust exception is gone). CONTRIBUTING.md says how a security fix is
  applied (one commit bumping the pin) and that a pin must exist for every OS its job runs on.
- **27 C2 mutants**, all killed (counted in the 289 above).
- **`conversion_rate_source`** (C3, owner decision P4, ADR 0018 amendment of 2026-12-15) on every withdrawn and
  `historical_non_iso` record, next to `conversion_rate`: the URL of the text that fixes the rate (EUR-Lex ELI for an EU
  regulation, else the gazette or the central bank), null where the rate is null. A set rate with a null source keeps a
  `recheck_date`. `tools/validate.py` refuses a source without a rate (`CONVERSION_RATE_SOURCE_WITHOUT_RATE`) and a
  source the note does not quote (`CONVERSION_RATE_SOURCE_NOT_QUOTED`). Set on 27 of the 103 records with a rate: the 21
  euro predecessors, CUC (the Gaceta), ANG (the CBCS), and TRL, MZM, ZMK, SLL (C3's batch). In all four wrappers (Python
  `conversion_rate_source`, JavaScript `conversionRateSource`, Go `ConversionRateSource *string`, Rust
  `conversion_rate_source: Option<String>`), the `adr0018_fields` fixture group (129 vectors), the CLI and every export
  (the last column).
- **The third legal-tender sourcing batch** (C3, brief Part 2): the ten 2005-2023 redenominations (ROL, TRL, AZM, MZM,
  GHC, ZMK, BYR, MRO, STD, SLL). Four get `legal_tender_end`, its source, the ratio's source and a note quoting both:
  TRL (the Central Bank of Turkey on Law No 5083), MZM (the Banco de Moçambique's Aviso 3/GGBM/2006 and Lei 7/2005), ZMK
  (the Re-Denomination of Currency Act 2012), SLL (the Bank of Sierra Leone (Amendment) Act 2024 and the Bank's 2022
  guidelines). The other six stay null with their recheck date. No minor unit is sourced. Values under Changed.
- **`tests/test_c3_sources.py`** (C3): every value C3 sets, held to the document that states it, and the new field both
  ways.
- **25 C3 mutants**, all killed (counted in the 289 above).
- **`legal_tender_applicable`** (C4, owner decision A, ADR 0018 amendment of 2026-12-15), a required boolean on every
  withdrawn and `historical_non_iso` record: true if the code was issued as notes or coins with legal-tender status,
  false if it never was (a funds code, an account, a unit of account). False means `legal_tender_end` is null because
  there is no such day, not because none is sourced yet, and `legal_tender_end_source` is the text that shows what the
  code is, quoted in the note under a dated "Not legal tender (2.0.0 C4):" passage; it then counts as sourced for legal
  tender in the `recheck_date` rule. `tools/validate.py` (`validate_legal_tender_applicable`) refuses a false with a
  day, without a source or without the passage, and, the other way, a true record with a source but no day. In all
  four wrappers (Python `legal_tender_applicable`, JavaScript `legalTenderApplicable`, Go `LegalTenderApplicable *bool`,
  Rust `legal_tender_applicable: Option<bool>`; null on active and non-ISO entries), the `adr0018_fields` fixture group
  (135 vectors), the CLI and every export (the last column: SQL `BOOLEAN`, SQLite `INTEGER` 0/1, CSV `true`/`false`,
  Parquet `bool`; null on active rows). False on 6 of 135: USS, XRE, XFU, ZAL, CHC, ESB (values under Changed).
- **`tests/test_c4_sources.py`** (C4): every value C4 sets, held to the document that states it, and the new field both
  ways.
- **32 C4 mutants**, all killed (counted in the 289 above).
- **`tests/test_c5_sources.py`** (C5): every value C5 sets or keeps, held to the document that states it.
- **18 C5 mutants**, all killed (counted in the 289 above).
- **`succession`** (C6, owner decision D2, ADR 0018 amendment of 2026-12-21), a required key on every withdrawn and
  `historical_non_iso` record: "renaming" (the same currency under a new code, no exchange of notes and coins:
  `replaced_by` the new code, `conversion_rate` 1 with its source, `legal_tender_end` null because the notes did not stop
  being legal tender, `legal_tender_end_source` the text that shows the renaming, quoted under a dated "Renamed (2.0.0
  C6):" passage), "replacement" (new notes and coins exchanged; set only where the note quotes the text that fixes the
  ratio, `conversion_rate_source`) or null (not established, the default). `tools/validate.py` (`validate_succession`)
  checks it both ways, and C4's "a source with no day is an error" gets its one exception, a renaming. In the four
  wrappers (Python `succession: Optional[str]`, JavaScript `succession: string | null`, Go `Succession *string`, Rust
  `succession: Option<String>`; null on active and non-ISO entries), the `adr0018_fields` fixture group (141 vectors),
  the CLI and every export (the last column: SQL `VARCHAR(20)`, SQLite `TEXT` with a CHECK, CSV text, Parquet string;
  null on active rows). Renaming on 2 (GHP, ZWN), replacement on 30, null on 97 withdrawn and the 6
  `historical_non_iso` records.
- **SIX sources a day only by quoting the issuer** (C6, owner decision D1, ADR 0018 amendment of 2026-12-21):
  `tools/validate.py` (`validate_six_legal_tender_day`) requires a dated "Issuer's text, as SIX quotes it (2.0.0 C6):"
  passage, with the quotation, for a day sourced on a SIX amendment, and "Issuer's text, as SIX hosts it (2.0.0 C6):" for
  a day sourced on a document SIX only hosts; either marker without such a day is an error.
- **`tests/test_c6_sources.py`** (C6): every value C6 sets or keeps, held to the document that states it, and both rules
  both ways.
- **34 C6 mutants**, all killed (counted in the 307 above).
- **`tests/test_c7_sources.py`** (C7): every value C7 sets, keeps or removes, held to the text that states it; a
  successor existed when each batch code ended, and the Brazilian, Argentine and Peruvian chains have no loop.
- **18 C7 mutants**, all killed (counted in the 401 above).
- **`tests/test_c8_sources.py`** (C8): every value C8 sets, keeps or removes, held to the text that states it; no doc
  states the old "replacement" wording; MXP and MXN_OLD agree.
- **17 C8 mutants**, all killed (counted in the 401 above).
- **`tests/test_c9_sources.py`** (C9): every value C9 sets, keeps or removes, held to the text that states it; PES and
  PEH, GNS and GNE, UGS and UGW agree field by field and carry one passage per pair; MXP and MXN_OLD differ only in the
  fields ADR 0001 and ADR 0006 make differ; no name calls a code an alternative.
- **17 C9 mutants**, all killed (counted in the 401 above).
- **`tests/test_c10_sources.py`** (C10): every value C10 sets, keeps or removes, held to the text that states it; no
  withdrawn or historical symbol is its own code but SIT, ROL and LVR; the active codes whose symbol is their code are
  pinned as they are, for an owner decision.
- **`withdrawn_format` fixture group** (C10): a withdrawn code with a null symbol formats with its code, read by the
  Python, JavaScript, Go and Rust suites (PLZ 1000.5 → "PLZ1,000.50", GEK 500 → "GEK500").
- **17 C10 mutants**, all killed (counted in the 401 above).
- **`tests/test_c11_sources.py`** (C11): the rust-toolchain pin and its manual check, the apply.sh template, LVR's and
  ROL's null symbols, batch C11's null days and readings, its two sourced rates, its notes, the README.
- **`EXPECTED_BRANCH`** in `tests/test_ci_supply_chain.py` (C11): the branch each checked third-party action SHA is
  expected on (dtolnay/rust-toolchain: `master`, checked 2026-12-23); every rust-toolchain step must use that SHA with
  the comment `# master` and `toolchain:` equal to the Rust pin. No network.
- **15 C11 mutants**, all killed (counted in the 401 above).
- **`tests/test_c12_sources.py`** (C12): batch C12's null days (ISJ's re-read named), its three sourced rates and MTP's
  renaming, the unsourced values left unchanged, its notes, the README.
- **7 C12 mutants**, all killed (counted in the 401 above).
- **`recheck_date` says why** (R1, owner decision D1; ADR 0018, amendment of 2026-12-24): every record with a
  `recheck_date` carries one note passage "Recheck (2.0.0 R1): <category>[, <category>...]." naming what blocks its null
  source fields: `retry-source` or `mirror-only` (2027-06-30), `two-readings` or `no-text-found` (2028-06-30), the
  earliest of those named. `tools/validate.py` (`validate_recheck_reason`) checks it both ways (RECHECK_REASON_MISSING,
  _REPEATED, _WITHOUT_DATE, _MALFORMED, _UNKNOWN, _DATE). Notes still carry no URL (ADR 0005): a `retry-source`
  document is named in the note.
- **`tools/sourcing_progress.py`** (R1, D3): writes the README's sourcing counters from `iso4217.json` between two
  markers (`--check`, `--write`); `tools/check_readme_drift.py` runs the same comparison (its `progress` check).
- **`docs/sourcing-log.md`** (R1, D3): the README's "Sourcing progress" paragraph, word for word, and R1's record.
- **Cross-language fixture group `active_non_iso_format`** (R1, D2): BOV, CLF, VED, USN and TUSD, read by the four
  wrappers: an active or non_iso code whose symbol is null formats with its code.
- **`tests/test_r1_sources.py`, `tests/test_recheck_reason.py`, `tests/test_sourcing_progress.py`,
  `tests/recheck_reasons.py`** (R1): each record's recheck categories are pinned in `tests/recheck_reasons.py`.
- **10 R1 mutants**, all killed (counted in the 401 above).
- **No note carries a to-do** (R2): `tools/validate.py` (`validate_note_todos`) fails with NOTE_HAS_TODO when a note in
  any section (active, withdrawn, `historical_non_iso`, every `non_iso` group) carries VERIFY, TODO, FIXME or TBD as a
  word (case-sensitive). `tests/test_note_todos.py` checks it both ways.
- **`tests/test_r2_sources.py`** (R2): USDP's symbol, the seven non_iso records, the documents read in full, DDM, ALK,
  BAD, TPE and the docs.
- **11 R2 mutants**, all killed (counted in the 401 above).

### Changed

- **`minor_units` is nullable in the Rust and Go wrappers** (A3).
  - This is **source-incompatible** for anyone building them from a clone: Rust `Currency.minor_units` is
    `Option<u8>` (was `u8`), Go `Currency.MinorUnits` is `*int` (was `int`), on every record type.
  - These wrappers are not published (the README says "install from a clone", and the Go module path is not this
    repository), so no released consumer breaks.
  - Migration: `c.minor_units.unwrap_or(...)` in Rust; a nil check before `*c.MinorUnits` in Go.
  - `try_to_minor`/`try_from_minor`/`try_format` (Rust) and `ToMinorChecked`/`FromMinorChecked`/`FormatChecked` (Go)
    return `MinorError::UnknownMinorUnits` / `ErrUnknownMinorUnits` for AYM. The plain forms panic with
    "AYM has no known minor unit" instead of using a wrong scale.
  - Python raises ValueError and JavaScript throws Error with the same message.
  - There is no "known" flag: a 0 that meant "unknown" could not be told apart from JPY's real 0.
- **`code_lifetime.to` is a month in the Rust and Go wrappers too** (A3): `CodeLifetime.to` is `Option<String>` /
  `*string`, since a historical record may have none.
- **`code_lifetime.to` → `iso_withdrawn.to` on 134 records** (A3; ADR 0006 Amendment 1, Accepted 2026-12-25; `*` = now in
  `historical_non_iso`, whose `to` is CLDR's or null). By new value, with the old value in brackets:
  - → 1970-01-01: ARM* (1969-12-31)
  - → 1979-12: LAJ (1979-12-31)
  - → 1981-12: ESA (1999-01-01), GWE (1975-01-01), ILP (1980-02-23), MZE (1980-06-15), RHD (1980-04-17)
  - → 1983-06: MTP (1972-05-30)
  - → 1983-06-01: ARL* (1983-05-31)
  - → 1984-11: MLF (1984-01-01)
  - → 1985-05: LSM (1985-01-01)
  - → 1985-07: ARP (1985-06-14)
  - → 1986-02: GNS (1985-12-31), PES (1985-01-31)
  - → 1986-03: BRB (1986-02-28)
  - → 1986-06: GQE (1985-01-01)
  - → 1987-02: BOP (1986-12-31)
  - → 1987-05: UGS (1987-05-14)
  - → 1989-02: BRC (1989-01-15)
  - → 1989-12: ALK (1965-08-15), GNE (1985-12-31), MVQ (1981-01-31), UYN (1975-06-30), ZWC (1980-04-17)
  - → 1990-01: YUD (1989-12-31)
  - → 1990-02: BUK (1989-06-17)
  - → 1990-03: BEC (1999-01-01), BEL (1999-01-01), BRN (1990-03-15), LUC (1999-01-01), LUL (1999-01-01)
  - → 1990-09: DDM (1990-06-30)
  - → 1990-10: NIC (1991-04-30)
  - → 1990-12: ARY (1983-05-31), BGJ (1997-07-04), BGK (1999-07-04), CSJ (1993-02-07), ILR (1985-12-31), ISJ (1980-12-31), PEH (1985-01-31), ROK (1952-01-27), SUR (1991-12-25), UGW (1987-05-14), VNC (1978-05-02)
  - → 1991-03: AOK (1990-09-24)
  - → 1991-07: PEI (1991-06-30)
  - → 1991-09: YDD (1990-05-21)
  - → 1992-01: ARA (1991-12-31)
  - → 1993-01: MXP (1992-12-31)
  - → 1993-03: BRE (1993-08-01), CSK (1993-02-07), UYP (1992-12-31)
  - → 1993-05-20: MKN* (1993-05-04)
  - → 1993-07: LTT (1993-06-24)
  - → 1993-10-01: YUR* (1993-09-30)
  - → 1994-02: ZRZ (1993-10-31)
  - → 1994-07: BRR (1994-07-01)
  - → 1994-12: ESB (1999-01-01), LVR (1993-03-04)
  - → 1995-01: HRD (1994-05-29)
  - → 1995-03: ZAL (1995-03-12)
  - → 1995-10: GEK (1995-10-01)
  - → 1995-11: YUN (1992-06-30)
  - → 1996-09: UAK (1996-09-01)
  - → 1997-01: PLZ (1994-12-31)
  - → 1997-05: GWP (1997-05-01)
  - → 1998-06: SDP (1992-01-08)
  - → 1998-07: BAD (1998-06-21)
  - → 1999-01: XEU (1998-12-31)
  - → 1999-06: ZRN (1997-06-30)
  - → 1999-11: XRE (1999-12-31)
  - → 2000-02: AON (1995-06-30), AOR (1999-11-30)
  - → 2000-09: ECS (2000-03-12), ECV (2000-03-12)
  - → 2001-01: BYB (1999-12-31)
  - → 2001-04: TJR (2000-10-29)
  - → 2002-02-17: MCF* (1999-01-01)
  - → 2002-03: ATS (1999-01-01), BEF (1999-01-01), DEM (1999-01-01), ESP (1999-01-01), FIM (1999-01-01), FRF (1999-01-01), GRD (2001-01-01), IEP (1999-01-01), ITL (1999-01-01), LUF (1999-01-01), NLG (1999-01-01), PTE (1999-01-01)
  - → 2002-11: TPE (2002-01-01)
  - → 2003-01: AFA (2003-01-01)
  - → 2003-07: ADP (1999-01-01), YUM (2003-06-30)
  - → 2003-11: BGL (1999-12-31)
  - → 2003-12: SRG (2003-12-31)
  - → 2004-01: RUR (1998-01-01)
  - → 2004-11: CHC (2004-12-31)
  - → 2004-12: MGF (2004-12-31)
  - → 2005-06: ROL (2005-07-01)
  - → 2005-12: AZM (2006-12-31), TRL (2005-01-01)
  - → 2006-06: MZM (2006-06-30)
  - → 2006-09: ZWN (2008-07-31)
  - → 2006-10: CSD (2006-10-24), XFO (2003-12-31)
  - → 2007-01: SIT (2007-01-01)
  - → 2007-06: GHP (2007-06-30)
  - → 2007-07: SDD (2007-01-09)
  - → 2008-01: CYP (2008-01-01), GHC (2007-06-30), MTL (2008-01-01), VEB (2007-12-31)
  - → 2008-08: ZWD (2006-07-31)
  - → 2009-01: SKK (2009-01-01), TMM (2008-12-31)
  - → 2009-06: ZWR (2009-02-01)
  - → 2011-01: EEK (2011-01-01)
  - → 2012-12: ZMK (2012-12-31)
  - → 2013-11: XFU (2013-12-31)
  - → 2014-01: LVL (2014-01-01)
  - → 2014-03: USS (2014-03-28)
  - → 2014-12: LTL (2015-01-01)
  - → 2017-01: BYR (2016-06-30)
  - → 2017-12: MRO (2017-12-31), STD (2017-12-31)
  - → 2018-08: VEF (2018-08-19)
  - → 2021-06: CUC (2021-06-30)
  - → 2023-01: HRK (2023-01-01)
  - → 2023-12: SLL (2021-12-31)
  - → 2024-09: ZWL (2009-04-11)
  - → 2025-03: ANG (2025-06-30)
  - → 2026-01: BGN (2026-01-01)
  - → null: MXN_OLD* (1993-01-01)
- **`withdrawn_date` → null on 131 records** (A2; `*` = now in `historical_non_iso`), by old value. C0 then removed the
  field; `legal_tender_end` is null on the same records, except the twenty-one that C1 and C2 sourced (listed next):
  - 1952-01-27 → null: ROK
  - 1965-08-15 → null: ALK
  - 1969-12-31 → null: ARM*
  - 1972-05-30 → null: MTP
  - 1975-01-01 → null: GWE
  - 1975-06-30 → null: UYN
  - 1978-05-02 → null: VNC
  - 1979-12-31 → null: LAJ
  - 1980-02-23 → null: ILP
  - 1980-04-17 → null: RHD, ZWC
  - 1980-06-15 → null: MZE
  - 1980-12-31 → null: ISJ
  - 1981-01-31 → null: MVQ
  - 1983-05-31 → null: ARL*, ARY
  - 1984-01-01 → null: MLF
  - 1985-01-01 → null: GQE, LSM
  - 1985-01-31 → null: PEH, PES
  - 1985-06-14 → null: ARP
  - 1985-12-31 → null: GNE, GNS, ILR
  - 1986-02-28 → null: BRB
  - 1986-12-31 → null: BOP
  - 1987-05-14 → null: UGS, UGW
  - 1989-01-15 → null: BRC
  - 1989-06-17 → null: BUK
  - 1989-12-31 → null: YUD
  - 1990-03-15 → null: BRN
  - 1990-05-21 → null: YDD
  - 1990-06-30 → null: DDM
  - 1990-09-24 → null: AOK
  - 1991-04-30 → null: NIC
  - 1991-06-30 → null: PEI
  - 1991-12-25 → null: SUR
  - 1991-12-31 → null: ARA
  - 1992-01-08 → null: SDP
  - 1992-06-30 → null: YUN
  - 1992-12-31 → null: MXP, UYP
  - 1993-01-01 → null: MXN_OLD*
  - 1993-02-07 → null: CSJ, CSK
  - 1993-03-04 → null: LVR
  - 1993-05-04 → null: MKN*
  - 1993-06-24 → null: LTT
  - 1993-08-01 → null: BRE
  - 1993-09-30 → null: YUR*
  - 1993-10-31 → null: ZRZ
  - 1994-05-29 → null: HRD
  - 1994-07-01 → null: BRR
  - 1994-12-31 → null: PLZ
  - 1995-03-12 → null: ZAL
  - 1995-06-30 → null: AON
  - 1995-10-01 → null: GEK
  - 1996-09-01 → null: UAK
  - 1997-05-01 → null: GWP
  - 1997-06-30 → null: ZRN
  - 1997-07-04 → null: BGJ
  - 1998-01-01 → null: RUR
  - 1998-06-21 → null: BAD
  - 1998-12-31 → null: XEU
  - 1999-01-01 → null: ADP, ATS, BEC, BEF, BEL, DEM, ESA, ESB, ESP, FIM, FRF, IEP, ITL, LUC, LUF, LUL, MCF*, NLG, PTE
  - 1999-07-04 → null: BGK
  - 1999-11-30 → null: AOR
  - 1999-12-31 → null: BGL, BYB, XRE
  - 2000-03-12 → null: ECS, ECV
  - 2000-10-29 → null: TJR
  - 2001-01-01 → null: GRD
  - 2002-01-01 → null: TPE
  - 2003-01-01 → null: AFA
  - 2003-06-30 → null: YUM
  - 2003-12-31 → null: SRG, XFO
  - 2004-12-31 → null: CHC, MGF
  - 2005-01-01 → null: TRL
  - 2005-07-01 → null: ROL
  - 2006-06-30 → null: MZM
  - 2006-07-31 → null: ZWD
  - 2006-10-24 → null: CSD
  - 2006-12-31 → null: AZM
  - 2007-01-01 → null: SIT
  - 2007-01-09 → null: SDD
  - 2007-06-30 → null: GHC, GHP
  - 2007-12-31 → null: VEB
  - 2008-01-01 → null: CYP, MTL
  - 2008-07-31 → null: ZWN
  - 2008-12-31 → null: TMM
  - 2009-01-01 → null: SKK
  - 2009-02-01 → null: ZWR
  - 2009-04-11 → null: ZWL
  - 2011-01-01 → null: EEK
  - 2012-12-31 → null: ZMK
  - 2013-12-31 → null: XFU
  - 2014-01-01 → null: LVL
  - 2015-01-01 → null: LTL
  - 2016-06-30 → null: BYR
  - 2017-12-31 → null: MRO, STD
  - 2018-08-19 → null: VEF
  - 2021-12-31 → null: SLL
  - 2023-01-01 → null: HRK
  - 2026-01-01 → null: BGN
- **`conversion_rate` → null on 30 records** (A2, A3), no source stating a rate:
  - 1.0 → null: BRN, YUM, AOK, CSK, CSJ, GNE, GWE, GNS, ECV, ZWL, ZWC, BUK, DDM, TPE, VNC, CSD, MTP, MVQ, MZE, RHD, SUR,
    ZAL, ALK, ISJ, LSM, XEU, XFO, XFU, XRE;
  - 1000000.0 → null: YUR*, whose target YUO is removed (its `replaced_by` YUO → null too).
  - USS (funds code of USD), ANG (1:1, stated by the CBCS) and CHC (WIR funds code replaced by CHW) keep 1.0.
- **Six records move from `currencies.withdrawn` to `historical_non_iso`** (A2, A3): ARL, ARM, MCF, MKN, MXN_OLD, YUR.
  - They lose `source_url` (it was iso.org, which never listed them).
  - In the exports their `status` is `historical_non_iso` (was `withdrawn`).
- **MKD's `numeric_reused` is false** (A2): MKN, which shared 807, is no longer a withdrawn ISO code.
- **The vendored ISO 3166 snapshot is v1.14.1** (A1, was v1.8.0). `tools/vendor_iso3166.py` accepts its schema 1.1.0 as
  well as 1.0.0. Effects:
  - One row of `currencies_by_region.parquet` changes: (Americas, XCD) has subregion "Latin America and the Caribbean". It
    was null, because Anguilla's subregion was "Caribbean" until ISO 3166 v1.9.0.
  - GE, BQ and BY now also exist as withdrawn ISO 3166 entries, as AI and SK do. They still resolve to Georgia, Bonaire and
    Belarus.
  - PU and FX exist only as withdrawn entries.
- **The four CW/SX allow-list entries of v1.9.7 are removed** (A1). ISO 3166 v1.14.1 lists XCG for Curaçao and Sint
  Maarten, so the two registries agree.
- **The CLI's lookup output** (A3) has the export's columns, 21 after B and C0, and `status` may be `historical_non_iso`.
- **ADR 0018**:
  - Facts (A2): FRF has twelve List Three entries, not ten; CUC's day is stated by SIX amendment 178, not by the
    Gaceta.
  - Outcomes (A3): the codes CLDR lists, the five removed, and AYM's nulls.

- **`symbol` is null where no source states one, never ""** (B, brief D3): AYM, USDC and DAI change from
  "" to null. In the exports a null symbol is SQL NULL, an empty CSV field, a Parquet null.
  - **`format()` without a symbol prints the code**, with no space, identically in Python, JavaScript, Go and Rust:
    `XAD 1000` → "XAD1,000.00", `USDC 1000` → "USDC1,000.000000". Pinned in the cross-language fixture.
- **Source-incompatible wrapper types** (B), as A3's `minor_units` change, for anyone building from a clone:
  - Go: `Symbol *string`, `CentralBank *string`, `IsIndependent *bool` (were `string`, `string`, `bool`) on the public
    types; new `IsoName *string`.
  - Rust: `symbol: Option<String>`, `central_bank: Option<String>`, `is_independent: Option<bool>` (were `String`,
    `String`, `bool`); new `iso_name: Option<String>`. The loader keeps an explicit null for `central_bank` and
    `is_independent` instead of defaulting it.
  - Python: `symbol`, `central_bank` and `is_independent` are `Optional`. JavaScript: `symbol`, `centralBank` and
    `isIndependent` may be `null` (index.d.ts).
  - Migration: Go `if c.Symbol != nil { s = *c.Symbol }`; Rust `c.symbol.as_deref().unwrap_or(&c.code)`; or call
    `format()`, which already does this.
  - `NonISO("XAU")` / `non_iso("XAU")` returns nil/None/null; `Currency("XAU")` and `active` find it.
  - The summary's minor-unit distribution skips the X-codes whose minor unit is unknown.
- **Exports** (B): 313 rows (were 299 after A3): 178 active, 129 withdrawn, 6 `historical_non_iso`. `is_independent`
  is null (SQL NULL, empty CSV field, Parquet null) where the registry says null; an absent value still exports false.
- **`tests/test_six_list_one_parity.py` has no exceptions** (B, brief D6): the active codes are exactly List One's,
  numeric and minor units agree, funds follow IsFund, `iso_name` equals CcyNm. The expiry clause is gone, and a test
  refuses any exception table or date literal in the file.
- **`source.verified_against`** lists only what the repository can show was checked: List One and List Three (B removed
  two entries; C0 removed the central-bank one, owner decision O3).
- **XAD cites SIX ISO 4217 amendment 179** (C0): its `source_url` is the amendment's PDF, and its note names the
  amendment (02 May 2025, effective 12 May 2025) and quotes its row. Values unchanged: the amendment and List One agree.
- **`validate.py`** (C0) checks `legal_tender_end` itself (future or invalid day; `code_lifetime.to`), not its removed
  alias. `update_from_iso.py` no longer dates a moved code with today.
- **Contributor source lists** (C0): CONTRIBUTING.md and the currency-update issue template ask for List One, List
  Three, the SIX amendment, and the issuer's own document for a legal-tender day or a withdrawn minor unit; PROVENANCE's
  source table names the fixtures and parity tests that check them.
- **schema.json describes `name` as the registry's common English name**, not ISO's official one (B). ISO's is
  `iso_name`.
- **Docs** (B): README counts and classification table, ADR 0003 Amendment 1 (Accepted 2026-12-25), PROVENANCE, AUDIT,
  WRAPPER_VALIDATION, parquet-schema, withdrawal-dates, CONTRIBUTING and the wrapper READMEs.
- **Docs** (C0): every mention of the unreleased work says 2.0.0; ADR 0018's text as approved keeps v1.10.0, marked
  as planned, with a dated amendment of decision 3; ADR 0018 "Exports" and ADR 0002 Amendment 2 record the dropped
  column and the nullable `numeric_code`; ADR 0006 notes the removal.

- **`legal_tender_end` of the 2002 euro changeover** (C1). By currency: v1.9.7's `withdrawn_date` → 2.0.0's
  `legal_tender_end` (the last legal-tender day), and its source:
  - DEM 1999-01-01 → **2001-12-31**: Deutsche Bundesbank; DM-Beendigungsgesetz § 1 ("Mit Ablauf des
    31. Dezember 2001").
    The Bundesbank also says cash payments in DM were possible until 28 February 2002: acceptance, not legal tender.
  - NLG 1999-01-01 → **2002-01-27**: Staatsblad 2001, 652 ("met ingang van 28 januari 2002").
  - IEP 1999-01-01 → **2002-02-09**: Central Bank of Ireland; S.I. No. 313/2001.
  - FRF 1999-01-01 → **2002-02-17**: décrets n° 2002-191 and 2002-192 ("à compter du 18 février 2002").
  - ATS, ESP, FIM, ITL, LUF, PTE 1999-01-01 and GRD 2001-01-01 → **2002-02-28**: the Eurogesetz (BGBl. I Nr. 72/2000),
    the Banco de España, Suomen Pankki, the Banca d'Italia, the Banque centrale du Luxembourg, the Banco de Portugal;
    GRD, and BEF (1999-01-01 → **2002-02-28**), from the ECB's speech of 28 February 2002.
  - Each record's `recheck_date` stays 2027-06-30 while its minor unit is unsourced (all but IEP and NLG).
- **Conversion rates cite their regulation** (C1): each of the twelve notes names Council Regulation (EC) No 2866/98,
  Article 1 (GRD: as inserted by Council Regulation (EC) No 1478/2000) and the rate it prints. No value changes: every
  rate already equalled the regulation's.
- **`legal_tender_end` of the 2007-2026 euro adopters** (C2). v1.9.7's `withdrawn_date` (the changeover day) → 2.0.0's
  `legal_tender_end` (the last day of the dual circulation, by law):
  - SIT 2007-01-01 → **2007-01-14**, CYP and MTL 2008-01-01 → **2008-01-31**, SKK 2009-01-01 → **2009-01-16**,
    EEK 2011-01-01 → **2011-01-14**, LVL 2014-01-01 → **2014-01-14**, LTL 2015-01-01 → **2015-01-15**: the ECB's
    changeover pages (MTL also the Central Bank of Malta).
  - HRK 2023-01-01 → **2023-01-14**: Narodne novine 85/2022, point II, and NN 57/2022, art. 3(8).
  - BGN 2026-01-01 → **2026-01-31**: the ECB; the Law on the Introduction of the Euro, art. 24 (one month).
  - `recheck_date` → null where the minor unit is sourced too (SIT, CYP, SKK, LTL, HRK, BGN); MTL, EEK, LVL keep it.
- **Their conversion rates cite their regulation** (C2): each note names the Council Regulation that inserted the rate
  into Article 1 of Regulation 2866/98 (SIT 1086/2006, CYP 1135/2007, MTL 1134/2007, SKK 694/2008, EEK 671/2010, LVL
  870/2013, LTL 851/2014, HRK 2022/1208, BGN 2025/1409). No value changes.
- **The C1 quotes for IEP, ITL, LUF, BEF and GRD** (C2, P3) were re-read in the documents: no day changes; each note now
  names the page or section, IEP's cites the Euro Changeover (Amounts) Act 2001 ("the day immediately following"), and
  LUF's quotes the government's statement, one day earlier than the central bank's, beside it.
- **SKK's and HRK's notes quote Article 1** of Council Regulations (EC) No 694/2008 (OJ L 195, 24.7.2008, p. 3) and (EU)
  2022/1208 (OJ L 187, 14.7.2022, p. 18) (C3, P2), read in the Official Journal; C2's "was not read" is gone. No value
  changes (30.126 and 7.5345 are the regulations').
- **LTL's day is sourced to its law** (C3, P3): Law No XII-828, Article 26(1) (15 calendar days of legal tender from the
  euro's adoption), with the ECB as a second quote; BGN's note says 31 January 2026 is the registry's reading of Article
  24's "one month". No day changes.
- **`legal_tender_end` of four 2005-2023 redenominations** (C3). v1.9.7's `withdrawn_date` → 2.0.0's `legal_tender_end`:
  - TRL **2005-12-31**: the Central Bank of Turkey; the lira lost legal tender status from 1 January 2006.
  - MZM **2012-12-31**: the Banco de Moçambique's Aviso 3/GGBM/2006, art. 5 (loss of "poder liberatório"), and the
    Governor's speech of 17 May 2017; not the end of the 2006 simultaneous circulation.
  - ZMK **2013-06-30**: the Re-Denomination of Currency Act 2012, s. 6(2).
  - SLL **2023-12-31**: the Bank of Sierra Leone (Amendment) Act 2024, s. 26(4), the last of three decisions (30 September
    2022, 31 March 2023).
  - Their notes' unsourced "Revalued at …" sentence is replaced by the quoted ratio (SLL's gave 2022-01-01; the Bank's
    guidelines say 1 July 2022). No ratio changes.
- **XFO's note** (C1) states List Three's row (ZZ01_Gold-Franc, Gold-Franc, no numeric, 2006-10). It described the
  railways' UIC-Franc and said "withdrawn 2003".
- **USS's minor unit cites SIX amendment 158**, whose row gives minor unit 2 (C1).
- **`iso4217 list --sort numeric_code`** (C1) sorts XFU's null numeric last. It raised TypeError once C0 made it null.
- **Docs** (C1): the README's field table, counts and a "Sourcing progress" paragraph (15 of 129 withdrawn days sourced,
  4 of 135 minor units); PROVENANCE's rows for minor units, `minor_units_source`, `legal_tender_end`, `recheck_date` and
  the eurozone rates; the wrapper READMEs' `numeric` types.

- **Docs** (C2): ADR 0018 amendment of 2026-12-13 (what `recheck_date` waits for); the README's recheck rule and counts
  (24 of 129 days, 10 of 135 minor units); PROVENANCE's rows for minor units, the eurozone rates, `conversion_rate`,
  `legal_tender_end`, `minor_units_source` and `recheck_date`; CONTRIBUTING.md's "Toolchain pins".

- **Docs** (C3): ADR 0018 amendment of 2026-12-15 (`conversion_rate_source`); the README's field table, export shape and
  counts (28 of 129 days, 27 of 103 rate sources, 8 of 135 records fully sourced); PROVENANCE's rows for
  `conversion_rate_source`, `legal_tender_end` and `recheck_date`; CONTRIBUTING.md's withdrawn fields and toolchain pins;
  the wrapper READMEs and `docs/WRAPPER_VALIDATION.md`.

- **SLL's day cites the Bank of Sierra Leone's notice** (C4, P1): the public notice of 10 March 2023 (attached by SIX
  to ISO 4217 amendment 175), points 1 and 2 quoted, with the Bank of Sierra Leone (Amendment) Act 2024, s. 26(4), as
  second quote. The day stays 2023-12-31.
- **ZMK cites the National Assembly** (C4, P2): `legal_tender_end_source` and `conversion_rate_source` move from the
  laws.africa mirror to the National Assembly's page for the Re-Denomination of Currency Act 2012; the note quotes
  ss. 3, 4(2) and 6(2) with their pages (pp. 184-185). Day and ratio unchanged.
- **AZM's last day and ratio are sourced** (C4, P3): `legal_tender_end` null → **2006-12-31**, from Presidential
  Decree No. 189 of 7 February 2005, point 2 (e-qanun.az, the official legal database); the ratio 5000 from point 1.
  The note's 2007-01-01 for the revaluation is corrected to 1 January 2006.
- **CUC's note says its source is a mirror** (C4, P5) of Gaceta Oficial No. 73 Extraordinaria (GOC-2020-856-EX73) on a
  Cuban university's site; the Gaceta's own site could not be reached. TRL is unchanged (P4): the Resmî Gazete and the
  legislation database could not be reached.
- **Six codes were never notes or coins** (C4, R3), `legal_tender_applicable` false:
  - USS: amendment 158 removes it from Table A.2, "Funds codes registered with the Maintenance Agency".
    `legal_tender_end` 2014-03-28 → **null**: that date is ISO's removal of the code, and stays in the note as such.
  - XRE and XFU: List Three flags them as funds (`IsFund="WAHR"`); XFU's note adds amendment 157. XFU then has every
    source set, so its `recheck_date` 2027-06-30 → null.
  - ZAL: the South African Reserve Bank's history of the dual rand system (a rate for non-residents' capital).
  - CHC: List Three's name, "WIR Franc (for electronic)".
  - ESB: List Three's name, ""A" Account (convertible Peseta Account)".
  BEC, BEL, LUC, LUL, ESA, ADP, ECV, XEU, XFO and AYM stay true: no tier 1-4 text read says they were never cash.
- **Docs** (C4): ADR 0018 amendment of 2026-12-15 (codes that were never notes or coins); the README's field table,
  export shape and counts (28 of 129 days, 6 of 135 not applicable, 101 null and unsourced, 28 of 103 rate sources, 9 of
  135 records fully sourced); PROVENANCE's rows for `legal_tender_applicable` and `legal_tender_end`; CONTRIBUTING.md's
  withdrawn fields; the wrapper READMEs and `docs/WRAPPER_VALIDATION.md`.
- **No successor before it existed** (C5, owner decision P1; ADR 0018 amendment of 2026-12-21): BEC, BEL, LUC, LUL
  (List Three 1990-03), ESA (1978 to 1981) and ESB (1994-12) lose `replaced_by` EUR and their euro rates (40.3399,
  166.386) → **null** and null: ISO withdrew them before the euro existed, and no text read names another successor or a
  rate. Their notes lose the false "withdrawn alongside ... when ... adopted the Euro" sentences and the "pegged 1:1"
  claims; the four Belgian and Luxembourg codes quote the Banque Nationale de Belgique on the end of the dual exchange
  market (5 March 1990).
- **ESA's and ESB's notes** (C5, P2) say only what List Three and the Orden of 23 January 1981 say: ESB's "Account B"
  (List Three: '"A" Account (convertible Peseta Account)') and ESA's "Account A" (List Three: "Spanish Peseta") go.
- **STD keeps a null day** (C5, P3): its note quotes the two texts of the Banco Central de São Tomé e Príncipe that give
  two last days, NAP 20/2017, Article 4 (29 June 2018) and its reform page (30 June 2018).
- **Batch C5, the 1998-2018 redenominations** (AFA, BGL, SRG, RUR, MGF, GHP, SDD, VEB, VEF, TMM, YUM, CSD):
  - RUR: `legal_tender_end` null → **1998-12-31** and its rate's source, from the Bank of Russia's Annual Report 1998
    (parallel circulation throughout 1998; 1000:1); RUR had no note and has one, written from that report and List Three.
  - VEB: its rate of 1000 gets its source, a Comunicado of the Banco Central de Venezuela.
  - The other ten keep a null day; GHP waits for an owner decision (amendment 139: the new cedi's first code, renamed GHS).
- **Docs** (C5): the README's sourcing progress (29 of 129 days, 100 of 135 null and unsourced, 30 of 97 rate sources);
  PROVENANCE's `replaced_by`, `legal_tender_end` and `conversion_rate_source` rows.
- **CUC's day under the SIX rule** (C6, D1): `legal_tender_end_source` ISO 4217 amendment 178 → **the Gaceta Oficial's
  own copy of No. 51 Extraordinaria (21 June 2021)**, Decreto-Ley 37/2021, Artículo 2 (from 1 July 2021 the peso
  convertible "deja de tener aceptación"); the day stays 2021-06-30. Amendment 178 describes the withdrawal in SIX's own
  words, so it no longer sources the day; its sentence stays in the note as ISO's description. ADR 0018's line 46 is
  corrected in place, its old wording quoted.
- **TMM** (C6, D1): `legal_tender_end` null → **2009-12-31**, from ISO 4217 amendment 142, which quotes in quotation
  marks the transition rules of the Central Bank of Turkmenistan ("will cease to be legal tender after 31 December
  2009"). SLL's note says its source is the Bank of Sierra Leone's notice that SIX hosts.
- **The renamings** (C6, D2): GHP (ISO 4217 amendment 139: "The Bank of Ghana requested that we change the alpha code
  from GHP to GHS") `conversion_rate` 10000 → **1**, `succession` "renaming", its "alternative code for the old cedi" note
  rewritten; ZWN (amendment 133: the Reserve Bank of Zimbabwe could not adopt ZWN, and "ZWD will remain the valid currency
  code for the time being") `replaced_by` ZWR → **ZWD**, `conversion_rate` 10,000,000,000 → **1**, "renaming"; ZWD
  `replaced_by` ZWN → **ZWR**, `conversion_rate` 1000 → **10,000,000,000** (amendment 141's factor, no rate source).
  YUM, CSD, MGF, RHD, ZWC and AOK stay null: no tier 1-4 text read shows a renaming.
- **ESA's and ESB's names** (C6, C5's leftover L1): "Spanish Peseta (Account A)" → **"Spanish Peseta"** and "Spanish
  Peseta (Account B)" → **'"A" Account (convertible Peseta Account)'**, List Three's.
- **Batch C6, Zimbabwe and Angola** (RHD, ZWC, ZWD, ZWN, ZWR, ZWL, AOK, AON, AOR): no last day found.
  - ZWL: `replaced_by` USD → **ZWG** and `conversion_rate` null → **2498.7242**, from ISO 4217 amendment 177 ("the new
    currency ZWG will replace the old currency ZWL", "1:2498.7242 (ZWG:ZWL)"); no Reserve Bank text read, so no rate
    source. The 2009 multi-currency system and the 2015 demonetisation are other events; neither ended the code.
  - MGF: its rate of 5 gets its source, Loi n° 94-004, Article 7 (the ariary "valant cinq francs Malgaches");
    `succession` stays null (a change of unit, neither a renaming nor a shown replacement).
- **Docs** (C6): the README's sourcing progress (30 of 129 days, 97 of 135 null and unsourced, 2 renamings, 33 of 98 rate sources,
  succession's counts); the withdrawn row no longer says `replaced_by` is null only for AYM; PROVENANCE's
  `legal_tender_end`, `conversion_rate_source` and new `succession` rows; CONTRIBUTING.md; the wrapper READMEs and
  `docs/WRAPPER_VALIDATION.md`; ADR 0018 amendments of 2026-12-21 (the SIX rule; renamings, a field).
- **CUC's note** (C7): Decreto-Ley 37/2021, Artículo 2, cites "Artículo 3.2 del Decreto-Ley 17" (shops take the peso
  convertible during the 180-day term), where the note cited only 2.2 and 2.3 (the term and its end); the note now gives
  both decrees' numbering as printed (Decreto-Ley 17: "Artículo 2.1." then "2." and "3."; "Artículo 3.1." then "2.") and
  says Decreto-Ley 17 was read only on a mirror (the Gaceta answers 403). The day, its source and the chain stay.
- **Batch C7, Brazil, Argentina and Peru** (BRB, BRC, BRN, BRE, BRR, ARP, ARA, ARY, PES, PEH, PEI; ARL and ARM in
  `historical_non_iso`): no last day found. The texts give a term (Decreto-Lei 2.284: twelve months; Lei 9.069: 30 days),
  leave the dates to the central bank (Lei 8.024, Lei 8.697, Ley 22.707, Ley 25295), say "até 15.09.94" (Circular
  2.471: last day or first day without), or list an undefined per-denomination date (the BCRA). Each note says so.
  - Rates sourced, `succession` "replacement": BRB 1000 (Decreto-Lei 2.284), BRC 1000 (Resolução 1.565), BRE 1000
    (Resolução 2.010), BRR 2750 (the Banco Central do Brasil's page on the monetary standard), ARP 1000 and ARM 100 (the
    BCRA's page on earlier issues), ARA 10000 (Decreto 2128/1991), ARL 10000 (Ley 22.707), PEI 1000000 (the Banco
    Central de Reserva del Perú's communiqué of 18 June 1991).
  - BRN: `conversion_rate` null → **1**, `succession` **"renaming"**, `legal_tender_end_source` and
    `conversion_rate_source` Resolução 1.689 (Lei 8.024, art. 1: the national currency renamed cruzeiro, "O cruzeiro
    corresponde a um cruzado novo"; the cruzado novo notes kept legal tender as cruzeiros).
  - ARY: `replaced_by` ARP → **null**, `conversion_rate` 10000 → **null** (List Three withdrew ARP in 1985-07, before
    ARY's "1989 to 1990"). PEH: `replaced_by` PEI → **null**, `conversion_rate` 1000 → **null** (the inti replaced one
    sol; PES, withdrawn 1986-02, fits; nothing ties PEH to it). PES keeps PEI at 1000, unsourced.
  - ARP: `minor_units_source` null → **Ley 22.707** (Artículo 1: the centavo is the hundredth of the peso argentino).
  - Notes: each batch note opens with List Three's name, entity, numeric and month; the unsourced openings ("Revalued at
    N:1 into X on D", and ARY's and PES's "Alternative ISO 4217 code" claims) are quoted at the end where they said
    something no text supports. ARY's and PES's `name` fields and PEI's `minor_units` (0, against the BCRP's "Divisible
    en 100 céntimos") wait for an owner decision.
- **ADR 0018, "replacement"** (C8, owner decision P2): a dated amendment of 2026-12-22 quotes the old wording ("new
  notes and coins exchanged for the old ones") and redefines it as a change of monetary unit at a ratio a quoted text
  states, whether the old notes and coins were exchanged or carried on at the new value. The README, PROVENANCE,
  CONTRIBUTING, the schema's description, the validator's docstring and the four wrappers' docs follow. No record changed
  value; MGF meets the new wording and waits for an owner decision.
- **BRN** (C8, P1): the renaming stays; the note says the later loss of legal tender of the cruzado novo notes (Lei
  8.024, art. 2 § 2) is an end for those notes as cruzeiros, not an end of BRN.
- **PEI** (C8, P3): `minor_units` 0 → **2**, `minor_units_source` the Banco Central de Reserva del Perú's book on its notes
  ("Divisible en 100 céntimos", p. 186).
- **ARY, PES** (C8, P4): `name` "Argentine Peso Ley (alternative code)" → **"Peso"**, "Peruvian Sol (alternative code)" →
  **"Sol"**, List Three's names, in every export.
- **PES** (C8, P5): its note quotes the Banco Central de Reserva del Perú's "Regulación Inti No. 001-85-EF/90 - Ley
  24064" of 25 January 1985 (a scan filed under Ley 24064 in the Congreso's archive; not the law's text): the inti from
  1 February 1985, soles de oro "de aceptación forzosa" with no end. `replaced_by` PEI is now named by that text; C7's
  choice by List Three's months is withdrawn; the regulation cannot tell PES from PEH and gives no ratio, so the rate
  stays unsourced and `succession` null.
- **ECV** (C8, P6): unchanged; no text of the Banco Central del Ecuador or of the law that created the UVC was found.
- **Batch C8, Uruguay, Bolivia, Nicaragua, Mexico and Ecuador** (UYN, UYP, BOP, NIC, MXP, ECS; MXN_OLD in
  `historical_non_iso`): no last day found. Decreto-Ley 14.316 and Ley 16.226 keep the old notes legal tender until the
  Banco Central del Uruguay orders an exchange; Ley 901's day (legal tender ending 1 January 1988) was moved by Leyes 956
  and 1033, read only on unofficial copies; the Banco de México's 1995 demonetisation covers coins only; no official text
  was read for Nicaragua or Ecuador.
  - Rates sourced, `succession` "replacement": UYN 1000 (Decreto-Ley 14.316), UYP 1000 (Decreto 636/992), BOP 1000000
    (Ley 901), MXP and MXN_OLD 1000 (the Banco de México's "Familias de monedas").
  - NIC (5000000) and ECS (25000): rates stay unsourced; their notes say why.
  - Notes: each opens with List Three's facts; quoted as unsourced: UYP's "1993-01-01" (Decreto 636/992 gives 1 March
    1993), NIC's ratio and day, MXN_OLD's "The code MXN was reintroduced", ECS's day and "since 1884".
- **Batch C12, the last legal-tender batch** (LAJ, ILP, ILR, MTP, BUK, VNC, ISJ, MVQ, YDD, TPE; MCF in
  `historical_non_iso`): no last day; four rates sourced:
  - ILP: rate 10 sourced (the Bank of Israel: one sheqel worth 10 Israeli pounds from 24 February 1980), "replacement";
  - ILR: rate 1000 sourced (the Bank of Israel: the new sheqel worth 1,000 old sheqalim, 4 September 1985),
    "replacement";
  - ISJ: rate null → **100** (Lög nr. 35/1979, 2. gr.: one new króna worth one hundred old ones), "replacement"; the
    note's 1:1 was false. Its last day, 1981-06-30 if 7. gr. reads as its fragments suggest, waits for a full reading;
  - MTP: **renaming** to MTL, rate null → **1** (Malta's Act No. XIII of 1983, s. 4 and 5(2): a change in the English
    name of the currency only); `legal_tender_end_source` the Act, `legal_tender_end` null;
  - TPE: UNTAET Regulation No. 2000/7 made the US dollar official from 24 January 2000 and does not name the escudo;
  - LAJ, BUK, VNC, MVQ, YDD, MCF: no issuer or gazette text found; LAJ's and YDD's unsourced rates kept with
    `recheck_date`; MCF's note no longer states an unsourced 1:1 peg to the French franc;
  - notes open with List Three's facts; the unsourced openings are quoted.
- **ISJ's last day** (R1): `legal_tender_end` null → **1981-06-30**, `legal_tender_end_source` null → Lög nr.
  35/1979 (Alþingi's Lagasafn PDF), 7. gr., read in full: "Frá og með 1. júlí 1981 skulu seðlar þeir og mynt, sem út
  var gefin fyrir 1. janúar 1981, hætta að vera lögmætur gjaldmiðill í lögskiptum manna." Days sourced 34 → 35.
- **XEU** (R1): `conversion_rate` null → **1**, `conversion_rate_source` null → Council Regulation (EC) No 1103/97
  (EUR-Lex), `succession` null → "replacement" (Article 2(1): "at a rate of one euro to one ECU"). Rates sourced
  60 → 61 of 103; replacements 51 → 52.
- **Fragment quotes re-read** (R1): ISJ's 2. gr. quoted to the end of its sentence, read in full; DDM's Article 10(5)
  quoted in its first sentence (C11 had a paraphrase); HRD, MKN, BAD, ALK, DDM, CSK, MTP, TPE, ILP and ILR: a dated
  "Reading (2.0.0 R1)" passage says their quotes are a reading tool's fragments. No value changed.
- **ADP, SDP, ECV, AYM notes** (R1): ADP's note no longer says Regulation 2866/98, "ECB", fixes its rate (it is the
  Council's and names no Andorran peseta; 166.386 stays unsourced); SDP's and ECV's unsourced openings are quoted as
  former text; AYM's note says List Three's entry carries AZN's name. BEC, BEL, LUC, LUL, ESA, XFO: a dated passage
  says no text was found for a last day or for "never notes or coins".
- **`recheck_date`** (R1, D1): 2027-06-30 → **2028-06-30** on 109 of the 126 records that have one (no-text-found or
  two-readings only); 17 stay 2027-06-30 (retry-source or mirror-only: ALK, BAD, BOP, BYB, CSK, DDM, ECS, GWP, HRD, ILP,
  ILR, MGF, MKN, MLF, SUR, TPE, ZRN).
- **Symbols of active and non_iso records** (R1, D2), for users: `format` now prints the code where these are null,
  as before for the code itself, so the formatted text does not change; `symbol` does:
  - BOV, CHE, CHW, CLF, COU, MXV, USN, UYI, UYW, VED: `"<code>"` → **null**;
  - FRAX, TUSD (stablecoins): `"<code>"` → **null**;
  - kept, each with the quote in its note: CHF (the Swiss National Bank: "CHF 26.1 billion"), XRP, SOL, BNB, ADA (each
    project's documentation).
- **USDP's symbol** (R2): `"USDP"` → **null**. R1 had kept it on Paxos' "1 USDP = 1 USD", a conversion formula that
  writes two codes, not a sign (the reason LVR and ROL went null in C11). `format` prints the code, as before.
- **TUSD's entity** (R2): "Archblock (formerly TrustToken)" → **"TrueUSD"**, the name the issuer's own site gives
  ("© 2026 TrueUSD. All rights reserved."); it names no company.
- **The seven non_iso to-dos** (R2: XRP, SOL, BNB, ADA, DOGE, FRAX, TUSD): each "VERIFY" note is replaced by what was
  checked. `introduced` quoted from the project's own pages for SOL (2020-03-16), ADA (2017-09-29) and DOGE
  (2013-12-06), no value changed; XRP's 2012-06-01 keeps a day the page does not give (June 2012; the schema needs a
  date); BNB's minor unit 18 is unsourced; each `market_cap_rank` is said to be the v1.4.0 snapshot of
  `tools/refresh_market_caps.py`, not rerun.
- **Saved documents read in full** (R2), no value changed: HRD (Narodne novine 37/1994, items 665 and 682), MKN (the
  NBRM's Annual Report 1993), ILR and ILP (the Bank of Israel's series pages), MTP (Act No. XIII of 1983, section 5(2)
  on the page images), XEU (Regulation 1103/97), ALK (the Bank of Albania's booklet: the 1965 sentence quoted whole),
  BAD (the CBBH), and DDM: Article 10(5) of the Staatsvertrag quoted as printed where R1 had a paraphrase, the 1991
  coin notice's "Gemäß Artikel 1 Abs. 4 der Anlage I" quoted, both days still held (that article unread). ILP's rate
  still rests on "The Israeli currency system", read in fragments. ALK's rate stays null: nothing read ties List
  Three's "Old Lek" (withdrawn 1989-12) to the 1947 lek. TPE's regulation now answers 404.
- **`recheck_date`** (R2): 2027-06-30 → **2028-06-30** on HRD, MKN, ILR, ALK, BAD and TPE (retry-source gone); 11 stay
  2027-06-30, 115 are 2028-06-30.
- **Docs** (R2): `docs/sourcing-log.md` gains R2's section; the README its R2 row; CONTRIBUTING.md the session tag of the
  recheck passage and the to-do rule; PROVENANCE's `symbol` row (null on 13, kept on 5).
- **README** (R1, D3): the sourcing progress is a generated counter table and one row per session (C0 to C12, R1); the
  paragraph moved to `docs/sourcing-log.md`.
- **Docs** (C12): the README's sourcing progress (34 days, 91 null and unsourced, 60 of 102 rates, 14 minor units, 4
  renamings, 51 withdrawn and 4 historical replacements) records C12.
- **CI: dtolnay/rust-toolchain** (C11): pinned to d915a31, the head of its `master` branch on 2026-12-23, with the
  comment `# master`; `toolchain: 1.100.1` unchanged. The pin it replaces, 686976e, was the head of `stable`, which was
  force-moved so that no branch keeps it (`compare 686976e...stable`: diverged). CONTRIBUTING's "Toolchain pins" gives
  the `gh api` commands that re-check it, and says why Go's exact `'1.27.5'` needs no `check-latest`.
- **Patch bundles** (C11): CONTRIBUTING's "Applying a patch bundle" holds the `apply.sh` template every bundle ships:
  it applies all patches in a scratch worktree, checking each tree against `trees.txt`, before it touches the real tree.
- **LVR, ROL** (C11, P1): `symbol` "LVR"/"ROL" → **null**: in "1 LVL = 200 LVR" and "Symbol: RON (prev: ROL, …)" the
  issuers write ISO codes, not signs (the registry gives the lats "Ls", the leu "lei"); an ISO code written by an issuer
  is a code, not a sign. SIT keeps "SIT". The `withdrawn_format` fixture adds LVR and ROL.
- **Batch C11** (ROK, BGJ, BGK, CSJ, CSK, DDM, HRD, BAD, YUD, YUN, YUR, MKN, ALK): no last day; two rates sourced, both
  replacements:
  - HRD: rate 1000 sourced (the Narodna banka Hrvatske, Narodne novine 37/1994, item 682: 1 kuna worth 1000 dinars);
  - MKN: rate 100 sourced (the Narodna banka na Republika Makedonija, Annual Report 1993: the denar reduced 100:1);
  - DDM, HRD, MKN null with two readings each quoted; DDM's treaty gives two ratios (1:1 and 2:1), so its rate stays
    null; CSK, BAD and ALK quote a year or a first day, not a last day;
  - ROK, BGJ, BGK, CSJ, BAD, YUD, YUN, YUR: no issuer or gazette text found; unsourced rates kept with `recheck_date`;
  - notes open with List Three's facts (CLDR's for YUR and MKN); the unsourced openings are quoted.
- **Docs** (C11): the README's sourcing progress (34 days, 92 null and unsourced, 56 of 100 rates, 14 minor units, 48
  withdrawn and 4 historical replacements) records C11; PROVENANCE's `symbol` row says SIT alone keeps its code.
- **GNS, GNE** (C10, owner decision P1): from the Banque Centrale de la République de Guinée's "Histoire de la monnaie
  Guinéenne" (printed pp. 28-29: "le nouveau franc guinéen (GNF) remplace le syli sur la base de 1 syli = 1 GNF", new
  notes exchanged from 2 to 28 January 1986): `succession` null → **replacement**, `conversion_rate` null → **1**,
  `conversion_rate_source` the book; `minor_units` 0 (no source) → **2**, `minor_units_source` the book (printed pp. 12
  and 21: the syli "divisé en 100 cauris"). `legal_tender_end` stays null: the book gives a reform start, an exchange
  window and an issue date, never the syli's last legal-tender day.
- **MXP, MXN_OLD** (C10, P2): `symbol` null → **"$"**: the Decreto of 22 June 1992 says the unit "continuará
  representándose con el símbolo "$"". `minor_units` stays null.
- **Symbols that were codes** (C10, P3): of the 32 withdrawn and `historical_non_iso` records whose `symbol` was their
  own code, 29 → **null** (BAD, CHC, CSD, GEK, GWE, HRD, ILP, LTT, LUC, LUL, MKN, MLF, MZE, PLZ, RUR, SDD, SDP, SRG, SUR,
  TJR, UAK, UGS, UGW, USS, UYN, UYP, XFO, XRE, ZAL), each note with a dated Symbol passage; SIT, ROL and LVR keep theirs,
  their issuers writing amounts with the code (quoted). `format` prints the code where the symbol is null. Active and
  `non_iso` codes are out of scope (an owner decision before the tag).
- **Batch C10** (SUR, GEK, UAK, LTT, LVR, TJR, BYB, PLZ): four last days and four rates, each a replacement:
  - UAK: `legal_tender_end` **1996-09-16**, rate 100000 sourced (the National Bank of Ukraine);
  - LTT: **1993-07-20**, rate 100 sourced (Lietuvos bankas, on the Lito komitetas resolution of 14 June 1993);
  - LVR: **1993-10-17** (Latvijas Bankas rīkojums Nr. 11, Latvijas Vēstnesis 1993: no longer a means of payment from 18
    October), rate 200 sourced (Latvijas Banka);
  - PLZ: **1996-12-31**, rate 10000 sourced (Ustawa of 7 July 1994 o denominacji złotego, Dz.U. 1994 Nr 84 poz. 386);
  - GEK and TJR null, their texts admitting two readings; BYB and SUR null, read only on mirrors (SUR covers the USSR);
  - notes open with List Three's facts; the unsourced openings are quoted.
- **Docs** (C10): the README's sourcing progress (34 days, 92 null and unsourced, 54 of 100 rates, 14 minor units, 47
  withdrawn replacements) records C10; PROVENANCE's `symbol` row states the P3 rule.
- **MGF** (C9, owner decision P1): `succession` stays null. The note says Loi n° 94-004, Article 7, admits the ariary as
  a denomination worth five francs, and that the 2005 change of monetary unit is in Loi n° 2003-004, which was not read
  (the Assemblée nationale's copy did not answer), so no text read states the change of unit "replacement" requires.
- **PES, PEH** (C9, P2): one story. PEH: `replaced_by` null → **PEI**, `conversion_rate` null → **1000** (unsourced).
  Both: `conversion_rate_source` null, `succession` null, `legal_tender_end` null, and one Successor passage (List
  Three's two "Sol" entries with numeric 604; the 1985 Inti regulation names no ISO code and no ratio, so it cannot
  tell PES from PEH; neither List Three month decides). C7's null for PEH ("nothing read ties PEH to the inti") is
  withdrawn and quoted.
- **MXP, MXN_OLD** (C9, P3): one story. No tier 1-2 text read states the old peso's minor unit or sign (the Banco de
  México's "Familias de monedas" lists centavo coins of the old unit without their number to the peso; the Decreto of 22
  June 1992 divides and signs the new unit only; the Ley Monetaria, Artículo 1, states no division). MXP: `minor_units`
  0 → **null**, `symbol` "$" → **null**; MXN_OLD: `minor_units` 2 → **null**, `symbol` "MXP" → **null**,
  `conversion_rate` 1000 → **1000.0** (the same value, written as every other rate). Both notes carry one quoted
  passage. In every export the two rows have NULL minor units and symbol.
- **GNS, UGW** (C9, P4): `name` "Guinean Syli (alternative code)" → **"Syli"**, "Ugandan Shilling (old, alternative)" →
  **"Old Shilling"**, List Three's names, in every export. A sweep of every section found no other name calling a code
  an alternative.
- **Batch C9, Africa** (ZRZ, ZRN, GWE, GWP, MZE, MLF, GQE, GNS, GNE, LSM, UGS, UGW): no last day and no rate found.
  The BEAC (Equatorial Guinea in its zone from 1 January 1985), the Banco de Moçambique (Lei 2/80 created the metical
  "to replace the Portuguese Escudo"), the Banque Centrale de la République de Guinée (the nouveau franc guinéen
  replaced the syli in 1985 - 1986) and the Bank of Uganda (a new currency after 1986) name what came next without a
  ratio or a last day; the BCEAO's texts on Mali and Guinea-Bissau did not answer or could not be read to the page;
  ZRN's 1998 Décret-loi was read only on a private mirror. Successors and rates are unchanged and stay unsourced.
  - GNS and GNE, and UGS and UGW: two codes for one currency each, with one Legal tender and one Successor passage per
    pair; nothing read tells the codes of a pair apart.
  - GQE: the BEAC names the bipkwele (1979 to 1985) as the currency in issue before the CFA franc; List Three calls GQE
    "Ekwele"; the note says nothing read tells which GQE stood for.
  - Notes: each opens with List Three's facts; quoted as unsourced: the days of ZRZ, ZRN, GWE, GWP, MLF, GQE, LSM and
    UGS, the 1:1 ratios of GWE, MZE and LSM, GNS's and UGW's "alternative code" claims, GNE's 1971 date and its
    franc-zone return in 1985.
- **Docs** (C9): the README's sourcing progress (rate sources 48 of 98) records C9; PROVENANCE's `minor_units` and
  `symbol` rows say where the value itself is null and why.
- **Docs** (C8): the README's sourcing progress (rate sources 48 of 97, minor-unit sources 12, succession 3 renamings and
  41 replacements of 129, 3 of 6 historical); PROVENANCE's rate-source and minor-unit rows.
- **Docs** (C7): the README's sourcing progress (30 of 129 days, 96 of 135 null and unsourced, 3 renamings, 43 of 97 rate
  sources, 11 minor-unit sources, succession's counts: 3 renamings and 37 replacements of 129, 2 of 6 historical);
  PROVENANCE's `minor_units_source` and `conversion_rate_source` rows.

### Fixed

- **`check_release_claims.py` checks a released version's claims at its tag** (A2).
  - It works in a temporary worktree, and checks doc-facts against the working tree; HEAD is checked when no tag
    exists.
  - This fixes main's red "Release claims hold" job (run 46320454899).
  - CI checks out with `fetch-depth: 0` where the tags are needed.
- **`tools/enrich_field.py` corrects a value already set** (C0): its write path only inserted missing fields, so it
  printed "NO CHANGES" while `--check` printed "WRONG". It now rewrites the one line and reports what it corrected.

### Removed

- **ADF, SML, VAL, YUG and YUO** (A3, owner decision O3): no source for its existence. ISO's List Three does not list
  them, and Unicode CLDR release-49 does not list them either: ADF is absent; SML, VAL, YUG and YUO appear only in
  comments of `supplementalData.xml`. They are gone from the JSON, every wrapper and every export (303 → 299 rows,
  with AYM added).
- **`non_iso.commodities`** (B): its four codes are active ISO codes. The schema's `commodity` definition goes, and
  `source.commodity_source` leaves the JSON (the schema keeps the property, described as removed, so an older
  registry still validates). The four records' former values go with them: names "(troy ounce)", minor units 2, the
  code as symbol, and their notes. XDR, XUA, XSU and XAD lose their `special_purpose` values the same way, including
  XAD's amendment-179 note and minor units 0 on XDR, XUA and XSU.
- **Two `verified_against` entries** (B, brief D5): "SWIFT ISO 4217 public table" and "SIX Group amendment summaries".
  Nothing in the repository records a check against either.
- **The List One parity exceptions** (B): the six `DEFERRED` entries for XBA, XBB, XBC, XBD, XTS and XXX, the
  `not_active` entries for the eight others, and the 2027-03-31 expiry.
- **`withdrawn_date`** (C0, owner decision O2): see Breaking changes.
- **"Central bank official websites for minor unit verification"** from `verified_against` (C0, owner decision O3):
  nothing in the repository records such a check.
- **XFU's numeric 956** (C0): no source gave it; SIX amendment 157 shows none.
- **XFU's minor unit 0 and symbol "XFU"** (C1): no source gave them; SIX amendment 157 gives the minor unit as "---" and
  states no symbol.
- **Three sentences of XFO's note** (C1), which no primary source supports: "Special settlement currency used by the BIS
  for international rail transport liabilities.", "Withdrawn from ISO 4217 in 2003." and "Withdrawn without a direct
  currency successor."
- **PROVENANCE's claim that the eurozone rates were "cross-checked against each member state's central bank
  announcement"** (C1): nothing in the repository recorded such a check. The row now names the check that exists, and the
  regulation as the Council's, not the ECB's.
- **MCF's conversion rate 6.55957** (C2, owner decision P2), derived from the French franc's, and its note's attribution
  to "ECB Council Regulation (EC) No 2866/98", which has no line for Monaco.

### Known open items

- **`recheck_date`** is set on 126 records: 11 on 2027-06-30 and 115 on 2028-06-30. By what blocks them
  (a record can name several; ADR 0018, amendment of 2026-12-24): retry-source 7 (2027-06-30), mirror-only
  5 (2027-06-30), two-readings 7 (2028-06-30), no-text-found 126 (2028-06-30). A null `legal_tender_end`
  means not yet sourced, never "still legal tender".
- **ADR 0016** (`docs/decisions/rules-numbering.md`) stays Proposed: its open items are in the Exchange Calendar and ISO
  10383 repositories.
- **XRP's `introduced`** is 2012-06-01, although its project's text gives only "June 2012"; the schema needs a full date.
  A precision field for such dates is proposed after 2.0.0.
- **GS and XK** (ADR 0010): List One names no currency for South Georgia and the South Sandwich Islands ("No
  universal currency"); the registry keeps GS under GBP as a territory and both GS atoms on the allow-list until ISO
  3166 changes GS. XK, a user-assigned code that List One does not list, stays on the allow-list as EUR `adopting`.
- **`market_cap_rank`** on the crypto and stablecoin records is the snapshot of v1.4.0 (2026-09-14);
  `tools/refresh_market_caps.py` was not rerun for 2.0.0.
- **The Dependabot branch** is not merged in 2.0.0.

---
## [1.9.7] — 2026-11-28

The registry says what the maintenance agency says, and a test now says when it does not. SIX's List One (published
2026-09-17) and List Three (published 2026-01-01) show four codes this registry had wrong on the active side: CUC, USS and
ANG are withdrawn, and XCG, which replaced ANG, is current. This release corrects all four, each with its day and rate taken
from a primary source, pins the active section to List One with a test, names both lists as verification sources, and fixes
the coverage and harness defects found while releasing v1.9.6.

**For consumers.** `all_active()` has 164 entries and `all_withdrawn()` 139.

- **CUC** is withdrawn: on 2021-06-30, replaced by CUP, `conversion_rate` 1/24. That is 24 CUP per CUC; the field counts units
  of the old currency per unit of the new.
- **USS** is withdrawn: on 2014-03-28, replaced by USD at 1.0. USN is unchanged.
- **ANG** is withdrawn: on 2025-06-30, replaced by XCG at 1.0.
- **XCG** (Caribbean Guilder, 532, 2 minor units) is active for Curaçao and Sint Maarten, pegged to USD at 1.79. Its
  `numeric_reused` is true: 532 was ANG's, so a join on numeric codes must check the section.
- CUC and USS no longer appear in `pegged_to("USD")`. XCG takes ANG's place there.

### Fixed

- **CUC was listed as active five years after its withdrawal.** It is in `withdrawn`.
  - The day comes from ISO 4217 amendment 178 (SIX, 4 February 2025): the withdrawal "was completed within 180 days, ending on
    June 30, 2021".
  - The rate comes from Resolución 177/2020 of the Banco Central de Cuba (Gaceta Oficial No. 73 Extraordinaria, 10 December
    2020), artículo TERCERO: "veinticuatro (24) pesos cubanos por un (1) peso convertible". Artículo UNDÉCIMO converted
    state-sector balances at 1:1; the note says so.
  - `source_url` is a public copy of that Gaceta issue.
- **USS was listed as active twelve years after ISO removed it.**
  - ISO 4217 amendment 158 (SIX, 28 March 2014) says, "With immediate effect": "The US Dollar (Same day) is no longer in use and
    therefore will be removed from the ISO 4217 lists."
  - USS was a funds code of the US dollar, so its rate is 1.0. The withdrawn funds codes BEC, BEL, LUC, LUL, ESA and ESB
    likewise carry their currency's rate.
- **ANG was listed as active and XCG was missing, after the Caribbean guilder replaced the Netherlands Antillean guilder.**
  - The Centrale Bank van Curaçao en Sint Maarten states that XCG "is legal tender as of March 31, 2025".
  - NAf cash payments were possible "until June 30, 2025", which is ANG's `withdrawn_date`.
  - The rate is 1:1.
  - XCG is "legally pegged to the U.S. dollar at a fixed exchange rate of US$1 = 1.79", and its symbol is Cg.
  - ANG's stale "not yet active" note is gone.
- **The moved records' allow-list entries.**
  - The CU/CUC and US/USS entries are removed.
  - CW and SX each gain two `fix-in-3166` atoms (ANG 3166-only, XCG 4217-only). ISO 3166 still lists ANG for both, in the
    vendored snapshot v1.8.0 and in its latest tag, v1.14.0.
- **`tools/parse_source.py`'s curated active set** now equals the active section: it drops CUC and ANG and adds XCG.
- **`npm test` ran two of the four JavaScript suites.** It now runs `test.js`, `numeric_contract.test.js`,
  `lookup_contract.test.js` and `collection_order.test.js`, so CI's JavaScript leg runs all four.
- **`check_cross_language.sh` printed a literal `✓` instead of ✓ under a C or POSIX locale.** The marks are now written as
  UTF-8 bytes.
- **The release script's CI wait was shorter than CI.** `validate.yml` took 8m16s on the 1.9.6 release commit; the default
  `--poll-timeout` is now 1200 s (it was 300).

### Added

- **`tests/test_six_list_one_parity.py`.**
  - Every active code is in SIX's List One with the same numeric code and minor units, and every List One code is active.
  - The only exceptions are named, each with a reason and an expiry date (2027-03-31): the 14 X-codes deferred to v1.10.0.
    XBA, XBB, XBC, XBD, XTS and XXX are absent; XAU, XAG, XPT, XPD, XDR, XUA, XSU and XAD are in `non_iso`.
  - An expired exception, or one no longer needed, fails the test. The four corrections were held there as dated exceptions
    until each landed; none remains.
  - While a correction is blocked, `source.verified_against` may not name a SIX list.
- **`tools/six_facts.py` and `tests/fixtures/six_list_one_facts.json`.** The facts of List One (178 codes: code, numeric code,
  minor units, publication date), derived from SIX's XML, which is not committed. `--check` compares a downloaded copy with the
  fixture.
- **`tests/test_v197_data_corrections.py`.** It holds:
  - the CUC, USS, ANG and XCG records to their sources;
  - every count the README states to the registry (the drift check reads only the summary sentence);
  - the curated active set to the registry;
  - the source metadata to the lists it names.
- **A `cross-language` job in `validate.yml`.** `tools/check_cross_language.sh` (four wrappers, one fixture) runs on every
  push, with all four toolchains and no excused suite. Before, it ran only as a gate step.
- **41 mutants in `tests/test_v197_mutations.py`**, at least one per item; every one is killed. The suite is 2465 tests, from
  2329 at v1.9.6.

### Changed

- **`source.verified_against`** names "SIX ISO 4217 List One (published 2026-09-17)" and "SIX ISO 4217 List Three (published
  2026-01-01)", and `source.last_verified` is 2026-11-28. `source.last_amendment_applied` stays 180: the lists are a
  verification source, not an amendment.
- **Counts:**
  - 164 active (was 166) and 139 withdrawn (was 136);
  - 154 circulating, 9 fund, 1 indexation;
  - 43 pegged, 41 single-anchor;
  - 41 currencies across 8 anchors in `pegs_summary.parquet`;
  - 303 rows in `iso4217.parquet`.

  Every export and the four wrapper copies of `iso4217.json` were regenerated.
- **ADR 0015 (Proposed)** gains Amendment 1: every collection is in file order in all four languages, as 1.9.6 enforced. It
  corrects the ADR's claim that Go already returned file order.
- **ADR 0010 (Proposed)** answers its CUC question from List Three and records the move. Row 19 (US) keeps USN only. Rows 26-27
  record the CW and SX lag in ISO 3166.
- **`CONTRIBUTING.md`** no longer states a test count (it said 768, as of 1.5.0); the suite is run with `--fail-on-skip`.

### Not changed

- **The ISO 3166 snapshot** stays the vendored v1.8.0. slimissa/iso3166 needs XCG for CW and SX, and this repository does not
  edit it.
- **ANG's symbol** stays "ƒ"; the central bank says "NAf" was used.
- **The rest of the withdrawn section, `non_iso` and `schema.json`** wait for v1.10.0. That includes ZWL's and TPE's
  placeholder `conversion_rate` of 1.0, which needs the schema to allow a null rate.

## [1.9.6] — 2026-11-27

One registry, one answer, in every language. This release closes the two items the third audit pass left open (items 6 and 7 of the fourth
audit's input list in `docs/audits/third-pass.md`): the four wrappers now list every collection in the same order, the lookups that take a
country or anchor code fail by name on a non-string, Go and Rust are formatted and kept formatted by the gate, a workflow is polled because
a push runs it and never escapes because of its name, and quoted gate output can no longer break the verification document. No registry
data changed; no schema change.

**For consumers.** Every collection is now in file order in all four languages: the order of the entries in `iso4217.json`, section by
section, one entry per code. Rust used to return hash-map order and Go a different random order on every call; both now match Python and
JavaScript. In Python and JavaScript, `issued_by`/`issuedBy`, `used_in`/`usedIn` and `pegged_to`/`peggedTo` now raise the same
`TypeError("code must be a string, got ...")` as the currency lookups for `None`, `null`, `undefined` or any other non-string, instead of an
accidental `AttributeError` or an unrelated `TypeError`.

### Fixed

- **Rust and Go returned collections in hash order.** `all_active`, `all_withdrawn`, `all_non_iso`, `all_currencies`, `pegged_to`,
  `independent`, `with_minor_units`, `issued_by`, `used_in`, `by_classification` (and Rust's `iter()`) walked a hash map. The audit named
  Rust; Go's maps are iterated in a random order, so its lists changed from call to call. Both keep their maps for lookup and walk an order
  index beside them. No lookup result changed.
- **Three lookups failed by accident on a non-string (Python and JavaScript).** The country lookups (the audit called them `by_country`; they
  are `issued_by` and `used_in`) and `pegged_to`, Python's module-level function included, now use the P5-09 helper.
- **Go and Rust sources were not formatted** (`gofmt -l` listed two files, `rustfmt` 45 differences on v1.9.4). Both are formatted; the
  formatting commits change formatting only, with the same test counts before and after.
- **A push-triggered workflow could escape CI polling by its name.** `check_workflows_covered` exempted any workflow whose name started with
  `monitor`, `fetch`, `refresh`, `update` or `schedule`. A workflow is now polled if and only if a push runs it: the trigger decides, read by
  `scripts/workflow_triggers.py`, which fails closed on what it cannot read. A polled workflow that no push runs is also refused.
- **Gate output could break the generated verification document.** A fence line indented by one to three spaces, or one after a form feed or
  ` `, closed the quoted block, and any banned word after it failed the checker. `check_verification_doc.py --quote` now writes the
  block, with a fence longer than any run of backticks in the output, over the lines the checker itself reads.

### Added

- The `collection_order` group of `tests/cross_language_consistency.json` (14 lists: four collections and five `pegged_to` anchors for the
  shipped registry, five for a synthetic one with repeated codes), read by `tests/test_wrapper_collection_order.py`,
  `collection_order.test.js`, `collection_order_test.go` and Rust's `collection_order_fixture` module. On v1.9.5 it fails in Go and Rust.
- `tools/check_formatting.sh` (gate step 31, and a step of CI's Go and Rust legs, which now install `rustfmt`), with
  `tests/test_check_formatting.py`.
- `scripts/workflow_triggers.py` (standard library only; `on: push`, flow and block forms, quoted keys, the YAML 1.1 `on` → `True` trap)
  with `tests/test_workflow_triggers.py`.
- 35 mutants in `tests/test_v196_mutations.py`, at least one for each fix; every one is killed. The suite is 2329 tests, from 2046 at v1.9.5.

### Changed

- The gate is 31 steps (it was 30).
- The `lookup_contract` invalid-input set covers eight methods (40 cases, from 25).
- `docs/audits/third-pass.md`: the "pass 3" note is settled (all three mentions mean the v1.7.11 audit, with the evidence), and input-list
  items 6 and 7 are marked closed with the patches that closed them.
- The harness test that pinned the five name prefixes as exempt now pins them as refused for a push-triggered workflow.

### Not changed

- Fourth-audit input-list items 1 to 5, 8 and 9. CUC. The Proposed ADRs (0014 taxonomy, 0015, 0016, 0017, the numeric contract).

## [1.9.5] — 2026-11-21

The audit's documents are held to the same standard as its code. This release closes the third audit pass (v1.9.1 to v1.9.5): the
wrappers' lookup contract (P5-09), one numbering for the release rules (P5-10 and EC), the verification-document checker (P5-11), the
audit's own file name, and the decisions v1.9.4 left open. Each is decided in an ADR first ([ADR 0015](./docs/decisions/wrapper-lookup-contract.md),
[0016](./docs/decisions/rules-numbering.md), [0017](./docs/decisions/verification-doc-history.md); Proposed until the owner commits them),
then tested, then mutated.

**For consumers.** When a code appears in more than one section of a registry, `currency()` now returns the entry the documentation has always
promised: active first, then withdrawn, then non-ISO. This changes nothing for the registry that ships (the validator already refuses such
overlaps) and matters only for hand-edited registries. In Python and JavaScript, passing something that is not a string, `None` and `null`
included, now raises a `TypeError` that says so, instead of an accidental `AttributeError`; Go and Rust cannot be given such a value and are
unchanged. The release script's dry-run now also checks the verification document it would write, and a re-run on a later day no longer moves
the release date.

### Fixed

- **`currency()` returned the last section that mentioned a code, not the first the documentation named (P5-09).** All four wrappers built
  the any-code index in the documented order and let each later section overwrite the earlier one, so a non-ISO entry beat an active one.
  Measured by running all four before the change. The index now keeps the earliest section; within one section the last entry for a code still
  wins, and a collection has one entry per code, now written down and tested.
- **`currency(None)` failed with an accident (P5-09).** Python raised `AttributeError`, JavaScript an unrelated `TypeError` from
  `.toUpperCase`. Both now raise `TypeError("code must be a string, got ...")` from `currency`, `active`, `withdrawn`, `non_iso`/`nonIso` and
  the membership test.
- **`check_verification_doc.py --all` was unusable and its OK line named nothing (P5-11).** Eleven of its 24 findings on the v1.9.4 tree were the prose
  word "placeholder" matched case-insensitively (the other 13: a 79-line record and a stub that shipped). `PLACEHOLDER` is now a marker only in upper case; the OK line names the document and its length (and,
  with `--all`, what it set aside); the two genuine historical exceptions, `docs/v1.5.0-verification.md` (79 lines) and
  `docs/v1.5.4-verification.md` (a stub that shipped), are listed with reasons in `docs/verification-grandfathered.json`, and a listed entry
  that became clean or whose file is gone is an error. The gate and CI now run `--all`.
- **An unterminated code fence hid the rest of a verification document (P5-11).** Fence tracking is now exact (character and length), and an
  unterminated fence is an error.
- **The audit document had two names.** `docs/audits/fifth-pass.md` is now `docs/audits/third-pass.md`; two CHANGELOG links already pointed
  at the new name and had been dead. The `P5-` finding IDs keep their prefix (an identifier, cited on about 110 lines), and a paragraph at the
  top of the document says so.
- **The dry-run could not predict a failing verification document.** v1.9.4's first real release exited 8 because the generated document
  quoted a gate line that the checker rejected. The dry-run now renders the document in its throwaway copy and runs the checker on it, and a
  line in a gate step's output that starts a code fence can no longer open or close one in the document.
- **A re-run on a later day moved the release date and made a second Release commit.** A re-run now keeps the date of the release commit.
- **Hygiene rule 6b did not render as a heading** in `RELEASE_PATTERN.md`: its heading had a non-breaking space after the hashes. The new
  rules checker found it.

### Added

- ADRs 0015, 0016 and 0017, and Amendment 1 to ADR 0014.
- `docs/rules.md`, the numbering authority for the release rules (`E1` to `E8`, `H1` to `H10`), an adoption matrix for the four registries
  labelled "not verified by tooling", and `tools/check_rules_refs.py`, which keeps this repository's side true. Cross-repository citations are
  prefixed (`4217/H7`).
- `tools/check_doc_paths.py`: every `docs/` path a document cites must exist. Gate steps 28 to 30.
- `tests/test_wrapper_lookup_contract.py`, the `lookup_contract` group of `tests/cross_language_consistency.json` (14 vectors and 25
  invalid-input cases), and the suites that read it in JavaScript (`lookup_contract.test.js`), Go (`lookup_contract_test.go`) and Rust (the
  `lookup_contract` module).
- 36 mutants: 32 in `tests/test_v195_mutations.py` and 4 more in `tests/test_release_harness_mutations.py` (35 there now). Every one is killed.
  The suite is 2046 tests collected, from 1889 at v1.9.4.
- The closing section of `docs/audits/third-pass.md`: every finding with the release that closed it and the test or tool that holds it, the
  lessons, and the list of what the fourth audit takes up.

### Changed

- The gate is 30 steps (it was 28): `check_doc_paths.py` and `check_rules_refs.py` are new, and the verification-document step runs `--all`.
- `RELEASE_PATTERN.md` points at `docs/rules.md`, no longer says "Four rules" above thirteen, and has a review-history entry.

### Not changed

- `check_workflows_covered` still exempts workflows by name prefix; exempting by trigger is on the fourth audit's list.
- Rust's collection accessors still return hash-map order; `by_country(None)` and `pegged_to(None)` still raise `AttributeError` in Python.
  Both are recorded as findings for the fourth audit. No registry data changed.

### Corrections

- The entries for 1.9.0, 1.9.3 and 1.9.4 and the 1.9.1, 1.9.3 and 1.9.4 verification documents call the audit file `docs/audits/fifth-pass.md`;
  it is `docs/audits/third-pass.md`. Those documents carry a dated correction note; the sentences are unchanged.
- The 1.9.3 and 1.9.4 verification documents say there are 21 non-ISO currencies; there are 22.

---
## [1.9.4] — 2026-10-28

The release script is tested the same way the registry is. The audit (`docs/audits/fifth-pass.md`) found that `scripts/release.sh`,
the biggest check in the system, had no test that ran it from start to finish or forced most of its failures (P5-07). This
release writes the script's semantics down first ([ADR 0014](./docs/decisions/release-harness.md), Proposed until the owner
commits it), then runs the real script against a fake remote and makes every path in it fail on purpose.

**For consumers.** The release script is now tested the same way the registry is. Every precondition, every bump, every error
path has a test that forces its failure. A release that would have shipped a broken commit now fails before the commit.

### Fixed

- **Six of the seven version bumps could do nothing and let the release finish (P5-07).** With a site's pattern gone, the
  release exited 0 and shipped that site at the old version (the CHANGELOG miss was caught only later, by the gate). Each
  bump now fails loudly, names the site, and reads its result back. One of them also rewrote the first `"version"` anywhere
  in `iso4217.json` when `meta.version` was missing; it now addresses `meta.version` only.
- **`--force` could not do what it said (P5-07).** It let an existing tag through and then failed at the end, and the tag
  check never asked origin, so a tag that existed only there was not seen. The tag state is now read from origin first.
  `--force` recreates a tag that exists only locally (a release whose tag push failed). A tag on origin is never moved.
- **The release script pushed a verification document that its own check rejects (P5-07).** The stub had `TODO` markers and
  failed CI until someone edited it. The script now writes a complete document (tag commit, CI run ids, the output of every
  gate step), checks it before committing it, and does not commit it if it fails.
- **`--dry-run` only printed a plan (P5-07).** It now bumps, regenerates and runs the whole gate on a throwaway copy of the
  tree, so it says whether the gate would pass, and it never touches your working tree.

### Added

- ADR 0014, `tests/test_release_harness.py` (111 tests that run `release.sh` from `main()` against a bare git remote and
  a stub `gh`), and `tests/test_release_harness_mutations.py` (31 mutants of the script, every one killed).
- `scripts/bump_version.py`: one call per site, idempotent, fails loudly, never reads the clock.

### Changed

- Exit codes. 0 success, 1 a precondition found a problem, 2 usage, 3 could not run, 4 a generator, bump or the gate failed
  (tree modified, nothing committed), 5 commit or push failed, 6 CI not green, 7 the tag failed, 8 the verification doc
  failed. Each is a different recovery. The meanings of 0 to 3 are unchanged.
- The four older `tests/test_release_*.py` files define the new helper and assert the new codes.

### Not changed

- The gate is still 28 steps; the new tests run inside the existing `pytest tests/` step.
- `check_workflows_covered` still exempts workflows whose names start with `monitor`, `fetch`, `refresh`, `update` or
  `schedule`.
- A re-run on a later day still rewrites `meta.updated` to that day.

---
## [1.9.3] — 2026-10-27

The four wrappers produce identical numbers for every input. The audit (`docs/audits/fifth-pass.md`) found the four wrappers
diverging numerically (P5-04). Measuring them confirmed its table: the rounding mode was never the problem, since all four
already round half away from zero and the `100.005 -> 10001` fixture vector holds. The disagreements were in `format`,
in overflow, in NaN and infinity, and in two rounding edges the audit did not list. This
release writes the contract down first ([ADR 0013](./docs/decisions/wrapper-numeric-contract.md), Proposed until the
owner commits it) and then makes every wrapper pass one shared fixture group.

**For consumers.** The four wrappers now produce identical numbers for every input. `to_minor` now returns an error
instead of a wrong number when the result doesn't fit in int64. Python and JavaScript previously returned correct big
integers on 18-decimal tokens; they now raise, matching Go and Rust. A bignum API is planned. The `format` function now
agrees with `to_minor` on tie-breaking, so an amount shows the same cents it converts to.

### Fixed

- **`format` disagreed with `to_minor` and with the other wrappers (P5-04).** `format(0.125, USD)` was `$0.12` in Python,
  Go and Rust and `$0.13` in JavaScript while `to_minor` gave 13. `format` now rounds exactly as `to_minor` does and
  prints that value, in every wrapper.
- **Python truncated JPY (P5-04).** `format(2.9, JPY)` was `¥2`; it is `¥3`. JavaScript rounded `-2.5` to `-2` for JPY
  (`Math.round`); every wrapper now gives `¥-3`.
- **Go returned `INT64_MIN` for a large positive amount (P5-04).** `ToMinor(1e17)` on a 2-decimal currency returned
  `-9223372036854775808` (amd64). Go and Rust now panic, with the message "amount too large", instead of returning a wrong
  or saturated number, and both gain a variant that returns an error.
- **Non-finite amounts formatted differently everywhere (P5-04).** NaN is `$nan` and infinities are `$inf` and `$-inf`
  in all four wrappers. Go's `Format(+Inf)` was the malformed `$+,Inf`; JavaScript's was `$∞`.
- **Python and JavaScript rounded with `floor(x + 0.5)` (P5-04).** It disagrees with Go and Rust at
  `0.49999999999999994` and loses the half above 2^52 (`to_minor(4503599627370497.0, JPY)` returned `...498`). All four now
  round exactly.
- JavaScript `toMinor` no longer returns `-0`.

### Added

- `ToMinorChecked`, `ErrNonFinite` and `ErrOverflow` (Go); `try_to_minor` and `MinorError` (Rust). The existing `ToMinor` and
  `to_minor` keep their signatures.
- ADR 0013, the `numeric_contract` group in `tests/cross_language_consistency.json` (83 vectors, every expected value
  computed by `tests/numeric_contract_oracle.py`), a contract test in each wrapper's own suite, and
  `tests/test_wrapper_numeric_contract.py`. A sweep of 29 mutants, including the v1.9.2 behavior of each wrapper, is
  killed by these tests.

### Changed

- `to_minor` raises `OverflowError` (Python) or `RangeError` (JavaScript) for a float or int whose rounded result does not fit in
  int64. A Python `Decimal` is unaffected: it stays exact and unbounded.
- `format` for 18-decimal assets prints the exact digits of the rounded double (`1.15` ETH is `Ξ1.149999999999999872`).
- JavaScript `format` no longer uses `Intl` or `toLocaleString`, so it does not depend on the runtime's locale data.
- Python `format(Decimal)` rounds half away from zero (it was half-even), matching `to_minor`.

### Not changed

- The rounding mode, `from_minor`, every existing fixture vector, and two behaviors that are consistent across wrappers
  and under review: 0-decimal currencies print without thousands separators, and a negative amount that rounds to zero
  prints `$-0.00` (JPY: `¥0`).

---
## [1.9.2] — 2026-10-26

A consumer who downloads the wheel gets a valid registry. The third-pass audit (`docs/audits/third-pass.md`) found the Python wheel shipping a schema that rejected
its own registry (P5-01), 25 countries where ISO 4217 and ISO 3166 name different currencies and nothing looked (P5-03),
and a line-ending policy that covered three file types (P5-06). This release decides each one in an ADR first
([0010](./docs/decisions/country-currency-taxonomy.md) is still Proposed: six rows await a read of the ISO 4217 page,
[0011](./docs/decisions/wheel-contents.md), [0012](./docs/decisions/line-ending-policy.md)) and then closes it with a
check that is proven able to fail. The registry gains four `countries[]` entries; the schema is unchanged.

**For consumers.** The Python wheel now ships only the registry; the bundled schema, which rejected that registry, is
gone, and the schema to validate against is the one at the release tag. Four territories (American Samoa, the United
States Minor Outlying Islands, the Åland Islands and the French Southern Territories) now carry their currency in the
registry. The 21 other countries where ISO 4217 and ISO 3166 differ are listed in `docs/COUNTRY_CURRENCY_ALLOWLIST.md`,
each with a reason. Every text file in the repository is LF, and CI now checks a Windows checkout.

### Fixed

- **The wheel shipped a schema that rejected its own registry (P5-01).** `wrappers/python/schema.json` was the v1.3.0
  schema and gave 314 errors against the v1.4.0 registry beside it. Nothing read it. The wheel and the sdist no longer
  ship a schema (ADR 0011). `tests/test_wheel_contents.py` builds the real wheel, installs it in a clean virtualenv, and
  validates the installed registry against the repository's schema; the same tests fail on the v1.9.1 packaging.
- **Country-currency drift was undetected (P5-03).** `check_country_codes.py` asked whether a country code resolves and
  never whether the currency agrees. Moving Germany to USD exited 0. `--membership` now compares both directions
  against the vendored ISO 3166 snapshot and the reviewed allow-list. It also fails on a stale allow-list entry.
- **Only `*.csv`, `*.tsv` and `VERSION` were pinned to LF (P5-06).** `.gitattributes` now carries `* text=auto eol=lf`
  and explicit rules for `*.sh`, `*.py`, `*.json` and `*.sql` (ADR 0012). `tools/check_line_endings.py` fails on a CR
  byte in any text file, including one not yet added to git.

### Changed

- **Four territories joined `countries[]` (P5-03, ADR 0010).** AS and UM on USD, AX and TF on EUR, each as `territory`.
  ISO 3166 assigns those currencies; the registry was silent. The countries Parquet, `currencies_by_region.parquet` and
  the four wrapper copies were regenerated.
- **The gate is now 28 checks** (`check_country_codes.py --membership` and `check_line_endings.py`). CI has one job for
  each, and three Windows jobs run `check_line_endings.py`, `vendor_iso3166.py --check` and `check_release_claims.py`
  with `core.autocrlf=true` set before checkout.

### Removed

- `windows-verify-manifest.txt`: v1.5.1 hashes that nothing read and that no longer matched the files.

### Added

- `docs/COUNTRY_CURRENCY_ALLOWLIST.md` (25 entries) and ADRs 0010 to 0012.
- Mutation cases for both new checks in `tests/test_gate_mutations.py` (rule 10), and a sweep of 16 mutants over the new
  checks and the wheel test.

---
## [1.9.1] — 2026-10-25

The gate learns to fail. The third-pass audit (`docs/audits/third-pass.md`) forced four gate tools to exit 0 and all
1,421 tests stayed green. This release adds the tests that make every gate tool prove it can fail (P5-02), the rule that
requires them (R10), a check that keeps `docs/AUDIT.md` true (AD), CI and gate parity (P5-05), the fix for the
`check_release_claims.py --audit` crash (P5-08) and `vendor_iso3166.py --check-upstream` (F31). No registry data change;
no schema change. The other audit findings are queued for later releases.

### Fixed

- **`check_release_claims.py` crashed on Parquet files (P5-08).** `check_claim` read every claimed file as UTF-8 before
  looking at the claim's shape, so the v1.7.4 existence claims on `.parquet` files raised `UnicodeDecodeError`, and so did
  `--audit` (hygiene rule 6c's mechanism) and `check_release_claims.py 1.7.4`, exiting 1 like a finding. An existence
  claim no longer reads the file; a `contains` or `absent` claim on a non-text file now fails with a message. `--audit`
  has tests, including one over the real manifest.
- **CI and the release gate ran different checks (P5-05).** The 277-test CLI suite (`wrappers/python/tests/`) ran only in CI
  and is now a gate step. `npm run lint` ran nowhere and now runs in CI and in the gate through `tools/check_js_lint.sh`.
  The two Python pytest commands in `validate.yml` now pass `--fail-on-skip` (the CLI suite gets the flag through
  `wrappers/python/tests/conftest.py`, which loads the repository's `tests/conftest.py`). `tests/test_ci_parity.py` fails
  when a workflow pytest command lacks the flag, a workflow runs a tool the gate does not, or a workflow's pytest target
  is not covered by a gate step. The gate is now 26 checks.

### Changed

- **The JavaScript dependency audit now includes dev dependencies.** CI installs and runs eslint, so `npm audit` no
  longer passes `--omit=dev`. The release machine needs `npm` for the lint gate step; a missing `npm` is exit 3 and fails
  the gate.

### Added

- **Every gate tool is now tested in its failing state (P5-02).** `tests/test_gate_mutations.py` breaks one thing in
  a copy of the project per case, runs the real tool, and asserts its exit code, for `check_country_codes`,
  `check_version_consistency`, `sync_wrappers --check`, `enrich_field --check` (all four fields),
  `check_snapshot_freshness`, `check_registry_freshness` (the 180/181-day boundary), the five exporters' `--check`
  modes, `validate`, `check_mojibake` and `check_release_claims`. A meta-test fails when a tool joins the gate
  without a case or a written exemption. Before this, forcing `check_country_codes`, `check_version_consistency`,
  `sync_wrappers --check` or `enrich_field --check` to exit 0 left all 1,421 tests green.
- **Hygiene rule 10 (R10): a check that cannot fail is not a check.** `RELEASE_PATTERN.md` states it, cites P5-02, and
  names its enforcement (`tests/test_gate_mutations.py`). The numbering collides with ISO 3166's rules 10 to 19
  (P5-10); the rule is proposed to the siblings.
- **`tools/check_audit_table.py` derives `docs/AUDIT.md` from the tree (AD).** It reads `tools/`, the workflows and
  `run_gate()` and compares the `--check`, CI and Gate columns row by row; exit 0 match, 1 disagreement, 2 fatal. It is
  a gate step (the gate is now 24 checks) and a CI job. The table was true when the fifth-pass audit re-derived it;
  nothing kept it true.
- **`vendor_iso3166.py --check-upstream` (F31).** Lists the ISO 3166 tags with `git ls-remote --tags`, takes the highest
  stable `vX.Y.Z` and compares it with the vendored `source_version`: exit 0 current, 1 behind (or not an upstream tag),
  2 no stable tags or bad flags, 3 the tags could not be read. It is not a gate step (it needs the network, and a new
  upstream tag with no data change should not block a release). Against the vendored v1.8.0 it reports behind: ISO 3166
  v1.8.1 exists and changes no data.

### Notes

- **Fifth-pass audit complete.** 11 new findings (P5-01 through P5-11) and 2 meta-additions (R10, AD) identified; the
  report is `docs/audits/fifth-pass.md`. Queued for v1.9.1 through v1.9.5.

---
## [1.9.0] — 2026-10-22

The wrappers and the CLI: the npm package carries its data, the four wrappers fail the same way on malformed data, and
the CLI stops crashing, stops echoing terminal escapes, and stops losing digits. Audit findings F6, F13, F14, F15 and
F28, with F27 (cleanup) and F30 (CI topology) folded in and F29 recorded as accepted. No registry data change, no
schema change; the vendored ISO 3166 snapshot is re-vendored (see Changed). The Python wrapper's API gains a Decimal
overload.

### Fixed

- **The npm package shipped without its data (F6).** `package.json` listed `iso4217.json` under `files`, but the file
  was not in `wrappers/javascript/`, and `npm pack` omits a missing entry silently: the tarball held `index.js` and no
  registry, and an installed package could not find its data unless the caller's working directory held one.
  `tools/sync_wrappers.py` now keeps a fourth copy, `wrappers/javascript/iso4217.json`; a test packs the real package,
  reads the tarball, installs it into an empty project and loads it.
- **`iso4217 --registry <directory>` died with an `IsADirectoryError` traceback and exit 1 (F14).** It now exits 3 with
  a message, like every other unusable registry; so do unreadable paths and paths through a file.
- **The CLI echoed untrusted text into the terminal (F15).** `iso4217 lookup $'\x1b]0;PWNED\x07'` set the window title.
  Every error message that echoes input, argparse's own included, now escapes control, format, surrogate and
  line-separator characters (`\x1b`, `\u202e`); ordinary text, Windows paths and non-ASCII letters are untouched.
- **`iso4217 minor` and `format` lost digits through `float()` (F28).** `minor 99999999999999999999 USD` now prints
  `9999999999999999999900`. Amounts are parsed as `decimal.Decimal`; `NaN` and `Infinity` are still refused (exit 2);
  amounts of more than 100 integer digits are refused instead of computed. **Output changes** for decimal ties a binary
  float cannot hold: `minor 1.005 USD` is now `101` (it was `100`).

### Changed

- **One strict validation pass and one documented error type per wrapper (F13).** A malformed registry now fails at load,
  with the same message shape in all four languages, `malformed registry data: <JSON path>: <reason>`: Python
  `RegistryDataError` (a `ValueError`), JavaScript `RegistryDataError` (an `Error`), Go an error wrapping
  `ErrMalformedRegistry`, Rust `Err(String)` starting with that text. The contract is `docs/WRAPPER_VALIDATION.md`;
  `tests/cross_language_consistency.json` gains `malformed_registry_tests` (33 registries to reject with the path each
  must name, 6 to accept), so `tools/check_cross_language.sh` exercises all four. **Behaviour change:** Python no longer
  raises `json.JSONDecodeError` or `UnicodeDecodeError` for an unparsable file; both are `RegistryDataError` (still a
  `ValueError`). The CLI maps it to exit 3.
- `Currency.to_minor()` and `Currency.format()` in the Python wrapper accept a `Decimal` and convert it exactly (round
  half away from zero). `int` and `float` behave as before.

- **Cleanup (F27).** Unused imports removed: `hashlib` and `defaultdict` in `tools/update_from_iso.py`, the unused
  `jsonschema` import line in `tools/validate.py` (`SchemaError`, and `validate` with it), `overload` in the Python
  wrapper. `pyyaml` leaves the Python dev extra (nothing imports it) and `CONTRIBUTING.md` stops saying it is needed.
  `npm run lint` failed because `eslint` was not a dependency: it is now in `devDependencies`, exactly pinned, with an
  `eslint.config.js` (ESLint 9 and later will not run without one). `tools/check_mojibake.py` scanned by suffix and so
  skipped eight text files (`.gitattributes`, both `.gitignore`, `LICENSE`, `VERSION`, `MANIFEST.in`, `go.mod`,
  `go.sum`); it now scans them by name. The five `.parquet` outputs are binary and stay skipped.
- **CI topology (F30).** In `validate.yml`, `validate-wrappers` no longer waits for `validate-json`; both start once their
  export and sync checks have passed. Dependency caches: pip (four jobs), npm and Go (their legs of the wrapper matrix)
  and Rust through a SHA-pinned `Swatinem/rust-cache`, because `dtolnay/rust-toolchain` has no `cache` input. Each cache
  names its dependency file (`cache-dependency-path`) because this repo has none of the default ones and setup-python and
  setup-node fail the step without one. The JavaScript audit now runs `npm audit --omit=dev`: it audits what ships, as
  before, instead of the linter's dependency tree. The Go leg of the matrix runs on a newer Go than `wrappers/go/go.mod`
  declares (1.21), as it has since 1.8.5.
- `tools/iso3166_snapshot.json` re-vendored from ISO 3166 v1.8.0. Closes six releases of drift (v1.7.0 through v1.8.0),
  including the independent field correction in v1.7.3 and the note provenance fix in v1.7.4. `check_snapshot_freshness.py`
  did not catch this because it checks `review_by`, not source-version drift; that gap becomes F31 in v1.9.1.

### Added

- `docs/WRAPPER_VALIDATION.md`, `tests/test_js_package.py`, and tests for each item: the schema of the shared fixture in
  all four wrapper suites, directory and escape cases in `wrappers/python/tests/test_cli.py`, Decimal cases in both the
  wrapper and the CLI.
- Claims for all of the above in `tools/release_claims.json`; `doc-facts` asserts the CLI no longer parses amounts with
  `float()`.

### Notes

The duplicated code in `tools/` (e.g., `load_registry`, `_atomic_write_binary`) is accepted by design. Each tool is deliberately self-contained so it can be read, run, and reviewed alone.

Audit closure. All 30 findings from the v1.7.11 audit are either closed (F1–F28, F30) or explicitly accepted (F29). F31 (upstream-drift detection) is a new finding surfaced during the v1.9.0 release cycle and is scheduled for v1.9.1.

### Not in this release

- `iso4217 major` still prints its result through `float` (`from_minor()` returns a float), so a very large minor amount
  loses digits on output. Its input is already an exact `int`.
- JavaScript cannot tell `2.0` from `2`, so it accepts an integral float for `minor_units`; Python, Go and Rust reject it.
- The wrappers do not check for duplicate currency codes; the last one wins, as before.
- The release gate runs `pytest tests/` only. `wrappers/python/tests/` (the CLI suite) runs in CI, not in the gate.
- The `check-wrapper-sync` job's `git diff` list still omits `wrappers/python/iso4217.json` (`sync_wrappers.py --check`
  covers it in CI and the gate). `docs/LAYERS.md` and `CONTRIBUTING.md` still describe two or three wrapper copies, not four.
- `CONTRIBUTING.md` still says "As of v1.8.4". Nothing bumps that line.
- Other unused imports remain, outside the F27 list: `subprocess`, `Set` and `Tuple` in `tools/update_from_iso.py`,
  `from email import errors` in `tools/validate.py`, and ones in `enrich_field.py`, `export_aggregated.py` and
  `refresh_market_caps.py`. No check enforces it.
- `npm run lint` is not run in CI, and the Go leg of the CI matrix does not test the minimum `go 1.21` the module declares.

---
## [1.8.5] — 2026-10-20

Input hardening: `tools/validate.py` stops passing when it could not run, stops crashing on hostile input, and rejects
what `json.loads` silently accepts; the vendored ISO 3166 snapshot records its own hash. Audit findings F10, F11, F12,
F21 and F26. No data change, no schema change, no change to `RELEASE_PATTERN.md`.

### Fixed

- **`tools/validate.py` exited 0 when its schema layer did not run (F11).** A missing `schema.json` appended a warning
  and the run ended in "VALIDATION PASSED". The warning was never printed either: `validate()` rebuilds its warning list
  from the error list at the end, so the one it had appended was discarded. A missing schema file (default location or
  `--schema`) now exits 2, a missing `jsonschema` package exits 3, and `--no-schema` skips the layer on purpose and says
  so (`SCHEMA_SKIPPED`). An empty schema object `{}` was treated as "not found"; it is a schema.
- **Hostile input crashed `tools/validate.py` with a traceback and exit 1 (F10),** the code that means "a problem was
  found". Deep nesting (`RecursionError`), an integer of thousands of digits (`ValueError`), invalid UTF-8
  (`UnicodeDecodeError`) and a non-object root (`AttributeError`) now exit 2 with `FATAL: <file>: <reason>`. Integer
  literals are capped at 100 digits by the parser's own hook, so the result does not depend on the Python version. The
  schema file goes through the same loader.
- **The loader accepted duplicate keys and non-standard numbers (F12).** A file whose first `"version"` was wrong and
  whose second was right passed. Duplicate keys at any depth, `NaN`, `Infinity`, `-Infinity` and numbers that overflow
  to infinity (`1e999`, not named in the finding) now exit 2.

### Added

- `snapshot_sha256` in `tools/iso3166_snapshot.meta.json`, written by `tools/vendor_iso3166.py` and checked first by
  `--check`, before the tag is fetched; a missing or malformed value exits 2 (F21).
- `tests/test_validate_schema_guard.py`, `tests/test_validate_hostile_input.py`, `tests/test_validate_strict_json.py`:
  every case runs the tool as a subprocess and asserts the exit code and the absence of a traceback. New tests in
  `tests/test_vendor_iso3166.py` (a mutated snapshot fails the hash check before any fetch) and
  `tests/test_check_readme_drift.py`.
- `tools/check_readme_drift.py` documents that it needs a git work tree and reads the index, not the disk (F26).
- Claims for all of the above in `tools/release_claims.json`; `doc-facts` asserts `tools/validate.py` no longer carries
  the two warning codes it used to swallow.

### Not in this release

- A registry whose root is an object but whose shape is wrong below it (`"currencies": []`) still reaches the domain
  validators and ends in an `AttributeError` traceback with exit 1. Only the four input classes of F10 are caught.
- Only `tools/validate.py` is hardened. The other loaders of `iso4217.json` (the exporters, `update_from_iso.py`) are
  unchanged.
- `--check` on the snapshot already byte-compared it with the tag when the network was up. The hash adds a verdict
  before any network access, a value that shows in the meta diff, and a test that runs offline; it does not catch
  anything the byte comparison missed.
- F26 as written ("fails ungracefully without git") was fixed in 1.8.3 (exit 3, no traceback). 1.8.5 documents the
  requirement; it changes no behaviour.
- `CONTRIBUTING.md` still says "As of v1.8.4". Nothing bumps that line.

---
## [1.8.4] — 2026-10-20

Eleven items from the ISO 3166 and ISO 10383 review threads: a reachability table for every tool, the rule for which
layer compares bytes and which compares content, two `release.sh` tag fixes, the coordination-note rule, four stale
documentation lines, and dependency audits in CI. No data change. One description change in `schema.json`.

### Fixed

- **`release.sh` tag verification.** The message file is checked non-empty before the tag is created. The recorded
  message is compared with `$(...)` and `[[ ]]` before the push, as before; what is new is that `git tag -d` on a
  mismatch is checked. Under `set -e` a failing delete used to stop the script with git's own exit code before `fail`
  printed anything, leaving a local tag that nothing reported (A12).
- `release.sh` passes `--cleanup=verbatim` to `git tag`, so git records the message file exactly as written instead of
  running the whitespace cleanup over it (A13).
- `docs/LAYERS.md` named ISO 3166 v1.5.2 as the vendored snapshot; it is v1.6.9 (G1).
- `CONTRIBUTING.md` said "As of v1.5.0: registry is `1.5.0`, Python package is `1.1.0`"; it now says 1.8.4 for both (G2).
- The README tool tree omitted `tools/vendor_iso3166.py` (G3).
- `schema.json` described `meta.amendment_date` as an effective date; the field holds the date printed on the amendment
  PDF (G4). This closes the limitation recorded under "Not in this release" in 1.8.0.

### Added

- `docs/AUDIT.md`: every tool in `tools/`, its `--check`, its CI workflow and its gate status, in three categories, with
  the gaps listed. Operator-hygiene rule 8 links to it (A10).
- `RELEASE_PATTERN.md`: "CURATED vs AGGREGATED comparison" (A11), including the two CURATED Parquet files as the
  documented exception; "Coordination notes" (A14); operator-hygiene rule 9, "Every lockfile is audited on every
  push" (H9b).
- CI: `cargo audit`, `npm audit --audit-level=high`, `pip-audit` and `govulncheck ./...` run in the
  `validate-wrappers` job. The Rust and JavaScript jobs generate their lockfile first (both are gitignored);
  `pip-audit` reads `requirements-ci.txt`. `cargo-audit` is installed with a SHA-pinned `taiki-e/install-action`. The Go
  job's `setup-go` moves from 1.21 to a supported release so `govulncheck` is not scanning an end-of-life standard
  library; `wrappers/go/go.mod` still says `go 1.21`. They are polled by `release.sh`, not gate steps (H9a).
- `tests/test_release_tag.py`: a failing `git tag -d` aborts and says the tag still exists; source checks for the
  agreed forms.
- Claims for all of the above in `tools/release_claims.json`; `doc-facts` asserts `release.sh` contains neither
  `diff -q` nor the old cleanup flag.

### Not in this release

- `tools/export_parquet.py` and `export_countries_parquet.py` compare logical content, not bytes, against the A11 rule
  as worded. `pyarrow` is pinned, so a byte comparison is possible; it is a separate decision.
- `docs/AUDIT.md` is not checked by any tool. `parse_source.py` runs neither in CI nor in the gate and no decision
  records why. `update_from_iso.py` and `refresh_market_caps.py` are out of CI and the gate by design (manual,
  network-dependent); the table says so.
- The Go wrapper is no longer tested in CI on the minimum Go it declares (`go 1.21`).
- The JavaScript audit has no dependencies to audit. The audits run on push only, so an advisory published between
  pushes is seen at the next push.
- `wrappers/python/schema.json` is not synced by `sync_wrappers.py` and differs from the root `schema.json`.
- `docs/LAYERS.md` still names `check_country_codes.py --refresh-from` as the snapshot's refresh command;
  `vendor_iso3166.py` writes it. `CONTRIBUTING.md` still calls wrapper versions independent; they move together.

---
## [1.8.3] — 2026-10-19

Six audit findings (F5, F16, F18, F20, F22, F23), the amendment row in the versioning policy, and the lessons from the
ISO 10383 round-trip. Tooling, tests and documentation; no data change and no schema change.

### Fixed

- **`tools/check_release_claims.py` silently ignored every claim key except `file` and `contains`.** A claim
  `{"file": ..., "absent": ...}` passed as "file exists". It now supports `absent`, fails on any unknown key and on a
  missing file for every claim shape, and checks a top-level `"doc-facts"` list on every run, for every release.
- `tools/vendor_iso3166.py` read the clock: `--vendored-at` defaulted to `datetime.now`. It is now required in write mode.
- `CONTRIBUTING.md` step 3 listed four generators; `release.sh` runs six. A contributor following it got a red
  `export_aggregated.py --check`. The list is the release script's, and a test keeps the two equal (F5).
- `tools/validate.py` cited ADR 0006 for schema-version consistency (ADR 0009) and ADR 0005 for numeric-code reuse
  (ADR 0008). Nothing checked ADR citations in tools; a test now does (F16).
- `tools/check_registry_freshness.py` printed `check_snapshot_freshness.py` as its own name, in `--help`, its docstring
  and its report header; `docs/PROVENANCE.md` attributed the 180-day check to the snapshot tool (F18).
- Exit codes (F20): `check_verification_doc.py` and `check_readme_drift.py` exited 3 for a missing local input, the
  code the convention keeps for "could not run"; both now exit 2. `check_readme_drift.py` with git absent was an uncaught
  traceback, exit 1, which reads as drift; it now exits 3. `check_verification_doc.py` had no tests.
- `docs/JOINS.md` gave a hard-coded count at ISO 3166 v1.5.2; it now says what the check reports.

### Added

- Absence claims in `doc-facts`: `tools/vendor_iso3166.py` must not contain `date.today(`, `datetime.now(`, `time.time(`,
  `random.` or `uuid.uuid4(`, and `scripts/release.sh` must not contain `&& info `. The tokens end at the open parenthesis
  because `datetime.now()` is not a substring of `datetime.now(timezone.utc)`. `tests/test_check_release_claims.py`
  evaluates them on every pytest run and parses the tool's syntax tree for aliased calls.
- `docs/PROVENANCE.md` section 9: a per-field table, 46 rows (field, where, source, refresh trigger, checked by), and
  `tools/check_provenance.py`, which fails when a field of `iso4217.json` has no row, a row names a missing field, a cell
  is empty, or "Checked by" names a file that does not exist. CI job and gate step; the gate is now 23 steps (F22).
- `docs/JOINS.md`: the `region` and `subregion` edge from ISO 3166, consumed by `export_aggregated.py` (F23).
- Versioning policy: an ISO amendment that changes which currencies are active is Minor, not Patch (`CONTRIBUTING.md`,
  `README.md`).
- `RELEASE_PATTERN.md`: corollary "pin the render, not only the settings"; the exit-code convention (0 ok, 1 finding,
  2 fatal or usage, 3 could not run); "Asserting on prose"; the rule 6d paragraph on reading a structured file as stored.
- Tests: ADR citations, tool self-names, CONTRIBUTING against `release.sh`, the versioning policy, `check_verification_doc.py`.

---
## [1.8.2] — 2026-10-17

Closes the ISO 3166 v1.6.9 exchange: the vendored snapshot gets a tool and a CI check, the enrichment tool gets a CI
check, four rules are written down, and two docstring notes are corrected. One data change: the vendored snapshot.

### Fixed

- **`tools/iso3166_snapshot.json` was not a copy of any ISO 3166 release.** It was labelled v1.6.7, but BG `currency_codes`
  had been edited by hand to `["EUR"]` before ISO 3166 shipped that change (`docs/v1.8.0-verification.md` records it as vendored
  ahead of its source). It is now byte-identical to v1.6.9. Against the old file that changes BG `last_verified` and `note`,
  and the snapshot's own `meta.version` and `updated`; no currency code changes and `check_country_codes.py` is unaffected.
- `tools/check_mojibake.py` docstring: the entry attributed to a check mark is the Latin-1 corruption of the Mathematical
  Operators block, and the entry attributed to box drawing is the Latin-1 corruption of General Punctuation. Box drawing
  corrupts to a different prefix that no pattern covers; the docstring now says so, and tests compute the provenance.
- `tools/enrich_field.py` docstring: `--field` is required.
- `release.sh`: `regenerate_artifacts` wrote each generator as `cmd >/dev/null && info ...`, and a failure in a
  non-final position of an `&&` list does not trigger `set -e`. A failing generator now stops the release and is named.

### Added

- `tools/vendor_iso3166.py` with `--check`: the snapshot is vendored byte for byte, and `--check` calls the same builder the
  write path calls, compares the snapshot with the ISO 3166 tag named in `tools/iso3166_snapshot.meta.json`, and compares
  `source_version` with the source's own version. Exit 3 when the tag cannot be fetched. `tests/test_vendor_iso3166.py` is new.
- CI: job "ISO 3166 snapshot matches its source" runs `vendor_iso3166.py --check`; `enrich_field.py --check` runs for all four
  fields (four jobs). Both are also release-gate steps (invariant 5): the gate is now 22 steps.
- `RELEASE_PATTERN.md`: invariant 5 covers the commands that produce what the release commits (ISO 3166 v1.6.9); operator-hygiene
  rule 8, every tool proves its own reachability (ISO 3166 v1.6.9); a "Version-pinned byte outputs" section with its settings
  corollary (ISO 3166 v1.6.8 and `4b272e5`).

---
## [1.8.1] — 2026-10-16

Five tooling and documentation fixes from the ISO 3166 v1.6.8 review. No data changes; no schema changes.

### Fixed

- `release.sh`: the orphan-variable check never ignored comments. It filtered comment lines out of `grep -n`
  output, where every line starts with `N:`, so the filter matched nothing and a `$VAR` named in a comment
  aborted the release as an undefined variable. The filter now anchors after the prefix. A trailing comment
  on a code line is still scanned.
- `tools/check_mojibake.py`: two signatures added, the Windows-1252 reading of the prefix shared by dashes,
  curly quotes and ellipses, and the U+FFFD replacement character. The docstring described U+201A as a
  corrupted em dash; it is what a corrupted euro sign leaves behind. `tests/test_check_mojibake.py` is new;
  the checker had no tests.

### Changed

- `requirements-ci.txt`: `pyarrow>=26,<27` → `pyarrow==26.0.0`. Every Parquet footer records the pyarrow
  version that wrote it.
- `tools/check_snapshot_freshness.py` docstring: names the two freshness mechanisms, scheduled re-verification
  and the consumer's cross-reference check, and says not to merge them.
- `RELEASE_PATTERN.md`: new section "The `[Unreleased]` rule" (presence, not position).

---
## [1.8.0] — 2026-10-16

Amendment 180 applied: Bulgaria joins the euro on 2026-01-01 and BGN becomes a historic code.

### Changed

- **BGN moved from `currencies.active` to `currencies.withdrawn`** (withdrawn 2026-01-01, replaced by EUR at 1.95583), shaped like HRK. A consumer that looks BGN up in `active`, or lists the EUR-pegged currencies, no longer finds it. Active 167 → 166, withdrawn 135 → 136.
- Bulgaria (`BG`) added to the EUR `countries[]` as `issuing`.
- `meta.amendment` and `source.last_amendment_applied` 179 → 180. `meta.amendment_date` and `source.last_amendment_date` now hold the date printed on the amendment's PDF, 2025-09-22 (see `docs/PROVENANCE.md`). `source.last_verified` 2026-07-29 → 2026-10-15.
- `tools/iso3166_snapshot.json` re-vendored from ISO 3166 1.6.7, where BG's `currency_codes` is `["EUR"]`.
- `tools/check_amendments.py`: `KNOWN_LATEST_AMENDMENT` 179 → 180; the history entry for 179 is corrected (its date and "no currency additions" were wrong).

### Added

- **XAD**, Arab Accounting Dinar (numeric 396, minor unit 2, Arab Monetary Fund), in `non_iso.special_purpose` beside XDR, XUA and XSU. It is the whole content of amendment 179 (PDF 2025-05-02, effective 2025-05-12); earlier releases omitted it. Non-ISO 21 → 22.

### Fixed

- **The registry was created on 2026-07-29 at "amendment 179", ten months after amendment 180 was published (2025-09-22) and seven months after it took effect (2026-01-01). Every release from v1.0.0 to v1.7.15 listed BGN as active.** The amendment monitor that should have caught it reported success on a page it could not parse until v1.7.15.

### Not in this release

- `tools/update_from_iso.py --apply` is unchanged and still must not be used for an amendment.
- `schema.json` still describes `meta.amendment_date` as an "effective date"; the field holds the PDF date.

---
## [1.7.15] — 2026-10-15

The amendment monitor fails closed, CI is pinned, and three release-script
rough edges are gone. Findings F4, F7, F8, F9, and F24 of the v1.7.11 audit, and
the three release-script items from `docs/v1.7.14-verification.md`. No data
changes; no schema changes.

### Fixed

- The amendment monitor could go blind and stay green (F9). When it could not
  read the SIX page, `tools/check_amendments.py` exited 0 and reported the
  hard-coded 179; a page that parsed to no amendment number did the same
  (`parse_failed`, which is what the page does today). It now exits 3, retries
  transient failures three times first, and turns an uncaught exception into
  exit 2 instead of Python's 1 (which meant "new amendment"). The workflow no
  longer uses `continue-on-error`: exit 1 opens the "amendment N detected" issue,
  exit 3 opens or updates a separate "cannot read the SIX page" issue (label
  `monitor-blind`) and turns the run red.
  The page parser is repaired as well: the amendment number is also read from
  the download link's file name (`dl-currency-iso-amendment-180.pdf`; the
  redesigned page shows it nowhere else in its text), so the monitor reads
  amendment 180, which the registry does not yet apply.
- `monitor-amendments.yml` had no `permissions:` block and the repository's
  default token is read-only, so its `issues.create` call could not have
  worked (F8). The job now holds `contents: read` and `issues: write`.
- `validate.yml` ran only when a listed path changed, and the list omitted
  files whose tests live in the suite it runs (F4). It now runs on every push
  to main and every pull request, with no path filter.
- `version-and-hygiene.yml` ran two checks as steps of a job named "Country
  codes resolve" (F24). Each check now has its own job; "Country codes resolve"
  keeps its name. The header no longer states a count.
- `release.sh`: `commit_and_push` no longer opens a pager when run
  interactively; `check_no_orphan_variables` called an undefined `die` and
  now calls `fail`; `print_plan` lists all 17 gate steps, in gate order.

### Added

- Supply-chain pins (F7): all six workflow actions are pinned by commit SHA
  with a version comment; `requirements-ci.txt` pins the CI Python
  dependencies (duckdb exactly) and every pip install reads it;
  `--upgrade pip` and `npm install` are gone; `.github/dependabot.yml`
  covers `github-actions`, `pip`, `gomod`, and `cargo`.
- `check_amendments.py --simulate undetermined|new-amendment`, and a
  `simulate` input on `workflow_dispatch`, to exercise both alert paths
  without contacting SIX.
- Tests (1088 → 1177): `test_check_amendments.py`, `test_monitor_workflow.py`, `test_check_amendments_page.py`,
  `test_ci_supply_chain.py`, `test_ci_job_layout.py`, `test_ci_triggers.py`,
  `test_release_hygiene.py`.

### Changed

- `RELEASE_PATTERN.md` rule 7 cites v1.7.15 (F9) as its fourth instance.
- `docs/PROVENANCE.md` §2 says what the monitor does when it cannot read the
  page.

---
## [1.7.14] — 2026-10-11

Release-script and test-gate patch. Findings F3, F17, F19, and F25 of the
v1.7.11 audit, and operator-hygiene rule 7. No data changes; no schema changes.

### Fixed

- Skipped tests counted as passes. Without pandas, 8 tests were skipped and
  `pytest tests/` still exited 0, so CI and the release gate could be green
  without them (and without the demo test when duckdb was missing). CI now
  installs pandas, and both CI and the gate run `pytest tests/` with the new
  `--fail-on-skip` option; the allowed number of skips is 0.
- The release commit could contain files the release did not mean to change.
  `commit_and_push` ran `git add -A` and committed without showing what was
  staged. It now aborts on any untracked file, prints `git diff --cached --stat`,
  and aborts (unstaging first) if any staged path is not a plain modification.
- Dates were taken from the machine's local clock while CI runs in UTC. The
  release date, `meta.updated`, the CHANGELOG date, `last_verified`,
  `withdrawn_date`, and the freshness and validation comparisons now use UTC.
  The one-day tolerance in `check_registry_freshness.py` stays.
- `RELEASE_PATTERN.md` invariant 7 described a tag message written to a file and
  read back; `release.sh` used `git tag -a -m`. Both `-m` and `-F` also stripped
  every line beginning with `#`, so tag messages lost their `### Fixed` and
  `### Added` headings. The message is now written to a file, tagged with
  `-F <file> --cleanup=whitespace`, read back from the tag object and compared;
  a mismatch deletes the local tag and stops before the push. Tags before this
  release are immutable and unchanged. The stale "nine artifacts" count in
  `RELEASE_PATTERN.md` is removed.

### Added

- `tests/conftest.py` with `--fail-on-skip`.
- Operator-hygiene rule 7 in `RELEASE_PATTERN.md`: a check that cannot run must
  fail, not pass.
- Tests: `test_fail_on_skip.py`, `test_release_commit_and_push.py`,
  `test_utc_dates.py`, `test_release_tag.py`.

### Changed

- `RELEASE_PATTERN.md` — hygiene rule 6c now precedes 6d, and its heading has no
  stray `**`.
- `README.md` — the release-pipeline section describes the four behaviours above.

---
## [1.7.13] — 2026-10-10

Cross-language check fails closed. Finding F2 of the v1.7.11 audit. No data
changes; no schema changes.

### Fixed

- `tools/check_cross_language.sh` — a wrapper suite whose toolchain was
  missing was reported as `skipped` and the script still exited 0
  (`OK: 2 wrapper suite(s) passed, 2 skipped`), so the release gate could pass
  having run two of four suites. Every suite is now required: a suite that
  cannot run is `NOT RUN` and the script exits 3.
- `tools/check_cross_language.sh` — with no toolchain installed it printed
  `OK: 0 wrapper suite(s) passed, 4 skipped` and exited 0; the documented exit 2
  ("no suite could be run at all") was unreachable because skipped suites
  counted toward the total. That case now exits 2.
- `tools/check_cross_language.sh` — the header said CI runs the strict path.
  No workflow calls the script; CI's wrapper matrix runs each suite directly.
  The header is rewritten.
- `scripts/release.sh` — the gate and the dry-run plan wrapped the
  cross-language step in `if [[ -f tools/check_cross_language.sh ]]`, so a
  missing script dropped the step silently. Both guards are removed; a missing
  script now fails the gate step by name.

### Added

- `--allow-skip LANG` (repeatable; python, javascript, go, or rust, any case):
  the only way to excuse a suite. The exception is printed in the output.
- Exit code 3: no suite failed, but a required suite did not run.
- `tests/test_check_cross_language.py` — runs the real script against stub
  toolchains and covers every exit code, the skip path, and `--allow-skip`.

### Removed

- `--strict`. A suite that does not run is now a failure by default, so the flag
  has nothing left to do. Passing it is a usage error that says so.

### Changed

- `README.md` — states that all four toolchains are required and how to excuse
  one.

---
## [1.7.12] — 2026-10-09

Release-script patch. `poll_ci` no longer returns success on any path where
it did not see every polled workflow complete green. Finding F1 of the
v1.7.11 audit. No data changes; no schema changes.

### Fixed

- `scripts/release.sh` — `poll_ci` returned success on three paths where it
  had not polled: `gh` not installed, a run that never appeared (the loop ran
  to the timeout), and the 5-minute timeout itself. `tag_release` ran next, so
  a commit whose CI had not passed could be tagged, contradicting invariant 7
  (tag only on green). Every one of those paths now fails the release.
- `scripts/release.sh` — `gh run list ... 2>/dev/null || echo ""` made a `gh`
  authentication or API error indistinguishable from "no runs yet". A `gh`
  error now fails at once and prints `gh`'s own message.
- `scripts/release.sh` — `poll_ci` returned as soon as the runs it could see
  were green, so a workflow whose run had not been created yet (for example
  `validate.yml` while `version-and-hygiene.yml` had finished) was not waited
  for. It now requires a run for every workflow in `POLLED_WORKFLOWS`.

### Added

- `--poll-timeout N` (seconds, positive integer, default 300). Validated when
  parsed; a bad value is a usage error (exit 2) before anything runs.
- `check_gh_ready` in the preconditions: `gh` must be installed and able to
  list this repository's workflow runs. It runs under `--dry-run` too, so a
  dry-run on a machine that cannot poll CI fails instead of passing. There is
  deliberately no flag to skip polling.
- `tests/test_release_poll_ci.py` — runs `poll_ci` and `check_gh_ready` in a
  bash subshell with stub `gh`, `git`, and `sleep`; covers all of the above.

### Changed

- `README.md` — the release-pipeline section names the `gh` prerequisite and
  the `--poll-timeout` flag.

---
## [1.7.11] — 2026-10-07

CI-only patch. Wires the stores-200 demo test into the `validate-json`
CI job, and acknowledges a divergence recorded by v1.7.10's
verification doc.

### Fixed

- `.github/workflows/validate.yml` — the `validate-json` job did not
  install `duckdb`, so `tests/test_stores_200.py` skipped at
  collection in CI even though it ran in the release gate. The job
  now installs `duckdb` before the test step.
- `.github/workflows/validate.yml` — trailing whitespace left on the
  blank line after the pytest step by commit `82668a0` is removed.

### Note

v1.7.10's CHANGELOG stated that the demo test runs in CI. It did
not: commit `82668a0`, titled "Run stores-200 demo test in CI",
carried only a whitespace change to the workflow file. The tag is
immutable and stays where it is. This release makes the claim true.
`docs/v1.7.10-verification.md` records the divergence.

---

## [1.7.10] — 2026-10-07

Test-only patch. Adds an end-to-end test for `examples/stores-200`,
the companion demo. No data changes; no schema changes.

### Added

- `tests/test_stores_200.py` — reproduces the repository layout in a
  tmp directory, runs the demo unchanged, and asserts the specific
  numbers it prints: the 508-row join fan-out and the
  2,589,336,423 USD-equivalent overcount (Q1), the 7 stores whose
  countries have no region and the 193-of-200 naive join (Q4), the
  0-of-200 negative result (Q5), and the 13.2% pegged revenue share
  (Q6). The module skips cleanly when `duckdb` or `pyarrow` is
  unavailable.
- The test runs in CI alongside the main suite.

### Note

The fixture symlinks the registry's Parquet files and the whole
`tools/` directory into the tmp root, because the demo reads its
inputs from two directories above its own cwd. The fixture was
corrected twice during development, both times because a file the
demo reads was not enumerated. Symlinking `tools/` as a directory
covers any future read from there without a fixture change.

---

## [1.7.9] — 2026-10-07

Tooling-only patch. Adds a check that verifies README.md's structural
claims against the repository, wired into both CI's fast workflow and
the release gate. No data changes; no schema changes.

### Added

- `tools/check_readme_drift.py` — four checks against `README.md`:
  every relative link resolves, every file named in the Project
  Structure block exists, every count claim (`167 active currencies`,
  `sixteen-check gate`, ...) matches its source of truth, and every
  ADR number is unique with every README reference resolved.
- `tests/test_check_readme_drift.py` — eight tests, one per check
  plus the fatal path, each against a minimal fake repo in `tmp_path`.
- The check runs in CI's fast workflow (`version-and-hygiene.yml`)
  and as the fifteenth step of `release.sh`'s gate.

### Changed

- `README.md` — the release-pipeline section now says
  `sixteen-check gate`, matching the gate's sixteen steps. The check
  found this drift the moment it was added; it is the check's first
  catch.

---

## [1.7.8] — 2026-10-07

Three defects surfaced after the v1.7.7 verification; a fourth, in
`tools/export_aggregated.py`, was found while preparing this patch.
No data changes; no schema changes.

### Fixed

- `scripts/release.sh` — `tools/check_country_codes.py` was not in
  the gate. `docs/JOINS.md` claimed it ran "in the release gate and
  in CI"; only CI ran it. Added as the fifteenth gate step, after
  `check_registry_freshness.py` and before `check_cross_language.sh`.
  This restores the invariant 5 rule added in v1.7.6: the gate must
  include every check that runs in CI's fast workflow.
- `wrappers/python/iso4217_cli.py` — piping the CLI into a reader
  that closes early (`head`, `less`) raised an uncaught
  `BrokenPipeError` traceback. The CLI now exits 141 quietly and
  suppresses the final flush traceback. Subprocess tests cover
  the behavior.
- `tools/export_aggregated.py` — a `## [X.Y.Z] — Unreleased`
  CHANGELOG heading, which `release.sh` expects to find, was rejected
  as a malformed date and failed `--check` (exit 2). Such a heading
  is now skipped: an unreleased version has no row in
  `coverage_timeline.parquet` until the release script dates it.

### Changed

- `README.md` — rewritten against the v1.7.7 tree. The previous
  README pinned v1.7.3, described a nine-artifact eleven-check
  release, carried the wrong ADR numbers, claimed packages were
  published to PyPI/npm/crates.io, and said `axes.json` was read
  by the version check. None of that was true.

---
## [1.7.7] — 2026-10-07

Test-only patch. Adds coverage for the two freshness tools'
date-handling paths. No data changes; no schema changes.

### Added

- `tests/test_check_registry_freshness.py` — 18 tests covering the
  `--today` flag, the one-day timezone tolerance, the threshold
  flag, the fatal paths, the `--json` output, and one assertion
  against the committed registry.
- `tests/test_check_snapshot_freshness.py` — 8 tests covering the
  three-state design (`ISO date` / `"closed"` / `null`), the
  sibling-metadata preference, and the no-snapshots fatal case.

### Fixed

- `tools/check_registry_freshness.py` — an invalid `--today`
  value previously raised an uncaught `ValueError`. It now returns
  `EXIT_FATAL` with a diagnostic message. Found by the new test
  suite.

### Note

The `--today` flag on `check_registry_freshness.py` was added in
v1.7.6 with no test. The v1.7.6 verification report named this as
a follow-up. This release closes it.

---

## [1.7.6] — 2026-10-07

Two follow-ups from the v1.7.5 incidents. No data changes; no
schema changes.

### Added

- `--today YYYY-MM-DD` on `tools/check_registry_freshness.py`.
  Matches the shape already on `check_snapshot_freshness.py`. The
  timezone-tolerance fix from v1.7.5 is now testable without
  changing the system clock.
- `RELEASE_PATTERN.md` invariant 5 gains the rule: "the gate must
  include every check that runs in CI's fast workflow." Names the
  v1.7.5 pytest incident as the reference case.

### Note

The `--today` flag has no test yet. A synthetic test that exercises
the one-day tolerance and the two-day failure is a follow-up.

---

## [1.7.5] — 2026-10-07

Documentation-only patch. Fixes a CHANGELOG placeholder date and
resolves an ADR numbering collision. No data changes; no schema
changes.

### Fixed

- `CHANGELOG.md` — the v1.5.3 heading carried the placeholder
  `2026-09-XX` instead of the tag's actual date. Corrected to the
  date recorded on the `v1.5.3` tag. The
  `export_aggregated.py --check` note about the placeholder no
  longer fires.
- `docs/decisions/numeric-code-reuse.md` — renumbered from ADR 0005
  to ADR 0008. The number 0005 was already claimed by
  `note-source-split.md` (v1.6.0).
- `docs/decisions/schema-version-consistency.md` — renumbered from
  ADR 0006 to ADR 0009. The number 0006 was already claimed by
  `code-lifetime.md` (v1.6.0).
- Cross-references updated to name the new numbers.

### Note

The numbering is unique but not strictly chronological: 0007 was
assigned to `aggregated-layer-0007.md` at v1.7.4, and 0008/0009
renumber the two duplicates that followed in release order. A
future renumber to restore full chronological order is possible
but not necessary.

---

## [1.7.4] — 2026-10-06

Ships the AGGREGATED layer. Adds one CURATED projection, three
aggregated artifacts, and two new CI jobs. No data changes; no
schema changes.

### Added

#### CURATED

- `iso4217.countries.parquet` — one row per (currency, country,
  relationship). Five columns: `currency_code`, `country_code`,
  `country_name`, `relationship`, `status`. A sixth column,
  `classification`, is nullable and carries the currency's v1.6.0
  classification alongside the country join.
- `tools/export_countries_parquet.py` — the generator, in the shape
  of `tools/export_parquet.py` (`--check`, atomic writes, exit codes
  0/1/2/3, deterministic output).

#### AGGREGATED

- `currencies_by_region.parquet` — one row per (region, currency).
  Joins `iso4217.countries.parquet` with the vendored ISO 3166
  snapshot. `subregion` is populated only when every country in a
  group shares it, and is null otherwise. `XK` (Kosovo) and `TW`
  (Taiwan) have no region in the snapshot; those rows are retained
  with a null region, sorted last.
- `pegs_summary.parquet` — one row per anchor currency, aggregating
  the 44 single-peg currencies across 8 anchors.
- `coverage_timeline.parquet` — one row per released version,
  parsed from CHANGELOG headings. Counts are null for versions
  whose totals aren't in the CHANGELOG; no extrapolation.
- `tools/export_aggregated.py` — reads only from the CURATED layer
  and the vendored snapshot. It never opens `iso4217.json`.

#### Infrastructure

- CI jobs `check-countries-parquet` and `check-aggregated-export`
  in `version-and-hygiene.yml`.
- `docs/decisions/aggregated-layer-0007.md` — ADR 0007.
- `tests/test_export_countries_parquet.py` (37 tests) and
  `tests/test_export_aggregated.py` (68 tests).

### Changed

- `scripts/release.sh` — regenerates the four new artifacts; the
  gate runs thirteen checks (was eleven).
- `docs/LAYERS.md` — the AGGREGATED layer is now shipped, with the
  three artifacts and the rule that it reads CURATED only.
- `README.md` — new "Aggregated exports" subsection; Project
  Structure tree updated.
- `tools/check_version_consistency.py` — docstring notes why only
  the flat `iso4217.parquet` is a version site; the four new
  Parquet files' footers are checked by their own `--check` modes.

### Note

- The ISO 3166 snapshot contains `SK` and `AI` in both the active
  and withdrawn lists (Sikkim, Afars and Issas — historical codes
  reassigned to Slovakia and Anguilla). The country join resolves
  against `countries.active` only. Merging the lists would have
  misclassified both countries.

---

## [1.7.3] — 2026-09-29

Hardens the release-claims workflow and documents two release
patterns. No data changes; no schema changes.

### Added

- `check_manifest_has_version` precondition in `scripts/release.sh`.
  Fails before version bump when the manifest has no entry for the
  version being released. The v1.7.2 release caught the same
  condition at gate time, after artifact regeneration; the
  precondition moves the catch two seconds in.
- `--audit` mode in `tools/check_release_claims.py`. Iterates every
  manifest entry and reports per-entry pass counts. Diagnostic
  tool for verifying new claims before committing them.
- `RELEASE_PATTERN.md` operator-hygiene rule 6c — "Manifest claims
  describe state, not intent," sourced from ISO 3166 v1.6.7.
- `RELEASE_PATTERN.md` gate-block shape rule under invariant 5.
  Names per-check capture and subshell-with-set-e as valid; the
  bare brace group as invalid. Sourced from ISO 3166 v1.6.6 and
  confirmed against 4217's per-check capture.

### Changed

- `print_plan()` lists the new manifest precondition.

### Adopted from

- ISO 3166 v1.6.6 (gate-block shape)
- ISO 3166 v1.6.7 (rule 6c)

---

## [1.7.2] — 2026-09-29

Fixes the orphan check to fail on finding, records the gate-only
design for the release-claims check, and adds two conventions to
`RELEASE_PATTERN.md`. No data changes; no schema changes.

### Fixed

- `check_no_orphan_variables` now `die`s on finding. The warn-only
  behavior in v1.6.3 of the source was a bug: the check's name implies
  failing, and the failure class it catches is exactly what produced
  a partial release in an earlier registry. Reciprocal port from the
  source, matching the source's own v1.6.6 fix.

### Added

- `RELEASE_PATTERN.md` operator hygiene rule 6b — "the commit is not
  the working tree." Names two instances of the same failure class.
- `RELEASE_PATTERN.md` "Review history format" — the attribution
  convention from the ISO 10383 exchange. Every entry names its
  source repo.
- `tools/check_release_claims.py` docstring — the gate-only design
  rationale, plus a note in `RELEASE_PATTERN.md` invariant 5.

### Changed

- `RELEASE_PATTERN.md` invariant 5 — "gate before commit" softened to
  allow gate-only checks whose inputs are version-scoped.

---

## [1.7.1] — 2026-09-29

Ports two release checks from ISO 3166. No data changes; no schema
changes.

### Added

- `check_no_orphan_variables` in `scripts/release.sh` preflight,
  ported from ISO 3166 v1.6.3. Warns (does not fail) on names
  referenced in the script but defined nowhere.
- `tools/check_release_claims.py` and `tools/release_claims.json`,
  ported from ISO 3166 v1.6.5. The release gate runs the claims
  check after version consistency. Mechanically enforces
  operator-hygiene rule 6 (implementation-detail coupling). Claims
  are checked at release time, not in CI.

### Changed

- `scripts/release.sh` gate now runs eleven checks.
- `print_plan()` output aligned with the actual preconditions and
  gate steps.

---

## [1.7.0] — 2026-09-27

Closes the schema-version-consistency gap and (optionally) the
cross-wrapper is_independent default. No data changes; no schema
changes.

### Fixed

- `tools/validate.py` — removed the hardcoded schema-version check.
  It warned on every run since v1.6.0 because the constant drifted
  from the schema. Version agreement is owned by
  `tools/check_version_consistency.py`. Warning count returns to 26.
- Wrapper `is_independent` default aligned across Python, JavaScript,
  Go, and Rust. Absent field reads as `False` in all four, matching
  the CSV export. Previously JS/Go/Rust defaulted to `True`.

### Added

- `docs/decisions/schema-version-consistency.md` — ADR 0006.
- `RELEASE_PATTERN.md` — subsection on registry freshness vs.
  snapshot freshness, co-authored with ISO 3166.

---

## [1.6.3] — 2026-09-27

Adopts ISO 3166's multi-source snapshot freshness check and restores
the registry freshness check as a separate tool. No data changes; no
schema changes.

### Added

- `tools/check_registry_freshness.py` — the registry's own freshness
  check, restored under a name that describes its purpose. Reads
  `iso4217.json → meta.updated` and fails if older than 180 days.
- CI job `check-registry-freshness`.

### Changed

- `tools/check_snapshot_freshness.py` — adopted from ISO 3166 v1.6.1.
  Now reads a sibling `<stem>.meta.json` when present, falling back
  to the snapshot's own `meta` block. Scoped to vendored snapshots;
  the registry's own freshness is checked separately.
- `tools/iso3166_snapshot.meta.json` — `review_by` and
  `refresh_cadence` moved under a `meta` object to match the shape
  the adopted tool reads.
- CI job `check-snapshot-freshness` — replaces the previous
  `check-freshness`, which had been named for the wrong scope.
- `scripts/release.sh` — the release gate now runs both freshness
  checks.

### Adopted from

- ISO 3166 v1.6.1 (`check_snapshot_freshness.py` sibling-metadata
  support)

---

## [1.6.2] — 2026-09-27

Two release-script fixes and two validator-doc updates. No data
changes; no schema changes.

### Fixed

- `scripts/release.sh` now polls **every** workflow triggered by the
  release commit, not just the first. The previous `head -1` only
  checked one run per SHA; a second workflow still in progress could
  let a tag land on a partially-green commit. Verified against the
  release commit's `gh run list` output.
- `scripts/release.sh` now fetches `origin/main` and refuses to
  release when local `HEAD` differs from the remote. A local main one
  commit behind origin could previously proceed.
- `scripts/release.sh` now verifies that every per-push workflow in
  `.github/workflows/` is in the poll list. A newly-added workflow
  could previously be missed by the poll silently.

### Added

- `docs/decisions/numeric-code-reuse.md` — ADR 0005, documenting the
  26 permanent, expected warnings from the validator.
- `tools/iso3166_snapshot.meta.json` — vendoring metadata for the
  ISO 3166 snapshot, carrying `review_by` and `refresh_cadence`. The
  snapshot itself stays byte-for-byte.

### Changed

- `tools/validate.py` — `UNUSUAL_MINOR_UNITS_COUNT` now checks only
  circulating currencies. Fund and indexation units (CLF, UYW) carry
  their ISO 4217 precision without firing the warning. Warning count
  drops from 27 to 26.

---

## [1.6.1] — 2026-09-26

Convention extension and the first cross-registry snapshot. No data
changes; no schema changes.

### Added

- `axes.json` — declares the two version axes (registry, schema) and
  the 11 sites that carry them. Not yet read by the check script;
  exists as a stable contract for registries that will adopt it.
- `tools/iso3166_snapshot.json` — vendored byte-for-byte copy of
  ISO 3166 v1.5.2's `iso3166.json`.
- `tools/check_country_codes.py` — verifies every `countries[].code`
  in the registry resolves in the snapshot.
- CI job `check-country-codes`.

### Changed

- `tools/check_mojibake.py` — signature set extended from three
  literal byte sequences to four patterns. The fourth is a range
  check covering every Latin-1 accented-character round-trip:
  circumflexed, cedilla, tilde, and acute accents, and the
  Latin Extended-A range. Added `.sql` and `.html` to the scan
  suffixes. Added a `# mojibake-scan: skip` marker for test
  fixtures that deliberately contain corrupted bytes.
- `README.md` — ISO 3166 added to the "Consumed by" table with the
  vendored version.
- `docs/LAYERS.md` — vendored-snapshots subsection under CURATED.

### Verified

- `python3 tools/check_mojibake.py` exits 0 on the clean repo
- `python3 tools/check_country_codes.py` exits 0
- `python3 tools/validate.py` — 0 errors
- All eight gate checks pass

---

## [1.6.0] — 2026-09-26

Data model extension. Adds four fields to the registry, extends the
schema, and adds validation rules. No breaking changes — every new
field is optional at the schema level; the wrappers read absent fields
as null.

### Added

#### Registry data
- `classification` on every active entry (`circulating` | `fund` |
  `settlement` | `indexation`)
- `numeric_reused` on every active entry (boolean)
- `source_url` on every active and withdrawn entry (http(s) URI)
- `code_lifetime` on every withdrawn entry (`{from, to}` object)
- `meta.amendment` and `meta.amendment_date`

#### Schema
- Four new fields on `activeCurrency`, two on `withdrawnCurrency`
- Two new fields on `meta`
- `$id` bumped to `v1.4.0`

#### Tooling
- `tools/enrich_field.py` — one tool, four modes, formatting-preserving
- `tools/validate.py` — six new rules, `validate_v160_fields()`

#### Documentation
- Four ADRs under `docs/decisions/`
- `README.md` "Enums" section
- `README.md` per-field coverage table

#### Wrappers
- `classification`, `numeric_reused`, `source_url`, `code_lifetime`
  on `Currency` in Python, JavaScript, Go, and Rust
- `by_classification(cls)` / `byClassification(cls)` /
  `ByClassification(cls)` / `by_classification(cls)` on
  `CurrencyRegistry` in all four
- Extended `tests/cross_language_consistency.json` with
  `classification_tests`

### Changed

- `tools/parse_source.py` — removed stray `USS` from `ACTIVE_ISO_CODES`
- `schema.json` — `amendment` and `amendment_date` moved out of `version`
  up to `meta.properties`

### Verified

- `python3 tools/validate.py` — 0 errors
- All four `--check` commands exit 0
- All four wrapper suites pass
- `bash tools/check_cross_language.sh` exits 0

---

## [1.5.4] — 2026-09-26

Port the convention: add the VERSION file, the version consistency check
tool, and reconcile every version site. No data changes; no schema changes.

### Added

- `VERSION` at repo root
- `tools/check_version_consistency.py` — two-axis version check
- `.gitattributes` rule for `VERSION` (eol=lf)

### Changed

- All version sites reconciled to `1.5.4`
- `iso4217.json` → `meta.schema_version` set to `1.3.0`
- `wrappers/python/iso4217.json` added to `sync_wrappers.py`
- `tools/validate.py` schema version expectation updated to `1.3.0`

### Fixed

- `tools/parse_source.py`: removed stray `USS` from `ACTIVE_ISO_CODES`

### Verified

- `python3 tools/check_version_consistency.py` exits 0
- All six export and validation checks exit 0

---

## [1.5.3] — 2026-09-18

A patch release correcting five issues surfaced by an external audit of
v1.5.2: one code defect, one verification report with unverified
claims, one incorrect layering-discipline statement, one incorrect
provenance field, and one stale documentation reference. No schema
changes, no currency data changes. `iso4217.json` differs from v1.5.2
only in `source.crypto_source` and `source.stablecoin_source`
(`meta.version` and `meta.updated` are bumped at release, not here).

### Fixed

- **`tools/update_from_iso.py::save_registry`** required a `path`
  argument but was called with one argument from `--add-currency` and
  `--apply`, raising `TypeError: save_registry() missing 1 required
  positional argument: 'path'`. `path` now defaults to
  `REGISTRY_PATH`.

- **`docs/v1.5.2-verification.md`** section 8.4 claimed two DuckDB
  query results that did not match the actual Parquet file. Corrected
  `WHERE is_independent AND minor_units = 3` from `['JOD', 'OMR']` to
  `['IQD', 'LYD', 'TND']`, and the top-three-by-`peg_rate` result from
  `XAF`/`XOF`/`DJF` to `XAF`/`XOF`/`KMF`. The Parquet export was
  correct; the report was written from a template, not from command
  output.

- **`docs/LAYERS.md`** stated *"No tool writes to `iso4217.json`. It is
  edited by hand."* This is false — `tools/refresh_market_caps.py` and
  `tools/update_from_iso.py` both write to it directly. Corrected to
  *"No tool commits changes to `iso4217.json`. Every write must be
  reviewed and committed by a human,"* plus an explicit write-capable
  tools table naming both tools and their review gates.

- **`iso4217.json`** — `source.crypto_source` and
  `source.stablecoin_source` said CoinMarketCap. The actual fetch code
  (`tools/refresh_market_caps.py`, `COINGECKO_MARKETS_URL`) and
  `docs/PROVENANCE.md` both say CoinGecko. Corrected.

- **README** Project Structure tree named `.github/workflows/monitor.yml`;
  the actual file is `monitor-amendments.yml`.

### Added

#### Tests

- **`tests/test_update_from_iso.py`** — 89 tests. The only
  write-capable tool in the repository had no coverage before this
  release. Includes
  `TestSaveRegistry::test_save_registry_with_one_argument_no_longer_raises`,
  the regression guard for the `save_registry` fix above, plus
  coverage of the diff engine, change application, backup naming, and
  report formatting.

- Two tests in **`tests/test_export_parquet.py`** —
  `test_independent_three_decimal_currencies` and
  `test_top_three_by_peg_rate` — locking in the corrected values from
  section 8.4 of the v1.5.2 verification report.

- Full suite: **1,008 tests passing** (up from 917 at v1.5.2).

### Process

- Verification reports must be produced by running commands, not by
  filling in a template. The v1.5.2 report contained two claims that
  were never verified against the actual file. The correction and the
  two new lock-in tests prevent this class of error.

### Verified

- *To be filled in after release verification.*

---

## [1.5.2] — 2026-09-16

A patch release that adds a fourth consumption format and formalizes the
registry's data-layering discipline. No data changes — `iso4217.json` is
byte-identical to v1.5.1 except for `meta.version` and `meta.updated`.

### Added

#### Parquet export

- **`iso4217.parquet`** — a single typed, columnar, snappy-compressed
  Parquet file. 302 rows, 11 columns, ~15 KB. The eleven columns match
  the CSV export's names and order; the types differ where Parquet's
  type system allows it.

- **`tools/export_parquet.py`** — the generator. Same structure as
  `export_sql.py` and `export_csv.py`: `--check` mode, atomic writes,
  exit codes 0/1/2/3. One documented divergence: `--check` compares
  *logical content*, not bytes, because Parquet permits byte-different
  files with identical content.

- **`tests/test_export_parquet.py`** — 143 tests. Covers the schema,
  native types (`int8`, `bool`, `float64`), null semantics, metadata,
  determinism, sort order, the tampered-value / tampered-type /
  tampered-metadata failure modes of `--check`, and cross-checks
  against the CSV and SQL exports.

- **`docs/decisions/parquet-schema.md`** — ADR recording the schema
  decision, the three type differences from CSV, the null policy, the
  metadata contract, and the alternatives considered (Avro, Iceberg,
  no-export, CSV-compatible types).

#### Data layering

- **`docs/LAYERS.md`** — formal documentation of the three-layer model
  the registry follows: RAW (`iso4217.json`), CURATED (SQL, CSV, TSV,
  Parquet exports; wrapper copies; the CLI), and AGGREGATED (not yet
  implemented). States the rule — *a layer may only assume what the
  layer below guarantees* — and maps every artifact in the repository
  to its layer.

### Changed

- **README** gains a `Direct download (Parquet)` subsection documenting
  the three type differences from CSV and the footer metadata contract,
  plus a new "Why?" bullet for analytics teams and an updated Project
  Structure tree.

- **CONTRIBUTING**'s "after editing `iso4217.json`" step now regenerates
  the Parquet export alongside SQL, CSV, and the wrapper copies. The
  full regeneration sequence is four commands, not three.

### Fixed

- **`validate-json` CI job now installs pyarrow.** The parquet test file
  imports pyarrow at module level; `validate-json` runs the full test
  suite and did not have pyarrow in its install step, so collection
  failed. This was the sole cause of the failure on commits `bd54a16`
  through `3ba251a`.

### Tests

- Parquet export test suite: **143 tests** (new)
- Full repository: **917 tests passing** (up from 774 at v1.5.1)

### Verified

- `tools/export_parquet.py --check` exits 0 against the committed file.
- `pandas.read_parquet('iso4217.parquet')` returns a DataFrame of shape
  `(302, 11)` with native dtypes: `is_independent` is `bool`,
  `minor_units` is `int8`, `pegged_to` has 256 nulls, `peg_rate` has
  258 nulls (256 + MAD + KWD).
- DuckDB reads the file natively and evaluates
  `WHERE pegged_to IS NOT NULL` correctly — 46 pegged currencies.
- CI has a new `check-parquet-export` gate; the pipeline now has six
  top-level jobs plus the four-language wrapper matrix.

### Known limitations

The `agg` keyword in the pyarrow writer is not used; default row-group
and compression settings are taken as-is. At 302 rows this is correct —
multiple row groups are a scale optimization the file will never need.
If the registry grows past 100,000 rows, revisit.

---

## [1.5.1] — 2026-09-15

A patch release focused on documentation accuracy and verification
completeness. No data changes, no schema changes, no wrapper API
changes — the JSON, the SQL exports, and the CSV/TSV exports are
byte-identical to v1.5.0 except for the version string in headers.

Triggered by an external review of the v1.5.0 README that found nine
issues — five documentation gaps, three design questions, and one
cross-repo inconsistency. The five that were in scope for a patch are
addressed here; the rest are deferred to v1.6.0 and tracked in
`docs/decisions/v1.6.0-candidates.md`.

### Added

#### Documentation

- **`docs/PROVENANCE.md`** — sources by category, refresh cadence,
  what `tools/check_amendments.py` actually checks (detection only, not
  ingestion), how Wikipedia is used (secondary only, never sole source),
  a five-step audit procedure for any currency code, and five explicit
  known gaps. Answers the "where does this data come from?" question
  institutional readers ask before adopting.

- **`docs/decisions/withdrawn-codes.md`** — an ADR for the
  `<STEM>_<OLD>` synthetic identifier convention. The withdrawn Mexican
  peso entry `MXN_OLD` is 7 characters; ISO 4217 codes are 3 letters.
  The ADR records why the synthetic identifier exists, what alternatives
  were rejected, and the consequences for SQL column widths and wrapper
  length assumptions.

- **`docs/decisions/v1.6.0-candidates.md`** — deferred decisions that
  did not fit the v1.5.x line, starting with the `standard` field on
  every JSON entry and the potential consolidation of the three Mexican
  entries (`MXN`, `MXP`, `MXN_OLD`).

- **`docs/v1.5.1-verification.md`** — post-release verification of the
  three CLI checks that did not complete during v1.5.0's Phase 8, plus
  the results of the documentation-review follow-ups.

#### Tests

- **`TestV151Counts`** in `tests/test_iso_codes.py` — crypto count (7)
  and stablecoin count (6) guards. Tied to the README's new count
  descriptions; if either count changes, this fails until the README is
  updated to match.

- **`TestV151CodeLengths`** in `tests/test_iso_codes.py` — active codes
  are always exactly 3 characters; withdrawn codes are either 3 chars
  or match the `<STEM>_<SUFFIX>` convention documented in the ADR.

- **`test_numeric_maps_to_numeric_code`** in `tests/test_export_sql.py`
  — codifies the JSON field → SQL column mapping the README now
  documents. Every row's `numeric_code` appears in the rendered SQL.

- **`test_numeric_not_used_as_column_name`** in
  `tests/test_export_sql.py` — regression guard. The SQL column list
  must never use `numeric` as an identifier.

- Full suite: **768 → 774 tests passing.**

### Changed

#### Documentation

- **README** — five targeted edits:
  - Documents the `numeric` → `numeric_code` rename. The JSON field is
    `numeric`; the SQL and CSV column is `numeric_code`. The rename is
    deliberate (`numeric` is an ANSI SQL reserved word) but was only
    documented in a code comment. Now it is in the README.
  - Corrects the non-ISO count descriptions. The counts (7 crypto, 6
    stablecoin) are correct; the "excluding X" phrasing implied BTC,
    ETH, USDT, USDC, and DAI were excluded when they are included.
  - Shows the top-level JSON shape so readers can see where `status`
    comes from. It is derived by the exporters from which array an
    entry lives in; it is not a JSON field.
  - Reframes "Adopted By" as "Consumed By" with two subsections
    ("Within the QuantOS ecosystem" and "External adopters") plus a
    "How to adopt" section.
  - Adds the Tempus integration code example — the generated C array
    that the Tempus compiler links into every binary. Makes the
    ecosystem feel wired together instead of adjacent.

### Fixed

- **`wrappers/python/setup.py`** — the `build_py` override now copies
  `iso4217.json` and `schema.json` into the wheel. setuptools does not
  ship non-Python files in a wheel for a `py_modules` distribution,
  regardless of `MANIFEST.in` or `include_package_data`. The override
  was added in `d718d21` (post-v1.5.0 tag) and is included in v1.5.1.
  A wheel built from v1.5.1 resolves its data file at runtime; a wheel
  built from v1.5.0 does not.

- **CLI verification** — three checks that did not complete during
  v1.5.0's Phase 8 (8.4.4 CLI-vs-TSV byte comparison, 8.4.5 help
  output, 8.5 README-vs-CLI subcommand parity) now run and pass. The
  initial verification run reported FAIL for 8.4.5 and 8.5 due to a
  grep-pattern bug: argparse indents subcommands with 4 spaces, not 2.
  After fixing the pattern, all three checks pass.

### Deferred to v1.6.0

- **`standard` field on every JSON entry** — would make filtering
  "give me only ISO 4217 entries" a one-liner. Deferred because it is
  a schema addition, and v1.5.1 is a patch.

- **Consolidation of the three Mexican entries** (`MXN`, `MXP`,
  `MXN_OLD`) — all share numeric code 484. Two withdrawn entries for
  the same currency lineage is a data-quality wart. Consolidating
  requires deciding which form is canonical and updating the schema,
  wrappers, and tests accordingly. Deferred because it is a data
  change, not a documentation one.

- **Author name consolidation across the ecosystem** — Tempus uses
  "LASS," ISO 4217 uses "Le P'tit," LAS_Shell uses "slimissa."
  Deferred to a coordinated cross-repo update.

- **Publication to PyPI, npm, and crates.io** — the packages are
  installable from source and from locally built wheels but are not
  yet published to the public registries. Tracked as a v1.6.0
  milestone.

### Known limitations

The v1.5.0 tag ships a wheel that lacks `iso4217.json` and
`schema.json`. The `build_py` fix landed after the tag, in `d718d21`.
Users installing from a wheel built at the `v1.5.0` tag will get a CLI
that cannot resolve its data file. Users installing from the v1.5.1
tag or from `main` are unaffected. The v1.5.0 tag is not retroactively
modified — the fix is captured in v1.5.1.

Windows-specific CSV checks (Excel encoding, CR bytes, BOM policy) and
the LibreOffice European-locale check were not run on the verification
host (Ubuntu). They are documented as "not tested — deferred" in
`docs/v1.5.1-verification.md` and will be appended when a Windows
environment is available.

### Verified

- 774 tests passing (`pytest tests/ wrappers/python/tests/ -q`)
- `tools/validate.py`: 0 errors, 27 warnings
- `tools/export_sql.py --check`: exit 0
- `tools/export_csv.py --check`: exit 0
- All three wrapper copies byte-identical to `iso4217.json`
- CI green across all six top-level jobs plus the four-language matrix

---

## [1.5.0] — 2026-09-15

### Added

#### SQL export — four dialects
- **`iso4217.sql`** — ANSI SQL-92 portable export. Works on PostgreSQL, MySQL 8+, MariaDB 10.4+, SQLite 3.37+, SQL Server 2016+, Oracle 12c+, and IBM Db2.
- **`iso4217.postgresql.sql`** — PostgreSQL 12+ export, with a commented `INSERT ... ON CONFLICT (code) DO NOTHING` alternative for append-only imports.
- **`iso4217.mysql.sql`** — MySQL 8+ / MariaDB 10.4+ export using `ENGINE=InnoDB` and `utf8mb4`.
- **`iso4217.sqlite.sql`** — SQLite 3.37+ export using `STRICT` tables for real type enforcement.
- **`tools/export_sql.py`** — dialect-parameterized generator with `--dialect`, `--stdout`, and `--check` modes. Atomic writes; deterministic row ordering; exit codes 0/1/2/3 aligned with the rest of the toolchain.
- **`tests/test_export_sql.py`** — 154 tests covering row construction, escaping, per-dialect rendering, determinism, sort order, `--check` mode, CLI exit codes, and cross-checks against the committed SQL files.
- **Schema:** one `currencies` table with seven columns (`code`, `numeric_code`, `name`, `minor_units`, `symbol`, `entity`, `status`). `status` is `'active'` or `'withdrawn'`, CHECK-constrained. `code` is the primary key in every dialect.
- The SQL files intentionally **exclude** non-ISO instruments, peg information, and country relationships — they are a reference table for foreign keys, not a relational mirror of the JSON.

#### CSV / TSV export — four dialects
- **`iso4217.csv`** — RFC 4180 comma-separated, 11 columns.
- **`iso4217.excel.csv`** — Excel-compatible, UTF-8 BOM.
- **`iso4217.european.csv`** — semicolon-delimited for European Excel locales.
- **`iso4217.tsv`** — tab-separated for terminal, clipboard, and Google Sheets workflows.
- **`tools/export_csv.py`** — dialect-parameterized generator with the same `--check` / `--stdout` interface as `export_sql.py`. LF line endings in all four files; BOM only in the Excel dialect; quoting delegated to the Python standard library's `csv` module rather than hand-rolled.
- **`tests/test_export_csv.py`** — 266 tests covering quoting round-trip via `csv.reader`, per-dialect delimiters, BOM policy, LF enforcement, determinism, full-file data-integrity scans, and a cross-check that the seven shared columns match `iso4217.sqlite.sql` row for row.
- The CSV files intentionally **include** peg metadata (`is_independent`, `pegged_to`, `peg_type`, `peg_rate`) and intentionally **exclude** countries, central banks, and non-ISO instruments — they are for human analysis, not for FK constraints.

#### Command-line interface
- **`iso4217` console script** — eight subcommands: `lookup`, `list`, `minor`, `major`, `format`, `peg`, `info`, `validate`. Supports bare-argument shorthand (`iso4217 USD` ≡ `iso4217 lookup USD`) and reads codes from stdin via `-`.
- **Five output modes** — default human-readable; `--json` (single object or array); `--jsonl` (newline-delimited); `--tsv` / `--csv` (columns match the corresponding export byte for byte); and `--raw FIELD` for bare-value extraction. Machine modes are mutually exclusive with each other and with the human default; piped output never contains color.
- **`ISO4217_COLOR=never|auto|always`** — environment variable for color control. Precedence: environment variable wins over TTY detection. Colors are limited to three roles: bold code, status green/dim, peg type yellow/blue/magenta.
- **`--registry PATH`** — test-only escape hatch for running against an alternate registry file. Composes with `--raw` and the bare-argument shorthand.
- **`wrappers/python/tests/test_cli.py`** — 171 tests covering every subcommand, every output mode, every exit code, stdin via `-`, the `--registry` flag and its compositions, help output, and a cross-check that `list --active --tsv` matches the committed `iso4217.tsv` row for row.
- The CLI reuses the existing Python wrapper (`CurrencyRegistry`, `pegged_to`, `with_minor_units`, `issued_by`, `used_in`) for all lookups and filters — no duplicated query logic. A regression in the wrapper's basket-peg rule changes the CLI's behavior in the same commit; no drift is possible by construction.

### Changed

- **Python package version bumped from `1.0.0` to `1.1.0`.** The registry remains at `1.5.0`; the wrapper's version tracks its own API surface independently of the registry data version, so a wrapper-only release (e.g., a bug fix in `format()`) does not require a registry bump and vice versa.
- **CI now gates on three parallel export checks** — `check-sql-export`, `check-csv-export`, and `check-cli` run simultaneously and all three must pass before `validate-json` and `validate-wrappers` start. A stale flat-file artifact fails the build in under a minute rather than after the slower wrapper matrix completes.

### Schema

- **`is_independent` is now permitted on non-ISO entries.** The wrapper's `is_independent` default changed from `True` to `False` (see Fixed, below) to match the CSV export's conservative choice, and eleven non-ISO entries — BTC, ETH, XRP, SOL, BNB, ADA, DOGE, and the four metals XAU/XAG/XPT/XPD — now carry the field explicitly. The schema's `additionalProperties: false` on those definitions was not updated at the same time as the data, so the schema file is now extended to allow `is_independent` on every non-ISO category. Backward-compatible: an entry without the field is still valid, and consumers must treat absent as `False`.
- `schema.json`'s `$id` remains at its previous version. The schema version is independent of the registry version, and this change relaxes a constraint rather than adding or removing a required field.

### Fixed

- **`Currency.is_independent` in the Python wrapper now defaults to `False`** when the field is absent from the source JSON, matching the CSV export's conservative choice. Previously it defaulted to `True`, silently reporting currencies without an explicit `is_independent` field as "freely floating" — which contradicts the `pegged_to is not None` invariant that `tools/validate.py` enforces on the source data. The CLI's cross-check against `iso4217.tsv` surfaced this on its first full run.
- **`wrappers/python/setup.py` entry point corrected.** The previous declaration referenced a function (`iso4217:main_validate`) that was never written. The entry point now points at the real CLI entry (`iso4217_cli:main`).
- **Data-file packaging corrected.** `package_data` and `data_files` were both silently failing for this `py_modules`-based distribution: `package_data` only applies to directories that are Python packages, and `data_files` with an empty target installs to `sys.prefix` rather than to the module directory. Replaced with `include_package_data=True` plus a `MANIFEST.in` that ships `iso4217.json` and `schema.json` next to the installed modules.

### Tests

- SQL export test suite: **154 tests**
- CSV/TSV export test suite: **266 tests**
- CLI test suite: **171 tests**
- Full repository: **768 tests passing** (`pytest tests/ wrappers/python/tests/ -q`)

### Verified

- `tools/validate.py` runs clean: 0 errors, same warning count as v1.4.1.
- `tools/export_sql.py --check` and `tools/export_csv.py --check` both exit 0 against the committed artifacts.
- CI is green with **eight top-level jobs** plus the four-language wrapper matrix (`check-wrapper-sync`, `check-sql-export`, `check-csv-export`, `check-cli`, `validate-json`, `validate-wrappers` × 4 languages).
- The Python package installs cleanly in a fresh virtualenv; `iso4217 --version` prints the registry version (`1.5.0`), not the package version (`1.1.0`).
- The three deliverables — SQL, CSV/TSV, and CLI — derive from `iso4217.json` and regenerate from a single command sequence.

---

## [1.4.1] — 2026-09-14

### Fixed
- `tests/test_refresh_market_caps.py::TestParseArgs::test_defaults` hardcoded
  the developer's absolute path to `iso4217.json`. It now compares against the
  module's own `DEFAULT_REGISTRY_PATH` constant, so the test passes on any
  machine — developer laptop, CI runner, or container. This was the sole cause
  of the v1.4.0 CI failure.

### Data
- **USDP `market_cap_rank` corrected from 50 to 700.** CoinGecko's current
  rank for Pax Dollar is 700 (below the tool's default `--top-n 250` fetch
  window). The tool correctly warned that USDP wasn't in the response — it
  wasn't delisted or renamed, just ranked lower than expected. The v1.4.0
  CHANGELOG's "Top 10 stablecoins" phrasing was too strong for a coin that has
  since dropped out of the top 250 globally; the registry documents
  *significant* stablecoins, not exclusively top-10 ones.
- USDP's `note` field now records the rank and the tool's fetch-window
  limitation.

### Docs
- Documented the tool's `--top-n 250` default and its consequence: entries
  below that rank won't be refreshed automatically, and need manual
  reconciliation via CoinGecko's `/coins/{id}` endpoint. This was learned the
  hard way with USDP.
  
## [1.4.0] — 2026-09-14

### Added

#### Registry Data — Non-ISO Expansion
- **5 new cryptocurrencies**: XRP, SOL, BNB, ADA, DOGE (top 10 by market cap, excluding existing BTC and ETH)
- **3 new stablecoins**: USDP (Paxos), FRAX (Frax Finance, Hybrid peg), TUSD (TrueUSD)
- Cryptocurrency count: 2 → **7**
- Stablecoin count: 3 → **6**
- BUSD intentionally excluded (deprecated by Paxos Feb 2024)
- Market cap ranks reflect a snapshot on 2026-09-14
- BNB uses 18 minor units (BEP20 convention); BEP2 uses 8 — documented in the entry's note

### Tests
- Added 8 ground-truth tests to `tests/test_iso_codes.py::TestNonISO`
- Test suite: 91 → **99 Python tests**

### Verified
- `tools/validate.py` runs clean: 0 errors, 27 expected warnings
- All existing tests still pass
- Wrapper copies synced (Go, Rust)
- Schema unchanged (new entries fit existing schema)

---

## [1.3.0] — 2026-08-26

### Added

#### Registry Data — Complete Withdrawn Coverage
- **111 new withdrawn currencies**, bringing the total from 24 to **135 of 135** — every withdrawn or obsolete ISO 4217 alphabetic code now present
- Revaluation chains covered:
  - **Brazilian**: BRB → BRC → BRN → BRE → BRR (5 currencies)
  - **Yugoslav**: YUD → YUN → YUR → YUO → YUG → YUM → CSD (7 currencies)
  - **Angolan**: AOK → AON → AOR (3 currencies)
  - **Bulgarian**: BGJ → BGK → BGL (3 currencies)
  - **Argentine**: ARM → ARL → ARP → ARA (4 currencies)
  - **Czechoslovak**: CSK, CSJ (2 currencies)
  - **Zimbabwean**: RHD → ZWC → ZWD → ZWN → ZWR → ZWL (6 currencies)
  - **Zairean**: ZRZ → ZRN (2 currencies)
  - **Peruvian**: PEH → PEI (3 currencies)
  - **Asian**: BUK, DDM, LAJ, TJR, TMM, TPE, VNC, YDD (8 currencies)
  - **African**: 37 currencies (BOP, CHC, CSD, GEK, GHC, GHP, GQE, HRD, LTT, LUC, LUL, LVR, MGF, MKN, MLF, MTP, MVQ, MZE, MZM, MRO, PLZ, SDD, SDP, SLL, SRG, STD, UAK, UGS, UGW, UYN, UYP, VEB, VEF, ZAL, ZMK, plus others)
  - **Eurozone micro-states**: ADF, ADP, MCF, SML, VAL
  - **Special settlement**: XEU (ECU), XFO (Gold Franc), XFU (UIC Franc), XRE (RINET)
- Every withdrawn currency includes `withdrawn_date`, `replaced_by`, and `conversion_rate` with documented sources

#### Tools
- Added `tools/generate_v1_3_skeletons.py` — reads `tools/parse_source.py`'s curated withdrawn-code set, diffs against the registry, and generates skeleton JSON entries with `TODO` placeholders. Auto-fills Eurozone rates (locked by ECB).
- Archived skeleton generators to `tools/archive/` (v1.2 and v1.3) — historical tools, job complete

#### Validation
- **Added revaluation chain detection**: same-entity numeric reuse (e.g., Brazil's 076 shared by BRB/BRC/BRN/BRE) now emits a warning, not an error. Different-entity reuse still errors.
- **Fixed entity mismatches**: SUR/RUR unified as Russia; RHD/ZWD/ZWC unified as Zimbabwe; CSD/YUM unified as Yugoslavia; micro-states aligned to parent currencies
- **Numeric code collision detection** now handles shared codes across revaluation chains correctly

#### CI/CD
- **CI matrix testing**: `validate-wrappers` split into 4 parallel jobs (Python, JavaScript, Go, Rust) with `fail-fast: false` — per-language visibility, faster runs
- **Automated ISO amendment monitoring**: `tools/check_amendments.py` + `.github/workflows/monitor-amendments.yml` — weekly check for new SIX Group amendments, creates GitHub Issue when detected

### Tests
- `tests/test_iso_codes.py` unchanged (already covered withdrawn currencies)
- Test suite remains **91 Python tests + 29 JavaScript tests + 60 Go tests + 42 Rust tests**

### Verified
- **135/135 withdrawn ISO 4217 currencies** — complete coverage against `tools/parse_source.py::WITHDRAWN_ISO_CODES`
- All 111 new currencies validated: numeric codes, replacement codes, conversion rates all correct
- `tools/validate.py` runs clean: 0 errors, 27 expected warnings
- Wrapper copies synced

---

## [1.2.0] — 2026-08-17

### Added

#### Registry Data — Full ISO 4217 Coverage

- **106 new active currencies**, bringing the total from 61 to **167 of 167** — every currently-assigned ISO 4217 alphabetic code is now present
- New currencies grouped by region:

| Region | Currencies |
|--------|------------|
| CFA franc zones (EUR-pegged) | XOF, XAF, XPF |
| Southern Africa | BWP, LSL, NAD, SZL (all ZAR-pegged), ZMW, ZWG, MWK, MZN |
| East Africa | AOA, BIF, CDF, DJF (USD-pegged), ERN (USD-pegged), ETB, KMF (EUR-pegged), MGA, MRU, MUR, RWF, SCR, SDG, SLE, SOS, SSP, STN (EUR-pegged), TZS, UGX |
| West Africa | CVE (EUR-pegged), GMD, GNF, LRD |
| Caribbean | ANG, AWG, BBD (USD-pegged), BMD, BSD, BZD, CUC, CUP, DOP, GYD, HTG, JMD, KYD, SVC, TTD, XCD |
| Central Asia | AMD, AZN, KGS, TJS, TMT, UZS |
| Middle East | AFN, IRR, SYP, YER |
| Balkan/Eastern Europe | ALL, BAM (EUR-pegged), BYN, GEL, MDL, MKD (EUR-pegged), RSD |
| Latin America | BOB, GTQ, HNL, NIO, PAB (USD 1:1), PYG, SRD, UYU, VES |
| Asia-Pacific | BND (SGD 1:1), BTN (INR 1:1), FJD, KHR, KPW, LAK, MMK, MNT, MOP (HKD-pegged), MVR, NPR (INR-pegged), PGK, SBD, TOP, VUV, WST |
| Territories (GBP 1:1) | FKP, GIP, SHP |
| Fund codes / indexation units | BOV, CHE, CHW, CLF, COU, MXV, USN, USS, UYI, UYW, VED |

- Every new currency includes: numeric code, official name, minor units, symbol, entity, central bank, peg information (where applicable), and country relationships with issuing/adopting/territory classification
- Pegged currency count increased from 11 to **46** (of 167 active)
- Fund codes include explanatory `note` fields clarifying they are indexation or settlement units, not circulating currencies

#### Tools

- Added `tools/generate_v1_2_skeletons.py` — reads `tools/parse_source.py`'s curated 167-code ground-truth set, diffs against the current registry, and generates skeleton JSON entries with `TODO` placeholders for manual research. Recognizes fund codes and adds explanatory notes.

### Changed

#### Validation

- **Removed `--allow-partial` from CI** — the registry now exceeds the 150-currency minimum, so the flag is no longer needed. Coverage enforcement is now unconditional.
- **Removed the tripwire test** (`test_current_registry_active_count_is_below_min_active_currencies`) — it was designed to fail when full coverage shipped, and has served its purpose.
- `tools/validate.py` now runs without any suppression flags

#### Documentation

- Rewrote README's `## Coverage` section: "61 of ~180, here's what's missing" → "**167 of 167 — complete ISO 4217 active coverage**"
- Updated Registry Contents table: Active ISO 4217 currencies now reads **167 of 167**
- Updated Quick Start download URL to point at the v1.2.0 tag
- Updated Adopted By section: Tempus now consumes via `make update-registry`

### Verified

- **167/167 active ISO 4217 currencies** — complete coverage against `tools/parse_source.py::ACTIVE_ISO_CODES`
- All 106 new currencies validated: numeric codes are 3-digit strings, codes match `^[A-Z]{3}$`, minor units in range 0–18
- All peg targets validated: every `pegged_to` reference resolves to an existing active currency
- No duplicate active codes, no duplicate withdrawn codes, no active/withdrawn overlap except the documented MXN/MXN_OLD 484 case
- `tools/validate.py` runs clean **without** `--allow-partial`: 0 errors, 2 expected warnings (numeric code reuse, unusual minor units on fund codes)
- Full test suite: **91 tests passing** (92 minus the removed tripwire test)
- Wrapper copies (Go, Rust) synced and byte-identical to root

---

## [1.1.0] — 2026-08-16

### Schema

- Added `peg_type` field to active currencies (`"single"` / `"basket"` / `"undisclosed"` / `null`), so consumers can tell a parseable ISO code apart from a free-text peg description without guessing
- Added conditional validation: `peg_type` is required whenever `pegged_to` is set; `pegged_to` must match `^[A-Z]{3}$` when `peg_type` is `"single"`, and must *not* match that pattern when `peg_type` is `"basket"` or `"undisclosed"`
- Added `iso_status` field to `special_purpose` entries (`"iso_code"` / `"market_convention"` / `"obsolete_iso"`), required
- Added optional `numeric` field to `special_purpose` entries

### Data

- Tagged all 11 pegged active currencies with `peg_type`: AED, SAR, QAR, HKD, JOD, BHD, OMR, DKK, BGN → `"single"`; MAD → `"basket"`; KWD → `"undisclosed"`
- Fixed XDR being flagged as a false-positive non-ISO code — it's a genuine ISO 4217 code (numeric 960), now tagged `iso_status: "iso_code"`
- Added XUA (ADB Unit of Account, numeric 965) and XSU (SUCRE, numeric 994) — both genuine ISO 4217 fund/unit-of-account codes previously missing from `special_purpose`
- Tagged CNH with `iso_status: "market_convention"` (it is not an ISO 4217 code)
- Documented the MXN/MXN_OLD numeric code 484 reuse in MXN_OLD's note (Mexico reused the numeric code after the 1993 revaluation)

### Wrappers (Python, JavaScript, Go, Rust)

- Added `peg_type` property/field to `Currency` in all four wrappers
- **Fixed a real bug**: `pegged_to()` / `peggedTo()` / `PeggedTo()` used substring matching and incorrectly returned MAD for `pegged_to("USD")` queries, because `"USD"` is a substring of MAD's basket description `"EUR+USD basket"`. Fixed to exact-match gated on `peg_type == "single"` in all four wrappers
- Standardized `to_minor()` / `toMinor()` / `ToMinor()` rounding to half-away-from-zero in all four wrappers — fixed Python (was using banker's rounding via `round()`) and JavaScript (`Math.round()` rounds half toward `+Infinity`, not away from zero, so `Math.round(-2.5)` was `-2` instead of `-3`)
- Fixed Go and Rust `Format()` / `format()` to add thousands separators, matching Python/JS (`"$1,000.00"` instead of `"$1000.00"`)
- Added `market_cap_rank` and `peg_mechanism` properties to the Python wrapper's `Currency` class, closing a cross-language API gap (Go/Rust/JS already had them)

### Tools

- Added `tools/sync_wrappers.py` — copies root `iso4217.json` into `wrappers/go/iso4217.json` and `wrappers/rust/iso4217.json`, which are embedded at compile time (`go:embed`, `include_str!`) and don't update automatically when root changes
- Added active-currency-count plausibility check to `tools/validate.py`: `MIN_ACTIVE_CURRENCIES = 150` (error), `WARN_ACTIVE_CURRENCIES = 100` (warning), independent of each other — a registry with 5 active currencies previously passed validation with no complaint
- Added `--allow-partial` CLI flag to downgrade the count-below-minimum error to a warning, for intentional partial releases (e.g. v1.0.0's 61 currencies)
- Added numeric-code collision detection: uniqueness enforced within active-only and withdrawn-only; active/withdrawn overlap allowed but warned on, since it can be legitimate historical reuse (MXN/MXN_OLD)
- Fixed a validator false positive on XDR — it was flagged for missing a "not an ISO code" disclaimer despite being a genuine ISO 4217 code; the check now reads the `iso_status` field instead of guessing from note text
- Fixed a related pre-existing text-matching bug affecting CNH: the disclaimer check looked for the substring `"not an iso"`, which didn't match CNH's actual note text `"Not an official ISO 4217 code"`

### Tests

- Added `wrappers/javascript/test.js` — 29 zero-dependency tests. The JavaScript wrapper previously had no tests at all; CI only ran a 4-line inline smoke script that didn't assert anything beyond "didn't throw"
- Ported `tests/cross_language_consistency.json` to JavaScript, Go, and Rust — previously only the Python wrapper's test suite exercised these vectors, so a behavioral divergence between wrappers (including the two bugs above) could ship undetected
- Added rounding-boundary test vectors (USD `100.005 → 10001`, JPY `2.5 → 3` and `0.5 → 1`, plus negative-boundary cases) to catch banker's-rounding-vs-half-away-from-zero divergence specifically
- Added 8 tests for the active-count plausibility check to `tests/test_validate_schema.py`
- Added `peg_type` assertions across all 11 pegged currencies to `tests/test_iso_codes.py`, plus a cross-cutting regression test
- Test suite: 92 Python tests (up from 83 at v1.0.0), plus 29 new JavaScript tests

### CI/CD

- Added `check-wrapper-sync` job: runs `sync_wrappers.py`, then `git diff --exit-code` on the two wrapper JSON copies, fails the build if they've drifted from root
- Expanded CI path filters to include wrapper source files (`wrappers/**/*.py`, `.js`, `.go`, `.rs`, `Cargo.toml`, `go.mod`, `package.json`) — previously, editing wrapper source code alone did not trigger CI at all
- `validate-wrappers` job now depends on `check-wrapper-sync`, so wrapper tests never run against a known-stale JSON copy
- JavaScript CI step now runs `npm test` (the real 29-test suite) instead of the inline smoke script
- CI now runs `validate.py --allow-partial`, temporarily, until v1.2.0 ships full ISO 4217 coverage

### Docs

- Added a `## Coverage` section to README.md: honestly states 61/~180 active-currency scope, lists what's included in v1.0.0 and what's targeted for v1.1.0 (grouped by region), and removes prior "canonical"/"complete" claims that overstated coverage
- Documented the MXN/MXN_OLD numeric code reuse in README's schema section
- Updated CONTRIBUTING.md to document the `tools/sync_wrappers.py` step as required before committing changes to `iso4217.json`

---

## [1.0.0] — 2026-07-29

### Added

#### Registry Data

- 61 actively traded ISO 4217 currencies with full metadata
- 24 withdrawn currencies with replacement information and conversion rates
- 12 non-ISO currencies across four categories:
  - Cryptocurrencies: BTC, ETH
  - Stablecoins: USDT, USDC, DAI
  - Commodities: XAU, XAG, XPT, XPD
  - Special purpose: XDR, CNH
- Rich currency entries including: central bank names, peg information (anchor, rate, band, date), country relationships with classification (issuing, adopting, territory, parallel, local_issue), market convention notes for currencies where ISO and market practice diverge (e.g., IDR)
- Eurozone irrevocable conversion rates for all pre-EUR currencies
- ISO 4217 amendment tracking (amendment 179)

#### Schema

- JSON Schema (`schema.json`) for structural validation of the registry
- Support for active currencies, withdrawn currencies, and four non-ISO categories
- Strict validation: required fields, pattern constraints, type checking

#### Wrappers

- **Python** (`wrappers/python/`): `Currency` + `CurrencyRegistry` classes, full type hints, minor/major conversion, formatting, peg filtering, singleton convenience functions
- **JavaScript** (`wrappers/javascript/`): `Currency` + `CurrencyRegistry` classes, TypeScript declarations, Map-based O(1) lookups
- **Rust** (`wrappers/rust/`): `Currency` + `CurrencyRegistry` structs, compile-time embedded via `include_str!()`, zero runtime I/O
- **Go** (`wrappers/go/`): `Currency` + `CurrencyRegistry` structs, compile-time embedded via `//go:embed`, singleton via `sync.Once`

#### Tools

- `tools/validate.py` — 6-layer validation: schema, meta, source, integrity, cross-reference, statistical anomaly detection
- `tools/update_from_iso.py` — semi-automated fetch/diff/apply workflow against SWIFT, Wikipedia, and SIX Group
- `tools/parse_source.py` — Wikipedia table classifier with active/withdrawn/non-ISO classification

#### Tests

- `tests/cross_language_consistency.json` — shared test vectors
- `tests/test_iso_codes.py` — 52 ground-truth assertions in 7 test classes
- `tests/test_validate_schema.py` — 17 schema and integrity tests
- `tests/test_wrappers.py` — 14 cross-wrapper consistency tests

#### Documentation & CI/CD

- Root README, wrapper READMEs, CONTRIBUTING, LICENSE
- GitHub Actions workflow for validation

### Verified

- All active currency codes against ISO 4217 amendment 179
- Schema validation: 0 errors, 0 warnings
- Test suite: 83/83 passing
- Rust crate: `cargo test` passing, `cargo clippy` clean
- Go module: `go test ./...` passing, `go vet ./...` clean

---

### Planned for v1.6.0

The v1.5.0 roadmap's three deliverables — SQL dump export, CSV export, and CLI tool for registry queries — all shipped in v1.5.0. Remaining planned work:

- Additional language wrappers (C#, Java, Swift, Kotlin, Ruby)
- ISO 3166 country registry — a companion registry that makes the 200+ country codes already referenced in `currencies[].countries[]` resolvable without a second lookup table

---

## Version History

| Version | Date | Active | Withdrawn | Non-ISO | Wrappers | Exports |
|---------|------|--------|-----------|---------|----------|---------|
| **1.5.0** | **2026-09-15** | **167** | **135** | **21** | Python, JS, Rust, Go | **SQL, CSV/TSV, CLI** |
| 1.4.1 | 2026-09-14 | 167 | 135 | 21 | Python, JS, Rust, Go | — |
| 1.4.0 | 2026-09-14 | 167 | 135 | 21 | Python, JS, Rust, Go | — |
| 1.3.0 | 2026-08-26 | 167 | 135 | 13 | Python, JS, Rust, Go | — |
| 1.2.0 | 2026-08-17 | 167 | 24 | 13 | Python, JS, Rust, Go | — |
| 1.1.0 | 2026-08-16 | 61 | 24 | 13 | Python, JS, Rust, Go | — |
| 1.0.0 | 2026-07-29 | 61 | 24 | 12 | Python, JS, Rust, Go | — |