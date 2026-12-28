# ADR 0018 - Meaning of withdrawal dates

**Status:** Accepted 2026-11-29 by the CTO. Target release: v1.10.0 (minor; changes the schema), as planned at the time; to ship as 2.0.0, a major release, under the amendment of 2026-12-07 below. Owner: LASS.

**Relation to earlier ADRs:** amends ADR 0001 (Withdrawn currency codes and synthetic identifiers) on where synthetic identifiers live; amends ADR 0006 (`code_lifetime`) only if its end date is derived from `withdrawn_date`, to be checked when this ADR is implemented. Amended 2026-11-29 after approval: the `MXN_OLD` rule follows ADR 0001 instead of dropping the code. Corrected 2026-11-30 (v2.0.0 work, then labelled v1.10.0; facts only): FRF has twelve List Three entries, not ten; CUC's day is stated by SIX amendment 178, not by the Gaceta (corrected again on 2026-12-21, see the amendment of that date: amendment 178 paraphrases, so it does not source the day). Implemented in 2.0.0's third session (A3) (owner decisions O1 to O4, 2026-11-30): AYM added with null minor_units and replaced_by; ADR 0006 amended (`code_lifetime.to` is ISO's month); the codes ISO never listed checked against Unicode CLDR, five kept and five removed; the exports' shape recorded below ("Exports"). Decisions 1 and 5 implemented in 2.0.0 B: List One's fourteen X-codes are active (eight moved from `non_iso`, six added; ADR 0003 Amendment 1 classifies them), `symbol` may be null, `iso_name` carries ISO's name, and `verified_against` lost the two sources with no evidence behind them.

## Decision in three lines

1. Replace the single `withdrawn_date` with two fields: `iso_withdrawn` (ISO's List Three value, copied exactly) and `legal_tender_end` (the issuer's last legal-tender day, sourced or null).
2. Codes that ISO never listed leave `withdrawn` for a new `historical_non_iso` section that makes no ISO claim.
3. `conversion_rate` becomes optional: null when no official rate exists, never a placeholder.

## Context

In v1.9.7 the registry was compared record by record against SIX's own lists, and the withdrawn side does not match them. The comparison used List One (published 2026-09-17) and List Three (published 2026-01-01), as provided by SIX, the ISO 4217 Maintenance Agency.

The schema defines `withdrawn_date` as "Date the currency ceased to be legal tender". ISO's List Three records something else: `WthdrwlDt`, the month the code left the list, sometimes as a range ("1989 to 1990", "1990-07 to 1990-09"). One field cannot hold both, and the data mixes them.

| Finding (on tag `v1.9.7`) | Count | Examples |
| --- | --- | --- |
| Withdrawal dates that disagree with List Three's month | 98 of 136 compared | DEM, FRF, ITL dated 1999-01-01 (List Three: 2002-03) |
| Dates wrong even by the schema's own meaning | at least 3 classes | Euro legacy currencies dated 1999-01-01, the day the conversion rates were fixed; the old notes stayed legal tender into 2002. ZWL dated 2009-04-11; List Three gives 2024-09 for numeric 932. SLL dated 2021-12-31; List Three gives 2023-12 |
| Codes in `withdrawn` that List Three does not contain, each citing an iso.org URL | 11 | ADF, MCF, SML, VAL, ARL, ARM, MKN, YUG, YUO, YUR, `MXN_OLD` (a synthetic identifier, ADR 0001) |
| List Three codes missing from the registry | 1 | AYM (945, withdrawn 2005-10): assigned briefly, never circulated, so it has no legal-tender end |
| `conversion_rate` placeholders | 2 known | ZWL, TPE carry 1.0 with no official rate behind it |

Root cause [Likely]: the registry was first built from Wikipedia (`tools/parse_source.py`), and the amendment monitor checks only the latest amendment number. v1.9.7 fixed the active side and added a parity test against List One; nothing yet checks the withdrawn side.

## Decision: two dates, two sources

Each withdrawn record carries both dates, and each date answers to exactly one kind of source.

| Field | Meaning | Source allowed | Format | Required |
| --- | --- | --- | --- | --- |
| `iso_withdrawn` | When ISO moved the code to List Three | SIX List Three, the `WthdrwlDt` text copied exactly, with List Three's publication date | `{"text": "2002-03", "from": "2002-03", "to": "2002-03"}`; ranges keep their text ("1989 to 1990") with `from` 1989-01 and `to` 1990-12 | Yes, for every record in `withdrawn` |
| `legal_tender_end` | Last day the currency was legal tender | The issuer: a central bank, an official gazette, or a SIX amendment that states a day | `YYYY-MM-DD`, or null | Field required; value may be null |
| `legal_tender_end_source` | Where that day comes from | Public URL of the issuer's document | URL | Required when `legal_tender_end` is not null |

Rules:

1. `iso_withdrawn` is never edited by hand. A gate check derives it from List Three and fails on any difference.
2. `legal_tender_end` is never derived from `iso_withdrawn`. A month is not a day; when the issuer's day is unknown the value is null, with a `recheck_date`.
3. A code that List Three lists more than once (FRF under twelve entities, VEF three times, HRK twice) gets the latest `WthdrwlDt` for the code; the per-entity entries go in an `iso_entries` list with entity, numeric and `WthdrwlDt`.
4. `withdrawn_date` stays as a deprecated alias equal to `legal_tender_end` through the v1.10.x line, and is removed in v2.0.0. (As planned at the time. Amended 2026-12-07: removed in 2.0.0, the release that introduces `legal_tender_end`; see below.)

The three records moved in v1.9.7 already meet this rule: CUC 2021-06-30 (as written on 2026-11-29: "SIX amendment 178, which states the day"; corrected on 2026-12-21 by the amendment of that date below: amendment 178 describes the withdrawal in SIX's own words and quotes no text of the issuer, so it does not source the day, which since 2.0.0 C6 stands on Decreto-Ley 37/2021, Gaceta Oficial No. 51 Extraordinaria of 21 June 2021, Artículo 2; the Gaceta Oficial No. 73 Extraordinaria, Resolución 177/2020, gives a 180-day period and no day, and is the source of the rate), USS 2014-03-28 (SIX amendment 158), ANG 2025-06-30 (CBCS). BGN does not yet: it is dated 2026-01-01, the euro changeover day, while [Likely] the lev stayed legal tender during a dual-circulation month; its day needs the Bulgarian National Bank's source.

## Codes ISO never listed, and optional conversion rates

**A new `historical_non_iso` section.** The 11 codes that are absent from List Three move out of `withdrawn` into a section that makes no ISO claim. Each record keeps `legal_tender_end` and its issuer source; `iso_withdrawn` does not exist there. Their `source_url` values pointing at iso.org are removed, because List Three does not contain these codes.

- `MXN_OLD` stays, as ADR 0001 (Accepted 2026-09-15) allows: a synthetic identifier for the pre-1993 peso, which ISO lists as `MXP`. It moves to `historical_non_iso`, marked synthetic, linked to `MXP` instead of an iso.org URL. This ADR supersedes ADR 0001 only where ADR 0001 places synthetic identifiers in `withdrawn`.
- Each code's origin is recorded (for example, a pre-ISO national code or a library convention), with a source. A code with no source for its existence is removed and listed in the CHANGELOG.
- AYM is added to `withdrawn` with `iso_withdrawn` 2005-10 and `legal_tender_end` null, because it never circulated.
- **Outcome (2.0.0, owner decision O3):**
  - Unicode CLDR (release-49) lists MCF, ARL, ARM, MKN and YUR. They cite CLDR's `common/bcp47/currency.xml` and `supplementalData.xml` at that tag.
  - CLDR does not list ADF, SML, VAL, YUG or YUO; four of them appear only inside XML comments. They are removed, with no source for their existence.
  - YUR's successor was YUO, so YUR's `replaced_by` and `conversion_rate` are null.
  - `historical_non_iso` holds 6 records.
- **AYM (owner decision O1):**
  - List Three gives no minor unit and no replacement, so `minor_units` and `replaced_by` are null (schema 1.7.0) and `conversion_rate` is null.
  - In the typed wrappers, converting an amount in AYM is an error.

**`conversion_rate` becomes optional.** Its meaning is unchanged: units of this currency per one unit of the replacement. When no official rate exists, the value is null and a note says why. Placeholder 1.0 values (ZWL, TPE, and any others the sweep finds) are replaced by null or by a sourced rate. A rate of 1.0 stays where a source states it (ANG to XCG, CBCS: "1:1") or where the code is a funds code of the same currency (USS to USD).

## Consumer impact and migration

As planned on 2026-11-29: v1.10.0 adds fields and keeps the old ones, so existing consumers keep working; v2.0.0 removes the deprecated ones. The amendment of 2026-12-07 (below) folds both columns into one release, 2.0.0: the fields are added and `withdrawn_date` is removed together.

| Change | v1.10.0 (planned) | v2.0.0 (planned) |
| --- | --- | --- |
| `iso_withdrawn`, `legal_tender_end`, `legal_tender_end_source` | Added to every `withdrawn` record | Kept |
| `withdrawn_date` | Kept, equal to `legal_tender_end`; null where that is null | Removed |
| `historical_non_iso` section | Added; 11 codes moved there and 5 were then removed (6 remain) | Kept |
| Codes leaving `withdrawn` | A lookup by code still finds them through `all_currencies()` and the per-section lookups | Same |
| `conversion_rate` | May be null | Same |

What a consumer sees change:

- **Values change**: `withdrawn_date` values move to the issuer's day or to null. Anyone joining on that date gets different rows. The CHANGELOG lists every changed record.
- **Null where there used to be a number**: `withdrawn_date` and `conversion_rate` can be null. All four wrappers, SQL (nullable columns), CSV (empty field) and Parquet (nullable type) must handle it; the cross-language fixture gains null cases.
- **Counts change**: `withdrawn` loses 11 codes and gains AYM (139 → 129); `historical_non_iso` holds 6 after five removals (owner decision O3).

Semver [Likely], as reasoned on 2026-11-29: values that were wrong are corrected and fields are added, so v1.10.0 is a minor release. The null values are the edge case: a strict consumer that assumed a number may break. That is why the CHANGELOG names it under "Changed" with the list of affected records, and why the field removal waits for v2.0.0. (Superseded 2026-12-07: session B broke the data contract anyway, so the release is 2.0.0 and the removal comes with it.)

## Enforcement

Every rule above is checked by a test or a gate step; none relies on a reviewer noticing.

| Check | Fails when | Where |
| --- | --- | --- |
| List Three parity (new) | Any `withdrawn` code is absent from List Three, a List Three code is absent from the registry, or `iso_withdrawn` differs from `WthdrwlDt` | pytest plus the `release.sh` gate, reading a committed facts fixture derived from List Three (as the v1.9.7 List One parity test does) |
| No month-derived days | `legal_tender_end` equals the first or last day of the `iso_withdrawn` month and its source is not an issuer document | pytest |
| Source required | `legal_tender_end` is set and `legal_tender_end_source` is empty, or points at iso.org | `check_provenance.py` |
| No ISO claim outside List Three | A `historical_non_iso` record has an iso.org URL | `check_provenance.py` |
| No placeholder rates | `conversion_rate` is 1.0 with no source and no same-currency funds-code reason | pytest |
| Re-check existing values | `enrich_field.py --check` skips a value that is already set (the v1.9.7 `numeric_reused` gap) | Fix the tool; a mutant proves it |
| Fixture freshness | The List One or List Three facts fixture is older than 365 days | A recheck-date check, as in exchange-calendar |

The SIX XML files are not committed; only facts derived from them are (code, numeric, dates). SIX publishes no reuse terms for the files themselves; a request was sent on 2026-11-29.

## Exports (amendment, v2.0.0)

**Status:** Accepted 2026-12-25 by the owner (v2.0.0, third session; planned then as v1.10.0). Evidence: `tests/test_exports_cross_format.py`, "54 passed", and `tools/check_sql_dialects.py` on SQLite, PostgreSQL and MySQL, "178 active + 129 withdrawn + 6 historical_non_iso rows, nulls and samples as in iso4217.json" (2.0.0 R2). It records the SQL and CSV shape; ADR 0002 Amendment 1 records the
Parquet shape. All three carry the same ten columns, in the same order, after the columns they already had:

`iso_withdrawn_text`, `iso_withdrawn_from`, `iso_withdrawn_to`, `legal_tender_end`, `legal_tender_end_source`,
`recheck_date`, `withdrawn_date`, `code_lifetime_to`, `replaced_by`, `conversion_rate`.

- **SQL (four dialects).** One table, `currencies`, with 17 columns: the seven of v1.9, then the ten.
  - Types: days are `DATE` (TEXT `YYYY-MM-DD` in SQLite's STRICT table); months and List Three's text are
    `CHAR(7)`/`VARCHAR`; `conversion_rate` is `DOUBLE PRECISION` (MySQL `DOUBLE`, SQLite `REAL`).
  - Nulls: `minor_units` and every new column are nullable, and a null is SQL `NULL`.
  - `status` is `VARCHAR(20)`, and its CHECK accepts `historical_non_iso`. A new CHECK requires `conversion_rate > 0`
    where set.
  - Transactions: the PostgreSQL (`BEGIN`/`COMMIT`), MySQL (`START TRANSACTION`/`COMMIT`) and SQLite
    (`BEGIN TRANSACTION`/`COMMIT`) files wrap the data in one transaction, so a failed row leaves no partial table. The
    ANSI file does not: its targets disagree on the syntax, so it leaves the transaction to the client.
- **CSV (four dialects).** Twenty-one columns: the eleven of v1.9, then the ten. A null is an empty field. CSV cannot tell
  an empty string from a null: for `symbol` and `entity` an empty field is `""`, for every new column it is null. A rate
  is written with `repr()`, so it reads back as the same double.
- **Rows.** Active, then withdrawn, then `historical_non_iso` (status `historical_non_iso`), each sorted by `code`, in
  every format. That is the same table, as A2's design proposed.
  - The codes ISO never listed leave `currencies.withdrawn` but stay findable in every export.
  - Active rows have null in all ten columns.
  - A `historical_non_iso` row has null `iso_withdrawn_*`.
  - Not exported: `origin`, `synthetic`, `iso_equivalent`, `iso_entries` and notes. They are in the JSON.
- **v2.0.0 B: `iso_name`.** Every export appends one more column after the ten: `iso_name`, ISO's name for the code
  (List One's CcyNm for an active row, the latest List Three row's for a withdrawn one; null on `historical_non_iso`
  rows). SQL has 18 columns, CSV and Parquet 22. It is last so that no earlier column moves.
- **2.0.0 (session C0, 2026-12-07; owner decisions O1, O2).** The `withdrawn_date` column is removed from every export,
  in the release that removes the field (decision 3 as amended below). The ADR 0018 columns are nine, in the order above
  without it; SQL has 17 columns, CSV and Parquet 21, and `iso_name` is still last. A consumer reads
  `legal_tender_end`: the same day, or null where it was null.
  - In the same release `numeric_code` becomes nullable: SQL `NULL` (the DDL drops `NOT NULL`), an empty CSV field, a
    nullable Parquet string. Only XFU's row has none, after SIX amendment 157 showed the UIC-Franc had no numeric code;
    an active row always has one.
- **Proof.**
  - `tests/test_exports_cross_format.py` holds every format to the same rows, order and values, nulls included.
  - `tools/check_sql_dialects.py` loads the SQL into real databases and reads it back:
    - SQLite always.
    - PostgreSQL 16 and MySQL 8 in CI job `check-sql-dialects`, which requires both, so an unreached database fails.

## Alternatives rejected

| Alternative | Why rejected |
| --- | --- |
| Keep one field, redefine it as ISO's withdrawal month | Loses the legal-tender day, which is what payment and accounting consumers need; CUC, USS and ANG were just sourced to the day |
| Keep one field, fill it with ISO's month as the first day (2002-03-01) | Invents a day no source states; this is the error class v1.9.7 refused under its rule D2 |
| Keep the 11 non-List-Three codes in `withdrawn` with a flag | `withdrawn` would still mean "ISO withdrew it" for most records but not all; consumers filter by section, not by flag |
| Delete the 11 codes | Some have real use as historical codes; delete only those with no source for their existence |
| Commit the SIX XML files | SIX publishes no reuse terms for them; facts derived from them are enough for every check |
| Do it all in v2.0.0 at once | The wrong dates stay wrong until then; v1.10.0 fixes the values now and keeps the old field (reasoned on 2026-11-29; on 2026-12-07 the release itself became 2.0.0, so the values and the removal ship together) |

## Decisions on the open questions (approved 2026-11-29)

1. **Scope of v1.10.0 (to ship as 2.0.0):** v1.10.0 also carries the X-codes (8 ISO codes out of `non_iso`; XBA to XBD, XTS, XXX added) and `iso_name`, before the List One parity test's 2027-03-31 expiry.
2. **Sourcing legal-tender days:** where no issuer document is found, `legal_tender_end` is null with a `recheck_date`; the current unsourced value is not kept.
3. **Deprecation:** `withdrawn_date` stays as an alias through the v1.10.x line and is removed in v2.0.0. (As decided on 2026-11-29. Amended 2026-12-07, below: removed in 2.0.0, the release that introduces `legal_tender_end`.)
4. **SIX reuse terms:** a request was sent to SIX on 2026-11-29. Until an answer, only derived facts are committed.
5. **`verified_against`:** "SWIFT ISO 4217 public table" and "SIX Group amendment summaries" are removed in v1.10.0 (as decided on 2026-11-29) unless evidence is added. (Done in 2.0.0 B: no script, fixture or report showed either was checked. "Central bank official websites for minor unit verification" had no evidence either; the owner removed it on 2026-12-07 (decision O3), done in 2.0.0 C0, and withdrawn and historical minor units now name their source in `minor_units_source`.)
6. **ISO 3166 dependency:** done. iso3166 v1.14.1 (2026-11-29) lists CW and SX with XCG; iso4217 2.0.0 re-vendors it and removes the v1.9.7 allowlist entries.

## Amendment (2026-12-07): decision 3, and the release number

**Status:** decided by the owner on 2026-12-07 (decisions O1 and O2); written in 2.0.0, session C0. It amends decision 3
above ("stays as an alias through the v1.10.x line and is removed in v2.0.0") and item 4 of "Decision: two dates, two
sources"; the text of both is kept as it was approved, marked as planned at the time.

1. **The release is 2.0.0, not 1.10.0 (O1).** Session B broke the data contract: `non_iso.commodities` is gone,
   `symbol`, `central_bank` and `is_independent` are nullable (with Go and Rust type changes), and fourteen active codes
   have no country. A minor number would hide that.
2. **`withdrawn_date` is removed in 2.0.0 (O2),** the release that introduces `legal_tender_end`, instead of being kept
   as its alias through a v1.10.x line. One breaking release, said once, done once. It leaves the schema, the data, the
   tools, every export (see "Exports" above, and ADR 0002 Amendment 2) and all four wrappers.
3. **Migration.** Read `legal_tender_end`: it holds the same day, or null where the alias was null. There were three
   days (CUC 2021-06-30, USS 2014-03-28, ANG 2025-06-30); every other record was null in both. Where a null day needs
   checking again, `recheck_date` says when.

The "Consumer impact and migration" table above is the plan of 2026-11-29; under this amendment both of its columns
happen in 2.0.0.

## Amendment (2026-12-13): what `recheck_date` waits for

**Status:** decided by the owner on 2026-12-13 (decision P1, accepting 2.0.0 C1's open item O-1); written in 2.0.0,
session C2. It amends the second rule of "Decision: two dates, two sources" and decision 2 of "Decisions on the open questions",
which tie `recheck_date` to a null `legal_tender_end`; their text is kept as approved.

1. **Meaning.** `recheck_date` says when to look again because **at least one source field of the record is still
   null**: `legal_tender_end_source`, `minor_units_source`, and `numeric_source` where the record has one (List Three
   gives no numeric). The schema has no source field for a conversion rate; a rate's source is cited in the note, and a
   rate no document states is null (decision 2 above and "optional conversion rates").
2. **Both ways.** A record with a `recheck_date` has at least one null source field; a record whose source fields are
   all set has `recheck_date` null. `tools/validate.py` (`validate_recheck_date`) fails on either breach, on withdrawn
   and `historical_non_iso` records.
3. **What it changes.** Session C1 already applied the rule to the day and the minor unit (owner decision P4: CUC and
   ANG keep 2027-06-30 with a sourced day; IEP, NLG and USS are null). Adding `numeric_source` changes no record: XFO and
   XRE (null `numeric_source`) and XFU have a null day, so they already carry a recheck date.

## Amendment (2026-12-15): a source field for the conversion rate

**Status:** decided by the owner on 2026-12-15 (decision P4); written in 2.0.0, session C3. It amends the amendment of
2026-12-13 above, whose first rule says the schema has no source field for a conversion rate; that text is kept as
approved, and this amendment replaces that one sentence.

1. **The field.** Every withdrawn and `historical_non_iso` record carries `conversion_rate_source`, next to
   `conversion_rate`: the public URL of the text that fixes the rate. For an EU regulation that is its EUR-Lex address
   (ELI, `https://eur-lex.europa.eu/eli/reg/YYYY/N/oj`, or CELEX); otherwise the official gazette or the central bank.
   The key is required; the value may be null.
2. **Both ways.**
   - `conversion_rate` null → `conversion_rate_source` null. A null rate has nothing to source and does not count as
     an unsourced field (`schema.json`, and `tools/validate.py`: CONVERSION_RATE_SOURCE_WITHOUT_RATE).
   - `conversion_rate` set and `conversion_rate_source` null → the rate is unsourced, so `recheck_date` is set: the
     source field joins the ones `validate_recheck_date` reads (`source_fields`).
3. **Quoted.** A set `conversion_rate_source` is a text the note quotes (`validate_conversion_rate_source`,
   CONVERSION_RATE_SOURCE_NOT_QUOTED): a EUR-Lex URL whose regulation the note names ("No 2866/98", "No 694/2008",
   "2022/1208"), or a URL the record already cites for a document the note quotes (`source_url`,
   `legal_tender_end_source`, `minor_units_source`, `numeric_source`), or, failing both, a note with a dated
   "Conversion rate (" passage that quotes the text (notes carry no URLs: NOTE_CONTAINS_URL); and the note speaks of
   the rate. The last branch checks that the passage exists, not which document it names. `legal_tender_end_source`
   had no such check, so this one is new.
4. **Filled only from what is quoted.** Session C3 fills the field only where the note already quotes the text that
   fixes the rate (the 21 euro predecessors, CUC, ANG) and for the redenominations of its batch 3; every other set rate
   keeps a null source and a recheck date. USS is the one record whose `recheck_date` this turns from null to set: its
   rate of 1.0 is the registry's reading of a funds code, which no document quoted in its note states.
5. **Exports and wrappers.** Every export carries the field as one more column, appended after `iso_name` so that no
   earlier column moves (SQL 18 columns, CSV and Parquet 22, as in 2.0.0 B for `iso_name`); all four wrappers expose it
   where they expose `legal_tender_end_source` (Go `*string`, Rust `Option<String>`, null when unset). This records the
   column; it does not accept the Proposed "Exports" amendment above.

## Amendment (2026-12-15): codes that were never notes or coins

**Status:** decided by the owner on 2026-12-15 (decision A); written in 2.0.0, session C4. It adds to the amendments of
2026-12-13 and 2026-12-15 above and changes nothing they decide for currencies that were cash.

1. **The field.** Every withdrawn and `historical_non_iso` record carries `legal_tender_applicable`, a required boolean.
   `true`: the code was issued as notes or coins with legal-tender status. `false`: it never was: a funds code, a
   financial or convertible account, a unit of account, a settlement unit. For those, "the last day of legal tender"
   has no answer, and a null would read as "not sourced yet".
2. **Rules, both ways** (`tools/validate.py`, `validate_legal_tender_applicable`):
   - `false` → `legal_tender_end` null and `legal_tender_end_source` set to the text that shows what the code is (that it
     was a funds code, an account, a unit of account; not cash), quoted in the note under a dated "Not legal tender (2.0.0
     C4):" passage. A day with `false` is an error.
   - `false` → the record counts as sourced for legal tender in the `recheck_date` rule (its source is set); its other
     source fields count as before.
   - `true` → the C2 and C3 rules, unchanged; and a `legal_tender_end_source` with no day is an error, so that "not yet"
     (both null) and "never" (`false`, with its source) cannot be confused.
3. **Sources.** `false` is set only with a quoted text of the issuing central bank, an official journal or gazette (a
   government's official legal database included), the ECB, or the ISO 4217 Maintenance Agency (SIX), which may source
   what a code IS (its amendments and lists), never a legal-tender day. Without such a text, or where the code may have
   been cash, the record stays `true` and null.
4. **Exports and wrappers.** The field is appended after `conversion_rate_source` in every export, as session C3 did
   (SQL 19 columns, CSV and Parquet 23), and all four wrappers expose it as a nullable boolean (Python
   `Optional[bool]`, JavaScript `boolean | null`, Go `*bool`, Rust `Option<bool>`): the record types are shared with
   active records, which have no such field, and a plain boolean would read `false` ("never cash") for USD. Null on an
   active record means the question does not arise. The exports write it null on active rows. This records the column;
   it does not accept the Proposed "Exports" amendment above.

## Amendment (2026-12-21): no successor before it existed

**Status:** decided by the owner on 2026-12-15 (decision P1); written in 2.0.0, session C5. It adds a rule on
`replaced_by` and changes nothing else above.

1. **The rule.** A withdrawn record's `replaced_by` names a currency that existed on the day the code ended (ISO's
   month, `iso_withdrawn`, at the latest). The euro, introduced on 1 January 1999, is no successor of a code ISO withdrew
   before 1999.
2. **What it changed.** BEC, BEL, LUC and LUL (withdrawn 1990-03), ESA (1978 to 1981) and ESB (1994-12) carried
   `replaced_by` EUR and the euro rates of BEF, LUF and ESP. No text read names another successor or a rate, so both are
   null and the note says so; a successor sourced later (BEF, LUF, ESP), with the rate its text gives (1 where it says the
   account or market merged at par), would replace the null.
3. **USS.** ADR 0018's own rule for a rate of 1.0 ("where the code is a funds code of the same currency (USS to USD)")
   stands; it never rested on BEC.

## Amendment (2026-12-21): SIX sources a day only by quoting the issuer

**Status:** decided by the owner on 2026-12-21 (decision D1); written in 2.0.0, session C6. It amends the
`legal_tender_end` row of "Decision: two dates, two sources", whose Source column reads "The issuer: a central bank, an
official gazette, or a SIX amendment that states a day"; that text is kept as approved, and this amendment replaces its
last clause. It also narrows point 3 of the amendment of 2026-12-15 ("codes that were never notes or coins"), which says
SIX may source what a code is but "never a legal-tender day": SIX may, in the one case below. Line 46's account of CUC is
corrected in place, with its old wording quoted.

1. **The rule.** A SIX amendment sources a legal-tender day only where it quotes the issuer's own text that states that
   day, in quotation marks or as a reproduced notice. Its own words ("The withdrawal process was completed within 180
   days, ending on June 30, 2021", amendment 178) do not. When the issuer's text is found, it replaces the amendment as
   the source, and the amendment becomes the second quote.
2. **A document SIX only hosts.** A document on six-group.com that is the issuer's own text (SLL: the Bank of Sierra
   Leone's public notice of 10 March 2023, attached to amendment 175) is the issuer's text, not a SIX amendment, and
   sources the day as such; the note says so.
3. **Markers, checked both ways** (`tools/validate.py`, `validate_six_legal_tender_day`):
   - a day whose `legal_tender_end_source` is a SIX amendment (a six-group.com URL under `/amendments/`) needs a dated
     "Issuer's text, as SIX quotes it (2.0.0 C6):" passage in the note, with the quoted text in quotation marks
     (SIX_DAY_NOT_ISSUER_QUOTED);
   - a day whose source is any other six-group.com document needs a dated "Issuer's text, as SIX hosts it (2.0.0 C6):"
     passage saying whose text it is (SIX_HOSTED_TEXT_NOT_NAMED);
   - either marker in a note whose day is null or not sourced on six-group.com is an error
     (ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY), so the marker cannot outlive the source it explains.
4. **What it changed in 2.0.0 C6.** Every day sourced on six-group.com was checked: CUC (amendment 178) paraphrases, so
   the amendment no longer sources its day; the Gaceta Oficial's own copy of Decreto-Ley 37/2021 (No. 51 Extraordinaria,
   21 June 2021, Artículo 2: from 1 July 2021 the peso convertible "deja de tener aceptación") was found and now does.
   TMM (amendment 142) quotes the transition rules in quotation marks ("The outstanding banknotes and coins will cease to
   be legal tender after 31 December 2009"), so it gets 2009-12-31 from the amendment. SLL's source is the issuer's
   notice that SIX hosts. The records whose `legal_tender_end_source` is a SIX list or amendment with no day (USS, XFU,
   XRE, CHC, ESB: `legal_tender_applicable` false) are unaffected: the rule is about days.

## Amendment (2026-12-21): renamings, a field

**Status:** decided by the owner on 2026-12-21 (decision D2); written in 2.0.0, session C6. It adds a field and changes
point 2 of the amendment of 2026-12-15 ("codes that were never notes or coins") in one place: "a
`legal_tender_end_source` with no day is an error" now has one exception, a renaming.

1. **The field.** Every withdrawn and `historical_non_iso` record carries `succession`, a required key whose value is
   `"replacement"`, `"renaming"` or null. What a value means lives in this field, not in a sentence of the note.
2. **`"renaming"`**: the same currency under a new code, with no exchange of notes and coins (the old notes carried on
   under the new code, or the old code never had notes of its own). Then `replaced_by` names the new code;
   `conversion_rate` is 1 with its `conversion_rate_source`; `legal_tender_end` is null, because the notes did not stop
   being legal tender; `legal_tender_end_source` is the text that shows the renaming (tiers 1 to 4; SIX may show a code
   change), quoted in the note under a dated "Renamed (2.0.0 C6):" passage. The record counts as sourced for legal tender
   in the `recheck_date` rule. A renaming of a code that was never notes or coins (`legal_tender_applicable` false) is
   refused until a rule for it is written.
3. **`"replacement"`**: new notes and coins exchanged for the old ones. (Amended 2026-12-22, see "replacement covers
   notes carried on at a ratio" below: a change of monetary unit at a quoted ratio, whether the old notes were exchanged
   or carried on at the new value.) Set only where the note already quotes a text
   that fixes the ratio between the old currency and its successor: the record's `conversion_rate_source` (C1 to C5:
   the 21 euro predecessors, CUC, ANG, TRL, MZM, ZMK, SLL, AZM, RUR, VEB). An exchange that no quoted text shows, or a
   text with no ratio, leaves null until its rate is sourced.
4. **null**: not established. Every other record. "replacement" is never set by default: that would be a claim with no
   source.
5. **Both ways** (`tools/validate.py`, `validate_succession`): "renaming" with a missing successor, a rate other than 1,
   no rate source, a day, no source, no "Renamed (2.0.0 C6):" passage, or `legal_tender_applicable` false is an error; a
   "Renamed (" passage on a record that is not a renaming is an error; "replacement" without `replaced_by` or without
   `conversion_rate_source` is an error. `validate_legal_tender_applicable` lets exactly "renaming" carry a
   `legal_tender_end_source` with no day.
6. **Exports and wrappers.** The field is appended after `legal_tender_applicable` in every export (SQL 20 columns, CSV
   and Parquet 24), and all four wrappers expose it as a nullable string (Python `Optional[str]`, JavaScript
   `string | null`, Go `*string`, Rust `Option<String>`): the record types are shared with active records, which have no
   such field. The exports write it null on active rows. This records the column; it does not accept the Proposed
   "Exports" amendment above.

## Amendment (2026-12-22): "replacement" covers notes carried on at a ratio

**Status:** decided by the owner on 2026-12-22 (decision P2); written in 2.0.0, session C8. It amends point 3 of the
amendment of 2026-12-21 ("renamings, a field"), which reads: "**`"replacement"`**: new notes and coins exchanged for the
old ones. Set only where the note already quotes a text that fixes the ratio between the old currency and its successor";
that text is kept as approved, marked as amended.

1. **The definition.** `"replacement"` is a change of monetary unit at a ratio that a quoted text states, whether the old
   notes and coins were exchanged for new ones or carried on at the new value. Session C7's BRC (Resolução 1.565: the
   cruzado notes stayed legal tender at one thousandth of a cruzado novo) and BRE (Lei 8.697, art. 3: the cruzeiro notes
   "permanecem circulando normalmente") are of the second kind.
2. **The condition stays.** Set only with the ratio quoted in the note and `conversion_rate_source` set
   (`validate_succession`, REPLACEMENT_UNSOURCED); never by default. A renaming is still the same unit under a new code
   (ratio 1, no new unit), and nothing here changes it.
3. **What it changed.** No record changed value under this amendment: every record whose `succession` was already
   `"replacement"` keeps it, and no record became one because of it. MGF, which session C6 left null because "no text
   read shows an exchange of notes and coins", has a quoted ratio (Loi n° 94-004, Article 7) and a
   `conversion_rate_source`, so it meets the amended definition; it is outside session C8's batch and stays null until
   the owner decides it (2.0.0 C8 SPEC.md).

## Amendment (2026-12-24): `recheck_date` by what blocks the record

**Status:** decided by the owner on 2026-12-24 (decision D1); written in 2.0.0, session R1. It amends point 1 of the
amendment of 2026-12-13 ("what `recheck_date` waits for"), which reads: "`recheck_date` says when to look again because
**at least one source field of the record is still null**: `legal_tender_end_source`, `minor_units_source`, and
`numeric_source` where the record has one (List Three gives no numeric)." Its point 2 ("**Both ways.** A record with a
`recheck_date` has at least one null source field; a record whose source fields are all set has `recheck_date` null.")
stands unchanged; both texts are kept as approved, point 1 marked as amended.

1. **When it is set: unchanged.** `recheck_date` is set exactly while a source field of the record is null
   (`validate_recheck_date`, both ways). This amendment changes the date it holds and makes its reason readable.
2. **Why: one passage of fixed form.** Every record with a `recheck_date` carries exactly one dated note passage
   `Recheck (2.0.0 R1): <category>[, <category>...].`, listing each category that blocks one of its null source
   fields, once each. A record whose `recheck_date` is null carries none. The categories:
   - `retry-source`: an issuer or gazette document is known but was unreachable or only partly read (a reading tool's
     fragments) → **2027-06-30**;
   - `mirror-only`: the text was read only on a mirror, not on the issuer's or the gazette's own copy → **2027-06-30**;
   - `two-readings`: a text exists, but its wording leaves the last day (or the ratio) ambiguous → **2028-06-30**;
   - `no-text-found`: no tier 1-3 text (the issuer, the official gazette, the ECB) was found after a search → **2028-06-30**.
3. **The date.** A record blocked by several categories takes the earliest of their dates and lists each.
4. **No URL in the note.** The brief of session R1 asked for the exact URL of a `retry-source` document in the note;
   ADR 0005 says a note never contains a URL (NOTE_CONTAINS_URL). ADR 0005 stands: the note names the document (its
   title, number and publisher) and the session's SPEC.md lists its URL for the maintainer.
5. **Checked both ways.** `tools/validate.py` (`validate_recheck_reason`) fails when a record with a `recheck_date` has
   no passage (RECHECK_REASON_MISSING) or more than one (RECHECK_REASON_REPEATED), when a record with `recheck_date`
   null has one (RECHECK_REASON_WITHOUT_DATE), when a passage is not of the fixed form (RECHECK_REASON_MALFORMED),
   names a category outside the four or names one twice (RECHECK_REASON_UNKNOWN), or when `recheck_date` is not the
   earliest date of the categories it names (RECHECK_REASON_DATE). Applies to withdrawn and `historical_non_iso`
   records.
6. **The session tag.** The passage carries the session that last set it (`2.0.0 R1` here); the validator reads any
   `<version> <session>` tag of that shape, so a later session re-dates a record by rewriting its one passage.

## Amendment (2026-12-28): recheck after retry

**Status:** decided by the owner on 2026-12-28 (decision D2); written in 2.0.3, session D1. It amends point 2 of the
amendment of 2026-12-24 ("`recheck_date` by what blocks the record"), which reads: "`retry-source`: an issuer or gazette
document is known but was unreachable or only partly read (a reading tool's fragments) → **2027-06-30**;
`mirror-only`: the text was read only on a mirror, not on the issuer's or the gazette's own copy → **2027-06-30**".
That text is kept as approved, marked as amended; its points 1, 3, 4, 5 and 6 stand.

1. **The rule.** A record re-checked in a later session with a dated attempt that `docs/sourcing-log.md` records (the
   date, the URL and the result) and no new value keeps its categories and is due later: `retry-source` and
   `mirror-only` → **2027-12-31**; `two-readings` and `no-text-found` keep **2028-06-30**. The earliest date of the
   categories named still decides (point 3). A record whose categories change on evidence takes the dates of its new
   categories.
2. **Which table a passage answers to.** The passage keeps its fixed form, `Recheck (<version> <session>): <category>[,
   <category>...].` (point 6): a passage tagged 2.0.0 answers to the dates of 2026-12-24, a passage tagged by a later
   session to the dates of point 1 above. Both are accepted. `tools/validate.py` (`recheck_table`,
   `RECHECK_CATEGORIES_AFTER_RETRY`) reads the table from the tag and raises the same six codes as before
   (RECHECK_REASON_MISSING, RECHECK_REASON_REPEATED, RECHECK_REASON_WITHOUT_DATE, RECHECK_REASON_MALFORMED,
   RECHECK_REASON_UNKNOWN, RECHECK_REASON_DATE). The session's brief wrote the passage "Recheck (2.0.3): <category>.";
   point 6 requires the session in the tag, so the passages read `Recheck (2.0.3 D1): ...`.
3. **A category changes only on evidence** (owner decision D1). A record whose official text exists but could not be
   fetched stays `retry-source`; a record read only on mirrors stays `mirror-only`; it becomes `no-text-found` only when
   an official text read in full states no day, and `two-readings` only when the official text gives two defensible
   days.
4. **What it changed in 2.0.3 D1.** The eleven records due 2027-06-30 were re-checked; none is due that day any more.
   GWP, MLF, ECS and ILP became `no-text-found` only (2028-06-30): their texts were read in full (MLF's day and the rates
   of GWP, MLF and ECS were sourced on the way). DDM, CSK, BOP and MGF stay `retry-source` and BYB, SUR and ZRN
   `mirror-only`, each with its other categories, due 2027-12-31.
