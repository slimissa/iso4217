# Provenance

Where the data in `iso4217.json` comes from, how often each layer is refreshed, and how to audit a specific value.

This document exists because "canonical registry" is a claim, and claims about data need evidence. What follows is that evidence, stated plainly, including the limitations.

---

## 1. Sources by category

| Data category | Primary source | Cross-check | Refresh cadence |
|---------------|---------------|-------------|-----------------|
| Active ISO 4217 alphabetic codes | ISO 4217:2015 plus all published amendments through Amendment 180 | SIX ISO 4217 List One, checked code by code: `tests/fixtures/six_list_one_facts.json`, `tests/test_six_list_one_parity.py` (until 2.0.0 C0 this cell named the SIX amendment summary page, which nothing checks against) | Per amendment (quarterly or slower) |
| Withdrawn ISO 4217 codes | SIX ISO 4217 List Three, and the SIX amendment that withdrew a code where the repository holds it (CUC 178, USS 158, XFU 157) | `tests/fixtures/six_list_three_facts.json`, `tests/test_six_list_three_parity.py`; the issuer's document for each legal-tender day (`legal_tender_end_source`). Until 2.0.0 C0 this row named central bank archives, SIX revaluation tables and the ISO online browsing platform, none checked | Per amendment |
| Numeric codes | Active: List One. Withdrawn: List Three; where it gives none, the SIX amendment that settles it (`numeric_source`: XFU, amendment 157) or nothing yet (XFO, XRE) | The two parity tests; `tests/test_numeric_sources.py` | Per amendment |
| Minor units (decimal places) | Active codes: SIX ISO 4217 List One, pinned by `tests/test_six_list_one_parity.py` (no other field is needed: the list states them). Withdrawn and `historical_non_iso` codes: the document named in each record's `minor_units_source` (2.0.0 C0, owner decision O3); null means not yet sourced. 2.0.0 C1 sourced four (XFU and USS from their SIX amendments; IEP and NLG from the laws that defined the subdivision); 2.0.0 C2 six more (SIT, CYP, SKK, LTL, HRK and BGN, from their central banks or gazettes; none found for MTL, EEK and LVL); the rest are null until a session C sources them. No central-bank check is recorded in the repository, so none is claimed | `tests/test_six_list_one_parity.py`; `tools/check_provenance.py` (a source is a URL, never iso.org) | Each List One publication; sessions C for withdrawn codes |
| Currency symbols | Unicode CLDR currency data, plus central bank specification | Cross-checked against the currency's primary English-language Wikipedia entry | Annual spot-check |
| Central bank names | Central bank official website (the English-language "About" page) | Cross-checked against the Bank for International Settlements central bank directory | Annual spot-check |
| Peg information (anchor, type, rate, band, date) | Central bank official website and the IMF's Annual Report on Exchange Arrangements and Exchange Restrictions (AREAER) | Cross-checked against the currency's Wikipedia entry for the peg establishment date | Annual spot-check |
| Country relationships | ISO 3166-1 (country codes) and UN Statistics Division membership lists | Cross-checked against the currency's Wikipedia entry | Annual spot-check |
| Eurozone irrevocable conversion rates | Council Regulation (EC) No 2866/98, Article 1, and the regulations that insert later adopters into it (EUR-Lex) | `tests/test_c1_sources.py` holds the twelve 2002 rates to Article 1 (2.0.0 C1), and `tests/test_c2_sources.py` the nine later adopters' rates to the regulation that inserted each (2.0.0 C2); each record's note cites the regulation. Until 2.0.0 C1 this row named the regulation as the ECB's and claimed a cross-check against each member state's central bank announcement; the regulation is the Council's, and nothing in the repository records such a check | Never (historical fact) |
| Non-ISO cryptocurrencies | CoinGecko `/coins/markets` API endpoint | Manual review before commit | Weekly (manual, via `tools/refresh_market_caps.py`) |
| Non-ISO stablecoins | Issuer's transparency page plus CoinGecko market-cap rank | Manual review before commit | Weekly (manual) |
| ISO X-codes (precious metals, supranational and bond market units, XTS, XXX) | SIX ISO 4217 List One (v2.0.0: active, built from List One only; until v2.0.0 non_iso.commodities followed LBMA code conventions). XAD also cites SIX ISO 4217 amendment 179 (02 May 2025, effective 12 May 2025), its `source_url`, which agrees with List One (2.0.0 C0) | `tests/test_six_list_one_parity.py`, `tests/test_xad_amendment_179.py` | Each List One publication |

Every active and withdrawn currency entry traces to one of the rows above. The row that applies depends on which field is being verified — a currency's numeric code and its peg rate come from different sources and are verified independently.

---

## 2. What `tools/check_amendments.py` actually checks

The weekly amendment monitor does one thing: it fetches the SIX Group amendment page, extracts the highest amendment number mentioned, and compares it to `source.last_amendment_applied` in the registry.

It does **not** diff the currency list itself. It does not parse the amendment PDF. It does not fetch a structured feed.

What this means in practice:

- If ISO publishes Amendment 180 and it only updates a currency name, the monitor fires. A human reads the amendment, updates the affected entry, bumps `source.last_amendment_applied` to 180, and commits.
- If ISO publishes Amendment 180 and it adds a new currency, the monitor fires the same way. The human work is heavier — a new entry needs a numeric code, minor units, symbol, entity, central bank, and country relationships — but the detection mechanism is identical.

The monitor is a **detection** tool, not an **ingestion** tool. It tells you that something changed; it does not tell you what.

It also tells you when it cannot see. A run that cannot read the SIX page, or finds no amendment number in it, exits 3: the workflow goes red and opens (or comments on) an issue titled "Amendment monitor cannot read the SIX page". Before v1.7.15 that case exited 0, so a change to the page made the monitor report success every week while detecting nothing.

This is deliberate. Automated ingestion of ISO amendments would require parsing PDFs published in a variety of formats, and the failure mode — silently ingesting a mis-parsed entry — is worse than the failure mode of a human doing the update slowly. The registry's correctness guarantee depends on human review, and the monitor's only job is to make sure the review happens.

---

## 3. What Wikipedia is used for

Wikipedia is used in three specific ways and no others:

1. **Initial ingestion.** `tools/parse_source.py` parses Wikipedia's ISO 4217 table to bootstrap the active, withdrawn, non-ISO, and commodity classification. Every entry that enters the registry through this path is verified against a primary source before it is committed.

2. **Cross-check during manual review.** When a primary source is ambiguous or unavailable, the currency's Wikipedia entry is consulted as a secondary source. This happens most often for peg establishment dates and for country relationships.

3. **Never as a sole source.** No value in `iso4217.json` exists in the registry because Wikipedia said so and nothing else did. Every field has a primary source in the table above.

The reason for this discipline is simple: Wikipedia is a compilation of primary sources, and the registry is also a compilation of primary sources. If the registry copied Wikipedia, it would inherit Wikipedia's edit-war risk, its uncited-revision risk, and its vandalism risk. If it copies primary sources directly, it inherits none of those.

---

## 4. How to audit a specific entry

For any currency code `XYZ` in `iso4217.json`, here is the audit trail:

**Step 1 — Locate the entry.**

```
python3 -c "
import json
d = json.load(open('iso4217.json'))
for status in ('active', 'withdrawn'):
    for c in d['currencies'][status]:
        if c['code'] == 'XYZ':
            print(json.dumps(c, indent=2, ensure_ascii=False))
"
```

Or, more simply:

```
iso4217 lookup XYZ
```

**Step 2 — Verify the ISO codes.**

Cross-check the `numeric` field against the ISO 4217 online browsing platform (`iso.org/iso-4217-currency-codes.html`). For withdrawn codes, cross-check against the SIX Group amendment history.

**Step 3 — Verify the peg information.**

If the entry has `pegged_to` set, visit the `central_bank` website and confirm:

- The anchor currency or basket composition
- The peg rate (or the band around it)
- The establishment date

The IMF's AREAER report for the relevant country is a secondary cross-check.

**Step 4 — Verify the country relationships.**

For each entry in the `countries` array, verify the `relationship` field:

- `issuing` — the sovereign issuer. The country's central bank is the monetary authority for that currency.
- `adopting` — uses the currency without being the issuer (e.g., Ecuador uses USD).
- `territory` — a dependent territory of the issuing country.
- `parallel` — circulates alongside a local currency at fixed parity.
- `local_issue` — issues local banknotes or coins denominated in this currency.

The UN Statistics Division's country membership lists and the currency's Wikipedia entry are both reasonable cross-checks for this field.

**Step 5 — File an issue if anything diverges.**

Open a GitHub issue with the title `Correction: XYZ <field>` and include:

- The current value in the registry
- The value you believe is correct
- A link to the primary source supporting your correction

Do not open a pull request directly. Data corrections go through review, and the review needs the source link before it can start.

---

## 5. Known gaps and limitations

These are the ways the registry's provenance story is incomplete. They are listed here so institutional adopters can make informed decisions, not so they can be glossed over.

**No per-entry `source` field.** The registry does not record which source each specific value came from. The sources are known at the *category* level (see section 1), not the *entry* level. A consumer who wants to know "where did AED's peg rate come from?" has to consult this document and infer.

**No automated refresh against primary ISO sources.** The `tools/check_amendments.py` monitor detects new amendments. It does not ingest them. Between detection and ingestion, there is a human-in-the-loop step. This is deliberate (see section 2), but it means the registry can lag behind an ISO amendment by the time it takes a maintainer to apply the change.

**No cryptographic signature.** The JSON file is not signed. A consumer who downloads `iso4217.json` from GitHub has no way to verify that the bytes they received are the bytes that were committed, short of checking the git tag's hash against a trusted local copy of the repository. If signed releases become a requirement, they will be added in a future version.

**No secondary source for some fields.** For a small number of obscure currencies, the central bank's website is the only source that mentions the currency's peg rate at all. There is no second source to cross-check against. These entries are marked in the CHANGELOG as "single-source verified" when they are added.

**Non-ISO entries have weaker provenance than ISO entries.** Cryptocurrency and stablecoin entries depend on CoinGecko's API for market-cap rank, which is a commercial aggregator, not a primary source. The issuer's transparency page is consulted for peg mechanism, but there is no ISO-equivalent for stablecoins. Consumers who need non-ISO entries at the same confidence level as ISO entries should not use this registry for that purpose.

**Wikipedia references in the CHANGELOG.** A small number of CHANGELOG entries from early versions cite Wikipedia. Those citations remain because the CHANGELOG is a historical record; they do not represent the current sourcing discipline.

---

## 6. Verification workflow for a new entry

When a new currency is added to the registry — whether from an ISO amendment or from a market-cap snapshot for a non-ISO instrument — the following verification steps are mandatory before merge.

For an **ISO 4217** entry:

1. The alphabetic code appears in the ISO amendment or in ISO 4217 Table A.1.
2. The numeric code is exactly three digits and matches ISO's assignment.
3. The minor units match the ISO specification.
4. The symbol matches the Unicode CLDR value or the central bank's specification.
5. The central bank name appears on the central bank's own website.
6. Every country in the `countries` array traces to a UN membership list or an ISO 3166-1 assignment.
7. If the currency is pegged, the anchor, rate, band, and establishment date each have a central bank or IMF source.

For a **non-ISO** entry:

1. The code (or synthetic identifier) does not collide with an existing code in the registry.
2. The market-cap rank is sourced from the current CoinGecko snapshot and is recorded in the entry's `note`.
3. The `type` field is one of the enumerated values.
4. The `note` field states explicitly that the entry is not an ISO 4217 code.

A pull request that adds an entry without these checks passing will fail CI or will fail review. The two failure modes are equivalent — a maintained registry depends on both.

---

## 7. Versioning of this document

This document describes the provenance discipline in effect as of v1.8.3. If the discipline changes — for example, if per-entry source fields are added, or if signed releases ship — this document will be updated alongside the change, and the CHANGELOG entry will reference it.

**Last updated:** 2026-10-19
**Applies to registry version:** 1.8.3 (data and documentation)
**Maintainer:** [github.com/slimissa](https://github.com/slimissa)

---

## 8. Snapshot freshness

`tools/check_registry_freshness.py` fails CI when `iso4217.json`'s
`meta.updated` field is more than **180 days** old.

Rationale: ISO 4217 amendments are published irregularly, and the
registry's `check_amendments.py` detects new amendments but does not
ingest them — a human applies each change. A single missed cycle,
roughly two quarterly windows, is a signal that the review loop has
stalled, not that the source is late. 180 days is one clearly-missed
cycle without being noisy on a healthy schedule.

The threshold can be overridden at the command line
(`--threshold 365`) but the CI job uses the default.

## 9. Per-field provenance

Section 1 describes sources by category. This table names every field of `iso4217.json`, one row each: where the value comes from, what makes it change, and what checks it. `tools/check_provenance.py` fails CI and the release gate when a field of the data has no row here, when a row names a field that no longer exists, when a cell is empty, or when "Checked by" names a file that is not in the repository.

How to read it:

- **Where** lists the kinds of object the field appears in: `meta`, `source`, `active` and `withdrawn` (currency entries), `countries[]` (the objects inside `countries`), `non_iso`. A field that appears in several kinds has one row.
- **Source** restates section 1's categories for the field. It is the primary source the value is verified against, not a record of where a specific entry came from (see "No per-entry `source` field" in section 5).
- **Checked by** names what can fail when the value is wrong in form. `schema.json` is enforced through `tools/validate.py`. A row that says "type only" is checked for its JSON type and nothing else; a value that is the right type and wrong is caught by review, not by a tool.
- Rows were assembled from `schema.json`, the ADRs, section 1 and the code of each checker. Refresh triggers for ISO-derived fields are the amendment; for the rest they are the annual spot-check or the release.

| Field | Where | Source | Refresh trigger | Checked by |
|---|---|---|---|---|
| `amendment` | meta | The amendment number printed on the SIX Group amendment PDF last applied; mirrors `source.last_amendment_applied` | Each amendment | `schema.json` (integer 1-999), `tools/validate.py` |
| `amendment_date` | meta | The date printed on that amendment's PDF (see "Amendment dates") | Each amendment | `schema.json` (date), `tools/validate.py` |
| `central_bank` | active | The central bank's own website, English "About" page (section 1) | Annual spot-check | `schema.json` (required), `tools/validate.py` |
| `classification` | active | ADR 0003: which ISO 4217 list the code sits on (circulating, fund, settlement, indexation) | When an amendment adds or reclassifies a code | `tools/enrich_field.py` (`--field classification --check`, CI and gate), `schema.json` (enum), `tools/validate.py` |
| `code` | active, withdrawn, non_iso, countries[] | ISO 4217 alphabetic code (Table A.1 and amendments) for currency entries; the instrument's ticker or convention for non-ISO entries; ISO 3166-1 alpha-2 for `countries[]` | Per amendment; per ISO 3166 release for `countries[]` | `schema.json` (patterns), `tools/validate.py`, `tools/check_country_codes.py` (`countries[].code` against the vendored ISO 3166 snapshot) |
| `code_lifetime` | withdrawn | ADR 0006 (amended in v2.0.0): `from` is ISO's assignment date when documented, else null; `to` is `iso_withdrawn.to`, a month from List Three; in `historical_non_iso`, the record's own source's end (CLDR's `to`) or null | Each List Three refresh | `tools/fill_iso_withdrawn.py` (writes it; `--check`), `tools/enrich_field.py` (`--field code_lifetime --check`), `tools/validate.py`, `tests/test_fill_iso_withdrawn.py` |
| `conversion_rate` | withdrawn | Council Regulation (EC) No 2866/98 and successors for euro changeovers; the issuing authority's decree otherwise. A rate no document states is null (ADR 0018; MCF since 2.0.0 C2, whose 6.55957 was derived from the French franc's) | Never (historical fact) | `schema.json` (number), `tools/validate.py`, `tests/test_iso_codes.py` |
| `conversion_rate_source` | withdrawn, historical_non_iso | ADR 0018 (amendment of 2026-12-15, owner decision P4): the public URL of the text that fixes `conversion_rate`: EUR-Lex (ELI) for an EU regulation, else the official gazette or the central bank. Null where the rate is null; a set rate with a null source keeps a `recheck_date`. The note quotes the text. Sourced on 64 records since 2.0.0 C3: the 21 euro predecessors (Regulation (EC) No 2866/98 and the regulations that insert later adopters into it), CUC (Gaceta Oficial No. 73 Extraordinaria), ANG (CBCS), and four of batch 3's redenominations: TRL (Central Bank of Turkey, Law No 5083), MZM (Lei n.º 7/2005), ZMK (Act No. 8 of 2012) and SLL (Bank of Sierra Leone guidelines, Gazette No. 54 of 2022), since 2.0.0 C4 AZM (Presidential Decree No. 189 of 2005), since 2.0.0 C5 RUR (the Bank of Russia's Annual Report 1998) and VEB (a Comunicado of the Banco Central de Venezuela), and since 2.0.0 C6 GHP and ZWN, renamings (succession "renaming": a rate of 1, from ISO 4217 amendments 139 and 133, which show the code change) and MGF (Loi n° 94-004, Article 7: the ariary worth five francs), and since 2.0.0 C7 BRB (Decreto-Lei 2.284), BRC (Resolução 1.565 of the Banco Central do Brasil), BRN (a renaming, Resolução 1.689), BRE (Resolução 2.010), BRR (the Banco Central do Brasil's page on the monetary standard), ARP and ARM (the Banco Central de la República Argentina's page on earlier issues), ARA (Decreto 2128/1991), ARL (Ley 22.707) and PEI (a communiqué of the Banco Central de Reserva del Perú, 18 June 1991), and since 2.0.0 C8 UYN (Decreto-Ley 14.316, IMPO), UYP (Decreto 636/992, IMPO), BOP (Ley 901, the Banco Central de Bolivia), MXP and MXN_OLD (the Banco de México's "Familias de monedas"), and since 2.0.0 C10 GNS and GNE (the Banque Centrale de la République de Guinée's "Histoire de la monnaie Guinéenne", printed pp. 28-29: 1 syli = 1 GNF), UAK (the National Bank of Ukraine: 100 000 karbovanets for 1 hryvnia), LTT (Lietuvos bankas: one litas equal to 100 talonai), LVR (Latvijas Banka: 1 lats for 200 Latvian rubles) and PLZ (Ustawa z dnia 7 lipca 1994 r. o denominacji złotego, art. 2 ust. 2: 10000 starych złotych), and since 2.0.0 C11 HRD (the Narodna banka Hrvatske, Narodne novine 37/1994, item 682, point III: 1 kuna worth 1000 dinars) and MKN (the Narodna banka na Republika Makedonija's Annual Report 1993: the denar reduced 100:1), and since 2.0.0 C12 ILP and ILR (the Bank of Israel: one sheqel worth 10 pounds; the new sheqel worth 1,000 old sheqalim), ISJ (Lög nr. 35/1979, 2. gr.: one new króna worth one hundred old ones) and MTP (a renaming: Act No. XIII of 1983, a change in the English name of the currency only), and since 2.0.0 R1 XEU (Council Regulation (EC) No 1103/97, Article 2(1): a reference to the ECU replaced by one to the euro at one euro to one ECU), and since 2.0.3 D1 GWP and MLF (the BCEAO's history of the UMOA, Tome II, pp. 559 and 551: 65 pesos and 2 Mali francs to one franc CFA) and ECS (the Ley para la Transformación Económica del Ecuador as the Congreso Nacional certified it, Artículo 1: 25,000 sucres for each dollar) | With `conversion_rate` | `schema.json`, `tools/validate.py` (`validate_conversion_rate_source`, `validate_recheck_date`), `tests/test_c3_sources.py` |
| `countries` | active | ISO 3166-1 and the UN Statistics Division membership lists (section 1) | Annual spot-check | `schema.json` (array), `tools/validate.py` (at least one country), `tools/check_country_codes.py` |
| `crypto_source` | source | Names the CoinGecko `/coins/markets` endpoint (section 1) | Weekly (manual) | `schema.json` (type only) |
| `description` | meta | Written by the maintainer | Rarely | `schema.json` (type only) |
| `entity` | active, withdrawn, non_iso | The ISO 4217 table's Entity column for currency entries; the issuer or defining body for non-ISO entries | Per amendment; annual spot-check | `schema.json` (required), `tools/validate.py` |
| `introduced` | non_iso | The instrument's own launch documentation | When the entry is added | `schema.json` (date) |
| `is_independent` | active, non_iso | Peg information (section 1): central bank and AREAER; true when the currency floats or is a managed float, false when hard-pegged | Annual spot-check | `schema.json` (boolean), `tools/validate.py` |
| `iso_entries` | withdrawn | ADR 0018: every SIX List Three entry for the code (CtryNm, CcyNbr, WthdrwlDt), copied exactly, in List Three's order, from `tests/fixtures/six_list_three_facts.json`; never edited by hand. Absent on the codes List Three does not list (they move to `historical_non_iso`) | Each List Three publication | `tools/fill_iso_withdrawn.py --check`, `tools/six_facts.py --list three --check`, `tests/test_fill_iso_withdrawn.py`, `tests/test_six_list_three_parity.py`, `schema.json` |
| `iso_equivalent` | historical_non_iso | ADR 0001 and ADR 0018: the ISO code a synthetic identifier stands for (MXN_OLD: MXP); null for every other record | When a synthetic identifier is added | `schema.json`, `tools/validate.py` (set if and only if `synthetic`), `tests/test_six_list_three_parity.py` |
| `iso_name` | active, withdrawn | Brief D4 (v2.0.0 B): ISO's own name for the code. Active: SIX List One's CcyNm, exactly, trailing spaces trimmed. Withdrawn: the CcyNm of the code's latest List Three row. From `tests/fixtures/six_list_one_facts.json` and `six_list_three_facts.json`; never edited by hand. Absent on non_iso and historical_non_iso (ISO does not name them). `name` stays the registry's common English name | Each List One or List Three publication | `tools/fill_iso_name.py --check`, `tools/six_facts.py --check`, `tests/test_fill_iso_name.py`, `tests/test_six_list_one_parity.py`, `tests/test_six_list_three_parity.py`, `schema.json` |
| `iso_status` | non_iso | ISO 4217's own lists: whether the code is officially defined | When an amendment adds or withdraws a code | `schema.json` (enum), `tools/validate.py` |
| `iso_withdrawn` | withdrawn | ADR 0018: SIX List Three's WthdrwlDt for the code's latest entry, as text, with `from`/`to` months (a year range covers January to December) and the list's publication date; never edited by hand. Not a legal-tender date | Each List Three publication | `tools/fill_iso_withdrawn.py --check`, `tests/test_fill_iso_withdrawn.py`, `tests/test_six_list_three_parity.py`, `schema.json` |
| `last_amendment_applied` | source | The amendment number on the SIX Group amendment PDF | Each amendment | `tools/check_amendments.py` (weekly monitor compares it with the SIX page), `tools/validate.py`, `schema.json` |
| `last_amendment_date` | source | The date printed on that amendment's PDF (see "Amendment dates") | Each amendment | `schema.json` (date), `tools/validate.py` |
| `last_verified` | source | The UTC date the amendment PDF was last read (see "Amendment dates") | Each amendment or re-verification | `schema.json` (date), `tools/validate.py` |
| `legal_tender_applicable` | withdrawn, historical_non_iso | ADR 0018 (amendment of 2026-12-15, owner decision A): true if the code was issued as notes or coins with legal-tender status, false if it never was (a funds code, an account, a unit of account). False only with a quoted text (central bank, gazette, ECB, or SIX for what a code is) that `legal_tender_end_source` points to; `legal_tender_end` is then null | Per record, from that text | `schema.json`, `tools/validate.py` (`validate_legal_tender_applicable`), `tests/test_c4_sources.py` |
| `succession` | withdrawn, historical_non_iso | ADR 0018 (amendment of 2026-12-21, owner decision D2): `"renaming"` (the same currency under a new code, no exchange of notes and coins: `replaced_by` the new code, `conversion_rate` 1 with its source, `legal_tender_end` null and `legal_tender_end_source` the text that shows the renaming, quoted under "Renamed (2.0.0 C6):"), `"replacement"` (a change of monetary unit at a quoted ratio, the old notes exchanged or carried on at the new value, amendment of 2026-12-22; only where the note quotes the text that fixes the ratio, `conversion_rate_source`) or null (not established, the default) | Per record, from that text | `schema.json`, `tools/validate.py` (`validate_succession`), `tests/test_c6_sources.py` |
| `legal_tender_end` | withdrawn | ADR 0018: the issuer's last legal-tender day, set only where an issuer document (a central bank, an official gazette, or, since 2.0.0 C6, a SIX amendment that quotes the issuer's own text with that day: owner decision D1) states that exact day; otherwise null with a `recheck_date`. Never derived from `iso_withdrawn`. Since 2.0.0 C4 (owner decision A), also null where `legal_tender_applicable` is false: the code was never notes or coins, so there is no such day, and `legal_tender_end_source` is the text that shows what it is (USS, XRE, XFU, ZAL, CHC, ESB; USS's 2014-03-28 left the field). Sourced on 36 records: CUC (since 2.0.0 C6 from Decreto-Ley 37/2021, the Gaceta Oficial's own copy, no longer from amendment 178), ANG; since 2.0.0 C1, the twelve of the 2002 euro changeover (two of them, BEF and GRD, from the ECB's speech of 28 February 2002); since 2.0.0 C2, the nine later euro adopters (seven from the ECB's changeover pages, HRK from Narodne novine 85/2022, and LTL, since 2.0.0 C3, from Law No XII-828); since 2.0.0 C3, four of the ten 2005-2023 redenominations (TRL from the Central Bank of Turkey, MZM from the Banco de Moçambique, ZMK from its Act, SLL, since 2.0.0 C4, from the Bank of Sierra Leone's notice of 10 March 2023); since 2.0.0 C4, AZM (Presidential Decree No. 189 of 7 February 2005, e-qanun.az); since 2.0.0 C5, RUR (the Bank of Russia's Annual Report 1998, which speaks of circulation); since 2.0.0 C6, TMM (ISO 4217 amendment 142, which quotes the issuer's transition rules); since 2.0.0 C10, UAK (the National Bank of Ukraine: the karbovanets in parallel circulation until 16 September 1996), LTT (Lietuvos bankas: talonai usable until 20 July 1993), LVR (Latvijas Bankas rīkojums Nr. 11, Latvijas Vēstnesis, 1993: no longer a means of payment from 18 October 1993) and PLZ (Ustawa z dnia 7 lipca 1994 r. o denominacji złotego, Dziennik Ustaw 1994 Nr 84 poz. 386: no longer legal tender from 1 January 1997); since 2.0.0 R1, ISJ (Lög nr. 35/1979, 7. gr., Alþingi's Lagasafn: the old notes and coins cease to be lawful currency "Frá og með 1. júlí 1981", from and including 1 July 1981); since 2.0.3 D1, MLF (the BCEAO's communiqué, reproduced in its history of the UMOA, Tome II, p. 551: the Mali franc demonetised "pour compter du 1er juin 1984") | Each sourcing batch | `schema.json`, `tools/check_provenance.py`, `tests/test_legal_tender_end.py` |
| `legal_tender_end_source` | withdrawn | ADR 0018: the public URL of the issuer document that states `legal_tender_end`; null where that is null. Never iso.org | With `legal_tender_end` | `schema.json`, `tools/check_provenance.py`, `tests/test_legal_tender_end.py` |
| `license` | meta | The maintainer's choice (Apache-2.0) | Never expected | `schema.json` (enum) |
| `maintenance_agency` | source | ISO 4217 names SIX Group as its maintenance agency | Never expected | `schema.json` (enum) |
| `maintenance_agency_url` | source | The agency's published address | If the agency moves | `schema.json` (https pattern) |
| `market_cap_rank` | non_iso | CoinGecko `/coins/markets` rank (section 1) | Weekly (manual, `tools/refresh_market_caps.py`) | `schema.json` (integer, at least 1), `tests/test_refresh_market_caps.py` |
| `minor_units` | active, withdrawn, non_iso | Active: SIX List One (parity test). Withdrawn and `historical_non_iso`: the document in `minor_units_source`, or not yet sourced where that is null (2.0.0 C0); null itself where no text read states the minor unit (AYM since v2.0.0; MXP and MXN_OLD since 2.0.0 C9, owner decision P3). A price-precision convention for non-ISO entries | Each List One publication; sessions C for withdrawn codes | `schema.json` (integer range), `tools/validate.py`, `tests/test_six_list_one_parity.py` |
| `minor_units_source` | withdrawn, historical_non_iso | 2.0.0 C0 (owner decision O3): the public URL of the document that states the record's `minor_units`, or null for not yet sourced. Set on fourteen records: four since 2.0.0 C1 (XFU, USS, IEP, NLG), six since 2.0.0 C2 (SIT, CYP, SKK, LTL, HRK, BGN) one since 2.0.0 C7 (ARP, Ley 22.707) and one since 2.0.0 C8 (PEI, the Banco Central de Reserva del Perú's book on its notes, p. 186) and two since 2.0.0 C10 (GNS and GNE, the Banque Centrale de la République de Guinée's "Histoire de la monnaie Guinéenne", printed pp. 12 and 21: the syli "divisé en 100 cauris"); null on the other 121; sessions C fill it with each legal-tender day. Active records have no such field: List One states their minor units | When a session C sources the minor unit | `schema.json` (URL or null, required), `tools/check_provenance.py` (never iso.org), `tests/test_minor_units_source.py` |
| `name` | active, withdrawn, non_iso, countries[] | The registry's common English name for currency entries (not ISO's: ISO's is `iso_name`, v2.0.0 B); the instrument's name for non-ISO entries; the country's English short name for `countries[]` | Per amendment; annual spot-check | `schema.json` (type only), `tools/validate.py` |
| `note` | active, withdrawn, non_iso | Written by the maintainer. ADR 0005: `note` explains, `source_url` links. A non-ISO note must say the entry is not an ISO 4217 code (section 6) | With the entry | `tools/validate.py` (non-ISO disclaimer), `schema.json`, `tests/test_iso_codes.py` |
| `numeric` | active, withdrawn, non_iso | Active: SIX List One. Withdrawn: List Three's CcyNbr; where List Three gives none, the source in `numeric_source` (2.0.0 C0). Null only where a primary source shows the code had none (XFU, SIX amendment 157). Non-ISO entries carry one only where ISO assigned one | Per amendment | `schema.json` (three digits or null), `tools/validate.py`, `tools/enrich_field.py` (reuse derivation), `tests/test_numeric_sources.py` |
| `numeric_source` | withdrawn | 2.0.0 C0 (owner decision O4). Only on the three withdrawn records whose numeric List Three does not give: XFU cites SIX ISO 4217 amendment 157, which shows "---" (its `numeric` is null); XFO (955) and XRE (957) carry null, unsourced, each note saying so and naming them as candidate questions to the ISO 4217 Maintenance Agency | When a primary source settles XFO or XRE | `schema.json` (URL or null; required when `numeric` is null), `tests/test_numeric_sources.py` |
| `numeric_reused` | active | ADR 0004 and ADR 0008: derived, true when the numeric code also appears on a withdrawn entry | Whenever a code is added or withdrawn | `tools/enrich_field.py` (`--field numeric_reused --check`, CI and gate), `tools/validate.py` |
| `origin` | historical_non_iso | ADR 0018: one line on where the code comes from and a public URL that shows it exists (never iso.org). Since v2.0.0 every record has one (owner decision O3): a code Unicode CLDR lists cites CLDR's `common/bcp47/currency.xml` at a release tag, with `origin.cldr` (description, region, from, to, and the `supplementalData.xml` line); MXN_OLD cites ADR 0001; a code with no source was removed | Each CLDR release, when the tag is moved | `schema.json`, `tools/check_provenance.py` (origin required; CLDR at a release tag; a synthetic code names a withdrawn ISO code), `tests/test_adr0018_enforcement.py`, `tests/test_six_list_three_parity.py` |
| `peg_band_pct` | active | Central bank and the IMF AREAER (section 1) | Annual spot-check | `schema.json`, `tools/validate.py` |
| `peg_mechanism` | non_iso | The issuer's transparency page (section 1) | Weekly (manual) | `schema.json` (enum), `tools/validate.py` |
| `peg_rate` | active | Central bank and the IMF AREAER (section 1) | Annual spot-check | `schema.json`, `tests/test_iso_codes.py` |
| `peg_type` | active | The maintainer's reading of `pegged_to`: single anchor, basket or undisclosed | Annual spot-check | `schema.json`, `tools/validate.py` |
| `pegged_since` | active | The central bank, for the date the peg was established | Annual spot-check | `schema.json` (date), `tools/validate.py` |
| `pegged_to` | active, non_iso | Central bank and AREAER for currencies; the fiat currency the issuer tracks for stablecoins | Annual spot-check; weekly for stablecoins | `schema.json` (pattern for stablecoins), `tools/validate.py` (references resolve) |
| `project` | meta | The repository address, set by the maintainer | Never expected | `schema.json` (https://github.com/ pattern) |
| `recheck_date` | withdrawn, historical_non_iso | ADR 0018 (amended 2026-12-13, owner decision P1) and its amendment of 2026-12-15 (decision P4): when to look again for a source while at least one source field of the record is still null (`legal_tender_end_source`, `minor_units_source`, `numeric_source` where the record has it, and `conversion_rate_source` where `conversion_rate` is set). Set exactly while one is null, null once every source field is set. Since 2.0.0 R1 (owner decision D1, amendment of 2026-12-24) its date is set by what blocks the record, named in one note passage "Recheck (2.0.0 R1): <category>.": 2027-06-30 for `retry-source` (an issuer or gazette document known but unreachable or only partly read) and `mirror-only`, 2028-06-30 for `two-readings` and `no-text-found`, the earliest of those named (until then 2027-06-30, the sourcing batches' deadline) | Each sourcing batch | `schema.json`, `tools/validate.py` (`validate_recheck_date`, both ways; `validate_recheck_reason`), `tests/test_c2_sources.py`, `tests/test_recheck_reason.py` |
| `relationship` | countries[] | UN Statistics Division and ISO 3166-1; the five values are defined in section 4, step 4 | Annual spot-check | `schema.json` (enum), `tools/validate.py` |
| `replaced_by` | withdrawn | The ISO 4217 amendment or national decree that names the replacement. Since 2.0.0 C5 (owner decision P1, ADR 0018 amendment of 2026-12-21): the replacement existed on the day the code ended; where no text names one, null (AYM; BEC, BEL, LUC, LUL, ESA, ESB, withdrawn before the euro) | Each withdrawal | `schema.json` (pattern), `tools/validate.py`, `tests/test_iso_codes.py` |
| `schema_version` | meta | `schema.json`'s `$id`: the format-contract axis, separate from the data version | When the schema changes | `tools/check_version_consistency.py`, `schema.json` |
| `source_url` | active, withdrawn | ADR 0005: the entry's primary source address | With the entry | `tools/enrich_field.py` (`--field source_url --check`, CI and gate), `schema.json`, `tools/validate.py` |
| `stablecoin_source` | source | Names the issuer transparency pages and CoinGecko (section 1) | Weekly (manual) | `schema.json` (type only) |
| `standard` | source | The edition of ISO 4217 the data follows | When ISO publishes a new edition | `schema.json` (enum) |
| `symbol` | active, withdrawn, non_iso, historical_non_iso | Unicode CLDR currency data and the central bank (section 1); null where no source states one (v2.0.0, ADR 0018: unknown is null; MXP and MXN_OLD were null from 2.0.0 C9 to C10, and since 2.0.0 C10 carry "$", owner decision P2: the Decreto of 22 June 1992 says the unit "continuará representándose con el símbolo "$""; since 2.0.0 C10, owner decision P3, a code is not a symbol: the 29 withdrawn and `historical_non_iso` records whose symbol was their own code and whose issuer no text shows writing it are null, and SIT keeps its code, quoted from Banka Slovenije; ROL and LVR, which kept theirs in C10, are null since 2.0.0 C11 (P1: in "Symbol: RON (prev: ROL, …)" and "1 LVL = 200 LVR" the issuers write ISO codes, not signs; an ISO code written by an issuer is a code, not a sign); `format` prints the code where the symbol is null. Since 2.0.0 R1, owner decision D2, the 18 active and non_iso records whose symbol was their own code: null on 13 (the nine funds codes and units of account BOV, CHE, CHW, CLF, COU, MXV, USN, UYI, UYW; VED, the Banco Central de Venezuela writing no VED as a sign; the stablecoins FRAX and TUSD; since 2.0.0 R2 USDP, whose issuer writes it only in the formula "1 USDP = 1 USD", codes, not a sign), kept on 5 whose issuer or project writes an amount with the code, each quoted in the record's note: CHF (the Swiss National Bank, "CHF 26.1 billion"), XRP, SOL, BNB and ADA (each project's own documentation)) | Annual spot-check | `schema.json` (null or a non-empty string), `tools/validate.py`, `tests/test_export_csv.py`, `tests/test_exports_cross_format.py` |
| `synthetic` | historical_non_iso | ADR 0001: true for an identifier this registry made up (MXN_OLD), false otherwise | When a synthetic identifier is added | `schema.json`, `tools/validate.py`, `tests/test_six_list_three_parity.py` |
| `type` | non_iso | The maintainer's classification of the instrument; an enumerated value for special-purpose entries | When the entry is added | `schema.json` (enum for special-purpose), `tools/validate.py` |
| `updated` | meta | The UTC date of the release that last changed the data, set by `scripts/release.sh` | Every release | `tools/check_registry_freshness.py` (180 days), `tools/validate.py`, `schema.json` |
| `verified_against` | source | The sources the data was checked against, each backed by evidence in the repository: a script, a fixture or a report (ADR 0018 decision 5; v2.0.0 B removed the SWIFT table and SIX's amendment summaries, which had none; 2.0.0 C0 removed "Central bank official websites for minor unit verification", which had none either) | Each verification | `schema.json` (array only), `tests/test_adr0018_enforcement.py`, `tests/test_six_list_one_parity.py` |
| `version` | meta | The `VERSION` file, bumped by `scripts/release.sh` | Every release | `tools/check_version_consistency.py`, `schema.json` |

## Amendment dates

`meta.amendment_date` and `source.last_amendment_date` hold the date printed on the amendment's PDF at
`currency-iso.org` (amendment 180: 2025-09-22). They are not effective dates: one amendment has one issue
date and can carry several effective dates (180: 2026-01-01, with BGN and EUR in parallel circulation until
2026-01-31). `source.last_verified` is the UTC date the PDF was last read. Before v1.8.0 these fields read
`2025-06-15` for amendment 179, which matches neither that PDF's date (2025-05-02) nor its effective date
(2025-05-12).
