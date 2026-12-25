# ADR 0010 - Country-currency taxonomy

**Status:** Accepted 2026-12-25 by the owner. Evidence: the six rows the text named (AS, UM, AX, TF, GS, XK) were checked against SIX's List One (published 2026-09-17), the standard's own list, which the registry already treats as primary, in place of the OBP page (see "Verification still owed"); `tools/check_country_codes.py`, "OK: every referenced code resolves in the snapshot" (2.0.0 R2).
**Date:** 2026-10-25
**Context:** v1.9.2 - closing P5-03. Spine sentence: "A consumer who downloads the wheel gets a valid registry."

## Context

`check_country_codes.py` asks whether every `countries[].code` in `iso4217.json` resolves in the vendored ISO 3166
snapshot. It never asks whether the currency agrees. Comparing 4217 `countries[]` with the snapshot's
`currency_codes` (v1.8.0) gives **25 countries and 29 country-currency pairs** that differ. Every
one of them is classified below. The set was recomputed from the tree, not copied from the audit.

Two corrections to the brief that opened this release:

- Panama and Ecuador are not among the disagreements. Both sides already agree for PA (PAB and USD) and EC (USD). Only
  Zimbabwe from that list is in the set (ZW: USD is `adopting` in 4217, absent from 3166, while 3166 does list USD
  for PA; that inconsistency is upstream's).
- EU and UK have `currency_codes` null in 3166 (status `exceptionally-reserved`) and no currency in 4217. That is
  agreement, not a disagreement. The naive diff shows 27 rows; the real count is 25.

## Decision

### The comparison

For each country code, let `S4217` be the set of currency codes of **active** registry currencies whose `countries[]`
list it (withdrawn currencies are excluded: 3166 carries current currencies only), and `S3166` the snapshot's
`currency_codes` (null counts as empty). A **disagreement atom** is `(country, currency, side)`:

- `4217-only`: the currency is in `S4217` and not in `S3166`.
- `3166-only`: the currency is in `S3166` and not in `S4217`.

Both directions are checked. Funds and indexation codes are not skipped by rule; they are allow-listed explicitly,
so a new fund code on a country is a visible decision.

### The allow-list

`docs/COUNTRY_CURRENCY_ALLOWLIST.md` holds one fenced JSON block. Each entry is
`{country, currency, side, category, reason, source}` (plus `date` for `out-of-scope-historical`). The check fails on:

1. any atom not in the allow-list;
2. any allow-list entry that matches no current atom (**stale entry**), so the list cannot rot;
3. an entry with an empty reason or source, an unknown category, or a country absent from the snapshot;
4. a `fix-in-4217` entry. That category means "change the registry", so once the registry is fixed no entry may
   remain.

### The four categories

| Category | Meaning | Action |
|---|---|---|
| `fix-in-4217` | The registry's `countries[]` is wrong | Change `iso4217.json`. No allow-list entry. |
| `fix-in-3166` | ISO 3166's `currency_codes` is wrong | File an issue upstream; allow-list with the reference until the vendored snapshot moves. |
| `allow-list-with-reason` | The two standards describe different things, legitimately | Allow-list with the reason. |
| `out-of-scope-historical` | The currency changed on a date; the registry mirrors ISO's list | Allow-list with the date. |

### The 25 rows

Counts: `fix-in-4217` 4, `fix-in-3166` 1, `allow-list-with-reason` 18, `out-of-scope-historical` 2.

| # | Country | Disagreement | Category | Reason | Source | Action | Confidence |
|---|---|---|---|---|---|---|---|
| 1 | AS American Samoa | USD (3166-only) | `fix-in-4217` | 3166 assigns USD; 4217 `countries[]` omits the territory although USD is its legal tender. | 3166 snapshot v1.8.0 `currency_codes`=[USD]; ISO 4217 List One, Pblshd 2026-09-17: CtryNm "AMERICAN SAMOA", CcyNm "US Dollar", Ccy USD, CcyNbr 840 | Add AS to USD `countries[]` as `territory`. | [Confirmed] |
| 2 | AX Aland Islands | EUR (3166-only) | `fix-in-4217` | 3166 assigns EUR; 4217 `countries[]` omits the territory. | 3166 snapshot v1.8.0 `currency_codes`=[EUR]; ISO 4217 List One, Pblshd 2026-09-17: CtryNm "ÅLAND ISLANDS", CcyNm "Euro", Ccy EUR, CcyNbr 978 | Add AX to EUR `countries[]` as `territory`. | [Confirmed] |
| 3 | TF French Southern Territories | EUR (3166-only) | `fix-in-4217` | 3166 assigns EUR; 4217 `countries[]` omits the territory. | 3166 snapshot v1.8.0 `currency_codes`=[EUR]; ISO 4217 List One, Pblshd 2026-09-17: CtryNm "FRENCH SOUTHERN TERRITORIES (THE)", CcyNm "Euro", Ccy EUR, CcyNbr 978 | Add TF to EUR `countries[]` as `territory`. | [Confirmed] |
| 4 | UM United States Minor Outlying Islands | USD (3166-only) | `fix-in-4217` | 3166 assigns USD; 4217 `countries[]` omits the territory. | 3166 snapshot v1.8.0 `currency_codes`=[USD]; ISO 4217 List One, Pblshd 2026-09-17: CtryNm "UNITED STATES MINOR OUTLYING ISLANDS (THE)", CcyNm "US Dollar", Ccy USD, CcyNbr 840 | Add UM to USD `countries[]` as `territory`. | [Confirmed] |
| 5 | GS South Georgia and the South Sandwich Islands | FKP (3166-only); GBP (4217-only) | `fix-in-3166` | 3166 says FKP, the registry says GBP. SIX's List One (published 2026-09-17) shows 'No universal currency' for GS, so neither side is the standard's own statement. GBP matches the territory's de facto currency; FKP is the outlier. | 3166 snapshot v1.8.0 `currency_codes`=[FKP]; registry GBP `territory`; ISO 4217 List One, Pblshd 2026-09-17: CtryNm "SOUTH GEORGIA AND THE SOUTH SANDWICH ISLANDS", CcyNm "No universal currency", no Ccy, no CcyNbr | File an issue in the ISO 3166 repo to change GS to GBP; keep both atoms allowed until it ships, then the stale-entry check forces their removal. | [Confirmed] for List One's entry; GBP as the de facto currency rests on no list |
| 6 | BO Bolivia | BOV (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry BOV `classification` field; 3166 snapshot v1.8.0 `currency_codes` excludes BOV | Allow-list. | [Confirmed] |
| 7 | BT Bhutan | INR (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry INR `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes INR | Allow-list. | [Confirmed] |
| 8 | CH Switzerland | CHE (4217-only); CHW (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry CHE/CHW `classification`=fund; 3166 snapshot v1.8.0 `currency_codes`=[CHF] | Allow-list. | [Confirmed] |
| 9 | CL Chile | CLF (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry CLF `classification` field; 3166 snapshot v1.8.0 `currency_codes` excludes CLF | Allow-list. | [Confirmed] |
| 10 | CO Colombia | COU (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry COU `classification` field; 3166 snapshot v1.8.0 `currency_codes` excludes COU | Allow-list. | [Confirmed] |
| 11 | FK Falkland Islands | GBP (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry GBP `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes GBP | Allow-list. | [Confirmed] |
| 12 | GI Gibraltar | GBP (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry GBP `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes GBP | Allow-list. | [Confirmed] |
| 13 | HT Haiti | USD (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry USD `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes USD | Allow-list. | [Confirmed] |
| 14 | LS Lesotho | ZAR (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry ZAR `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes ZAR | Allow-list. | [Confirmed] |
| 15 | MX Mexico | MXV (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry MXV `classification` field; 3166 snapshot v1.8.0 `currency_codes` excludes MXV | Allow-list. | [Confirmed] |
| 16 | NA Namibia | ZAR (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry ZAR `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes ZAR | Allow-list. | [Confirmed] |
| 17 | SH Saint Helena | GBP (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry GBP `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes GBP | Allow-list. | [Confirmed] |
| 18 | SZ Eswatini | ZAR (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry ZAR `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes ZAR | Allow-list. | [Confirmed] |
| 19 | US United States | USN (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry USN `classification`=fund; 3166 snapshot v1.8.0 `currency_codes`=[USD] | Allow-list. USS was a second atom here until v1.9.7, when it moved to `withdrawn` per ISO 4217 amendment 158 (28 March 2014). | [Confirmed] |
| 20 | UY Uruguay | UYI (4217-only); UYW (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry UYI/UYW `classification`=fund; 3166 snapshot v1.8.0 `currency_codes`=[UYU] | Allow-list. | [Confirmed] |
| 21 | VE Venezuela | VED (4217-only) | `allow-list-with-reason` | 3166 `currency_codes` lists the circulating currency only. The ISO 4217 code is a funds/indexation unit issued for the same country, not a currency of general circulation (registry `classification` = fund or indexation). | registry VED `classification` field; 3166 snapshot v1.8.0 `currency_codes` excludes VED | Allow-list. | [Confirmed] |
| 22 | XK Kosovo | EUR (4217-only) | `allow-list-with-reason` | XK is a user-assigned code, not an officially assigned ISO 3166-1 code, so 3166 carries `currency_codes`=null. The registry records the unilateral euro adoption. | 3166 snapshot v1.8.0 status `user-assigned`, `currency_codes`=null; registry EUR `adopting`; ISO 4217 List One, Pblshd 2026-09-17: no CcyNtry names Kosovo | Allow-list; revisit only if ISO assigns the code. | [Confirmed] |
| 23 | ZW Zimbabwe | USD (4217-only) | `allow-list-with-reason` | The registry's `relationship` field records a currency that circulates alongside the country's own currency (`parallel`/`adopting`). 3166 `currency_codes` lists only the territory's own ISO-assigned currency. | registry USD `countries[]` relationship; 3166 snapshot v1.8.0 `currency_codes` excludes USD | Allow-list. | [Confirmed] |
| 24 | CU Cuba | CUC (4217-only) | `out-of-scope-historical` | CUC was demonetized in January 2021. 3166 lists CUP only. The registry keeps CUC because its own `source_url` still points at the ISO 4217 entry. | registry CUC note ('Demonetized January 2021'); 3166 snapshot `currency_codes`=[CUP]; date 2021-01 | Allow-list with date 2021-01. Whether CUC should move to `withdrawn`: yes, per SIX List Three (2026-01-01: WthdrwlDt 2021-06); moved in v1.9.7 per amendment 178 (see below), and the allow-list entry removed. | [Likely] |
| 25 | SV El Salvador | SVC (4217-only) | `out-of-scope-historical` | El Salvador dollarized in 2001. 3166 lists USD only. The registry keeps SVC because ISO 4217 still lists it; the registry is a snapshot of ISO's list, not of circulation. | registry SVC note ('dollarized to USD in 2001', 'ISO 4217 continues to list as active'); 3166 snapshot `currency_codes`=[USD]; date 2001-01-01 | Allow-list with date 2001-01-01. | [Likely] |

### Rows added in v1.9.7

ANG moved to `withdrawn` and XCG became active (ISO 4217 List One and List Three; Centrale Bank van Curaçao en Sint Maarten: the Caribbean guilder is legal tender as of 31 March 2025). Each country gains two atoms. The 25 rows above are the original survey and keep their numbers.

**Update (v2.0.0):** ISO 3166 v1.14.1 (2026-11-29) lists XCG for CW and SX. The snapshot was re-vendored from it, and the
four atoms of rows 26 and 27 left the allow-list, which the stale-entry check required.

| # | Country | Disagreement | Category | Reason | Source | Action | Confidence |
|---|---|---|---|---|---|---|---|
| 26 | CW Curaçao | ANG (3166-only); XCG (4217-only) | `fix-in-3166` | ISO 3166 lags ISO 4217: List One (2026-09-17) lists XCG 532 for CURAÇAO and SINT MAARTEN (DUTCH PART); List Three (2026-01-01) lists ANG as withdrawn (2025-03). The registry follows ISO 4217. | SIX List One 2026-09-17; SIX List Three 2026-01-01; 3166 snapshot v1.8.0 and ISO 3166 v1.14.0 (latest tag) `currency_codes`=[ANG] | Allow-list both atoms until ISO 3166 lists XCG; then re-vendor, and the stale-entry check forces their removal. This repository does not edit ISO 3166. | [Confirmed] |
| 27 | SX Sint Maarten | ANG (3166-only); XCG (4217-only) | `fix-in-3166` | ISO 3166 lags ISO 4217: List One (2026-09-17) lists XCG 532 for CURAÇAO and SINT MAARTEN (DUTCH PART); List Three (2026-01-01) lists ANG as withdrawn (2025-03). The registry follows ISO 4217. | SIX List One 2026-09-17; SIX List Three 2026-01-01; 3166 snapshot v1.8.0 and ISO 3166 v1.14.0 (latest tag) `currency_codes`=[ANG] | Allow-list both atoms until ISO 3166 lists XCG; then re-vendor, and the stale-entry check forces their removal. This repository does not edit ISO 3166. | [Confirmed] |

## Rationale

Twenty-one of the 25 countries need no change to the data. They disagree because ISO 3166 lists one currency per
territory while ISO 4217 also lists funds and indexation codes (8 rows), the registry records circulating-alongside
currencies (9 rows), and two rows are superseded currencies (CU, SV). Treating those as errors would delete information. The four `fix-in-4217` rows are different in kind: 3166
names a currency for a territory and the registry says nothing, so a consumer joining 3166 to 4217 loses the row.

## Verification still owed

- **Answered 2026-12-25 (the six rows):** the "Source" column cites the 3166 snapshot and registry fields, read in
  v1.9.2. For AS, UM, AX, TF, GS and XK it named the ISO 4217 OBP entry, which was not read. The six were checked instead
  against SIX's List One, `<ISO_4217 Pblshd="2026-09-17">`, the standard's own list: "AMERICAN SAMOA" -> US Dollar, USD,
  840; "UNITED STATES MINOR OUTLYING ISLANDS (THE)" -> US Dollar, USD, 840; "ÅLAND ISLANDS" -> Euro, EUR, 978; "FRENCH
  SOUTHERN TERRITORIES (THE)" -> Euro, EUR, 978; "SOUTH GEORGIA AND THE SOUTH SANDWICH ISLANDS" -> CcyNm "No universal
  currency", no Ccy, no CcyNbr; no CcyNtry names Kosovo. The registry already carries each row's outcome: AS and UM in
  USD `countries[]` and AX and TF in EUR `countries[]`, all as `territory`; GS as GBP `territory`, with both GS atoms
  (FKP, GBP) on the allow-list; XK on the allow-list as EUR `adopting`. List One names no currency for GS, so GBP
  there rests on no list.
- **Open question, answered in v1.9.7:** whether CUC (demonetized January 2021) belongs in `withdrawn`. Yes: SIX's List
  Three (published 2026-01-01) lists it, `<Ccy>CUC</Ccy>` with `<WthdrwlDt>2021-06</WthdrwlDt>`, and List One (published
  2026-09-17) no longer does. The move landed in v1.9.7 (its second patch bundle; the first stopped because no source
  for the day was attached): ISO 4217 amendment 178 (4 February 2025) gives the day the withdrawal was completed, 30 June
  2021, and Resolución 177/2020 of the Banco Central de Cuba (Gaceta Oficial No. 73 Extraordinaria, 10 December 2020),
  artículo TERCERO, the rate of 24 CUP per CUC, stored as 1/24 (units of CUC per CUP). The CU/CUC allow-list entry and
  the parity test's exception for CUC were removed with it.

## Consequences

- 4 countries gain a `countries[]` entry on USD or EUR. This is a data change, hence a minor for the data and a
  patch for the registry.
- Allow-list entries: 25 after the four fixes
  (the 4 `fix-in-4217` atoms disappear when the data is fixed).
- When the vendored 3166 snapshot moves (F31 currently reports upstream v1.8.1), new disagreements fail the check
  and need a row here before the re-vendor lands.
- The 3-to-4 direction is now enforced on the 4217 side. The 3166 repo's own side is not audited here.
