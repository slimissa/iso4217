# ADR 0006 — code_lifetime for withdrawn entries

**Status:** Accepted
**Date:** 2026-09-26
**Context:** v1.6.0 — recording the full lifespan of withdrawn codes

## Context

Every withdrawn entry has a `withdrawn_date`. None has an assignment
date — the date the code was first published in ISO 4217.

For a consumer reconstructing a historical join — "was code XYZ valid
on date D?" — the withdrawn date alone is insufficient. The consumer
must know when the code *started* being valid, and today must consult
the ISO amendment history for that.

## Decision

Add `code_lifetime` to every withdrawn entry. An object:

    { "from": "YYYY-MM-DD" | null, "to": "YYYY-MM-DD" }

- `from` — the assignment date, if documented. `null` otherwise.
- `to` — identical to the existing `withdrawn_date`.

The registry does not have an assignment date for every entry. Some
codes were assigned before ISO began publishing per-amendment dates.
Fabricating a date would be worse than leaving it null. The rule:

> If a primary source documents the assignment date, record it. If no
> primary source exists, `from` is `null`. Do not infer, extrapolate,
> or approximate.

The count of null `from` values is published in `docs/PROVENANCE.md`.
It is a fact about the registry's coverage, not a gap to hide.

## Consequences

- A consumer can reconstruct a code's lifetime, when both ends are
  known.
- When `from` is null, the consumer knows the registry does not know —
  rather than being told a wrong date.
- The SQL and CSV exports do not carry `code_lifetime` — they carry
  `status` and nothing finer.

## Alternatives considered

**Option A — A flat pair of columns (`valid_from`, `valid_to`).**
Rejected. The `{from, to}` object groups the concept and makes the
"both or neither" relationship obvious in the JSON.

**Option B — Approximate `from` values where no source exists.**
Rejected. An approximation that looks like a fact is worse than a null
that looks like a gap. A consumer who needs the exact assignment date
can consult the ISO amendment log; the registry does not pretend to
know what it does not.

**Option C — Derive `from` from ISO amendment numbers.** Rejected.
Amendment numbers are published, but the effective dates vary by
currency within a single amendment. There is no reliable mapping.

## References

- `iso4217.json` — the 135 withdrawn entries
- `docs/PROVENANCE.md` — where assignment dates come from when known
- ADR 0001 — withdrawn code conventions
## Amendment 1 (v2.0.0): `to` is a fact of ISO's lists

**Status:** Accepted 2026-12-25 by the owner (owner decision O2, 2026-11-30). Evidence: `tools/fill_iso_withdrawn.py --check`, "OK: 129 withdrawn records carry List Three's values and code_lifetime.to", and `tools/enrich_field.py --field code_lifetime --check`, "OK: code_lifetime is up to date" (2.0.0 R2).

ADR 0018 split `withdrawn_date` into what ISO says (`iso_withdrawn`, from List Three) and what the issuer says
(`legal_tender_end`, sourced or null), and made `withdrawn_date` an alias of the second. That left this ADR ambiguous:
`from` describes the code (its assignment in ISO 4217) while `to` was "identical to `withdrawn_date`", now a legal-tender
day. A code's lifetime is a fact of ISO's lists, so both ends now describe the code.

- **`currencies.withdrawn`:** `code_lifetime.to` equals `iso_withdrawn.to`, a month (`YYYY-MM`), the end of ISO's listing
  as List Three gives it. A range text ("1989 to 1990", "1990-07 to 1990-09") ends at its last month (ADR 0018's parsing
  rules). The schema accepts a month for `to` since 1.7.0; a full date is still valid where a source gives one.
- **`historical_non_iso`:** no ISO list, so `to` is null unless the record's own source states an end. A code Unicode CLDR
  lists takes CLDR's `to` (`origin.cldr.to`), as CLDR writes it. MXN_OLD's source, ADR 0001, states none: null.
- **`from` is unchanged:** null everywhere, for the reasons above.
- **Written by a tool:** `tools/fill_iso_withdrawn.py` writes `to` with `iso_withdrawn` and `iso_entries`. Its `--check`
  runs in CI and in the release gate, and `enrich_field.py --field code_lifetime --check` re-derives the same rule. No
  value is edited by hand.
- **No longer true:** "`to` is identical to `withdrawn_date`". `withdrawn_date` is ADR 0018's deprecated alias of
  `legal_tender_end`; it is a different fact and may differ from `to` or be null. (2.0.0 C0, 2026-12-07: `withdrawn_date`
  is removed, ADR 0018 decision 3 as amended; where this ADR names it, the fact is `legal_tender_end`.)

In v2.0.0 this changed `code_lifetime.to` on 134 records: the 128 withdrawn records already there (from a day to a month)
and the six `historical_non_iso` records (five to CLDR's `to`, MXN_OLD to null). The CHANGELOG lists every value.
