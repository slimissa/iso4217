# ADR 0003 — Classification enum for active currencies

**Status:** Accepted; Amendment 1 (v2.0.0, List One's X-codes) Accepted 2026-12-25 by the owner
**Date:** 2026-09-26
**Context:** v1.6.0 — separating circulating currencies from fund and indexation units

## Context

Since v1.2.0, the registry has carried 167 active ISO 4217 codes. Ten of
them are not circulating currencies:

- **Fund codes** (BOV, CHE, CHW, CLF, COU, MXV, USN, UYI, UYW): units
  of account, indexation bases, or complementary currencies defined by
  a monetary authority but not used as primary legal tender.
- **Indexation units** (VED): a recently-introduced rebase of the
  Venezuelan bolívar, denominated in a separate unit.

Today, the only way to know that a code is not a circulating currency
is to read the entry's `note` field. That is prose, not a queryable
fact. Consumers who want "every circulating currency" must either
maintain their own exclusion list or parse English notes.

## Decision

Add a `classification` field to every active entry. Four values:

| Value | Meaning | Example |
|-------|---------|---------|
| `circulating` | Primary legal tender. Default. | USD, EUR, JPY |
| `fund` | Fund, unit of account, or complementary currency | CLF, USN, CHE |
| `settlement` | Settlement unit — a companion to a circulating currency | reserved |
| `indexation` | Indexation unit | VED |

The field is required on every active entry, absent on withdrawn entries.
Non-ISO entries do not carry it — they have a `type` field already.

The ten fund and indexation codes are:

    BOV, CHE, CHW, CLF, COU, MXV, USN, UYI, UYW  →  fund
    VED                                          →  indexation

All other 157 active currencies are `circulating`.

## Consequences

- A consumer can filter `by_classification("circulating")` in one
  query, without parsing notes.
- The SQL and CSV exports remain seven- and eleven-column because they
  exclude this field. It lives in JSON and Parquet only — the exports
  are for joining, not for classification.
- The Parquet export gains the field. A consumer can write
  `WHERE classification = 'circulating'` against the Parquet file and
  get the expected result.

## Alternatives considered

**Option A — Reuse the existing `note` field.** Rejected. Notes are
prose and vary in wording. A consumer cannot filter on them.

**Option B — Boolean `is_circulating`.** Rejected. It loses the
distinction between fund, settlement, and indexation — three categories
that matter differently to different consumers.

**Option C — More granular enum (`fund`, `bond_unit`, `wage_index`,
`complementary`).** Rejected for v1.6.0. The ten codes fall cleanly
into two buckets. A finer taxonomy adds vocabulary without adding
information. Revisit if future fund codes need finer discrimination.

## Amendment 1 (v2.0.0): List One's X-codes

**Status:** Accepted 2026-12-25 by the owner (v2.0.0, session B). Evidence: the guard it cites, `tests/test_six_list_one_parity.py`, "16 passed" (2.0.0 R2).

**Context.** ADR 0018 decision 1 (approved 2026-11-29) moves the fourteen codes that SIX's List One lists outside
`active` into `active`: XAU, XAG, XPT, XPD (until now `non_iso.commodities`); XDR, XUA, XSU, XAD (until now
`non_iso.special_purpose`); XBA, XBB, XBC, XBD, XTS, XXX (until now absent). None of them is a circulating currency,
and only one of them is a fund. The four values above cannot say what the other thirteen are.

**Decision.** Five values are added. Each is a group that List One itself draws: List One files ten of the codes under
its "ZZnn_" sort keys, by kind, and names the other four for their issuing organization.

| Value | Codes | What List One says |
|-------|-------|--------------------|
| `precious_metal` | XAU, XAG, XPT, XPD | `ZZ08_Gold`, `ZZ11_Silver`, `ZZ10_Platinum`, `ZZ09_Palladium` |
| `supranational_unit` | XDR, XUA, XSU | issued for the IMF, the African Development Bank Group's members, and the SUCRE system |
| `bond_market_unit` | XBA, XBB, XBC, XBD | `ZZ01_` to `ZZ04_Bond Markets Unit European_...` |
| `testing` | XTS | `ZZ06_Testing_Code`: "Codes specifically reserved for testing purposes" |
| `no_currency` | XXX | `ZZ07_No_Currency`: "The codes assigned for transactions where no currency is involved" |

**Funds follow List One's `IsFund` attribute, as the existing ten do.** Every code whose List One `CcyNm` carries
`IsFund="true"` is `fund`, and no other code is. In List One of 2026-09-17 that is BOV, CHE, CHW, CLF, COU, MXV, USN,
UYI, UYW and XAD. So XAD, the Arab Monetary Fund's Arab Accounting Dinar, is `fund`, not `supranational_unit`, though
it is a supranational unit of account too. The nine `fund` codes this ADR chose match List One's `IsFund` exactly, and
`tests/test_six_list_one_parity.py` now checks the rule for every active code.

**Why not fewer.** `testing` and `no_currency` could be one value ("reserved"), but List One gives them separate
entries and separate meanings: XTS marks a test, XXX marks a transaction with no currency. A consumer filtering one
out must not drop the other. `precious_metal` and `bond_market_unit` could fold into `supranational_unit`, but a metal
has no issuer and a bond unit is not a unit of account of any organization today; the merged value would be false
for them. `settlement` stays defined and unused.

**Consequences.**
- `classification` has nine values. `validate.py`, the schema and every wrapper's documentation list them.
- `by_classification("circulating")` is unchanged: none of the fourteen is circulating.
- A consumer that treated every active code as a currency of some country must now filter on `classification`, or on
  `countries` being non-empty: the thirteen non-fund X-codes and XAD have no country (ADR 0018 decision 1).

## References

- `docs/decisions/v1.6.0-candidates.md` — the deferred-items list
- `iso4217.json` — the ten fund and indexation codes
- `docs/PROVENANCE.md` — per-field sourcing