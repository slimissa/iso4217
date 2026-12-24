# ISO 4217 Currency Registry

**A canonical, versioned, machine-readable registry of ISO 4217 currency codes — 178 active ISO 4217 codes (all of List One), 129 withdrawn currencies with revaluation chains, and 14 commonly used non-ISO instruments.**

One JSON file is the source of truth. Everything else — SQL, CSV, Parquet, four language wrappers, a command-line tool, and three analytical tables — is regenerated from it and re-verified on every push.

[![Validate](https://github.com/slimissa/iso4217/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/slimissa/iso4217/actions/workflows/validate.yml)
[![Version and Hygiene](https://github.com/slimissa/iso4217/actions/workflows/version-and-hygiene.yml/badge.svg?branch=main)](https://github.com/slimissa/iso4217/actions/workflows/version-and-hygiene.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Schema Version](https://img.shields.io/badge/schema-2.0.0-green.svg)](./schema.json)
[![Registry Version](https://img.shields.io/badge/registry-1.9.7-orange.svg)](./iso4217.json)

---

## Contents

1. [At a glance](#at-a-glance)
2. [Why this exists](#why-this-exists)
3. [Where to start](#where-to-start)
4. [Quick start](#quick-start)
5. [The data model: three layers](#the-data-model-three-layers)
6. [The registry file](#the-registry-file)
7. [Flat exports: SQL, CSV, TSV, Parquet](#flat-exports-sql-csv-tsv-parquet)
8. [Countries and aggregated tables](#countries-and-aggregated-tables)
9. [Worked example: 200 stores](#worked-example-200-stores)
10. [Command-line interface](#command-line-interface)
11. [Language wrappers](#language-wrappers)
12. [Validation](#validation)
13. [Continuous integration](#continuous-integration)
14. [Release pipeline](#release-pipeline)
15. [Versioning](#versioning)
16. [Project structure](#project-structure)
17. [Documentation index](#documentation-index)
18. [Contributing](#contributing)
19. [Known limitations](#known-limitations)
20. [FAQ](#faq)
21. [Consumed by](#consumed-by)
22. [License and author](#license-and-author)
23. [What's next](#whats-next)

---

## At a glance

| | |
|---|---|
| **Active ISO 4217 currencies** | 178 — every code SIX's List One lists, the 14 X-codes included (v2.0.0) |
| **Withdrawn ISO 4217 currencies** | 129 — the codes ISO's List Three lists, with replacement code, conversion rate and ISO's withdrawal month (6 codes it never listed, MXN_OLD and five Unicode CLDR lists, are in `historical_non_iso`) |
| **Non-ISO instruments** | 14 — 7 cryptocurrencies, 6 stablecoins, 1 special-purpose (CNH); the ISO X-codes moved to `active` (v2.0.0) |
| **ISO amendment applied** | 180 (dated 2025-09-22) |
| **Source of truth** | [`iso4217.json`](./iso4217.json), validated against [`schema.json`](./schema.json) |
| **Export formats** | SQL (4 dialects), CSV/TSV (4 variants), Parquet (1 flat file) |
| **Analytical tables** | 1 curated Parquet projection, 3 aggregated Parquet files |
| **Wrappers** | Python, JavaScript, Rust, Go — identical behavior, one shared test fixture |
| **CLI** | `iso4217`, eight read-only subcommands, installed with the Python wrapper |
| **Runtime dependencies** | None. The JSON is the contract. |
| **Build-time dependency** | `pyarrow`, for the Parquet generators only |
| **License** | Apache 2.0 |

---

## Why this exists

Every quant library, trading system, payment processor, and fintech app maintains its own currency list. They are often outdated, inconsistent, or wrong. Some hardcode a few majors with no versioning. Some use a CSV from a 2015 Wikipedia scrape with no schema. Some are missing minor units or peg data entirely.

This project provides one versioned, schema-validated file that any tool can depend on, instead of every project hand-rolling and hand-maintaining its own. It carries the metadata a currency list usually lacks: minor units, central banks, peg anchors and rates, country relationships, withdrawal chains, and a source link for every entry.

The registry is language-agnostic by design. The JSON is the contract; the SQL, CSV, Parquet, wrapper, and CLI forms are ways to consume it without writing a parser.

The registry's central argument is that currency data is a **join dimension**: every fact table needs it and no fact table should own it. The [worked example](#worked-example-200-stores) shows what happens when it does not.

---

## Where to start

| If you are... | Start with |
|---------------|------------|
| A programmer who wants a library | [Language wrappers](#language-wrappers) |
| A database engineer | [`iso4217.sql`](./iso4217.sql) and its dialect variants — see [Flat exports](#flat-exports-sql-csv-tsv-parquet) |
| An analyst in Excel, Sheets, pandas, or DuckDB | [`iso4217.csv`](./iso4217.csv) or [`iso4217.parquet`](./iso4217.parquet) |
| A shell user | The [`iso4217` command](#command-line-interface) |
| Asking "which currencies circulate in which region?" | [`currencies_by_region.parquet`](#currencies_by_regionparquet) |
| Evaluating whether to trust the data | [`docs/PROVENANCE.md`](./docs/PROVENANCE.md) and [Known limitations](#known-limitations) |
| Wanting to see it used | [`examples/stores-200`](./examples/stores-200) |
| Contributing a correction | [`CONTRIBUTING.md`](./CONTRIBUTING.md) |
| Building a registry of your own with the same release discipline | [`RELEASE_PATTERN.md`](./RELEASE_PATTERN.md) |

---

## Quick start

### Direct download

```bash
curl -O https://raw.githubusercontent.com/slimissa/iso4217/main/iso4217.json
```

For anything reproducible, pin a release tag instead of `main`, for example `.../iso4217/v1.7.7/iso4217.json`. Tags are immutable. The available versions are listed in [`CHANGELOG.md`](./CHANGELOG.md).

### From a clone

The language packages are installed from a clone of this repository. Publication to PyPI, npm, and crates.io is deferred; see [What's next](#whats-next).

```bash
git clone https://github.com/slimissa/iso4217.git
cd iso4217
```

**Python** (3.8+, no dependencies; also installs the `iso4217` command):

```bash
pip install ./wrappers/python
```

```python
from iso4217 import currency

usd = currency("USD")
print(usd.to_minor(100.50))   # 10050 (cents)
print(usd.format(100.50))     # "$100.50"
```

**JavaScript** (Node, no dependencies; TypeScript types included):

```javascript
const { CurrencyRegistry } = require('./wrappers/javascript');
const registry = new CurrencyRegistry();

const jpy = registry.active('JPY');
console.log(jpy.toMinor(500));  // 500 (yen has no minor unit)
```

**Rust** (edition 2021) — add a path dependency to `Cargo.toml`:

```toml
[dependencies]
iso4217 = { path = "wrappers/rust" }
```

```rust
use iso4217::CurrencyRegistry;

let registry = CurrencyRegistry::load().unwrap();
let usd = registry.active("USD").unwrap();
assert_eq!(usd.to_minor(100.50), 10050);
```

**Go** (1.21+) — the module path is `github.com/slimissa/iso4217-go`; its source is [`wrappers/go`](./wrappers/go). From a clone, point a `replace` directive at it:

```go
// go.mod:  replace github.com/slimissa/iso4217-go => ../iso4217/wrappers/go
import iso4217 "github.com/slimissa/iso4217-go"

registry, _ := iso4217.Load()
usd := registry.Active("USD")
fmt.Println(usd.ToMinor(100.50))  // 10050
```

**Any SQL database:**

```bash
psql -f iso4217.postgresql.sql            # PostgreSQL
mysql < iso4217.mysql.sql                 # MySQL / MariaDB
sqlite3 registry.db < iso4217.sqlite.sql  # SQLite
psql -f iso4217.sql                       # any SQL-92 engine
```

**pandas / DuckDB:**

```python
import pandas as pd
df = pd.read_parquet("iso4217.parquet")

import duckdb
duckdb.query("SELECT code, name FROM 'iso4217.parquet' WHERE is_independent AND status = 'active'")
```

---

## The data model: three layers

The repository follows a three-layer model, documented in [`docs/LAYERS.md`](./docs/LAYERS.md). It is a discipline, not something enforced by one tool, and it is what makes every artifact reproducible.

| Layer | What lives here | Rule |
|-------|-----------------|------|
| **RAW** | [`iso4217.json`](./iso4217.json) | Never modified by tooling. Every field change is a human commit. |
| **CURATED** | SQL, CSV, TSV, Parquet exports; the countries projection; wrapper copies; the CLI | Regenerated from RAW by deterministic tools. Never hand-edited. Each generator has a `--check` mode that CI runs. |
| **AGGREGATED** | `currencies_by_region.parquet`, `pegs_summary.parquet`, `coverage_timeline.parquet` | Answers questions rather than reproducing facts. Reads CURATED, never RAW. |

**The rule that governs the layers:** a layer may only assume what the layer below it guarantees. The aggregated layer reads CURATED, never RAW. `tools/export_aggregated.py` enforces this structurally: it has no registry loader and no `--registry` flag, it accepts only Parquet, the vendored ISO 3166 snapshot, and the changelog as inputs, and it rejects any JSON input that looks like the RAW registry.

One aggregated file, `coverage_timeline.parquet`, reads `CHANGELOG.md`, a release document rather than a data layer. That is the single sanctioned exception; the reasoning is in [ADR 0007](./docs/decisions/aggregated-layer-0007.md).

Every generated artifact is committed to the repository. A stale artifact fails CI before it reaches `main`.

| Artifact | Layer | Generator | CI gate |
|----------|-------|-----------|---------|
| `iso4217.sql`, `.postgresql.sql`, `.mysql.sql`, `.sqlite.sql` | CURATED | `tools/export_sql.py` | `check-sql-export` |
| `iso4217.csv`, `.excel.csv`, `.european.csv`, `.tsv` | CURATED | `tools/export_csv.py` | `check-csv-export` |
| `iso4217.parquet` | CURATED | `tools/export_parquet.py` | `check-parquet-export` |
| `iso4217.countries.parquet` | CURATED | `tools/export_countries_parquet.py` | `check-countries-parquet` |
| `wrappers/{python,go,rust}/iso4217.json` | CURATED | `tools/sync_wrappers.py` | `sync-wrappers-check`, `check-wrapper-sync` |
| `currencies_by_region.parquet`, `pegs_summary.parquet`, `coverage_timeline.parquet` | AGGREGATED | `tools/export_aggregated.py` | `check-aggregated-export` |

Regeneration order follows the layers: CURATED first, then AGGREGATED. `export_aggregated.py` reads `iso4217.parquet` and `iso4217.countries.parquet`, so it must run after both.

---

## The registry file

[`iso4217.json`](./iso4217.json) has four top-level sections besides `meta` and `source`:

```text
meta        version, updated, amendment, amendment_date, schema_version, license
source      standard, maintenance agency, last verification date, sources used
currencies  active[]    178 entries
            withdrawn[] 129 entries
historical_non_iso[]    6 entries (codes ISO never listed; ADR 0018)
non_iso     cryptocurrencies[], stablecoins[], special_purpose[]   (commodities[] removed in v2.0.0: the metals are active)
```

### An active entry

```json
{
  "code": "AED",
  "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:AED",
  "numeric_reused": false,
  "classification": "circulating",
  "numeric": "784",
  "name": "UAE Dirham",
  "minor_units": 2,
  "symbol": "د.إ",
  "entity": "United Arab Emirates",
  "central_bank": "Central Bank of the UAE",
  "pegged_to": "USD",
  "peg_type": "single",
  "pegged_since": "1997-11-01",
  "peg_rate": 3.6725,
  "peg_band_pct": 0.0,
  "is_independent": false,
  "countries": [
    { "code": "AE", "name": "United Arab Emirates", "relationship": "issuing" }
  ]
}
```

`peg_rate` is the number of units of this currency per one unit of the anchor: 3.6725 AED per USD.

### A withdrawn entry

```json
{
  "code": "ATS",
  "code_lifetime": { "from": null, "to": "2002-03" },
  "source_url": "https://www.iso.org/obp/ui/#iso:code:4217:ATS",
  "numeric": "040",
  "name": "Austrian Schilling",
  "minor_units": 2,
  "minor_units_source": null,
  "symbol": "S",
  "entity": "Austria",
  "legal_tender_applicable": true,
  "succession": "replacement",
  "legal_tender_end": "2002-02-28",
  "legal_tender_end_source": "https://www.ris.bka.gv.at/Dokumente/BgblPdf/2000_72_1/2000_72_1.pdf",
  "recheck_date": "2028-06-30",
  "iso_withdrawn": { "text": "2002-03", "from": "2002-03", "to": "2002-03", "list_published": "2026-01-01" },
  "iso_entries": [{ "entity": "AUSTRIA", "numeric": "040", "text": "2002-03" }],
  "replaced_by": "EUR",
  "conversion_rate": 13.7603,
  "conversion_rate_source": "https://eur-lex.europa.eu/eli/reg/1998/2866/oj"
}
```

Its `note` (not shown) quotes both sources: the Austrian Eurogesetz for the last legal-tender day, and Article 1 of Council Regulation (EC) No 2866/98 for the rate. `recheck_date` stays set because the schilling's minor unit has no source yet.

### A non-ISO entry

```json
{
  "code": "BTC",
  "name": "Bitcoin",
  "minor_units": 8,
  "symbol": "₿",
  "type": "cryptocurrency",
  "entity": "Decentralized",
  "introduced": "2009-01-03",
  "market_cap_rank": 1,
  "note": "Not an ISO 4217 code. Included due to widespread financial market usage.",
  "is_independent": true
}
```

Non-ISO fields vary by type; [`schema.json`](./schema.json) is the authority.

### Field reference

| Field | Where | Meaning |
|-------|-------|---------|
| `code` | all | Three-letter alphabetic code. Primary key within its array. |
| `numeric` | ISO entries | Three-digit numeric code, as a string (leading zeros preserved). Null on XFU only: SIX amendment 157 shows the UIC-Franc had none (since 2.0.0). |
| `numeric_source` | XFO, XFU, XRE | Only where List Three gives no numeric: the primary source that settles it (XFU: SIX amendment 157), or null while it is unsourced (XFO 955, XRE 957; each note says so). Since 2.0.0. |
| `name`, `symbol`, `entity` | all | Display name, symbol, and issuing entity. `symbol` is null where no source states one (since v2.0.0, never an empty string); `format` then prints the code in its place, e.g. `USDC1,000.000000`. |
| `iso_name` | active, withdrawn | ISO's own name for the code, exactly as SIX writes it (trailing spaces trimmed): List One's CcyNm for an active code, the latest List Three row's for a withdrawn one. `name` is the registry's common English name, so the two can differ (`Japanese Yen` / `Yen`). Written by `tools/fill_iso_name.py`, never by hand (v2.0.0). |
| `minor_units` | all | Decimal places: ISO currencies use 0, 2, 3, or 4; non-ISO instruments may use more (BTC uses 8). The schema allows 0–18. Null on a withdrawn record whose minor unit no source gives (AYM, since v2.0.0); converting an amount in it is then an error in every wrapper. Active codes' minor units are List One's (the parity test pins them). |
| `minor_units_source` | withdrawn, historical_non_iso | The document that states `minor_units`, or null: not yet sourced. Set on 14 of the 135 records (XFU and USS: their SIX amendments; IEP and NLG: the laws that defined the subdivision; since 2.0.0 C2, SIT, CYP, SKK, LTL, HRK and BGN: their central banks or gazettes; since 2.0.0 C7, ARP: Ley 22.707; since 2.0.0 C8, PEI: the Banco Central de Reserva del Perú; since 2.0.0 C10, GNS and GNE: the Banque Centrale de la République de Guinée's book, the syli "divisé en 100 cauris"), null on 121. Never iso.org. Since 2.0.0. |
| `source_url` | ISO entries | Link to the entry in the ISO 4217 online browsing platform. |
| `classification` | active | What kind of unit it is. See [Enums](#enums). |
| `numeric_reused` | active | `true` if the entry's numeric code also appears on a withdrawn entry. Required on every active entry. See [ADR 0008](./docs/decisions/numeric-code-reuse.md). |
| `central_bank` | active | Monetary authority. |
| `is_independent` | active, non-ISO | Active: `true` if the currency floats independently or under a managed float, `false` if hard-pegged. Non-ISO: whether the instrument trades independently of another asset. |
| `pegged_to`, `peg_type`, `pegged_since`, `peg_rate`, `peg_band_pct` | active | Peg description. Meaningful only when `pegged_to` is set. |
| `countries[]` | active | Countries that use the currency, each with a `relationship`. Exactly one is `issuing`. |
| `note` | some | Free-text provenance or caveat. |
| `code_lifetime` | withdrawn, historical_non_iso | `{from, to}`. `to` is ISO's month, `iso_withdrawn.to` (ADR 0006 amended in v2.0.0); in `historical_non_iso` it is the record's own source's end (Unicode CLDR's `to`) or null. See [Known limitations](#known-limitations). |
| `iso_withdrawn`, `iso_entries` | withdrawn | When ISO moved the code to List Three: its `WthdrwlDt`, copied exactly, with `from`/`to` months, and every List Three entry for the code. See [ADR 0018](./docs/decisions/withdrawal-dates.md). |
| `legal_tender_end`, `legal_tender_end_source`, `recheck_date` | withdrawn, historical_non_iso | The issuer's last legal-tender day and the document that states it, or null. Never derived from ISO's month. `recheck_date` is when a missing source is looked for again: set while any source field of the record (`legal_tender_end_source`, `minor_units_source`, `numeric_source` where the record has one, and `conversion_rate_source` where the rate is set) is null, null once every one is set (ADR 0018, amended 2026-12-13 and 2026-12-15; `tools/validate.py` checks both ways). |
| `replaced_by`, `conversion_rate` | withdrawn, historical_non_iso | What replaced it, and units of this currency per unit of the replacement; either is null where no source gives it (AYM has neither). |
| `legal_tender_applicable` | withdrawn, historical_non_iso | `false` for a code that was never notes or coins (a funds code, an account, a unit of account): its `legal_tender_end` is null because there is no such day, not because none is sourced, and `legal_tender_end_source` is the text that shows what the code is (since 2.0.0 C4; ADR 0018, amended 2026-12-15). `true` otherwise. |
| `succession` | withdrawn, historical_non_iso | How the code ended (since 2.0.0 C6; ADR 0018, amended 2026-12-21): `"renaming"`, the same currency under a new code with no exchange of notes and coins (its `legal_tender_end` is null because the notes did not stop being legal tender, `legal_tender_end_source` is the text that shows the renaming, and `conversion_rate` is 1); `"replacement"`, a change of monetary unit at a ratio a quoted text states, whether the old notes and coins were exchanged or carried on at the new value (amended 2026-12-22), set only where the note quotes the text that fixes the ratio; null, not established. |
| `conversion_rate_source` | withdrawn, historical_non_iso | The URL of the text that fixes `conversion_rate` (EUR-Lex for an EU regulation, else the gazette or the central bank), which the note quotes; null where the rate is null, and where no quoted text fixes it yet, which keeps a `recheck_date` (since 2.0.0 C3; ADR 0018, amended 2026-12-15). |
| `synthetic`, `iso_equivalent`, `origin` | historical_non_iso | Whether the registry made the identifier up (MXN_OLD, for ISO's MXP), and where the code comes from: Unicode CLDR at a pinned release tag, or ADR 0001. |

### Coverage

| Group | Count | Notes |
|-------|-------|-------|
| Active ISO currencies | 178 | 154 circulating, 10 fund, 1 indexation, 4 precious_metal, 3 supranational_unit, 4 bond_market_unit, 1 testing, 1 no_currency |
| Pegged active currencies | 43 | 41 single-anchor (all with a numeric `peg_rate`), 1 basket (MAD), 1 undisclosed (KWD) |
| Withdrawn ISO currencies | 129 | Every one has `replaced_by` (null for AYM, which List Three gives none, and since 2.0.0 C5 for BEC, BEL, LUC, LUL, ESA and ESB, which ISO withdrew before the euro, and since 2.0.0 C7 for ARY, whose former successor does not fit), `iso_withdrawn`, `legal_tender_end` (a sourced day on 35, null on 94) and `code_lifetime.to`; since 2.0.0 C4 `legal_tender_applicable` (false on 6, codes that were never notes or coins); since 2.0.0 C6 `succession` ("renaming" on 4 and "replacement" on 52 of the 129, null on the other 73; "replacement" on 4 of the 6 `historical_non_iso` records, null on the other 2) |
| Cryptocurrencies | 7 | Selected from the top 10 by market cap |
| Stablecoins | 6 | Selected from the top stablecoins by market cap |
| Special purpose | 1 | CNH, the offshore renminbi (the IMF, AfDB, SUCRE and Arab Monetary Fund units are active ISO codes since v2.0.0) |

**Sourcing progress** (ADR 0018; one batch per session C): the last legal-tender day is sourced on 35 of the 129 withdrawn records (CUC and ANG; since 2.0.0 C1 the twelve currencies of the 2002 euro changeover: ATS, BEF, DEM, ESP, FIM, FRF, GRD, IEP, ITL, LUF, NLG, PTE; since 2.0.0 C2 the nine later euro adopters: SIT, CYP, MTL, SKK, EEK, LVL, LTL, HRK, BGN; since 2.0.0 C3 four of the ten 2005-2023 redenominations: TRL, MZM, ZMK, SLL; since 2.0.0 C4 AZM; since 2.0.0 C5 RUR, from the Bank of Russia's Annual Report 1998; since 2.0.0 C6 TMM, from ISO 4217 amendment 142, which quotes the issuer's transition rules; since 2.0.0 C10 UAK, LTT, LVR and PLZ, from the National Bank of Ukraine, Lietuvos bankas, Latvijas Banka's order No. 11 of 1993 and Poland's Ustawa of 7 July 1994; since 2.0.0 R1 ISJ, from Lög nr. 35/1979, 7. gr., read in full) and on none of the 6 `historical_non_iso` records; 90 of the 135 are null and unsourced, each with a `recheck_date` (2027-06-30 or 2028-06-30, by what blocks it: ADR 0018, amendment of 2026-12-24) (since 2.0.0 C6, GHP and ZWN are renamings, and since 2.0.0 C7 BRN and since 2.0.0 C12 MTP: no day, because their notes did not stop being legal tender, and the text that shows the renaming as `legal_tender_end_source`). Since 2.0.0 C4, 6 of the 135 are not applicable (`legal_tender_applicable` false: USS, XRE, XFU, ZAL, CHC, ESB, codes that were never notes or coins), so their day is null because there is none, and `legal_tender_end_source` is the text that shows what each code is; USS's 2014-03-28, the date ISO removed the code, left `legal_tender_end`. The minor unit is sourced on 14 of the 135. Each euro legacy currency's rate (21 records) is held to the Council Regulation that fixed it, and MCF, whose rate no document states, has none (since 2.0.0 C2). Since 2.0.0 C3 the text that fixes a rate is a field, `conversion_rate_source`: set on 61 of the 103 records with a rate (the 21 euro predecessors, CUC, ANG, TRL, MZM, ZMK, SLL of batch 3, since 2.0.0 C4 AZM, since 2.0.0 C5 RUR and VEB, and since 2.0.0 C6 GHP and ZWN, two renamings whose rate of 1 is sourced by the amendment that shows the code change, and MGF, from Loi n° 94-004, and since 2.0.0 C7 BRB, BRC, BRE, BRR, ARP, ARA, PEI, ARL and ARM, from the laws and central banks of Brazil, Argentina and Peru, and BRN, a renaming whose rate of 1 is sourced by the Banco Central do Brasil's Resolução 1.689, and since 2.0.0 C8 UYN and UYP (Uruguay's Decreto-Ley 14.316 and Decreto 636/992), BOP (Ley 901, the Banco Central de Bolivia's copy) and MXP and MXN_OLD (the Banco de México), and since 2.0.0 C10 GNS and GNE (the Banque Centrale de la République de Guinée's "Histoire de la monnaie Guinéenne"), replacements at 1, and UAK, LTT, LVR and PLZ (the National Bank of Ukraine, Lietuvos bankas, Latvijas Banka and Poland's Ustawa of 7 July 1994), and since 2.0.0 C11 HRD and MKN (the Narodna banka Hrvatske's decision in Narodne novine 37/1994 and the Narodna banka na Republika Makedonija's Annual Report 1993), and since 2.0.0 C12 ILP and ILR (the Bank of Israel), ISJ (Lög nr. 35/1979, 2. gr.) and MTP, a renaming whose rate of 1 is sourced by Malta's Act No. XIII of 1983, and since 2.0.0 R1 XEU, a replacement at 1, from Council Regulation (EC) No 1103/97); the other 42 keep a `recheck_date`. Since 2.0.0 C5, BEC, BEL, LUC, LUL, ESA and ESB have no successor and no rate: ISO withdrew them years before the euro, and no text read names what replaced them. Batch 3 (the ten 2005-2023 redenominations: ROL, TRL, AZM, MZM, GHC, ZMK, BYR, MRO, STD, SLL) sourced four days and four rates in C3 and AZM's in C4 (Presidential Decree No. 189 of 2005); the other five wait for a central bank or gazette text that could not be read (a second search in C4 found none for ROL, BYR, GHC, MRO or STD). In C4, SLL's day moved from its 2024 Act to the Bank of Sierra Leone's notice of 10 March 2023, and ZMK's day and rate from a mirror to the National Assembly's page for its Act; TRL and CUC keep their sources, the official copies (the Resmî Gazete, the Gaceta Oficial) being out of reach, and CUC's note says its source is a mirror. Of the sixteen candidates looked at in C4 as possibly never cash, six had a text that says so; the other ten (BEC, BEL, LUC, LUL, ESA, ADP, ECV, XEU, XFO, AYM) stay `true` until one is found. Batch C5 (the twelve 1998-2018 redenominations: AFA, BGL, SRG, RUR, MGF, GHP, SDD, VEB, VEF, TMM, YUM, CSD) sourced RUR's day and rate (the Bank of Russia's Annual Report 1998) and VEB's rate (the Banco Central de Venezuela) in C5; the other ten wait for a central bank or gazette text; GHP, which waited for an owner decision in C5 (ISO 4217 amendment 139 shows it was the new Ghana cedi's first code, renamed GHS, not the old cedi's), is a renaming since C6. Also in C5, STD's note quotes the two texts of its central bank that give two last days (29 or 30 June 2018), so its day stays null, and ESA's and ESB's notes say only what List Three and the Orden of 23 January 1981 say; CUC's day, from SIX amendment 178, waited for an owner decision on whether a SIX amendment may source a legal-tender day. In C6 (owner decision D1, ADR 0018 amended 2026-12-21) a SIX amendment sources a day only where it quotes the issuer's own text with that day: amendment 178 paraphrases, so CUC's 2021-06-30 now stands on Decreto-Ley 37/2021 (the Gaceta Oficial's own copy), and amendment 142 quotes the Central Bank of Turkmenistan's transition rules, so TMM has 2009-12-31; a note marks either case with a dated "Issuer's text, as SIX quotes it" or "as SIX hosts it" passage (SLL). Also in C6 (owner decision D2), `succession` records how a code ended: GHP and ZWN are renamings (a new code for the same currency: rate 1, no last day, the amendment that shows the change as the source), and the 30 records whose note quotes the text that fixes the ratio are replacements; YUM, CSD, MGF, RHD, ZWC and AOK stay null, no text read showing a renaming. ESA's and ESB's names are List Three's. Batch C6 (Zimbabwe and Angola: RHD, ZWC, ZWD, ZWN, ZWR, ZWL, AOK, AON, AOR) found no last day; it corrected three successors from ISO's amendments (ZWD to ZWR at 10,000,000,000, ZWN to ZWD, ZWL to ZWG at 2498.7242, none with a Reserve Bank text, so those rates keep a `recheck_date`) and sourced MGF's rate (Loi n° 94-004). RUR's decree and STD's ratio could not be read (pravo.gov.ru, kremlin.ru and bcstp.st did not answer). Batch C7 (Brazil, Argentina and Peru: BRB, BRC, BRN, BRE, BRR, ARP, ARA, ARY, PES, PEH, PEI, and in `historical_non_iso` ARL and ARM) found no last day: the texts read give a term, leave the dates to the central bank, say "until D" without saying whether D is the last day, or (the Banco Central de la República Argentina) list a date per note and coin without defining it. It sourced ten rates, made BRN a renaming of BRE (Lei 8.024 and Resolução 1.689: the cruzado novo notes carried on as cruzeiros), and nulled two successors that did not fit: ARY's (ARP had ended in 1985-07, before ARY's "1989 to 1990") and PEH's (the inti replaced one sol, and List Three's months point at PES). ARY's and PES's notes no longer call them alternative codes, a claim no source made; their `name` fields still do, pending an owner decision, as does PEI's minor unit (0, while the Banco Central de Reserva del Perú says the inti was divisible into 100 céntimos). Also in C7, CUC's note gives the article numbers of both decrees as each prints them: Decreto-Ley 37/2021 cites Artículo 3.2 of Decreto-Ley 17 (shops taking the peso convertible during the 180-day term), where the note cited only 2.2 and 2.3 (the term itself and its end). Session C8 applied four owner decisions: BRN's renaming stays, its later loss of legal tender being an end for the notes, not for BRN; ADR 0018's "replacement" now covers a new unit at a quoted ratio whether the old notes were exchanged or carried on (no record changed value; MGF meets the new wording and waits for a decision); PEI's minor unit is 2, from the Banco Central de Reserva del Perú's book; ARY and PES take List Three's names, "Peso" and "Sol". PES's successor is now named by the Banco Central de Reserva del Perú's 1985 Inti regulation, which cannot tell PES from PEH and gives no ratio. ECV stays legal tender applicable: no text of the issuer or the law that created the UVC was read. Batch C8 (Uruguay, Bolivia, Nicaragua, Mexico and Ecuador: UYN, UYP, BOP, NIC, MXP, ECS, and in `historical_non_iso` MXN_OLD) found no last day: the Uruguayan laws leave it to the central bank's exchange order, Bolivia's Ley 901 day was moved by later laws read only on unofficial copies, the Banco de México's day covers coins only, and no official text was read for Nicaragua's or Ecuador's. It sourced five rates and quoted the openings no text supports (UYP's day, which Decreto 636/992 contradicts; NIC's ratio and day; MXN_OLD's "reintroduced"; ECS's day). Session C9 applied four owner decisions: MGF's `succession` stays null, Loi n° 2003-004, which holds the 2005 change of unit, not having been read (the Assemblée nationale's copy did not answer); PES and PEH share one story, `replaced_by` PEI and an unsourced rate of 1000 on both, the 1985 Inti regulation naming no ISO code and no ratio, so C7's null for PEH is withdrawn; MXP and MXN_OLD share one story, `minor_units` and `symbol` null on both, no text read stating the old peso's minor unit or sign (the Banco de México's texts divide only the 1993 unit); GNS and UGW take List Three's names, "Syli" and "Old Shilling", the last two names that called a code an alternative. Batch C9 (Africa: ZRZ, ZRN, GWE, GWP, MZE, MLF, GQE, GNS, GNE, LSM, UGS, UGW) found no last day and no rate: the BEAC, the Banco de Moçambique, the Banque Centrale de la République de Guinée and the Bank of Uganda name what came next without a ratio; the BCEAO's texts on Mali and Guinea-Bissau did not answer or could not be read to the page; ZRN's 1998 Décret-loi was read only on a mirror. GNS and GNE, and UGS and UGW, two codes for one currency each, carry one story. The notes quote the openings no text supports. Session C10 ("a code is not a symbol") applied three owner decisions: GNS and GNE are replacements at 1 with a minor unit of 2, from the Banque Centrale de la République de Guinée's "Histoire de la monnaie Guinéenne" (the new franc replaced the syli "sur la base de 1 syli = 1 GNF", new notes exchanged from 2 to 28 January 1986; the syli "divisé en 100 cauris"), with no last day, the book giving none; MXP and MXN_OLD carry the sign "$", the Decreto of 22 June 1992 saying the unit "continuará representándose con el símbolo "$"" (their minor unit stays null); and of the 32 withdrawn and `historical_non_iso` records whose symbol was their own code, 29 are null and SIT, ROL and LVR keep it, their issuers writing amounts with it, so `format` prints the code where the symbol is null (a fixture group, `withdrawn_format`, holds the four wrappers to it). Batch C10 (the Soviet successor states and Poland: SUR, GEK, UAK, LTT, LVR, TJR, BYB, PLZ) sourced four last days and four rates, each a replacement: UAK (the National Bank of Ukraine, 16 September 1996, 100 000:1), LTT (Lietuvos bankas, 20 July 1993, 100:1), LVR (Latvijas Banka's order No. 11 of 1993, no longer a means of payment from 18 October 1993, so 17 October; 200:1) and PLZ (the Ustawa of 7 July 1994, legal tender until 31 December 1996, 10 000:1); GEK's and TJR's texts admit two readings, BYB's and SUR's were read only on mirrors, and SUR covers the whole USSR. Session C11 ("pin to what will still exist") pinned dtolnay/rust-toolchain to the head of its `master` branch, its `stable` branch having been force-moved off the commit pinned before (CONTRIBUTING.md, "Toolchain pins"), made every bundle's `apply.sh` check all its patches in a scratch worktree before touching the real tree (CONTRIBUTING.md, "Applying a patch bundle"), and nulled the symbols of LVR and ROL, which C10 had kept: in "1 LVL = 200 LVR" and "Symbol: RON (prev: ROL, …)" the issuers write ISO codes, not signs, and an ISO code written by an issuer is a code, not a sign; SIT alone keeps its code. Batch C11 (central and south-eastern Europe: ROK, BGJ, BGK, CSJ, CSK, DDM, HRD, BAD, YUD, YUN, YUR, MKN, ALK) sourced no last day and two rates, both replacements: HRD (the Narodna banka Hrvatske, Narodne novine 37/1994: 1 kuna worth 1000 dinars) and MKN (the Narodna banka na Republika Makedonija's Annual Report 1993: 100:1); DDM's, HRD's and MKN's texts give days with two readings, DDM's treaty gives two ratios, and for ROK, BGJ, BGK, CSJ, BAD and the three Yugoslav dinars no issuer or gazette text was found, so their unsourced rates stay with a `recheck_date` and their notes no longer open with claims no text states. Batch C12, the last legal-tender batch (Asia, the Middle East, Iceland, Malta, Monaco and Timor: LAJ, ILP, ILR, MTP, BUK, VNC, ISJ, MVQ, YDD, TPE, MCF), sourced no last day and four rates: ILP and ILR (the Bank of Israel: 10 pounds to the sheqel, 1,000 old sheqalim to the new sheqel) and ISJ (Lög nr. 35/1979: one new króna worth one hundred old ones, not 1:1), all three replacements, and MTP, a renaming (Malta's Act No. XIII of 1983: a change in the English name of the currency only, pound to lira). ISJ's last day (1981-06-30, if 7. gr. reads as its fragments suggest) waited for a full reading of the law, taken in 2.0.0 R1 (1981-06-30); LAJ, BUK, VNC, MVQ, YDD and MCF found no issuer or gazette text, and TPE's UNTAET regulation does not name the escudo. 9 of the 135 records have every source set and `recheck_date` null.

The non-ISO counts are inclusive: BTC and ETH are among the seven cryptocurrencies, not excluded from them. The selection rule is documented in the CHANGELOG entries for v1.4.0, which record which entries were excluded and why.

### Enums

Four closed vocabularies appear in the registry. Every value is one of those listed; no other value is valid.

**`classification`** — active currencies only ([ADR 0003](./docs/decisions/classification-enum.md) and its Amendment 1, v2.0.0)

| Value | Meaning | Count |
|-------|---------|-------|
| `circulating` | Primary legal tender. USD, EUR, JPY. | 154 |
| `fund` | A code List One marks `IsFund="true"`: CLF, USN, CHE, XAD ... | 10 |
| `indexation` | Indexation unit. VED. | 1 |
| `settlement` | Reserved for a companion to a circulating currency. Defined, currently unused. | 0 |
| `precious_metal` | XAU, XAG, XPT, XPD (List One "N.A." minor units, no country). | 4 |
| `supranational_unit` | XDR (IMF), XUA (African Development Bank), XSU (SUCRE). | 3 |
| `bond_market_unit` | XBA, XBB, XBC, XBD, the European bond market units. | 4 |
| `testing` | XTS, reserved for testing. | 1 |
| `no_currency` | XXX, a transaction with no currency. | 1 |

List One's fourteen X-codes belong to no country: their `countries` is empty and `central_bank`, `is_independent`,
`pegged_to` and `symbol` are null, because List One states none of them (ADR 0018 decision 1). Filter on
`classification` (or on a non-empty `countries`) to get the currencies of countries.

**`peg_type`** — active currencies, when `pegged_to` is set

| Value | Meaning |
|-------|---------|
| `single` | `pegged_to` is a bare three-letter ISO code. AED → `"USD"`. |
| `basket` | `pegged_to` is a free-text description of a weighted basket. MAD → `"EUR+USD basket"`. |
| `undisclosed` | Pegged, but the mechanism is not public. KWD → `"Currency basket"`. |

**`countries[].relationship`** — active currencies only

| Value | Meaning |
|-------|---------|
| `issuing` | Sovereign issuer. Exactly one per currency. |
| `adopting` | Uses the currency without issuing it. Ecuador, Panama. |
| `territory` | Dependent territory of the issuing country. |
| `parallel` | Circulates alongside a local currency at fixed parity. |
| `local_issue` | Issues local banknotes or coins denominated in this currency. |

**`status`** — derived, in SQL, CSV, and Parquet only

| Value | Meaning |
|-------|---------|
| `active` | The entry is in `currencies.active`. |
| `withdrawn` | The entry is in `currencies.withdrawn`. |

`status` is not a JSON field. The exporters derive it from which array the entry lives in; the JSON represents status by position.

Design decisions behind these fields are recorded as ADRs: [classification](./docs/decisions/classification-enum.md) (0003), [numeric reuse flag](./docs/decisions/numeric-reuse-flag.md) (0004), [source URL and note split](./docs/decisions/note-source-split.md) (0005), [code lifetime](./docs/decisions/code-lifetime.md) (0006).

---

## Flat exports: SQL, CSV, TSV, Parquet

All flat exports are regenerated from `iso4217.json`, committed, and verified byte-for-byte (SQL, CSV) or logically (Parquet) in CI.

### SQL

Four files, one per dialect, each self-contained and idempotent — safe to run twice.

| File | Target |
|------|--------|
| [`iso4217.sql`](./iso4217.sql) | ANSI SQL-92 — portable default; PostgreSQL, MySQL 8+, MariaDB 10.4+, SQLite 3.37+, SQL Server 2016+, Oracle 12c+, IBM Db2 |
| [`iso4217.postgresql.sql`](./iso4217.postgresql.sql) | PostgreSQL 12+ — includes a commented `INSERT ... ON CONFLICT (code) DO NOTHING` alternative |
| [`iso4217.mysql.sql`](./iso4217.mysql.sql) | MySQL 8+ / MariaDB 10.4+ — `ENGINE=InnoDB`, `utf8mb4` |
| [`iso4217.sqlite.sql`](./iso4217.sqlite.sql) | SQLite 3.37+ — `STRICT` tables for real type enforcement |

**What is in them:** one `currencies` table with twenty columns: seven core columns (`code`, `numeric_code`, `name`, `minor_units`, `symbol`, `entity`, `status`), then ADR 0018's nine (`iso_withdrawn_text`, `iso_withdrawn_from`, `iso_withdrawn_to`, `legal_tender_end`, `legal_tender_end_source`, `recheck_date`, `code_lifetime_to`, `replaced_by`, `conversion_rate`; since v2.0.0, which also removed the alias column `withdrawn_date`), then `iso_name` (ISO's name, NULL on `historical_non_iso` rows), then `conversion_rate_source` (since 2.0.0 C3: the URL of the text that fixes the rate, NULL where none), then `legal_tender_applicable` (since 2.0.0 C4: a boolean, FALSE for a code that was never notes or coins; SQLite stores 1/0), then `succession` (since 2.0.0 C6: 'replacement', 'renaming' or NULL). `numeric_code` is NULL on XFU's row only. One `INSERT` per active and withdrawn ISO 4217 code and per `historical_non_iso` code. `status` is `'active'`, `'withdrawn'` or `'historical_non_iso'`, enforced by a `CHECK` constraint. `NULL` means unknown or not applicable, never a placeholder; every ADR 0018 column is `NULL` on an active row. The PostgreSQL, MySQL and SQLite files load the data in one transaction. CI loads them into real PostgreSQL 16 and MySQL 8 and reads them back (`tools/check_sql_dialects.py`). `code` is the primary key. The table is foreign-key-ready: add `FOREIGN KEY (currency) REFERENCES currencies(code)` to any transaction table and start joining.

**What is intentionally absent:** pegs, countries, central banks, notes, `iso_entries`, `historical_non_iso`'s `origin`, and non-ISO instruments. The SQL export is a reference table for foreign keys, not a relational mirror of the JSON. If you need those fields, read the JSON, or use the CSV or Parquet.

### CSV and TSV

Four files, one per audience. No byte-order mark except where Excel needs it; LF line endings everywhere; headers always present.

| File | Audience |
|------|----------|
| [`iso4217.csv`](./iso4217.csv) | Universal — every CSV parser on every platform |
| [`iso4217.excel.csv`](./iso4217.excel.csv) | Excel on Windows — UTF-8 BOM so symbols render without an encoding prompt |
| [`iso4217.european.csv`](./iso4217.european.csv) | European Excel locales — semicolon-delimited so it opens without an import dialog |
| [`iso4217.tsv`](./iso4217.tsv) | Terminal, clipboard, Google Sheets, SQL clients — tab-separated |

Twenty-four columns: SQL's seven, four peg and independence columns (`is_independent`, `pegged_to`, `peg_type`, `peg_rate`), then the same nine ADR 0018 columns as SQL (since v2.0.0, appended so a positional reader of the first eleven keeps working), then `iso_name`, then `conversion_rate_source` (2.0.0 C3), then `legal_tender_applicable` (2.0.0 C4: `true` or `false`, empty on active rows), then `succession` (2.0.0 C6: `replacement`, `renaming` or empty). An empty field in an ADR 0018 column is a null. Rows: active, withdrawn, then `historical_non_iso`. The first seven names match the SQL export's, so joining the two is a straight comparison on `code`. There is no comment header: a leading comment block would break `pandas.read_csv` and violate RFC 4180.

```python
import pandas as pd
df = pd.read_csv("iso4217.csv")
```

### Parquet

[`iso4217.parquet`](./iso4217.parquet) — columnar, typed, snappy-compressed, readable by pandas, Polars, DuckDB, Spark, and every warehouse loader. 313 rows: 178 active, 129 withdrawn and 6 `historical_non_iso`.

Columns, in order: `code`, `numeric_code`, `name`, `minor_units`, `symbol`, `entity`, `status`, `is_independent`, `pegged_to`, `peg_type`, `peg_rate`, then ADR 0018's nine (`iso_withdrawn_text`, `iso_withdrawn_from`, `iso_withdrawn_to`, `legal_tender_end`, `legal_tender_end_source`, `recheck_date`, `code_lifetime_to`, `replaced_by`, `conversion_rate`), then `iso_name`, then `conversion_rate_source` (2.0.0 C3), then `legal_tender_applicable` (2.0.0 C4, a native boolean), then `succession` (2.0.0 C6, a string). Days are `date32`; months and List Three's text are strings ([ADR 0002 Amendment 1](./docs/decisions/parquet-schema.md)).

Three differences from the CSV, because Parquet has a type system:

- `minor_units` is a native integer, not the string `"2"`. `WHERE minor_units = 3` works without casting.
- `is_independent` is a native boolean. `WHERE is_independent` works directly.
- `pegged_to`, `peg_type`, and `peg_rate` use `null` for "not applicable", not empty strings. `WHERE pegged_to IS NOT NULL` returns only pegged currencies.

**Footer metadata.** The file carries `iso4217.version`, `iso4217.updated`, and `iso4217.amendment` in its footer, so a consumer who receives only the `.parquet` file can tell which registry version produced it.

The schema rationale is in [ADR 0002](./docs/decisions/parquet-schema.md). That decision applies to this flat file (twenty-four columns since 2.0.0 C6); it is the reason `countries[]` lives in a separate file.

### Comparison semantics

`--check` on a Parquet generator compares logical content — row count, column names, types, every value, and footer metadata — not bytes, because the Parquet format permits different but equivalent physical layouts. Two runs of a generator on the same inputs and the same `pyarrow` version do produce identical bytes.

---

## Countries and aggregated tables

Four more Parquet files answer questions the flat file cannot. One is a CURATED projection; three are AGGREGATED. All are deterministic, sorted on a total key, and carry no wall-clock timestamps.

### `iso4217.countries.parquet`

**CURATED.** Which countries use which currency, and how? One row per (currency, country) pair — a flattening of `countries[]`, not an aggregate. 268 rows. Generated from RAW by `tools/export_countries_parquet.py`.

| Column | Type | Notes |
|--------|------|-------|
| `currency_code` | string | |
| `country_code` | string | ISO 3166-1 alpha-2 |
| `country_name` | string | |
| `relationship` | string | `issuing`, `adopting`, `territory`, `parallel`, or `local_issue` |
| `status` | string | `active` or `withdrawn`, derived from which array the entry is in |
| `classification` | string, nullable | A denormalized currency attribute. Carried here because no other CURATED artifact exposes it. Null for withdrawn entries. |

Sorted by (`status`, `currency_code`, `country_code`). Footer keys: `iso4217.version`, `iso4217.updated`, `iso4217.countries_rows`. Only active entries carry `countries[]` today, so every row is `active`.

### `currencies_by_region.parquet`

**AGGREGATED.** Which currencies circulate in each world region, and in how many of its countries? One row per (region, currency). 178 rows.

| Column | Type | Notes |
|--------|------|-------|
| `region` | string, nullable | ISO 3166 region. Null for two codes the snapshot does not classify. |
| `subregion` | string, nullable | Set when every country in the group shares one subregion; null otherwise. Informational, not a grouping key. |
| `currency_code` | string | |
| `currency_name` | string | |
| `classification` | string | |
| `is_pegged` | bool | `pegged_to IS NOT NULL` |
| `country_count` | int | Distinct countries in this region that use the currency, across all relationships |

Sorted by `region` (nulls last), then `currency_code`. Four properties are worth knowing before you join to it:

- **The join key is the pair `(region, currency_code)`.** USD and EUR circulate in several regions, so joining on currency alone returns several rows per currency and overcounts anything you sum.
- **The ISO 3166 join uses the snapshot's `countries.active` list only.** The snapshot's withdrawn list reuses two live codes (`SK`, `AI`) for historical entities; merging both lists would file Slovakia and Anguilla in the wrong regions.
- **`XK` (Kosovo) and `TW` (Taiwan) have a null region.** The ISO 3166 snapshot does not place them in a region. The registry keeps them as rows with a null region rather than dropping them or inventing a label.
- **Null does not equal null.** Join on region with `IS NOT DISTINCT FROM`, or an ordinary `=` join will silently drop those rows.

An unresolvable country code stops the generator with exit code 2 and names the code. It is never dropped silently.

### `pegs_summary.parquet`

**AGGREGATED.** Which currencies anchor single-currency pegs, how many currencies hang off each, and at what rates? One row per anchor currency. 8 rows.

| Column | Type | Notes |
|--------|------|-------|
| `anchor_code` | string | |
| `anchor_name` | string | From the active entry with this code |
| `currency_count` | int | Currencies that peg to this anchor |
| `median_rate` | float64, nullable | Median of member `peg_rate` values |
| `min_rate`, `max_rate` | float64, nullable | |
| `currencies` | list of string | Sorted member codes |

Sorted by `anchor_code`. It covers only `peg_type = 'single'`; basket and undisclosed pegs (MAD, KWD) have no single anchor and are not in the file. The rate statistics are arithmetic over per-currency exchange rates whose magnitudes can differ widely within one anchor (EUR anchors both BAM, near 1.96, and XOF, near 656): they are not a "typical rate".

### `coverage_timeline.parquet`

**AGGREGATED.** How did the registry's coverage change across releases? One row per released version, sorted by version ascending. 23 rows.

| Column | Type | Notes |
|--------|------|-------|
| `version` | string | From a `## [X.Y.Z]` heading in the changelog |
| `date` | string, nullable | ISO 8601. Null if a heading carries a placeholder date. |
| `active_count` | int, nullable | |
| `withdrawn_count` | int, nullable | |
| `non_iso_count` | int, nullable | |
| `source` | string | `changelog` |

Counts come from the changelog's `## Version History` table and are null for versions that table does not list (today, every version after 1.5.0). They are never extrapolated. The table counts currencies per release; it does not say when any individual currency began.

### Footer metadata on the aggregated files

All three carry `iso4217.version` and `iso4217.updated`, copied from the CURATED inputs' footers, and `iso4217.rows`. If the two CURATED Parquet inputs disagree on version, the generator stops rather than join across two registry releases.

---

## Worked example: 200 stores

[`examples/stores-200`](./examples/stores-200) is a self-contained demo: a fictional chain of 200 stores in 25 countries, a year of daily revenue (73,200 rows), and six business questions answered by joining that fact table to the registry's Parquet files with DuckDB.

```bash
cd examples/stores-200
pip install -r requirements.txt     # pyarrow and duckdb; the registry itself needs neither
python3 generate_facts.py
python3 analyze.py
```

It is a companion, not part of the release pipeline. It demonstrates, with real numbers:

- why a fact table should carry only a currency code and let the registry supply region, minor units, and peg data;
- the cost of joining on currency alone (several rows per store, a large overcount);
- what an ordinary `=` join does to the stores in countries with no region;
- which registry artifact answers which class of question — and where the flat file would have been enough.

Its [README](./examples/stores-200/README.md) separates what is real (country codes, currencies, minor units, peg rates) from what is synthetic (stores, revenue, exchange rates for unpegged currencies).

---

## Command-line interface

Installing the Python wrapper (`pip install ./wrappers/python`) also provides an `iso4217` command. Eight subcommands, all read-only, all offline:

```bash
iso4217 lookup USD                   # all fields for one currency
iso4217 list --pegged-to USD         # filter across the registry
iso4217 minor 100.50 USD             # major → minor units    (→ 10050)
iso4217 major 10050 USD              # minor → major units    (→ 100.5)
iso4217 format 1000 USD              # symbol + separators    (→ $1,000.00)
iso4217 peg AED                      # peg details only
iso4217 info                         # registry metadata
iso4217 validate USD EUR JPY         # exit 0 if all exist, 1 otherwise
```

Every command supports machine-readable output modes:

- `--json` — one object (single lookup, peg, info) or an array (list, multi-lookup)
- `--jsonl` — newline-delimited JSON, one object per line
- `--tsv` / `--csv` — columns match `iso4217.tsv` and `iso4217.csv`
- `--raw FIELD` — the bare value only, one per line for lists

`lookup` accepts `-` to read codes from standard input, one per line.

```bash
# Every currency pegged to USD, formatted as "$100.00"
iso4217 list --pegged-to USD --raw code | xargs -I{} iso4217 format 100 {}

# Branch on "not in the registry" versus "you typed the command wrong"
if ! iso4217 validate "$USER_INPUT" 2>/dev/null; then
    case $? in
        1) echo "unknown code: $USER_INPUT" ;;
        2) echo "usage error" ;;
    esac
fi
```

**Exit codes:** 0 success; 1 code not found; 2 usage error (bad flag, missing argument); 3 registry file missing or invalid. Scripts can tell "not in the registry" from "you typed the command wrong".

Color is on when stdout is a terminal and off when piped. Override with `ISO4217_COLOR=never|auto|always`. Machine modes always disable color, so `diff` and golden-file tests stay stable.

---

## Language wrappers

Each wrapper is idiomatic to its language and behaves identically across all four. They are verified against one shared fixture, [`tests/cross_language_consistency.json`](./tests/cross_language_consistency.json), by `tools/check_cross_language.sh`.

| Language | Package name | Source | Import |
|----------|--------------|--------|--------|
| Python 3.8+ | `iso4217-registry` | [`wrappers/python`](./wrappers/python) | `from iso4217 import CurrencyRegistry` |
| JavaScript | `iso4217-registry` | [`wrappers/javascript`](./wrappers/javascript) | `const { CurrencyRegistry } = require('iso4217-registry')` |
| Rust (2021) | `iso4217` | [`wrappers/rust`](./wrappers/rust) | `use iso4217::CurrencyRegistry;` |
| Go 1.21+ | `github.com/slimissa/iso4217-go` | [`wrappers/go`](./wrappers/go) | `import iso4217 "github.com/slimissa/iso4217-go"` |

Each wrapper has its own README with the full API. The Python, Go, and Rust directories hold a byte-identical copy of `iso4217.json`, kept in sync by `tools/sync_wrappers.py`.

### One API, four spellings

| Operation | Python | JavaScript | Rust | Go |
|-----------|--------|------------|------|----|
| Load registry | `CurrencyRegistry()` | `new CurrencyRegistry()` | `CurrencyRegistry::load()` | `iso4217.Load()` |
| Look up an active currency | `.active("USD")` | `.active("USD")` | `.active("USD")` | `.Active("USD")` |
| Minor units | `.minor_units` | `.minorUnits` | `.minor_units` | `.MinorUnits` |
| Convert to minor units | `.to_minor(100.50)` | `.toMinor(100.50)` | `.to_minor(100.50)` | `.ToMinor(100.50)` |
| Format with symbol | `.format(100.50)` | `.format(100.50)` | `.format(100.50)` | `.Format(100.50)` |
| Currencies pegged to an anchor | `.pegged_to("USD")` | `.peggedTo("USD")` | `.pegged_to("USD")` | `.PeggedTo("USD")` |
| Peg type | `.peg_type` | `.pegType` | `.peg_type` | `.PegType` |
| Classification | `.classification` | `.classification` | `.classification` | `.Classification` |
| Filter by classification | `.by_classification(...)` | `.byClassification(...)` | `.by_classification(...)` | `.ByClassification(...)` |
| Look up a code ISO never listed (v2.0.0) | `.historical_non_iso("MXN_OLD")` | `.historicalNonIso("MXN_OLD")` | `.historical_non_iso("MXN_OLD")` | `.HistoricalNonISO("MXN_OLD")` |
| Last legal-tender day (v2.0.0) | `.legal_tender_end` | `.legalTenderEnd` | `.legal_tender_end` | `.LegalTenderEnd` |
| Convert, unknown minor unit (AYM) | raises `ValueError` | throws `Error` | `try_to_minor` → `Err(UnknownMinorUnits)` | `ToMinorChecked` → `ErrUnknownMinorUnits` |

Peg-type discrimination exists because `pegged_to("USD")` once returned MAD: "USD" is a substring of MAD's basket description, "EUR+USD basket". All four wrappers now match exactly and only when `peg_type` is `single`.

---

## Validation

The registry is validated through a multi-layer defense. Each check has one tool and one failure mode.

| Layer | What it checks | Tool |
|-------|----------------|------|
| **Schema** | JSON structure, types, required fields | `tools/validate.py` + `schema.json` |
| **Integrity** | Required fields, value ranges, format patterns | `tools/validate.py` |
| **Business logic** | Peg consistency, minor-unit conventions, conversion rates | `tools/validate.py` |
| **Cross-reference** | No duplicate codes, valid peg targets, no ISO/non-ISO overlap | `tools/validate.py` |
| **Coverage** | Active count at least 150 (`MIN_ACTIVE_CURRENCIES`), enforced without a flag | `tools/validate.py` |
| **Ground truth** | Historical facts: eurozone rates, numeric codes, peg relationships | `tests/test_iso_codes.py` |
| **Cross-language** | Identical behavior across all four wrappers | `tests/cross_language_consistency.json` |
| **Country codes** | Every `countries[].code` resolves in the ISO 3166 snapshot | `tools/check_country_codes.py` |
| **Country-currency membership** | Every disagreement between `countries[]` and ISO 3166's `currency_codes` is allow-listed with a reason ([ADR 0010](./docs/decisions/country-currency-taxonomy.md), [allow-list](./docs/COUNTRY_CURRENCY_ALLOWLIST.md)) | `tools/check_country_codes.py --membership` |
| **Mojibake** | No UTF-8 / Latin-1 round-trip corruption in any text file | `tools/check_mojibake.py` |
| **Line endings** | Every text file is LF; `.gitattributes` carries the policy ([ADR 0012](./docs/decisions/line-ending-policy.md)) | `tools/check_line_endings.py` |
| **Registry freshness** | `meta.updated` within 180 days (one day of timezone skew tolerated) | `tools/check_registry_freshness.py` |
| **Snapshot freshness** | Vendored snapshots within their `review_by` window | `tools/check_snapshot_freshness.py` |
| **Provenance** | Every field of `iso4217.json` has a row in `docs/PROVENANCE.md` | `tools/check_provenance.py` |
| **Version consistency** | All 11 version sites across 2 axes agree | `tools/check_version_consistency.py` |
| **Wrapper sync** | Wrapper copies match the root registry | `tools/sync_wrappers.py --check` |
| **Export drift** | SQL, CSV, Parquet, countries, and aggregated outputs match their inputs | each generator's `--check` |
| **Amendment monitoring** | A new ISO 4217 amendment is detected | `tools/check_amendments.py`, weekly |

Both freshness tools take `--today YYYY-MM-DD`, so the date logic can be tested without changing the system clock.

```bash
# Run all validations
python3 tools/validate.py

# Run the test suites
python3 -m pytest tests/ -q
python3 -m pytest wrappers/python/tests/ -q

# Verify every generated artifact is in sync
python3 tools/export_sql.py --check
python3 tools/export_csv.py --check
python3 tools/export_parquet.py --check
python3 tools/export_countries_parquet.py --check
python3 tools/export_aggregated.py --check
python3 tools/sync_wrappers.py --check

# Run the fast convention checks
python3 tools/check_version_consistency.py
python3 tools/check_mojibake.py
python3 tools/check_line_endings.py
python3 tools/check_country_codes.py
python3 tools/check_country_codes.py --membership
python3 tools/check_registry_freshness.py
python3 tools/check_snapshot_freshness.py
python3 tools/check_release_claims.py <version>

# Run all four wrapper test suites against the shared fixture.
# All four toolchains are required (python3, node, go, cargo); a suite that cannot
# run fails the check. Excuse one on purpose with --allow-skip go (repeatable).
bash tools/check_cross_language.sh

# Go and Rust sources must be formatted (gofmt, rustfmt); fix with
# gofmt -w wrappers/go and (cd wrappers/rust && cargo fmt).
bash tools/check_formatting.sh
```

For where each field comes from, how often it is refreshed, and what the amendment monitor does and does not check, see [`docs/PROVENANCE.md`](./docs/PROVENANCE.md).

---

## Continuous integration

Three workflows in [`.github/workflows`](./.github/workflows):

| Workflow | Runs on | Jobs |
|----------|---------|------|
| **Version and Hygiene** (fast) | every push to `main`, every tag push, pull requests | `check-version`, `check-mojibake`, `sync-wrappers-check`, `check-country-codes`, `check-registry-freshness`, `check-snapshot-freshness`, `check-countries-parquet`, `check-aggregated-export`, `check-readme-drift`, `check-verification-doc` |
| **Validate Registry** (slow) | push | `check-wrapper-sync`, `check-sql-export`, `check-csv-export`, `check-parquet-export`, `check-cli`, `validate-json`, and a `validate-wrappers` matrix, one per language |
| **Monitor ISO Amendments** | weekly, Monday 08:00 UTC | `check-amendments` |

CI rejects any pull request where a derived file is stale. The release gate (below) re-runs validation, every export `--check`, and the freshness checks before anything is committed.

---

## Release pipeline

Releases are cut by [`scripts/release.sh`](./scripts/release.sh):

```bash
bash scripts/release.sh <version> --dry-run   # run the gate and render the verification doc on a throwaway copy
bash scripts/release.sh <version>             # release
bash scripts/release.sh <version> --force     # re-run on an existing tag
bash scripts/release.sh <version> --poll-timeout 1800  # wait up to 1800 s for CI (default 1200)
```

The script is deterministic and refuses to start unless the `gh` CLI is installed and can list this repository's workflow runs (CI is polled before anything is tagged, and there is no flag to skip it), the working tree is clean, the branch is `main`, `HEAD` is at `origin/main`, the tag is free, the changelog has a section for the version, and the version-consistency check currently passes. Then it:

1. **Bumps eight version sites:** `VERSION`, the changelog heading and date (UTC), `iso4217.json` `meta.version` and `meta.updated`, the README registry badge, and the Python, JavaScript, and Rust package manifests.
2. **Regenerates sixteen files:** 4 SQL, 4 CSV/TSV, `iso4217.parquet`, `iso4217.countries.parquet`, the 3 aggregated files, and the 3 wrapper copies of the JSON — in layer order.
3. **Runs a 33-check gate:** `validate.py`, version consistency, the five export `--check` modes, wrapper sync, release claims, mojibake, line endings, snapshot freshness, registry freshness, country codes, country-currency membership, the vendored ISO 3166 snapshot, README drift, PROVENANCE fields, every verification doc (`--all`), the audit table, the cited `docs/` paths, the release-rule numbering, `enrich_field.py --check` for each of its four fields, `fill_iso_withdrawn.py --check` (List Three's values unedited), `fill_iso_name.py --check` (ISO's names unedited), the cross-language suite, the JavaScript lint, the Go and Rust formatting check (`gofmt -l`, `cargo fmt --check`), and `pytest` on `tests/` and `wrappers/python/tests/` with `--fail-on-skip` (a skipped test fails the gate).
4. **Commits and pushes** (it first checks that the gate left no untracked file and that every staged path is a plain modification, and prints the staged stat), then **polls every workflow** until each has a run for the release commit and every run has completed successfully. A missing run after 60 seconds, a failed run, a `gh` error, or the `--poll-timeout` expiring all stop the release before the tag.
5. **Tags** only when everything is green. The tag message is the first 15 lines of the changelog section, headings included; it is read back from the tag and compared before the tag is pushed.
6. **Writes a verification document**, `docs/v<version>-verification.md`, with the captured output of every check.

`pyarrow` is a build-time dependency of this script: the Parquet generators and their `--check` modes import it.

Each release has a manifest entry in [`tools/release_claims.json`](./tools/release_claims.json) — files that must exist and strings they must contain — checked by `tools/check_release_claims.py`. Claims describe state, not intent.

The eight invariants every release refuses on, plus the operator-hygiene rules, are in [`RELEASE_PATTERN.md`](./RELEASE_PATTERN.md). That document is shared with the ISO 3166 and ISO 10383 registries: three independent `release.sh` implementations, one convention. Tags are immutable.

---

## Versioning

The registry follows [Semantic Versioning](https://semver.org/):

- **Major** — breaking schema changes (removed or renamed required fields)
- **Minor** — new currencies, an ISO amendment that changes which currencies are active, or new optional fields (backward-compatible)
- **Patch** — data corrections and non-breaking fixes, including tooling-only releases

Two version axes are tracked independently, because the data version and the format-contract version can move separately:

| Axis | Source of truth | Sites |
|------|-----------------|-------|
| **Registry** | [`VERSION`](./VERSION) | 8: `VERSION`, first released changelog heading, `iso4217.json` `meta.version`, the `iso4217.parquet` footer, the README registry badge, and the Python, JavaScript, and Rust manifests |
| **Schema** | `schema.json`'s `$id` | 3: `schema.json` `$id`, `iso4217.json` `meta.schema_version`, the README schema badge |

`tools/check_version_consistency.py` verifies all 11 sites on every push. [`axes.json`](./axes.json) declares the same axes as a stable contract for the sibling registries; the check encodes the sites in code and does not read that file.

Three deliberate exclusions:

- **Go is not a site.** Go modules carry no version in `go.mod`; the version is the git tag.
- **The other Parquet footers are not sites.** `iso4217.countries.parquet` and the three aggregated files also carry `iso4217.version`, but their own `--check` modes already fail when it is stale ([ADR 0007](./docs/decisions/aggregated-layer-0007.md)).
- **Wrapper package versions track the registry version.** The Python package `iso4217-registry` at a given version ships that version's registry.

The current version is in [`VERSION`](./VERSION) and the badge above.

---

## Project structure

```text
iso4217/
├── VERSION                       # Registry version — single source of truth
├── axes.json                     # Declares the two version axes and their 11 sites
├── iso4217.json                  # RAW — the registry
├── schema.json                   # JSON Schema for validation
├── README.md                     # This file
├── CHANGELOG.md                  # Version history
├── CONTRIBUTING.md               # How to contribute
├── RELEASE_PATTERN.md            # The release convention shared across three registries
├── LICENSE                       # Apache 2.0
├── .gitattributes                # LF endings for every text file (ADR 0012)
├── .gitignore
│
├── iso4217.sql                   # CURATED — SQL, ANSI SQL-92 (portable)
├── iso4217.postgresql.sql        # CURATED — SQL, PostgreSQL 12+
├── iso4217.mysql.sql             # CURATED — SQL, MySQL 8+ / MariaDB 10.4+
├── iso4217.sqlite.sql            # CURATED — SQL, SQLite 3.37+
├── iso4217.csv                   # CURATED — CSV, RFC 4180
├── iso4217.excel.csv             # CURATED — CSV, Excel (UTF-8 BOM)
├── iso4217.european.csv          # CURATED — CSV, semicolon-delimited
├── iso4217.tsv                   # CURATED — TSV
├── iso4217.parquet               # CURATED — flat Parquet, 24 columns
├── iso4217.countries.parquet     # CURATED — one row per (currency, country)
├── currencies_by_region.parquet  # AGGREGATED — one row per (region, currency)
├── pegs_summary.parquet          # AGGREGATED — one row per anchor currency
├── coverage_timeline.parquet     # AGGREGATED — one row per released version
│
├── wrappers/
│   ├── python/                   # iso4217.py, iso4217_cli.py, setup.py, tests/
│   ├── javascript/               # index.js, index.d.ts, package.json, test.js
│   ├── rust/                     # Cargo.toml, src/
│   └── go/                       # go.mod, iso4217.go, iso4217_test.go
│
├── tools/
│   ├── validate.py                       # Six-layer validation
│   ├── export_sql.py                     # SQL generator (--check for CI)
│   ├── export_csv.py                     # CSV/TSV generator (--check)
│   ├── export_parquet.py                 # Flat Parquet generator (--check)
│   ├── export_countries_parquet.py       # Countries Parquet generator (--check)
│   ├── export_aggregated.py              # AGGREGATED-layer generator, 3 files (--check)
│   ├── sync_wrappers.py                  # Wrapper copy sync (--check)
│   ├── vendor_iso3166.py                 # ISO 3166 snapshot vendoring (--check)
│   ├── check_version_consistency.py      # 11 sites, 2 axes
│   ├── check_mojibake.py                 # UTF-8 / Latin-1 round-trip detector
│   ├── check_country_codes.py            # ISO 3166 join check; --membership compares currencies
│   ├── check_line_endings.py             # LF-only policy (ADR 0012)
│   ├── check_readme_drift.py             # README claims vs the tree
│   ├── check_verification_doc.py         # Refuse to ship a placeholder doc
│   ├── check_registry_freshness.py       # meta.updated within 180 days
│   ├── check_snapshot_freshness.py       # Vendored snapshot review_by check
│   ├── check_provenance.py               # PROVENANCE.md names every field
│   ├── check_release_claims.py           # Manifest verification at release time
│   ├── check_amendments.py               # Weekly ISO amendment monitor
│   ├── check_cross_language.sh           # Four wrappers, one fixture
│   ├── check_formatting.sh               # gofmt and rustfmt, report only
│   ├── enrich_field.py                   # Field enrichment
│   ├── parse_source.py                   # Source table classifier
│   ├── update_from_iso.py                # Fetch, diff, and apply pipeline
│   ├── refresh_market_caps.py            # Crypto and stablecoin rank refresh
│   ├── iso3166_snapshot.json             # Vendored ISO 3166 reference
│   ├── iso3166_snapshot.meta.json        # Vendoring metadata and review_by date
│   ├── release_claims.json               # Per-version claims for check_release_claims
│   └── archive/                          # Historical one-off generators
│
├── scripts/
│   └── release.sh                        # Deterministic release pipeline
│
├── tests/
│   ├── cross_language_consistency.json   # Shared fixture for all four wrappers
│   ├── test_iso_codes.py
│   ├── test_validate_schema.py
│   ├── test_export_sql.py
│   ├── test_export_csv.py
│   ├── test_export_parquet.py
│   ├── test_export_countries_parquet.py
│   ├── test_export_aggregated.py
│   ├── test_check_registry_freshness.py
│   ├── test_check_snapshot_freshness.py
│   ├── test_update_from_iso.py
│   ├── test_refresh_market_caps.py
│   ├── test_wrappers.py
│   ├── test_wrapper_numeric_contract.py  # ADR 0013: the numeric contract, all four wrappers
│   └── numeric_contract_oracle.py        # Reference implementation the fixture is checked against
│
├── examples/
│   └── stores-200/               # Companion demo: 200 stores, one registry, six queries
│
├── docs/
│   ├── PROVENANCE.md             # Per-field sourcing and known limits
│   ├── LAYERS.md                 # RAW / CURATED / AGGREGATED model
│   ├── JOINS.md                  # Cross-registry foreign-key graph (currency side)
│   ├── COUNTRY_CURRENCY_ALLOWLIST.md # Reviewed 4217/3166 currency disagreements
│   ├── v<version>-verification.md  # One per release since v1.5.0
│   └── decisions/                # Architecture decision records
│       ├── withdrawn-codes.md            # ADR 0001
│       ├── parquet-schema.md             # ADR 0002
│       ├── classification-enum.md        # ADR 0003
│       ├── numeric-reuse-flag.md         # ADR 0004
│       ├── note-source-split.md          # ADR 0005
│       ├── code-lifetime.md              # ADR 0006
│       ├── aggregated-layer-0007.md      # ADR 0007
│       ├── numeric-code-reuse.md         # ADR 0008
│       ├── schema-version-consistency.md # ADR 0009
│       ├── country-currency-taxonomy.md  # ADR 0010
│       ├── wheel-contents.md             # ADR 0011
│       ├── line-ending-policy.md         # ADR 0012
│       ├── wrapper-numeric-contract.md   # ADR 0013
│       └── v1.6.0-candidates.md          # Deferred decisions
│
└── .github/
    ├── workflows/
    │   ├── validate.yml                  # Slow: export checks, CLI, wrapper matrix
    │   ├── version-and-hygiene.yml       # Fast: convention checks and export drift
    │   └── monitor-amendments.yml        # Weekly ISO amendment monitor
    └── ISSUE_TEMPLATE/
        └── currency_update.md
```

---

## Documentation index

| Document | What it answers |
|----------|-----------------|
| [`docs/LAYERS.md`](./docs/LAYERS.md) | Which layer does a file belong to, and what may a tool read? |
| [`docs/PROVENANCE.md`](./docs/PROVENANCE.md) | Where does each field come from, and how is it refreshed? |
| [`docs/JOINS.md`](./docs/JOINS.md) | Which other registries reference ISO 4217's `code`, and which does it reference? |
| [`docs/decisions/`](./docs/decisions) | Why was each design choice made? One ADR per decision. |
| [`RELEASE_PATTERN.md`](./RELEASE_PATTERN.md) | What invariants does every release refuse on? |
| [`CHANGELOG.md`](./CHANGELOG.md) | What changed in each release? |
| `docs/v<version>-verification.md` | What did the gate print when this version was released? |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | How do I propose a correction, a new currency, or a tooling change? |
| [`examples/stores-200/README.md`](./examples/stores-200/README.md) | How does a fact table use this registry? |
| `wrappers/*/README.md` | The full API of each language wrapper. |

---

## Contributing

See [`CONTRIBUTING.md`](./CONTRIBUTING.md) for data corrections, new currencies, wrapper ports, and tooling changes. Every currency data change must cite an authoritative source.

Quick correction workflow:

1. Edit `iso4217.json`.
2. Run `python3 tools/validate.py` — it must pass with 0 errors.
3. Regenerate every derived artifact, **in this order** (CURATED first, then AGGREGATED):

   ```bash
   python3 tools/export_sql.py                 # four SQL files
   python3 tools/export_csv.py                 # four CSV/TSV files
   python3 tools/export_parquet.py             # flat Parquet
   python3 tools/export_countries_parquet.py   # countries Parquet
   python3 tools/sync_wrappers.py              # Python, Go, and Rust JSON copies
   python3 tools/export_aggregated.py          # three aggregated files (reads the two above)
   ```

4. Run the fast convention checks:

   ```bash
   python3 tools/check_version_consistency.py
   python3 tools/check_mojibake.py
   python3 tools/check_country_codes.py
   bash tools/check_cross_language.sh   # needs go and cargo too, or: --allow-skip go --allow-skip rust
   bash tools/check_formatting.sh       # gofmt and rustfmt; a Go or Rust change must be formatted
   ```

5. Run the full suite — `python3 -m pytest tests/ wrappers/python/tests/ -q` — all tests must pass.
6. Submit a pull request with your source cited and every regenerated artifact included.

Development setup, including the virtual environment the Python tooling needs on Debian and Ubuntu, is in [`CONTRIBUTING.md`](./CONTRIBUTING.md).

---

## Known limitations

Stated plainly, because a canonical registry is a claim and claims need their edges drawn.

- **`code_lifetime.from` is null for all 129 withdrawn entries.** None has a documented ISO assignment date. That is a fact about ISO's documentation, not an enrichment failure. If you have a primary source for any of them, open an issue.
- **The registry is a versioned snapshot, not a history.** `coverage_timeline.parquet` counts currencies per release; no artifact says when an individual active currency began. Questions like "did this currency exist in 2012?" cannot be answered from it.
- **Coverage counts are partial.** `coverage_timeline.parquet` has counts only for the versions the changelog's Version History table lists (1.0.0 through 1.5.0 today); later versions are null rather than inferred.
- **Two country codes have no region.** `XK` and `TW` are valid codes that the vendored ISO 3166 snapshot does not place in a region. They appear with a null region in `currencies_by_region.parquet`.
- **No exchange rates.** The registry records pegs, because a peg is a fact about a currency. It does not record market rates, because a rate is a fact about a day.
- **Basket pegs have no numeric rate.** MAD and KWD are pegged, but the registry has no single anchor or rate to give.
- **Non-ISO instruments are a selection, not a standard.** Cryptocurrencies, stablecoins, commodities, and special-purpose codes were chosen by documented rules and are kept in a separate array; they are never mixed into the ISO sets.
- **Only active entries carry `countries[]`.** Withdrawn entries have no country list.
- **Language packages are not yet published** to PyPI, npm, or crates.io; install from a clone.
- **The ISO 3166 snapshot is vendored**, byte-for-byte, and reviewed on a schedule (see `tools/iso3166_snapshot.meta.json`).

---

## FAQ

**Why is there no `countries` column in `iso4217.parquet`?**
That file mirrors the CSV's columns, one row per currency. A one-to-many relationship does not fit a flat table without repeating rows or nesting a list. The relationship lives in `iso4217.countries.parquet` in the shape it actually has. See [ADR 0002](./docs/decisions/parquet-schema.md) and [ADR 0007](./docs/decisions/aggregated-layer-0007.md).

**Why does the aggregated tool refuse to read `iso4217.json`?**
So that every aggregate has an auditable upstream in a lower layer, and so the layering rule cannot be quietly bypassed. If an aggregate needs a column no CURATED file carries, the fix is to extend a CURATED generator.

**Why can one numeric code belong to two currencies?**
ISO reuses numeric codes after a currency is withdrawn. The `numeric_reused` flag marks active entries whose numeric code also appears on a withdrawn entry; see [ADR 0008](./docs/decisions/numeric-code-reuse.md).

**Is a currency with no recorded peg "freely floating"?**
No. "Not pegged" means no peg is recorded in the registry. `is_independent` and `peg_type` carry the distinctions the data supports.

**How do I know which registry version produced a Parquet file I was handed?**
Read its footer: every Parquet file here carries `iso4217.version` and `iso4217.updated`.

**Why are the exports committed instead of built on demand?**
So a consumer can download one file without running anything, and so any drift between the JSON and a derived file fails CI instead of reaching users.

**How are releases tested before they ship?**
`bash scripts/release.sh <version> --dry-run` bumps, regenerates, runs the whole gate and renders the verification document on a throwaway copy of the tree, so it says whether the gate would pass; it never touches your working tree.

---

## Consumed by

### Within the QuantOS ecosystem

| Project | How it consumes this registry |
|---------|-------------------------------|
| **[Tempus](https://github.com/slimissa/Tempus)** | Compile-time `Price<CCY>` validation. The compiler generates its currency table from this registry via `make update-registry`. |
| **[ISO 3166](https://github.com/slimissa/iso3166)** | This repository vendors a byte-for-byte snapshot of ISO 3166 at `tools/iso3166_snapshot.json`; every `countries[].code` must resolve in `countries.active[].alpha_2`, checked in CI. In the other direction, every ISO 3166 `currency_codes[]` entry must resolve here, validated in ISO 3166's release gate. |
| **[ISO 10383](https://github.com/slimissa/iso10383)** | Hosts the venue side of the cross-registry foreign-key graph at [`docs/JOINS.md`](https://github.com/slimissa/iso10383/blob/main/docs/JOINS.md). |
| **[LAS_Shell](https://github.com/slimissa/Las_shell)** | *(planned)* Pipeline-stage currency validation. |
| **The registry layer itself** | The currency-side graph is at [`docs/JOINS.md`](./docs/JOINS.md): every registry that references ISO 4217's `code`, in both directions. |

The Tempus integration is the reference example. Its generator reads `iso4217.json` at build time, filters out non-ISO instruments, and emits a C array the compiler links into every binary:

```c
// Tempus compiler — generated by `make update-registry`
static const CurrencyInfo CURRENCY_TABLE[] = {
    { "USD", "840", 2, "$",  "United States" },
    { "EUR", "978", 2, "€",  "European Union" },
    { "JPY", "392", 0, "¥",  "Japan" },
    /* ... 175 more entries ... */
};
```

The registry version is captured in a `#define` alongside the table, so runtime code can assert compatibility at startup.

### External adopters

None yet. If you use this registry, open a pull request to add yourself — a one-line table row is all it takes.

### How to adopt

- **From the JSON directly** — the file is the contract. Pin a tag, read it, done.
- **Via a wrapper** — Python, JavaScript, Rust, or Go, from a clone of this repository.
- **Via an export** — SQL, CSV, or Parquet. All regenerate from the same source, and CI rejects any pull request where a derived file is stale.
- **Via the aggregated tables** — when the question is about regions, pegs, or coverage over time rather than about one currency.

---

## License and author

Apache 2.0 — use it anywhere, no attribution required. The currency data in this registry is factual information. The compilation, schema, tooling, and wrappers are licensed works. See [`LICENSE`](./LICENSE).

**Le P'tit** — [github.com/slimissa](https://github.com/slimissa)

---

## What's next

The registry is complete. Both sibling registries have shipped under the same convention: ISO 3166 and ISO 10383. Three independent implementations of the shared release pattern exist, and [`RELEASE_PATTERN.md`](./RELEASE_PATTERN.md) documents what they share.

Remaining work is deferred with concrete triggers:

- **Wrapper publication to PyPI, npm, and crates.io** — when a downstream consumer needs a package-registry install rather than a repository clone.
- **Exchange Calendar** — the fourth registry, waiting on a third per-push workflow before the poll-all-runs check becomes relevant.
- **Asset Identifiers and Corporate Actions** — convention adoption when each ships its next release.
- **Additional cross-registry join edges** — when a downstream registry adds a currency field that references `iso4217.code`.
- **Per-currency start dates** — if a primary source ever exists, `code_lifetime.from` and an introduction date for active currencies would let the registry answer "did this currency exist on this date?".

None are imminent. The registry layer is done.

*One source of truth per standard. One consumption pattern across all of them.*
