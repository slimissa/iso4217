#!/usr/bin/env python3
"""
ISO 4217 Currency Registry — Comprehensive Validator

Validates iso4217.json against:
1. JSON Schema (structural and type correctness)
2. Data integrity rules (domain-specific constraints)
3. Cross-reference consistency (no duplicate codes, valid peg targets, etc.)
4. Business logic rules (currency relationships, conversion rates, etc.)

Usage:
    python tools/validate.py                    # Validate default registry
    python tools/validate.py --registry path    # Validate specific file
    python tools/validate.py --quiet            # Only print errors
    python tools/validate.py --json             # Output results as JSON
    python tools/validate.py --no-schema        # Skip the schema layer on purpose

Hostile input: a file that is not UTF-8, is nested too deeply, holds an integer of more than 100 digits,
or whose top-level value is not an object stops the run with exit 2 and a message that names the file and
the failure. The same loader reads the schema.

Strict JSON: duplicate object keys (at any depth), NaN, Infinity, -Infinity and numbers that overflow to
infinity are rejected with exit 2. Python's json module would keep the last of two equal keys and accept the
others.

Exit codes:
    0 — All validations passed
    1 — Validation errors found
    2 — Fatal error (file not found, invalid JSON, schema file missing, etc.)
    3 — Could not run: the schema layer needs the jsonschema package and it is not installed

A check that cannot run must fail, not pass (RELEASE_PATTERN.md, operator-hygiene rule 7). A missing
schema.json or a missing jsonschema package therefore stops the run; --no-schema skips the schema layer
on purpose, and the report then says so (SCHEMA_SKIPPED).
"""

from email import errors
import json
import re
import sys
import argparse
from pathlib import Path
from datetime import date, datetime, timezone
from typing import Dict, List, Optional, Any, Tuple
from collections import Counter
from dataclasses import dataclass, field



# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

REQUIRED_PYTHON = (3, 8)

# Active-currency count sanity check (issue #9). ISO 4217 currently defines
# roughly 180 active currency codes. Nothing previously checked that the
# registry's active count was in a plausible range at all — a registry with
# 5 active currencies passed validation cleanly, which is exactly how the
# 61/180 coverage gap shipped in v1.0.0 without any test catching it.
MIN_ACTIVE_CURRENCIES = 150   # Expected once full ISO 4217 coverage lands (v1.1.0 target)
WARN_ACTIVE_CURRENCIES = 100  # Below this, warn even if not yet treated as an error

# Currencies that ISO 4217 lists with N minor_units but market convention uses M
# Format: code -> (iso_minor_units, market_minor_units, explanation)
KNOWN_MARKET_CONVENTIONS = {
    "IDR": (2, 0, "ISO specifies 2 decimal places, but market practice quotes without decimals"),
    "ISK": (0, 0, "Officially 0 minor units per ISO 4217"),
}

# Currencies with known complexities worth validating
THREE_DECIMAL_CURRENCIES = {"KWD", "BHD", "OMR", "JOD", "TND", "LYD", "IQD"}

# Valid relationship types for country-currency associations
VALID_RELATIONSHIPS = {"issuing", "adopting", "territory", "parallel", "local_issue"}

# Valid peg mechanisms for stablecoins
VALID_PEG_MECHANISMS = {
    "Fiat-collateralized",
    "Crypto-overcollateralized",
    "Algorithmic",
    "Commodity-collateralized",
    "Hybrid",
}

# Valid non-ISO types
VALID_NON_ISO_TYPES = {"cryptocurrency", "stablecoin", "commodity", "basket", "offshore", "unit_of_account", "other"}

# Maximum reasonable minor_units (Ethereum = 18)
MAX_MINOR_UNITS = 18

# v1.6.0 — classification and code_lifetime enums
# v2.0.0 B (ADR 0003 Amendment 1): five values for List One's X-codes.
VALID_CLASSIFICATIONS = {"circulating", "fund", "settlement", "indexation", "precious_metal", "supranational_unit",
                         "bond_market_unit", "testing", "no_currency"}
# The classifications of a currency of some country: never countryless, never a null minor unit, central bank or
# independence flag. Funds are absent because XAD, a fund (List One IsFund="true"), belongs to no country.
CURRENCY_CLASSIFICATIONS = {"circulating", "indexation", "settlement"}

# Matches any http(s) URL, used to reject URLs inside `note` text.
NOTE_URL_PATTERN = re.compile(r"https?://")

# ---------------------------------------------------------------------------
# Data classes for structured results
# ---------------------------------------------------------------------------

@dataclass
class ValidationError:
    """A single validation error."""
    severity: str  # "error" or "warning"
    category: str  # "schema", "integrity", "business_logic", "cross_reference"
    field: str     # JSON path or field name
    code: str      # Machine-readable error code
    message: str   # Human-readable description
    suggestion: Optional[str] = None  # How to fix it


@dataclass
class ValidationResult:
    """Aggregated validation results."""
    registry_path: str
    errors: List[ValidationError] = field(default_factory=list)
    warnings: List[ValidationError] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0

    @property
    def has_warnings(self) -> bool:
        return len(self.warnings) > 0

    @property
    def is_valid(self) -> bool:
        return not self.has_errors


# ---------------------------------------------------------------------------
# Schema validation
# ---------------------------------------------------------------------------

def validate_against_schema(registry: Dict, schema: Dict) -> List[ValidationError]:
    """Validate registry against JSON Schema. Returns list of schema errors."""
    errors: List[ValidationError] = []

    try:
        import jsonschema

        validator = jsonschema.Draft7Validator(schema)
        schema_errors = sorted(validator.iter_errors(registry), key=lambda e: e.path)

        for err in schema_errors:
            path = " → ".join(str(p) for p in err.path) if err.path else "(root)"
            errors.append(ValidationError(
                severity="error",
                category="schema",
                field=path,
                code="SCHEMA_VIOLATION",
                message=err.message,
                suggestion="Check field types, required fields, and pattern constraints."
            ))

    except ImportError:
        print("FATAL: the jsonschema package is not installed, so the schema layer cannot run.", file=sys.stderr)
        print("Install it (pip install jsonschema) or pass --no-schema to skip the layer on purpose.", file=sys.stderr)
        sys.exit(3)

    return errors


# ---------------------------------------------------------------------------
# Meta and source validation
# ---------------------------------------------------------------------------

def validate_meta(registry: Dict) -> List[ValidationError]:
    """Validate meta section of the registry."""
    errors: List[ValidationError] = []
    meta = registry.get("meta", {})

    # Version format
    version = meta.get("version", "")
    parts = version.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        errors.append(ValidationError(
            severity="error",
            category="integrity",
            field="meta.version",
            code="INVALID_VERSION",
            message=f"Version '{version}' is not valid semver (MAJOR.MINOR.PATCH)."
        ))

    # Updated date is not in the future
    updated = meta.get("updated", "")
    if updated:
        try:
            updated_date = date.fromisoformat(updated)
            if updated_date > datetime.now(timezone.utc).date():  # UTC, matching the freshness checks
                errors.append(ValidationError(
                    severity="warning",
                    category="integrity",
                    field="meta.updated",
                    code="FUTURE_DATE",
                    message=f"Updated date '{updated}' is in the future.",
                    suggestion="Set updated to today's date or the date of last change."
                ))
        except ValueError:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field="meta.updated",
                code="INVALID_DATE",
                message=f"Updated date '{updated}' is not valid ISO 8601 (YYYY-MM-DD)."
            ))

    # Schema version agreement is checked by tools/check_version_consistency.py,
    # which compares iso4217.json → meta.schema_version against schema.json → $id.
    # This validator does not hardcode a schema version — doing so is a second
    # source of truth that drifts on every schema bump. See ADR 0009.

    # v1.6.0 — meta.amendment and meta.amendment_date
    amendment = meta.get("amendment")
    if amendment is not None:
        if not isinstance(amendment, int) or isinstance(amendment, bool):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field="meta.amendment",
                code="INVALID_AMENDMENT",
                message=f"meta.amendment must be an integer, got {type(amendment).__name__}."
            ))
        elif amendment < 1 or amendment > 999:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field="meta.amendment",
                code="AMENDMENT_OUT_OF_RANGE",
                message=f"meta.amendment={amendment} is outside the expected range 1-999."
            ))

    amendment_date = meta.get("amendment_date")
    if amendment_date is not None:
        if not isinstance(amendment_date, str):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field="meta.amendment_date",
                code="INVALID_AMENDMENT_DATE",
                message="meta.amendment_date must be a string."
            ))
        else:
            try:
                date.fromisoformat(amendment_date)
            except ValueError:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field="meta.amendment_date",
                    code="INVALID_AMENDMENT_DATE",
                    message=f"meta.amendment_date='{amendment_date}' is not a valid ISO 8601 date."
                ))
    return errors


def validate_source(registry: Dict) -> List[ValidationError]:
    """Validate source section."""
    errors: List[ValidationError] = []
    source = registry.get("source", {})

    # Amendment is a reasonable number
    amendment = source.get("last_amendment_applied")
    if amendment is not None:
        if not isinstance(amendment, int) or amendment < 1 or amendment > 500:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field="source.last_amendment_applied",
                code="INVALID_AMENDMENT",
                message=f"Amendment number {amendment} is out of expected range (1–500)."
            ))

    # Amendment date is consistent
    amd_date = source.get("last_amendment_date", "")
    if amd_date:
        try:
            date.fromisoformat(amd_date)
        except ValueError:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field="source.last_amendment_date",
                code="INVALID_DATE",
                message=f"Amendment date '{amd_date}' is not valid ISO 8601."
            ))

    # Verification date is not ancient
    verified = source.get("last_verified", "")
    if verified:
        try:
            verified_date = date.fromisoformat(verified)
            days_since = (datetime.now(timezone.utc).date() - verified_date).days  # UTC, matching the freshness checks
            if days_since > 365:
                errors.append(ValidationError(
                    severity="warning",
                    category="integrity",
                    field="source.last_verified",
                    code="STALE_VERIFICATION",
                    message=f"Last verified {days_since} days ago. Consider re-verifying.",
                    suggestion="Re-verify against SWIFT table and central bank sources."
                ))
        except ValueError:
            pass  # Already caught elsewhere

    return errors


# ---------------------------------------------------------------------------
# Currency data integrity
# ---------------------------------------------------------------------------

def validate_active_currencies(active: List[Dict]) -> List[ValidationError]:
    """Validate the active currencies array."""
    errors: List[ValidationError] = []

    # NOTE: active-count plausibility (previously a flat "< 50 is an error"
    # check here) now lives in validate_statistics() as two graduated
    # thresholds (WARN_ACTIVE_CURRENCIES, MIN_ACTIVE_CURRENCIES), with
    # --allow-partial support for intentional partial releases. See issue #9.

    for i, currency in enumerate(active):
        code = currency.get("code", f"[index {i}]")
        prefix = f"currencies.active[{i}] ({code})"
        # v2.0.0 B (ADR 0018 decision 1, ADR 0003 Amendment 1): List One's X-codes are active but belong to no country,
        # and List One states no minor unit (but XAD's), central bank or independence for them: those are [] or null.
        # A circulating, indexation or settlement code (a currency of some country) may not have any of them missing.
        countryless = currency.get("classification") not in CURRENCY_CLASSIFICATIONS
        for field in ("minor_units", "central_bank", "is_independent"):
            if currency.get(field, 0) is None and not countryless:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.{field}",
                    code="NULL_ON_A_CURRENCY",
                    message=f"{code} is {currency.get('classification')!r} but its {field} is null; only List One's "
                            f"X-codes and funds may leave it unstated (ADR 0018 decision 1)."
                ))

        # Check required fields exist
        for field in ["code", "numeric", "name", "minor_units", "symbol", "entity", "central_bank", "countries", "is_independent"]:
            if field not in currency:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.{field}",
                    code="MISSING_REQUIRED_FIELD",
                    message=f"Required field '{field}' is missing for {code}."
                ))

        # Code is 3 uppercase letters
        if not currency.get("code", "").isupper() or len(currency.get("code", "")) != 3:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.code",
                code="INVALID_CODE_FORMAT",
                message=f"Currency code '{currency.get('code', '')}' must be exactly 3 uppercase letters."
            ))

        # Numeric code is 3 digits and matches code
        numeric = currency.get("numeric", "")
        if not numeric.isdigit() or len(numeric) != 3:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.numeric",
                code="INVALID_NUMERIC_FORMAT",
                message=f"Numeric code '{numeric}' must be exactly 3 digits (as string)."
            ))

        # Minor units in range
        mu = currency.get("minor_units")
        if isinstance(mu, int):
            if mu < 0 or mu > MAX_MINOR_UNITS:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.minor_units",
                    code="MINOR_UNITS_OUT_OF_RANGE",
                    message=f"minor_units={mu} is outside valid range [0, {MAX_MINOR_UNITS}]."
                ))
            # Check three-decimal currencies
            if mu == 3 and code not in THREE_DECIMAL_CURRENCIES:
                errors.append(ValidationError(
                    severity="warning",
                    category="business_logic",
                    field=f"{prefix}.minor_units",
                    code="UNEXPECTED_3_DECIMAL",
                    message=f"{code} has minor_units=3. This is unusual — verify against central bank spec.",
                    suggestion=f"Known 3-decimal currencies: {', '.join(sorted(THREE_DECIMAL_CURRENCIES))}."
                ))
            if code in THREE_DECIMAL_CURRENCIES and mu != 3:
                errors.append(ValidationError(
                    severity="error",
                    category="business_logic",
                    field=f"{prefix}.minor_units",
                    code="EXPECTED_3_DECIMAL",
                    message=f"{code} is known to have 3 minor units, but minor_units={mu}.",
                    suggestion="Verify against ISO 4217 and central bank specification."
                ))
            # Check known market conventions
            if code in KNOWN_MARKET_CONVENTIONS:
                iso_mu, market_mu, explanation = KNOWN_MARKET_CONVENTIONS[code]
                if mu == iso_mu and iso_mu != market_mu:
                    # ISO value is correct but differs from market — check for note
                    note = currency.get("note", "")
                    if not note:
                        errors.append(ValidationError(
                            severity="warning",
                            category="business_logic",
                            field=f"{prefix}.minor_units",
                            code="MISSING_MARKET_CONVENTION_NOTE",
                            message=f"{code}: {explanation}. Consider adding a 'note' field explaining this.",
                            suggestion=f"Add note: '{explanation}. This field follows the ISO standard. For display formatting, treat minor_units as {market_mu}.'"
                        ))

        # Peg consistency
        pegged_to = currency.get("pegged_to")
        is_independent = currency.get("is_independent")

        if pegged_to is not None and is_independent is True:
            errors.append(ValidationError(
                severity="error",
                category="business_logic",
                field=f"{prefix}.is_independent",
                code="PEGGED_BUT_INDEPENDENT",
                message=f"{code} is pegged to '{pegged_to}' but is_independent=true.",
                suggestion="Set is_independent=false for pegged currencies."
            ))
        if pegged_to is None and is_independent is False:
            errors.append(ValidationError(
                severity="error",
                category="business_logic",
                field=f"{prefix}.is_independent",
                code="FLOATING_BUT_NOT_INDEPENDENT",
                message=f"{code} has no peg but is_independent=false.",
                suggestion="Set is_independent=true for non-pegged currencies or specify pegged_to."
            ))

        # Peg fields completeness
        if pegged_to is not None:
            for peg_field in ["pegged_since", "peg_band_pct"]:
                if peg_field not in currency:
                    errors.append(ValidationError(
                        severity="error",
                        category="integrity",
                        field=f"{prefix}.{peg_field}",
                        code="MISSING_PEG_FIELD",
                        message=f"{code} is pegged but missing '{peg_field}' field."
                    ))

        # peg_type consistency — peg_type tells consumers how to interpret
        # pegged_to (parseable ISO code vs. free-text description). Without
        # this check, a currency could be pegged with no peg_type (leaving
        # consumers to guess), or peg_type could disagree with the actual
        # shape of pegged_to (e.g. peg_type="single" but pegged_to is a
        # basket description, or vice versa).
        peg_type = currency.get("peg_type")
        single_code_pattern = re.compile(r"^[A-Z]{3}$")

        if pegged_to is not None and peg_type is None:
            errors.append(ValidationError(
                severity="error",
                category="business_logic",
                field=f"{prefix}.peg_type",
                code="MISSING_PEG_TYPE",
                message=f"{code} is pegged to '{pegged_to}' but has no 'peg_type'.",
                suggestion="Set peg_type to 'single', 'basket', or 'undisclosed'."
            ))
        elif pegged_to is None and peg_type is not None:
            errors.append(ValidationError(
                severity="error",
                category="business_logic",
                field=f"{prefix}.peg_type",
                code="PEG_TYPE_WITHOUT_PEG",
                message=f"{code} has peg_type='{peg_type}' but pegged_to is null.",
                suggestion="Remove peg_type, or set pegged_to to describe the peg."
            ))
        elif peg_type is not None:
            if peg_type not in ("single", "basket", "undisclosed"):
                errors.append(ValidationError(
                    severity="error",
                    category="business_logic",
                    field=f"{prefix}.peg_type",
                    code="INVALID_PEG_TYPE",
                    message=f"{code} has peg_type='{peg_type}', not one of 'single', 'basket', 'undisclosed'."
                ))
            elif peg_type == "single" and not single_code_pattern.match(pegged_to):
                errors.append(ValidationError(
                    severity="error",
                    category="business_logic",
                    field=f"{prefix}.pegged_to",
                    code="PEG_TYPE_MISMATCH",
                    message=f"{code} has peg_type='single' but pegged_to='{pegged_to}' is not a bare 3-letter code.",
                    suggestion="Use peg_type='basket' or 'undisclosed' for free-text pegged_to values."
                ))
            elif peg_type in ("basket", "undisclosed") and single_code_pattern.match(pegged_to):
                errors.append(ValidationError(
                    severity="warning",
                    category="business_logic",
                    field=f"{prefix}.pegged_to",
                    code="PEG_TYPE_MISMATCH",
                    message=f"{code} has peg_type='{peg_type}' but pegged_to='{pegged_to}' looks like a bare currency code.",
                    suggestion="If this is really a single-currency peg, use peg_type='single' instead."
                ))

        # Countries validation
        countries = currency.get("countries", [])
        if not countries and not countryless:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.countries",
                code="NO_COUNTRIES",
                message=f"{code} has no countries listed. At minimum, the issuing entity must be present."
            ))

        # Must have at least one issuing country
        has_issuer = any(c.get("relationship") == "issuing" for c in countries)
        if not has_issuer and countries:
            errors.append(ValidationError(
                severity="error",
                category="business_logic",
                field=f"{prefix}.countries",
                code="NO_ISSUER",
                message=f"{code} has no country with relationship='issuing'.",
                suggestion="At least one country must be marked as the issuing authority."
            ))

        # Country codes and relationships
        for j, country in enumerate(countries):
            cprefix = f"{prefix}.countries[{j}]"
            country_code = country.get("code", "")

            # Country code format
            if not country_code.isupper() or len(country_code) != 2:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{cprefix}.code",
                    code="INVALID_COUNTRY_CODE",
                    message=f"Country code '{country_code}' must be exactly 2 uppercase letters (ISO 3166-1 alpha-2)."
                ))

            # Relationship type
            relationship = country.get("relationship", "")
            if relationship not in VALID_RELATIONSHIPS:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{cprefix}.relationship",
                    code="INVALID_RELATIONSHIP",
                    message=f"Relationship '{relationship}' is not valid. Must be one of: {', '.join(sorted(VALID_RELATIONSHIPS))}."
                ))

            # Name present
            if not country.get("name", "").strip():
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{cprefix}.name",
                    code="MISSING_COUNTRY_NAME",
                    message=f"Country name is empty for code '{country_code}'."
                ))

        # Symbol: null where no source states one (v2.0.0 B, ADR 0018); "" is refused by the schema. A currency of some
        # country without one is worth a look; an X-code without one is expected.
        symbol = currency.get("symbol")
        if symbol is None and not countryless:
            errors.append(ValidationError(
                severity="warning",
                category="business_logic",
                field=f"{prefix}.symbol",
                code="EMPTY_SYMBOL",
                message=f"{code} has no symbol. Is there really no display symbol?",
                suggestion="Set the symbol its source states; leave it null only when no source states one."
            ))

        # Entity should not be empty
        entity = currency.get("entity", "")
        if not entity.strip():
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.entity",
                code="EMPTY_ENTITY",
                message=f"{code} has an empty entity field."
            ))

        # Central bank should not be empty (null is handled above: X-codes only)
        central_bank = currency.get("central_bank", "")
        if central_bank is not None and not central_bank.strip():
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.central_bank",
                code="EMPTY_CENTRAL_BANK",
                message=f"{code} has an empty central_bank field."
            ))

    return errors


def validate_withdrawn_currencies(withdrawn: List[Dict]) -> List[ValidationError]:
    """Validate the withdrawn currencies array."""
    errors: List[ValidationError] = []

    for i, currency in enumerate(withdrawn):
        code = currency.get("code", f"[index {i}]")
        prefix = f"currencies.withdrawn[{i}] ({code})"

        # Required fields
        for field in ["code", "numeric", "name", "minor_units", "replaced_by", "conversion_rate"]:
            if field not in currency:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.{field}",
                    code="MISSING_REQUIRED_FIELD",
                    message=f"Required field '{field}' is missing for withdrawn currency {code}."
                ))

        # Conversion rate is positive
        rate = currency.get("conversion_rate")
        if isinstance(rate, (int, float)):
            if rate <= 0:
                errors.append(ValidationError(
                    severity="error",
                    category="business_logic",
                    field=f"{prefix}.conversion_rate",
                    code="INVALID_CONVERSION_RATE",
                    message=f"Conversion rate for {code} is {rate}. Must be positive.",
                    suggestion="Conversion rate is units of this currency per 1 unit of replacement."
                ))

        # The last legal-tender day is in the past (2.0.0: checked on legal_tender_end itself; its alias withdrawn_date,
        # which this check read until then, is removed)
        lte = currency.get("legal_tender_end") or ""
        if lte:
            try:
                end_day = date.fromisoformat(lte)
                if end_day > datetime.now(timezone.utc).date():  # UTC, matching the freshness checks
                    errors.append(ValidationError(
                        severity="warning",
                        category="integrity",
                        field=f"{prefix}.legal_tender_end",
                        code="FUTURE_WITHDRAWAL_DATE",
                        message=f"Last legal-tender day '{lte}' for {code} is in the future."
                    ))
            except ValueError:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.legal_tender_end",
                    code="INVALID_DATE",
                    message=f"Last legal-tender day '{lte}' for {code} is not valid ISO 8601."
                ))

        # Code format
        if not currency.get("code", "").isupper() or len(currency.get("code", "")) not in [3, 7]:
            errors.append(ValidationError(
                severity="warning",
                category="integrity",
                field=f"{prefix}.code",
                code="UNUSUAL_CODE_LENGTH",
                message=f"Withdrawn code '{currency.get('code', '')}' has unusual length.",
                suggestion="ISO codes are typically 3 letters. Special cases like 'MXN_OLD' should have a note."
            ))

    return errors


def validate_historical_non_iso(historical: List[Dict]) -> List[ValidationError]:
    """v2.0.0 (ADR 0018): the top-level historical_non_iso list, codes ISO never listed in List Three.

    The schema checks each record's shape. This checks what JSON Schema cannot: a unique code, no ISO claim (no
    iso_withdrawn, no source_url, no iso.org URL anywhere in the record), and `synthetic` iff `iso_equivalent`.
    """
    errors: List[ValidationError] = []
    seen: Dict[str, int] = {}
    for i, rec in enumerate(historical):
        code = rec.get("code", f"[index {i}]")
        prefix = f"historical_non_iso[{i}] ({code})"
        if code in seen:
            errors.append(ValidationError(
                severity="error", category="integrity", field=prefix, code="DUPLICATE_HISTORICAL_CODE",
                message=f"Duplicate historical_non_iso code '{code}' at indices {seen[code]} and {i}."))
        seen[code] = i
        for claim in ("iso_withdrawn", "iso_entries", "source_url"):
            if claim in rec:
                errors.append(ValidationError(
                    severity="error", category="integrity", field=f"{prefix}.{claim}", code="HISTORICAL_ISO_CLAIM",
                    message=f"{code} is in historical_non_iso but carries '{claim}', an ISO claim (ADR 0018).",
                    suggestion="A code List Three lists belongs in currencies.withdrawn."))
        if "iso.org" in json.dumps(rec):
            errors.append(ValidationError(
                severity="error", category="integrity", field=prefix, code="HISTORICAL_ISO_URL",
                message=f"{code} is in historical_non_iso but cites iso.org, which does not list it (ADR 0018)."))
        if bool(rec.get("synthetic")) != (rec.get("iso_equivalent") is not None):
            errors.append(ValidationError(
                severity="error", category="integrity", field=f"{prefix}.iso_equivalent",
                code="SYNTHETIC_WITHOUT_EQUIVALENT",
                message=f"{code}: synthetic={rec.get('synthetic')!r} but iso_equivalent={rec.get('iso_equivalent')!r}; "
                        "a synthetic identifier names the ISO code it stands for, and only it does (ADR 0001)."))
    return errors


# Phrases that count as a valid "this is not an ISO 4217 code" disclaimer.
# Not an exhaustive NLP check — a literal substring match — so keep this list
# in sync with whatever phrasing is actually used in iso4217.json. This exists
# because "not an iso" alone missed "Not an official ISO 4217 code" (CNH's
# actual wording), silently producing a false-positive warning.
_NON_ISO_DISCLAIMER_PHRASES = (
    "not an iso",
    "not an official iso",
    "not a currency",
)


def source_fields(record: Dict) -> List[str]:
    """The source fields a record carries: every key ending in `_source` (2.0.0: legal_tender_end_source,
    minor_units_source, and numeric_source where List Three gives no numeric). 2.0.0 C3 (ADR 0018, amendment of
    2026-12-15): conversion_rate_source counts only where conversion_rate is set; a null rate has nothing to source."""
    return sorted(k for k in record if k.endswith("_source")
                  and not (k == "conversion_rate_source" and record.get("conversion_rate") is None))


# EUR-Lex addresses of a regulation: ELI (eli/reg/YYYY/N/oj) or CELEX (3YYYYRNNNN).
_ELI = re.compile(r"^https?://(?:eur-lex\.europa\.eu|data\.europa\.eu)/eli/reg/(\d{4})/(\d+)/oj/?$")
_CELEX = re.compile(r"^https?://eur-lex\.europa\.eu/.*CELEX(?::|%3A)3(\d{4})R(\d{4})(?:\D|$)")


def _regulation(url: str) -> Optional[Tuple[int, int]]:
    """(year, number) of the EU regulation a EUR-Lex ELI or CELEX URL names, else None."""
    m = _ELI.match(url) or _CELEX.match(url)
    return (int(m.group(1)), int(m.group(2))) if m else None


def _names_regulation(note: str, year: int, number: int) -> bool:
    """True if the note names regulation `number` of `year` as the Official Journal writes it: "No 2866/98",
    "No 694/2008", or, from 2015, "2022/1208"."""
    forms = (rf"\bNo {number}/{year % 100:02d}\b", rf"\bNo {number}/{year}\b", rf"\b{year}/{number}\b")
    return any(re.search(f, note) for f in forms)


_NOT_APPLICABLE_PASSAGE = re.compile(r"Not legal tender \(2\.0\.0 C\d+\): ")


def validate_legal_tender_applicable(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 C4 (owner decision A, ADR 0018 amendment of 2026-12-15). On withdrawn and historical_non_iso records:
      - legal_tender_applicable false: legal_tender_end null (LEGAL_TENDER_DAY_NOT_APPLICABLE), legal_tender_end_source
        set to the text that shows what the code is (LEGAL_TENDER_NOT_APPLICABLE_UNSOURCED), quoted in the note under a
        dated "Not legal tender (2.0.0 C4):" passage (LEGAL_TENDER_NOT_APPLICABLE_NOT_QUOTED). Its source is then set,
        so validate_recheck_date counts legal tender as sourced; the record's other source fields count as before.
      - legal_tender_applicable true: a source with no day is "not applicable" written the wrong way
        (LEGAL_TENDER_SOURCE_WITHOUT_DAY); otherwise the C2/C3 rules are unchanged. 2.0.0 C6 (decision D2): the one
        exception is succession "renaming", whose source is the text that shows the renaming (validate_succession).
    """
    errors: List[ValidationError] = []
    sections = (("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", [])))
    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict) or "legal_tender_applicable" not in rec:
                continue
            code = rec.get("code", f"[index {i}]")
            field = f"{section}[{i}] ({code}).legal_tender_applicable"
            applicable = rec.get("legal_tender_applicable")
            day, src = rec.get("legal_tender_end"), rec.get("legal_tender_end_source")
            def err(c: str, msg: str) -> None:
                errors.append(ValidationError(severity="error", category="integrity", field=field, code=c,
                                              message=f"{code}: {msg} (ADR 0018, amendment of 2026-12-15, decision A)."))
            if applicable is False:
                if day is not None:
                    err("LEGAL_TENDER_DAY_NOT_APPLICABLE",
                        f"legal_tender_applicable is false but legal_tender_end is {day}; a code that was never notes or "
                        f"coins has no last legal-tender day")
                if src is None:
                    err("LEGAL_TENDER_NOT_APPLICABLE_UNSOURCED",
                        "legal_tender_applicable is false but legal_tender_end_source is null; it must be the text that "
                        "shows what the code is")
                if not _NOT_APPLICABLE_PASSAGE.search(rec.get("note") or ""):
                    err("LEGAL_TENDER_NOT_APPLICABLE_NOT_QUOTED",
                        "legal_tender_applicable is false but the note has no dated \"Not legal tender (2.0.0 C4):\" "
                        "passage quoting that text")
            elif applicable is True and day is None and src is not None and rec.get("succession") != "renaming":
                err("LEGAL_TENDER_SOURCE_WITHOUT_DAY",
                    f"legal_tender_end is null but legal_tender_end_source is {src}; null means not sourced yet, so its "
                    f"source is null too (a code that was never cash is legal_tender_applicable false)")
    return errors


_SIX_HOST = re.compile(r"^https?://(?:www\.)?six-group\.com/")
_SIX_QUOTES_PASSAGE = re.compile(r"Issuer's text, as SIX quotes it \(2\.0\.0 C\d+\): ")
_SIX_HOSTS_PASSAGE = re.compile(r"Issuer's text, as SIX hosts it \(2\.0\.0 C\d+\): ")


def validate_six_legal_tender_day(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 C6 (owner decision D1, ADR 0018 amendment of 2026-12-21). On withdrawn and historical_non_iso records:
      - a legal_tender_end whose source is a SIX amendment (six-group.com, under /amendments/) needs a dated
        "Issuer's text, as SIX quotes it (2.0.0 C6):" passage quoting the issuer's text in quotation marks
        (SIX_DAY_NOT_ISSUER_QUOTED): a SIX paraphrase does not source a day;
      - a legal_tender_end whose source is another six-group.com document (one SIX only hosts) needs a dated
        "Issuer's text, as SIX hosts it (2.0.0 C6):" passage saying whose text it is (SIX_HOSTED_TEXT_NOT_NAMED);
      - the other way: either passage in a note whose day is null or not sourced on six-group.com
        (ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY).
    """
    errors: List[ValidationError] = []
    sections = (("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", [])))
    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict):
                continue
            code = rec.get("code", f"[index {i}]")
            field = f"{section}[{i}] ({code}).legal_tender_end_source"
            day, src = rec.get("legal_tender_end"), rec.get("legal_tender_end_source")
            note = rec.get("note") or ""
            quotes, hosts = _SIX_QUOTES_PASSAGE.search(note), _SIX_HOSTS_PASSAGE.search(note)
            six = day is not None and isinstance(src, str) and bool(_SIX_HOST.match(src))
            def err(c: str, msg: str) -> None:
                errors.append(ValidationError(severity="error", category="integrity", field=field, code=c,
                                              message=f"{code}: {msg} (ADR 0018, amendment of 2026-12-21, decision D1)."))
            if six and "/amendments/" in src:
                if not quotes or '"' not in note[quotes.end():]:
                    err("SIX_DAY_NOT_ISSUER_QUOTED",
                        f"legal_tender_end {day} is sourced on SIX amendment {src}, but the note has no dated "
                        f"\"Issuer's text, as SIX quotes it (2.0.0 C6):\" passage quoting the issuer's text; a SIX "
                        f"paraphrase does not source a day")
            elif six:
                if not hosts:
                    err("SIX_HOSTED_TEXT_NOT_NAMED",
                        f"legal_tender_end {day} is sourced on {src}, a document SIX hosts, but the note has no dated "
                        f"\"Issuer's text, as SIX hosts it (2.0.0 C6):\" passage saying whose text it is")
            if (quotes or hosts) and not six:
                err("ISSUER_TEXT_MARKER_WITHOUT_SIX_DAY",
                    "the note has an \"Issuer's text, as SIX ...\" passage but the record's day is null or not "
                    "sourced on six-group.com")
    return errors


_RENAMED_PASSAGE = re.compile(r"Renamed \(2\.0\.0 C\d+\): ")
SUCCESSION_VALUES = (None, "replacement", "renaming")


def validate_succession(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 C6 (owner decision D2, ADR 0018 amendment of 2026-12-21). On withdrawn and historical_non_iso records,
    `succession` is "replacement", "renaming" or null (SUCCESSION_INVALID):
      - "renaming" (the same currency under a new code, no exchange of notes and coins): replaced_by set
        (RENAMING_WITHOUT_SUCCESSOR), conversion_rate 1 (RENAMING_RATE_NOT_ONE) with a conversion_rate_source
        (RENAMING_RATE_UNSOURCED), legal_tender_end null (RENAMING_WITH_DAY), legal_tender_end_source set to the text
        that shows the renaming (RENAMING_UNSOURCED), quoted in the note under a dated "Renamed (2.0.0 C6):" passage
        (RENAMING_NOT_QUOTED); and legal_tender_applicable true (RENAMING_NOT_APPLICABLE: a funds code that was renamed
        needs a rule first). validate_legal_tender_applicable lets a renaming carry a source without a day, and
        validate_recheck_date counts its legal tender as sourced.
      - the other way: a "Renamed (" passage on a record that is not "renaming" (RENAMED_PASSAGE_WITHOUT_RENAMING).
      - "replacement" (a change of monetary unit at a quoted ratio, the old notes exchanged or carried on at the new
        value; ADR 0018, amendment of 2026-12-22): replaced_by set
        (REPLACEMENT_WITHOUT_SUCCESSOR) and a conversion_rate_source, the quoted text that fixes the ratio
        (REPLACEMENT_UNSOURCED). Null is the default: "not established".
    """
    errors: List[ValidationError] = []
    sections = (("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", [])))
    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict) or "succession" not in rec:
                continue
            code = rec.get("code", f"[index {i}]")
            field = f"{section}[{i}] ({code}).succession"
            kind = rec.get("succession")
            note = rec.get("note") or ""
            def err(c: str, msg: str) -> None:
                errors.append(ValidationError(severity="error", category="integrity", field=field, code=c,
                                              message=f"{code}: {msg} (ADR 0018, amendment of 2026-12-21, decision D2)."))
            if kind not in SUCCESSION_VALUES:
                err("SUCCESSION_INVALID", f"succession is {kind!r}; it is \"replacement\", \"renaming\" or null")
                continue
            if kind == "renaming":
                if rec.get("replaced_by") is None:
                    err("RENAMING_WITHOUT_SUCCESSOR", "a renaming names the new code in replaced_by")
                rate = rec.get("conversion_rate")
                if isinstance(rate, bool) or rate != 1:
                    err("RENAMING_RATE_NOT_ONE", f"a renaming has conversion_rate 1, not {rate!r}")
                if rec.get("conversion_rate_source") is None:
                    err("RENAMING_RATE_UNSOURCED", "a renaming's rate of 1 needs its conversion_rate_source")
                if rec.get("legal_tender_end") is not None:
                    err("RENAMING_WITH_DAY", f"a renaming has no last legal-tender day, not {rec.get('legal_tender_end')}")
                if rec.get("legal_tender_end_source") is None:
                    err("RENAMING_UNSOURCED", "legal_tender_end_source must be the text that shows the renaming")
                if not _RENAMED_PASSAGE.search(note):
                    err("RENAMING_NOT_QUOTED", "the note has no dated \"Renamed (2.0.0 C6):\" passage quoting that text")
                if rec.get("legal_tender_applicable") is False:
                    err("RENAMING_NOT_APPLICABLE", "a renamed code that was never notes or coins needs a rule first")
            elif _RENAMED_PASSAGE.search(note):
                err("RENAMED_PASSAGE_WITHOUT_RENAMING",
                    f"the note has a \"Renamed (\" passage but succession is {kind!r}")
            if kind == "replacement":
                if rec.get("replaced_by") is None:
                    err("REPLACEMENT_WITHOUT_SUCCESSOR", "a replacement names its successor in replaced_by")
                if rec.get("conversion_rate_source") is None:
                    err("REPLACEMENT_UNSOURCED", "\"replacement\" is set only where the note quotes the text that fixes "
                        "the ratio (conversion_rate_source); not established is null")
    return errors


def validate_conversion_rate_source(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 C3 (owner decision P4, ADR 0018 amendment of 2026-12-15). On withdrawn and historical_non_iso records:
      1. conversion_rate null -> conversion_rate_source null (CONVERSION_RATE_SOURCE_WITHOUT_RATE);
      2. a set rate with a null source is unsourced: validate_recheck_date requires a recheck_date (source_fields);
      3. a set source is a text the note quotes (CONVERSION_RATE_SOURCE_NOT_QUOTED): a EUR-Lex ELI or CELEX URL
         whose regulation the note names, or a URL the record already cites for a quoted document (source_url,
         legal_tender_end_source, minor_units_source, numeric_source), or, failing both, a note with a dated
         "Conversion rate (" passage that quotes the text (a note may carry no URL: NOTE_CONTAINS_URL); and the note
         speaks of the rate. The last branch checks that a passage exists, not which document it names.
    The repository had no such check for legal_tender_end_source; this one is new.
    """
    errors: List[ValidationError] = []
    sections = (("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", [])))
    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict) or "conversion_rate_source" not in rec:
                continue
            code = rec.get("code", f"[index {i}]")
            field = f"{section}[{i}] ({code}).conversion_rate_source"
            rate, src = rec.get("conversion_rate"), rec.get("conversion_rate_source")
            if src is None:
                continue
            if rate is None:
                errors.append(ValidationError(
                    severity="error", category="integrity", field=field, code="CONVERSION_RATE_SOURCE_WITHOUT_RATE",
                    message=f"{code} has conversion_rate null but conversion_rate_source {src}; a null rate has a null "
                            f"source (ADR 0018, 2026-12-15)."))
                continue
            note = rec.get("note") or ""
            reg = _regulation(src) if isinstance(src, str) else None
            cited = {rec.get(k) for k in ("source_url", "legal_tender_end_source", "minor_units_source", "numeric_source")}
            if reg is not None:
                quoted = _names_regulation(note, *reg)
                why = f"the note does not name Regulation {reg[1]}/{reg[0]}"
            else:
                quoted = isinstance(src, str) and (src in cited or "Conversion rate (" in note)
                why = ("it is not a EUR-Lex regulation or a URL the record cites for a quoted document, and the note "
                       "has no dated \"Conversion rate (\" passage")
            if quoted and "rate" not in note.lower():
                quoted, why = False, "the note says nothing of the rate"
            if not quoted:
                errors.append(ValidationError(
                    severity="error", category="integrity", field=field, code="CONVERSION_RATE_SOURCE_NOT_QUOTED",
                    message=f"{code}: conversion_rate_source {src} is not a text the note quotes: {why} "
                            f"(ADR 0018, 2026-12-15)."))
    return errors


def validate_recheck_date(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 C2 (owner decision P1, ADR 0018 amendment of 2026-12-13): `recheck_date` means "at least one source field of
    this record is still null". Both ways: a record with a recheck_date has a null source field, and a record whose
    source fields are all set has recheck_date null. Applies to withdrawn and historical_non_iso records.
    """
    errors: List[ValidationError] = []
    sections = (("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", [])))
    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict) or "recheck_date" not in rec:
                continue
            code = rec.get("code", f"[index {i}]")
            unsourced = [k for k in source_fields(rec) if rec.get(k) is None]
            when = rec.get("recheck_date")
            if when is not None and not unsourced:
                errors.append(ValidationError(
                    severity="error", category="integrity", field=f"{section}[{i}] ({code}).recheck_date",
                    code="RECHECK_WITHOUT_NULL_SOURCE",
                    message=(f"{code} has recheck_date {when}, but every source field is set "
                             f"({', '.join(source_fields(rec))}); recheck_date must be null (ADR 0018, 2026-12-13).")))
            elif when is None and unsourced:
                errors.append(ValidationError(
                    severity="error", category="integrity", field=f"{section}[{i}] ({code}).recheck_date",
                    code="NULL_SOURCE_WITHOUT_RECHECK",
                    message=(f"{code} has recheck_date null, but {', '.join(unsourced)} "
                             f"{'is' if len(unsourced) == 1 else 'are'} null; set a recheck date (ADR 0018, 2026-12-13).")))
    return errors


# 2.0.0 R1 (owner decision D1, ADR 0018 amendment of 2026-12-24): the reason a record keeps a recheck_date.
RECHECK_CATEGORIES = {"retry-source": "2027-06-30", "mirror-only": "2027-06-30",
                      "two-readings": "2028-06-30", "no-text-found": "2028-06-30"}
# 2.0.3 D1 (owner decision D2, ADR 0018 amendment "recheck after retry"): a passage written by a session after 2.0.0
# records a re-check with a dated attempt in docs/sourcing-log.md; retry-source and mirror-only then wait until
# 2027-12-31. A passage tagged 2.0.0 keeps the R1 table above.
RECHECK_CATEGORIES_AFTER_RETRY = {"retry-source": "2027-12-31", "mirror-only": "2027-12-31", "two-readings": "2028-06-30",
                                  "no-text-found": "2028-06-30"}
_RECHECK_PASSAGE = re.compile(r"Recheck \((\d+\.\d+\.\d+ [A-Z]+\d+)\): ([a-z-]+(?:, [a-z-]+)*)\.")


def recheck_table(tag: str) -> Dict[str, str]:
    """The date table a "Recheck (<version> <session>):" passage answers to: 2.0.0's R1 table, or after-retry."""
    return RECHECK_CATEGORIES if tag.split(" ", 1)[0] == "2.0.0" else RECHECK_CATEGORIES_AFTER_RETRY


def validate_recheck_reason(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 R1 (owner decision D1, ADR 0018 amendment of 2026-12-24): a record with a recheck_date carries exactly one
    note passage "Recheck (2.0.0 R1): <category>[, <category>...]." naming what blocks it; recheck_date is the earliest
    date of those categories; a record with recheck_date null carries no such passage.
    2.0.3 D1 (owner decision D2, ADR 0018 amendment "recheck after retry"): the dates come from the passage's own tag:
    a 2.0.0 passage answers to RECHECK_CATEGORIES (retry-source and mirror-only 2027-06-30), a later one, written after
    a dated attempt, to RECHECK_CATEGORIES_AFTER_RETRY (retry-source and mirror-only 2027-12-31). Both have the same
    four categories and the same 2028-06-30 for two-readings and no-text-found.
    """
    errors: List[ValidationError] = []
    sections = (("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", [])))

    def err(section, i, code, kind, message):
        errors.append(ValidationError(severity="error", category="integrity",
                                      field=f"{section}[{i}] ({code}).note", code=kind,
                                      message=message + " (ADR 0018, amendment of 2026-12-24)."))

    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict) or "recheck_date" not in rec:
                continue
            code = rec.get("code", f"[index {i}]")
            note = rec.get("note") or ""
            when = rec.get("recheck_date")
            found = _RECHECK_PASSAGE.findall(note)
            if note.count("Recheck (") != len(found):
                err(section, i, code, "RECHECK_REASON_MALFORMED",
                    f"{code}'s note has a \"Recheck (\" passage not of the form "
                    f"\"Recheck (2.0.0 R1): <category>[, <category>...].\"")
                continue
            if when is None:
                if found:
                    err(section, i, code, "RECHECK_REASON_WITHOUT_DATE",
                        f"{code} has recheck_date null but its note gives a recheck reason")
                continue
            if not found:
                err(section, i, code, "RECHECK_REASON_MISSING",
                    f"{code} has recheck_date {when} but its note says not what blocks it")
                continue
            if len(found) > 1:
                err(section, i, code, "RECHECK_REASON_REPEATED", f"{code}'s note gives {len(found)} recheck reasons")
                continue
            cats = found[0][1].split(", ")
            bad = [c for c in cats if c not in RECHECK_CATEGORIES]
            if bad or len(set(cats)) != len(cats):
                err(section, i, code, "RECHECK_REASON_UNKNOWN",
                    f"{code}'s recheck reason names {', '.join(cats)}; each must be one of "
                    f"{', '.join(RECHECK_CATEGORIES)}, once")
                continue
            table = recheck_table(found[0][0])
            due = min(table[c] for c in cats)
            if when != due:
                err(section, i, code, "RECHECK_REASON_DATE",
                    f"{code} has recheck_date {when}, but its categories ({', '.join(cats)}) give {due} "
                    f"for a passage tagged {found[0][0]}")
    return errors


# 2.0.0 R2: a note never ships a to-do ("Nothing ships that says it is unchecked").
_NOTE_TODO = re.compile(r"\b(VERIFY|TODO|FIXME|TBD)\b")


def validate_note_todos(registry: Dict) -> List[ValidationError]:
    """
    2.0.0 R2: no note in any section (active, withdrawn, historical_non_iso, every non_iso group) contains the words
    VERIFY, TODO, FIXME or TBD (case-sensitive, whole word). A note says what a text shows or that no text was found; a
    to-do is neither (NOTE_HAS_TODO).
    """
    errors: List[ValidationError] = []
    sections = [("currencies.active", registry.get("currencies", {}).get("active", [])),
                ("currencies.withdrawn", registry.get("currencies", {}).get("withdrawn", [])),
                ("historical_non_iso", registry.get("historical_non_iso", []))]
    non_iso = registry.get("non_iso", {})
    if isinstance(non_iso, dict):
        sections += [(f"non_iso.{k}", v) for k, v in non_iso.items() if isinstance(v, list)]
    for section, records in sections:
        for i, rec in enumerate(records):
            if not isinstance(rec, dict):
                continue
            note = rec.get("note")
            if not isinstance(note, str):
                continue
            found = sorted(set(_NOTE_TODO.findall(note)))
            if found:
                code = rec.get("code", f"[index {i}]")
                errors.append(ValidationError(
                    severity="error", category="integrity", field=f"{section}[{i}] ({code}).note",
                    code="NOTE_HAS_TODO",
                    message=f"{code}'s note ships a to-do ({', '.join(found)}): check the field against a text and "
                            "quote it, or say that no text was found."))
    return errors


def _has_non_iso_disclaimer(note: str) -> bool:
    """True if `note` contains a recognized non-ISO-4217 disclaimer phrase."""
    lowered = note.lower()
    return any(phrase in lowered for phrase in _NON_ISO_DISCLAIMER_PHRASES)


def validate_non_iso(non_iso: Dict) -> List[ValidationError]:
    """Validate non-ISO currencies section."""
    errors: List[ValidationError] = []

    categories = ["cryptocurrencies", "stablecoins", "commodities", "special_purpose"]

    for category in categories:
        items = non_iso.get(category, [])
        for i, item in enumerate(items):
            code = item.get("code", f"[index {i}]")
            prefix = f"non_iso.{category}[{i}] ({code})"

            # Must have a type field
            item_type = item.get("type", "")
            if not item_type:
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.type",
                    code="MISSING_TYPE",
                    message=f"Non-ISO item {code} is missing 'type' field."
                ))

            # Must have note explaining non-ISO status — but ONLY for items that
            # actually are non-ISO. special_purpose is the one category that can
            # legitimately hold genuine ISO 4217 codes (XDR, XUA, XSU are all
            # real ISO fund/unit-of-account codes; they live in special_purpose
            # because they're not tradable currencies, not because they lack ISO
            # standing). cryptocurrencies, stablecoins, and commodities are never
            # ISO 4217 codes, so they keep the original text-based check.
            note = item.get("note", "")

            if category == "special_purpose":
                iso_status = item.get("iso_status")
                if iso_status is None:
                    # No ground-truth field to check against — schema validation
                    # will already flag this as missing a required field, but
                    # warn here too in case validate.py is ever run standalone
                    # against data that skipped schema validation.
                    errors.append(ValidationError(
                        severity="warning",
                        category="business_logic",
                        field=f"{prefix}.iso_status",
                        code="MISSING_ISO_STATUS",
                        message=f"special_purpose item {code} has no 'iso_status' field, so its ISO 4217 status can't be verified.",
                        suggestion="Set iso_status to 'iso_code', 'market_convention', or 'obsolete_iso'."
                    ))
                elif iso_status in ("market_convention", "obsolete_iso"):
                    if not _has_non_iso_disclaimer(note):
                        errors.append(ValidationError(
                            severity="warning",
                            category="business_logic",
                            field=f"{prefix}.note",
                            code="MISSING_NON_ISO_DISCLAIMER",
                            message=f"special_purpose item {code} has iso_status='{iso_status}' but its note doesn't clarify that it is not an ISO 4217 code.",
                            suggestion="Add note like: 'Not an ISO 4217 code. Included for [reason].'"
                        ))
                # iso_status == "iso_code": genuinely ISO-defined, no disclaimer needed.
            elif not _has_non_iso_disclaimer(note):
                errors.append(ValidationError(
                    severity="warning",
                    category="business_logic",
                    field=f"{prefix}.note",
                    code="MISSING_NON_ISO_DISCLAIMER",
                    message=f"Non-ISO item {code} should have a note clarifying it is not an ISO 4217 code.",
                    suggestion="Add note like: 'Not an ISO 4217 code. Included for [reason].'"
                ))

            # Stablecoin-specific checks
            if category == "stablecoins":
                if "pegged_to" not in item:
                    errors.append(ValidationError(
                        severity="error",
                        category="integrity",
                        field=f"{prefix}.pegged_to",
                        code="STABLECOIN_MISSING_PEG",
                        message=f"Stablecoin {code} is missing 'pegged_to' field."
                    ))
                if "peg_mechanism" not in item:
                    errors.append(ValidationError(
                        severity="error",
                        category="integrity",
                        field=f"{prefix}.peg_mechanism",
                        code="STABLECOIN_MISSING_MECHANISM",
                        message=f"Stablecoin {code} is missing 'peg_mechanism' field."
                    ))
                else:
                    mechanism = item.get("peg_mechanism", "")
                    if mechanism not in VALID_PEG_MECHANISMS:
                        errors.append(ValidationError(
                            severity="error",
                            category="integrity",
                            field=f"{prefix}.peg_mechanism",
                            code="INVALID_PEG_MECHANISM",
                            message=f"Peg mechanism '{mechanism}' is not valid. Must be one of: {', '.join(sorted(VALID_PEG_MECHANISMS))}."
                        ))

            # Commodity-specific checks
            if category == "commodities":
                if not item.get("code", "").startswith("X"):
                    errors.append(ValidationError(
                        severity="warning",
                        category="business_logic",
                        field=f"{prefix}.code",
                        code="COMMODITY_CODE_CONVENTION",
                        message=f"Commodity code '{code}' doesn't follow X-prefix convention (XAU, XAG, etc.)."
                    ))

    return errors


# ---------------------------------------------------------------------------
# Cross-reference validation (across all categories)
# ---------------------------------------------------------------------------

def validate_cross_references(registry: Dict) -> List[ValidationError]:
    """Validate references between different parts of the registry."""
    errors: List[ValidationError] = []

    active = registry.get("currencies", {}).get("active", [])
    withdrawn = registry.get("currencies", {}).get("withdrawn", [])
    non_iso = registry.get("non_iso", {})
    historical = registry.get("historical_non_iso", [])

    # Build sets of all codes
    active_codes: Dict[str, int] = {}
    for i, c in enumerate(active):
        code = c.get("code", "")
        if code in active_codes:
            errors.append(ValidationError(
                severity="error",
                category="cross_reference",
                field="currencies.active",
                code="DUPLICATE_ACTIVE_CODE",
                message=f"Duplicate active currency code '{code}' at indices {active_codes[code]} and {i}."
            ))
        active_codes[code] = i

    withdrawn_codes: Dict[str, int] = {}
    for i, c in enumerate(withdrawn):
        code = c.get("code", "")
        if code in withdrawn_codes:
            errors.append(ValidationError(
                severity="error",
                category="cross_reference",
                field="currencies.withdrawn",
                code="DUPLICATE_WITHDRAWN_CODE",
                message=f"Duplicate withdrawn currency code '{code}' at indices {withdrawn_codes[code]} and {i}."
            ))
        withdrawn_codes[code] = i

    # Active and withdrawn should not overlap
    overlap = set(active_codes.keys()) & set(withdrawn_codes.keys())
    if overlap:
        errors.append(ValidationError(
            severity="error",
            category="cross_reference",
            field="currencies",
            code="ACTIVE_WITHDRAWN_OVERLAP",
            message=f"Codes found in both active and withdrawn: {sorted(overlap)}.",
            suggestion="A currency cannot be both active and withdrawn. Check the codes."
        ))

    # Numeric code uniqueness. Unlike alphabetic codes, numeric codes CAN
    # legitimately repeat between active and withdrawn — ISO 4217 has
    # reused numeric codes after currency revaluations (e.g. MXN/MXN_OLD
    # both use 484). That reuse is allowed and only warned on. Within a
    # single category (active-only, withdrawn-only), a duplicate numeric
    # code is always a data error — two currently-circulating or two
    # historical currencies should never share one.
    active_numeric: Dict[str, List[str]] = {}
    for c in active:
        numeric = c.get("numeric")
        if numeric:
            active_numeric.setdefault(numeric, []).append(c.get("code", "?"))

    for numeric, codes in active_numeric.items():
        if len(codes) > 1:
            errors.append(ValidationError(
                severity="error",
                category="cross_reference",
                field="currencies.active[*].numeric",
                code="DUPLICATE_ACTIVE_NUMERIC",
                message=f"Numeric code '{numeric}' is used by multiple active currencies: {sorted(codes)}.",
                suggestion="Each active currency must have a unique numeric code."
            ))

    withdrawn_numeric: Dict[str, Dict[str, List[str]]] = {}
    for c in withdrawn:
        numeric = c.get("numeric")
        if numeric:
            entity = c.get("entity", "unknown")
            withdrawn_numeric.setdefault(numeric, {}).setdefault(entity, []).append(c.get("code", "?"))

    for numeric, entity_map in withdrawn_numeric.items():
        # Collect all codes across all entities for this numeric code
        all_codes = []
        for entity_codes in entity_map.values():
            all_codes.extend(entity_codes)

        if len(all_codes) > 1:
            if len(entity_map) > 1:
                # Different entities sharing a numeric code — genuine error
                entity_detail = "; ".join(
                    f"{entity}: {sorted(codes)}"
                    for entity, codes in sorted(entity_map.items())
                )
                errors.append(ValidationError(
                    severity="error",
                    category="cross_reference",
                    field="currencies.withdrawn[*].numeric",
                    code="DUPLICATE_WITHDRAWN_NUMERIC",
                    message=f"Numeric code '{numeric}' is used by multiple withdrawn currencies from different entities: {entity_detail}.",
                    suggestion="Each withdrawn currency must have a unique numeric code unless they are part of the same country's revaluation chain."
                ))
            else:
                # Same entity shares a numeric code — legitimate revaluation chain
                entity = list(entity_map.keys())[0]
                codes = sorted(all_codes)
                errors.append(ValidationError(
                    severity="warning",
                    category="cross_reference",
                    field="currencies.withdrawn[*].numeric",
                    code="REVALUATION_CHAIN_NUMERIC_REUSE",
                    message=f"Numeric code '{numeric}' is shared by {entity}'s revaluation chain: {codes}.",
                    suggestion="Legitimate historical reuse within a single country's currency revaluation sequence. No action needed."
                ))

    numeric_overlap = set(active_numeric.keys()) & set(withdrawn_numeric.keys())
    if numeric_overlap:
        affected = []
        for numeric in sorted(numeric_overlap):
            affected.append(f"{numeric} ({'/'.join(active_numeric[numeric])} active, {'/'.join(withdrawn_numeric[numeric])} withdrawn)")
        errors.append(ValidationError(
            severity="warning",
            category="cross_reference",
            field="currencies",
            code="NUMERIC_CODE_REUSE",
            message=f"Numeric code(s) shared between active and withdrawn currencies (historical reuse): {'; '.join(affected)}.",
            suggestion="Expected for legitimate historical reuse (e.g. MXN/MXN_OLD share 484). Verify each case is intentional, and never use numeric code as a unique key spanning active + withdrawn."
        ))

    # Non-ISO codes should not overlap with ISO codes
    all_iso_codes = set(active_codes.keys()) | set(withdrawn_codes.keys())
    non_iso_categories = ["cryptocurrencies", "stablecoins", "commodities", "special_purpose"]
    for category in non_iso_categories:
        for item in non_iso.get(category, []):
            code = item.get("code", "")
            if code in all_iso_codes:
                errors.append(ValidationError(
                    severity="error",
                    category="cross_reference",
                    field=f"non_iso.{category}",
                    code="NON_ISO_OVERLAPS_ISO",
                    message=f"Non-ISO code '{code}' in '{category}' conflicts with an ISO 4217 code.",
                    suggestion="Remove from non-ISO or verify it is genuinely not an ISO code."
                ))

    # Non-ISO codes should be unique across non-ISO categories
    non_iso_codes: Dict[str, List[str]] = {}
    for category in non_iso_categories:
        for item in non_iso.get(category, []):
            code = item.get("code", "")
            if code not in non_iso_codes:
                non_iso_codes[code] = []
            non_iso_codes[code].append(category)

    for code, cats in non_iso_codes.items():
        if len(cats) > 1:
            errors.append(ValidationError(
                severity="error",
                category="cross_reference",
                field="non_iso",
                code="DUPLICATE_NON_ISO_CODE",
                message=f"Non-ISO code '{code}' appears in multiple categories: {cats}.",
                suggestion="Each non-ISO code should appear in exactly one category."
            ))

    # Validate peg targets exist in active currencies.
    # Only meaningful for peg_type='single' — 'basket'/'undisclosed' pegs
    # have a free-text pegged_to that isn't a currency reference at all.
    for c in active:
        pegged_to = c.get("pegged_to")
        peg_type = c.get("peg_type")
        if pegged_to and peg_type == "single":
            if pegged_to not in active_codes:
                errors.append(ValidationError(
                    severity="error",
                    category="cross_reference",
                    field=f"currencies.active[{c.get('code', '?')}].pegged_to",
                    code="PEG_TARGET_NOT_FOUND",
                    message=f"{c.get('code', '?')} is pegged to '{pegged_to}' which is not an active currency.",
                    suggestion="Peg targets must be active ISO 4217 codes. Add the currency or fix the reference."
                ))

    # v2.0.0: a historical_non_iso code is in no other section (ADR 0018 moves it out of withdrawn).
    historical_codes = {h.get("code", "") for h in historical}
    for code in sorted(historical_codes & (set(active_codes) | set(withdrawn_codes) | set(non_iso_codes))):
        errors.append(ValidationError(
            severity="error",
            category="cross_reference",
            field="historical_non_iso",
            code="HISTORICAL_OVERLAPS_SECTION",
            message=f"historical_non_iso code '{code}' is also in another section.",
            suggestion="A code is either in ISO's lists (currencies), in non_iso, or in historical_non_iso."
        ))

    # Validate replaced_by targets exist (in active, withdrawn or, since v2.0.0, historical_non_iso)
    for c in list(withdrawn) + list(historical):
        replaced_by = c.get("replaced_by", "")
        if replaced_by:
            if replaced_by not in active_codes and replaced_by not in withdrawn_codes and replaced_by not in historical_codes:
                errors.append(ValidationError(
                    severity="warning",
                    category="cross_reference",
                    field=f"currencies.withdrawn[{c.get('code', '?')}].replaced_by",
                    code="REPLACEMENT_NOT_FOUND",
                    message=f"Withdrawn currency {c.get('code', '?')} replaced by '{replaced_by}' which is not in the registry.",
                    suggestion="Add the replacement currency or verify the code."
                ))

    # Validate stablecoin pegs target real currencies
    for item in non_iso.get("stablecoins", []):
        pegged_to = item.get("pegged_to", "")
        if pegged_to and pegged_to not in active_codes and pegged_to not in withdrawn_codes:
            errors.append(ValidationError(
                severity="warning",
                category="cross_reference",
                field=f"non_iso.stablecoins[{item.get('code', '?')}].pegged_to",
                code="STABLECOIN_PEG_NOT_FOUND",
                message=f"Stablecoin {item.get('code', '?')} pegged to '{pegged_to}' which is not in the ISO currency lists.",
                suggestion="Stablecoin pegs should reference ISO 4217 codes."
            ))

    return errors

# ---------------------------------------------------------------------------
# v1.6.0 field validation
# ---------------------------------------------------------------------------

_MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def _is_month(value: str) -> bool:
    """True for a YYYY-MM month (code_lifetime.to since v2.0.0, ADR 0006 as amended)."""
    return bool(_MONTH.match(value))


def validate_v160_fields(registry: Dict) -> List[ValidationError]:
    """
    Validate the fields introduced in v1.6.0:

        classification  — active only, required, one of nine values (ADR 0003 and Amendment 1)
        numeric_reused  — active only, required, boolean
        source_url      — active + withdrawn, required, http(s) URI
        code_lifetime   — withdrawn only, required, {from, to} shape
        note            — no URLs anywhere

    All six checks are additive; a failure in one does not suppress the
    others. Every error names the specific code and field at fault.
    """
    errors: List[ValidationError] = []

    active = registry.get("currencies", {}).get("active", [])
    withdrawn = registry.get("currencies", {}).get("withdrawn", [])

    # -- Active entries: classification, numeric_reused, source_url ------

    for i, c in enumerate(active):
        code = c.get("code", f"[index {i}]")
        prefix = f"currencies.active[{i}] ({code})"

        # classification
        cls = c.get("classification")
        if cls is None:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.classification",
                code="MISSING_CLASSIFICATION",
                message=f"{code} is missing required 'classification' field."
            ))
        elif cls not in VALID_CLASSIFICATIONS:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.classification",
                code="INVALID_CLASSIFICATION",
                message=(
                    f"{code} has classification='{cls}', not one of "
                    f"{sorted(VALID_CLASSIFICATIONS)}."
                )
            ))

        # numeric_reused
        reused = c.get("numeric_reused")
        if reused is None:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.numeric_reused",
                code="MISSING_NUMERIC_REUSED",
                message=f"{code} is missing required 'numeric_reused' field."
            ))
        elif not isinstance(reused, bool):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.numeric_reused",
                code="INVALID_NUMERIC_REUSED",
                message=(
                    f"{code} has numeric_reused={reused!r}, must be boolean."
                )
            ))

        # source_url
        url = c.get("source_url")
        if url is None:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.source_url",
                code="MISSING_SOURCE_URL",
                message=f"{code} is missing required 'source_url' field."
            ))
        elif not isinstance(url, str) or not url.startswith(("http://", "https://")):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.source_url",
                code="INVALID_SOURCE_URL",
                message=f"{code} has source_url='{url}', must be an http(s) URL."
            ))

        # code_lifetime must be absent on active entries
        if "code_lifetime" in c:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.code_lifetime",
                code="CODE_LIFETIME_ON_ACTIVE",
                message=(
                    f"{code} is active but carries 'code_lifetime'. "
                    "That field belongs only on withdrawn entries."
                )
            ))

        # note must not contain a URL
        note = c.get("note")
        if isinstance(note, str) and NOTE_URL_PATTERN.search(note):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.note",
                code="NOTE_CONTAINS_URL",
                message=(
                    f"{code}'s note contains a URL. "
                    "Move it to source_url and leave the prose in note."
                )
            ))

    # -- Withdrawn entries: source_url, code_lifetime, note -------------

    for i, c in enumerate(withdrawn):
        code = c.get("code", f"[index {i}]")
        prefix = f"currencies.withdrawn[{i}] ({code})"

        # source_url
        url = c.get("source_url")
        if url is None:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.source_url",
                code="MISSING_SOURCE_URL",
                message=f"{code} is missing required 'source_url' field."
            ))
        elif not isinstance(url, str) or not url.startswith(("http://", "https://")):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.source_url",
                code="INVALID_SOURCE_URL",
                message=f"{code} has source_url='{url}', must be an http(s) URL."
            ))

        # code_lifetime
        lifetime = c.get("code_lifetime")
        if lifetime is None:
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.code_lifetime",
                code="MISSING_CODE_LIFETIME",
                message=f"{code} is missing required 'code_lifetime' field."
            ))
        elif not isinstance(lifetime, dict):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.code_lifetime",
                code="INVALID_CODE_LIFETIME",
                message=f"{code} has code_lifetime={lifetime!r}, must be an object."
            ))
        else:
            # 'from' must be null or a valid ISO date
            frm = lifetime.get("from")
            if frm is not None:
                if not isinstance(frm, str):
                    errors.append(ValidationError(
                        severity="error",
                        category="integrity",
                        field=f"{prefix}.code_lifetime.from",
                        code="INVALID_CODE_LIFETIME_FROM",
                        message=f"{code} code_lifetime.from must be null or a date string."
                    ))
                else:
                    try:
                        date.fromisoformat(frm)
                    except ValueError:
                        errors.append(ValidationError(
                            severity="error",
                            category="integrity",
                            field=f"{prefix}.code_lifetime.from",
                            code="INVALID_CODE_LIFETIME_FROM",
                            message=(
                                f"{code} code_lifetime.from='{frm}' "
                                "is not a valid ISO 8601 date."
                            )
                        ))

            # 'to' must be a valid ISO date, or (since v2.0.0, ADR 0006 amended) a YYYY-MM month as List Three gives
            # it; a date must equal legal_tender_end where that is set (until 2.0.0 its alias withdrawn_date)
            to = lifetime.get("to")
            if not isinstance(to, str):
                errors.append(ValidationError(
                    severity="error",
                    category="integrity",
                    field=f"{prefix}.code_lifetime.to",
                    code="INVALID_CODE_LIFETIME_TO",
                    message=f"{code} code_lifetime.to must be a date string."
                ))
            elif _is_month(to):
                pass
            else:
                try:
                    date.fromisoformat(to)
                except ValueError:
                    errors.append(ValidationError(
                        severity="error",
                        category="integrity",
                        field=f"{prefix}.code_lifetime.to",
                        code="INVALID_CODE_LIFETIME_TO",
                        message=(
                            f"{code} code_lifetime.to='{to}' "
                            "is not a valid ISO 8601 date."
                        )
                    ))
                else:
                    wd = c.get("legal_tender_end")
                    if isinstance(wd, str) and to != wd:
                        errors.append(ValidationError(
                            severity="error",
                            category="integrity",
                            field=f"{prefix}.code_lifetime.to",
                            code="CODE_LIFETIME_TO_MISMATCH",
                            message=(
                                f"{code} code_lifetime.to='{to}' does not match "
                                f"legal_tender_end='{wd}'."
                            )
                        ))

            # from <= to when both are present
            if isinstance(frm, str) and isinstance(to, str):
                try:
                    inverted = (frm[:7] > to) if _is_month(to) else (date.fromisoformat(frm) > date.fromisoformat(to))
                    if inverted:
                        errors.append(ValidationError(
                            severity="error",
                            category="integrity",
                            field=f"{prefix}.code_lifetime",
                            code="CODE_LIFETIME_INVERTED",
                            message=(
                                f"{code} code_lifetime.from='{frm}' is after "
                                f"code_lifetime.to='{to}'."
                            )
                        ))
                except ValueError:
                    pass  # format errors already reported above

        # note must not contain a URL
        note = c.get("note")
        if isinstance(note, str) and NOTE_URL_PATTERN.search(note):
            errors.append(ValidationError(
                severity="error",
                category="integrity",
                field=f"{prefix}.note",
                code="NOTE_CONTAINS_URL",
                message=(
                    f"{code}'s note contains a URL. "
                    "Move it to source_url and leave the prose in note."
                )
            ))

    return errors

# ---------------------------------------------------------------------------
# Statistical checks (anomaly detection)
# ---------------------------------------------------------------------------

def validate_statistics(registry: Dict, allow_partial: bool = False) -> Tuple[List[ValidationError], Dict[str, Any]]:
    """Run statistical checks and return errors plus stats dictionary."""
    errors: List[ValidationError] = []
    stats: Dict[str, Any] = {}

    active = registry.get("currencies", {}).get("active", [])
    withdrawn = registry.get("currencies", {}).get("withdrawn", [])
    non_iso = registry.get("non_iso", {})

    # Count statistics
    stats["active_count"] = len(active)
    stats["withdrawn_count"] = len(withdrawn)
    stats["historical_non_iso_count"] = len(registry.get("historical_non_iso", []))
    stats["crypto_count"] = len(non_iso.get("cryptocurrencies", []))
    stats["stablecoin_count"] = len(non_iso.get("stablecoins", []))
    stats["commodity_count"] = len(non_iso.get("commodities", []))
    stats["special_purpose_count"] = len(non_iso.get("special_purpose", []))

    # Active currency count plausibility (issue #9). A registry that claims
    # ISO 4217 coverage but has an implausibly low active count should not
    # pass validation silently — that gap is exactly what let v1.0.0 ship
    # with 61/180 currencies unnoticed. These are two independent
    # thresholds, not an if/elif: a very low count (e.g. 5) is both below
    # WARN_ACTIVE_CURRENCIES and below MIN_ACTIVE_CURRENCIES, and should
    # surface both signals rather than only the more severe one.
    active_count = stats["active_count"]

    if active_count < WARN_ACTIVE_CURRENCIES:
        errors.append(ValidationError(
            severity="warning",
            category="statistical",
            field="currencies.active",
            code="ACTIVE_COUNT_LOW",
            message=f"Only {active_count} active currencies found (below {WARN_ACTIVE_CURRENCIES}).",
            suggestion="Consider expanding coverage toward full ISO 4217."
        ))

    if active_count < MIN_ACTIVE_CURRENCIES:
        message = (
            f"Only {active_count} active currencies found. Expected at least "
            f"{MIN_ACTIVE_CURRENCIES} per ISO 4217. If this is intentional "
            f"(partial release), suppress with --allow-partial."
        )
        errors.append(ValidationError(
            severity="warning" if allow_partial else "error",
            category="statistical",
            field="currencies.active",
            code="ACTIVE_COUNT_BELOW_MINIMUM",
            message=message,
            suggestion=(
                "Add more active currencies toward full ISO 4217 coverage, "
                "or run with --allow-partial if this partial release is intentional."
            )
        ))

    # Check for unexpected minor_units values, restricted to circulating
    # currencies. Fund and indexation units (CLF, UYW) carry their ISO 4217
    # precision without firing the warning — their precision is documented
    # in the ISO standard, not a data anomaly. See ADR 0008 for the
    # complementary treatment of numeric-code reuse.
    circulating_mu_dist = Counter(
        c.get("minor_units")
        for c in active
            if c.get("classification") == "circulating" and "minor_units" in c
    )

    for mu, count in circulating_mu_dist.items():
        if mu not in [0, 2, 3] and count > 0:
            errors.append(ValidationError(
                severity="warning",
                category="statistical",
                field="currencies.active[*].minor_units",
                code="UNUSUAL_MINOR_UNITS_COUNT",
                message=(
                    f"{count} circulating currencies have minor_units={mu}. "
                    f"This is unusual — most circulating currencies use 0, 2, or 3."
                ),
                suggestion="Verify these currencies against ISO 4217 specifications."
            ))

    # Peg distribution
    pegged_count = sum(1 for c in active if c.get("pegged_to") is not None)
    independent_count = sum(1 for c in active if c.get("is_independent") is True)
    stats["pegged_count"] = pegged_count
    stats["independent_count"] = independent_count

    # Most common peg targets (peg_type='single' only — basket/undisclosed
    # pegged_to values are descriptions, not currency codes, and shouldn't
    # be counted as "targets").
    peg_targets = Counter(
        c.get("pegged_to") for c in active
        if c.get("pegged_to") and c.get("peg_type") == "single"
    )
    stats["peg_targets"] = dict(peg_targets.most_common(10))

    # Country coverage
    all_countries: Dict[str, int] = {}
    for c in active:
        for country in c.get("countries", []):
            code = country.get("code", "")
            if code:
                all_countries[code] = all_countries.get(code, 0) + 1
    stats["unique_countries"] = len(all_countries)
    stats["total_country_references"] = sum(all_countries.values())

    # Countries claimed by multiple currencies
    multi_currency_countries = {code: count for code, count in all_countries.items() if count > 1}
    if len(multi_currency_countries) > 50:
        errors.append(ValidationError(
            severity="warning",
            category="statistical",
            field="currencies.active[*].countries",
            code="MANY_MULTI_CURRENCY_COUNTRIES",
            message=f"{len(multi_currency_countries)} countries are associated with multiple currencies. This may indicate incorrect country assignments.",
            suggestion="Review countries with >1 currency association to verify they are correct."
        ))

    stats["multi_currency_countries"] = len(multi_currency_countries)

    return errors, stats


# ---------------------------------------------------------------------------
# Main validation orchestrator
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Loading. Hostile or malformed input exits 2 with a message; it never reaches a traceback (audit F10).
# An uncaught exception exits 1 in Python, the code that means "the check found a problem".
# ---------------------------------------------------------------------------

# No field of the registry or of the schema has more than a handful of digits. The cap is applied by the parser's own
# parse_int hook, so it behaves the same on every interpreter: Python 3.11+ has a 4300-digit limit of its own, older
# versions convert a very long literal quietly.
MAX_INTEGER_DIGITS = 100


class HostileInput(ValueError):
    """Input that is well-formed JSON text but that this tool refuses to load."""


def _parse_int(text: str) -> int:
    digits = text.lstrip("-")
    if len(digits) > MAX_INTEGER_DIGITS:
        raise HostileInput(f"integer literal with {len(digits)} digits (limit {MAX_INTEGER_DIGITS})")
    return int(text)


def _reject_constant(name: str):
    raise HostileInput(f"non-standard JSON constant {name} (NaN and Infinity are not JSON)")


def _parse_float(text: str) -> float:
    value = float(text)
    if value in (float("inf"), float("-inf")):
        raise HostileInput(f"number {text[:20]!r} overflows to infinity")
    return value


def _reject_duplicate_keys(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise HostileInput(f"duplicate key {key!r} (json.loads would silently keep the last one)")
        seen[key] = value
    return seen


def _json_type_name(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "a boolean"
    if isinstance(value, (int, float)):
        return "a number"
    if isinstance(value, str):
        return "a string"
    if isinstance(value, list):
        return "an array"
    return type(value).__name__


def _fatal(path: Path, reason: str) -> None:
    print(f"FATAL: {path}: {reason}", file=sys.stderr)
    sys.exit(2)


def _parse_file(path: Path) -> Dict:
    """Read and parse one JSON file that must hold an object.

    FileNotFoundError propagates, so each caller can say what the missing file was. Every other failure prints
    "FATAL: <path>: <reason>" and exits 2.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise
    except UnicodeDecodeError as e:
        _fatal(path, f"not valid UTF-8 (byte {e.start}: {e.reason})")
    except OSError as e:
        _fatal(path, f"cannot be read: {e.strerror or e}")

    try:
        data = json.loads(text, object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_constant,
                          parse_int=_parse_int, parse_float=_parse_float)
    except RecursionError:
        _fatal(path, "nested too deeply for the JSON parser (RecursionError)")
    except json.JSONDecodeError as e:
        _fatal(path, f"invalid JSON at line {e.lineno} column {e.colno}: {e.msg}")
    except ValueError as e:
        _fatal(path, str(e))

    if not isinstance(data, dict):
        _fatal(path, f"top-level value is {_json_type_name(data)}, not an object")
    return data


def load_registry(path: Path) -> Dict:
    """Load and parse the registry JSON file."""
    try:
        return _parse_file(path)
    except FileNotFoundError:
        print(f"FATAL: Registry file not found: {path}", file=sys.stderr)
        sys.exit(2)


def load_schema(path: Path) -> Optional[Dict]:
    """Load the JSON Schema file. Returns None if not found."""
    try:
        return _parse_file(path)
    except FileNotFoundError:
        return None


def validate(registry_path: Path, schema_path: Optional[Path] = None, allow_partial: bool = False,
             skip_schema: bool = False) -> ValidationResult:
    """Run all validations and return structured results."""
    result = ValidationResult(registry_path=str(registry_path))

    # Load files
    registry = load_registry(registry_path)

    # 1. Schema validation. A check that cannot run must fail, not pass: a missing schema file stops the run
    #    unless the caller asked for the layer to be skipped.
    if skip_schema:
        # appended to result.errors on purpose: validate() splits errors and warnings by severity at the end and
        # rebuilds result.warnings from that split, so a warning added to result.warnings directly is dropped
        result.errors.append(ValidationError(
            severity="warning",
            category="schema",
            field="(schema layer)",
            code="SCHEMA_SKIPPED",
            message="Schema layer skipped by --no-schema. Structural validation did not run.",
            suggestion="Run without --no-schema to validate structure."
        ))
    else:
        schema_file = schema_path if schema_path is not None else registry_path.parent / "schema.json"
        schema = load_schema(schema_file)
        if schema is None:
            print(f"FATAL: {schema_file}: schema file not found; the schema layer cannot run.", file=sys.stderr)
            print("Create it, point --schema at it, or pass --no-schema to skip the layer on purpose.",
                  file=sys.stderr)
            sys.exit(2)
        result.errors.extend(validate_against_schema(registry, schema))

    # 2. Meta validation
    result.errors.extend(validate_meta(registry))

    # 3. Source validation
    result.errors.extend(validate_source(registry))

    # 4. Currency validation
    currencies = registry.get("currencies", {})
    result.errors.extend(validate_active_currencies(currencies.get("active", [])))
    result.errors.extend(validate_withdrawn_currencies(currencies.get("withdrawn", [])))

    # 5. Non-ISO validation
    non_iso = registry.get("non_iso", {})
    if non_iso:
        result.errors.extend(validate_non_iso(non_iso))

    # 5b. v2.0.0 (ADR 0018): codes ISO never listed
    result.errors.extend(validate_historical_non_iso(registry.get("historical_non_iso", [])))

    # 6. Cross-reference validation
    result.errors.extend(validate_cross_references(registry))

    # 6b. v1.6.0 field validation
    result.errors.extend(validate_v160_fields(registry))

    # 6c. 2.0.0 C2 (owner decision P1): recheck_date is set exactly while a source field is null
    result.errors.extend(validate_recheck_date(registry))
    # 2.0.0 R1 (owner decision D1): and its one note passage says what blocks it, with the matching date
    result.errors.extend(validate_recheck_reason(registry))
    # 2.0.0 R2: no note ships a to-do
    result.errors.extend(validate_note_todos(registry))
    result.errors.extend(validate_conversion_rate_source(registry))
    result.errors.extend(validate_legal_tender_applicable(registry))
    result.errors.extend(validate_six_legal_tender_day(registry))
    result.errors.extend(validate_succession(registry))

    # 7. Statistical checks
    stat_errors, stats = validate_statistics(registry, allow_partial=allow_partial)
    result.errors.extend(stat_errors)
    result.stats = stats

    # Separate errors and warnings
    true_errors = [e for e in result.errors if e.severity == "error"]
    warnings = [e for e in result.errors if e.severity == "warning"]
    result.errors = true_errors
    result.warnings = warnings

    return result


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def format_result(result: ValidationResult, quiet: bool = False, json_output: bool = False) -> str:
    """Format validation results for display."""
    if json_output:
        return json.dumps({
            "valid": result.is_valid,
            "registry": result.registry_path,
            "errors": [
                {"severity": e.severity, "category": e.category, "field": e.field,
                 "code": e.code, "message": e.message, "suggestion": e.suggestion}
                for e in result.errors
            ],
            "warnings": [
                {"severity": w.severity, "category": w.category, "field": w.field,
                 "code": w.code, "message": w.message, "suggestion": w.suggestion}
                for w in result.warnings
            ],
            "stats": result.stats
        }, indent=2)

    lines = []

    # Header
    lines.append("=" * 70)
    lines.append("  ISO 4217 Currency Registry — Validation Report")
    lines.append("=" * 70)
    lines.append(f"  Registry: {result.registry_path}")
    lines.append(f"  Errors:   {len(result.errors)}")
    lines.append(f"  Warnings: {len(result.warnings)}")
    lines.append("=" * 70)

    # Statistics (always show, even in quiet mode stats are useful)
    if result.stats:
        lines.append("")
        lines.append("  Statistics:")
        lines.append(f"    Active currencies:     {result.stats.get('active_count', 0)}")
        lines.append(f"    Withdrawn currencies:  {result.stats.get('withdrawn_count', 0)}")
        lines.append(f"    Cryptocurrencies:      {result.stats.get('crypto_count', 0)}")
        lines.append(f"    Stablecoins:           {result.stats.get('stablecoin_count', 0)}")
        lines.append(f"    Commodities:           {result.stats.get('commodity_count', 0)}")
        lines.append(f"    Special purpose:       {result.stats.get('special_purpose_count', 0)}")
        lines.append(f"    Pegged currencies:     {result.stats.get('pegged_count', 0)}")
        lines.append(f"    Independent currencies:{result.stats.get('independent_count', 0)}")
        lines.append(f"    Unique countries:      {result.stats.get('unique_countries', 0)}")

        mu_dist = result.stats.get("minor_units_distribution", {})
        if mu_dist:
            mu_str = ", ".join(f"{mu}: {count}" for mu, count in mu_dist.items())
            lines.append(f"    Minor units dist:      {mu_str}")

    # Errors
    if result.errors:
        lines.append("")
        lines.append(f"  ❌ ERRORS ({len(result.errors)}):")
        lines.append("  " + "-" * 68)
        for i, err in enumerate(result.errors, 1):
            lines.append(f"  [{i}] [{err.code}] {err.field}")
            lines.append(f"      {err.message}")
            if err.suggestion:
                lines.append(f"      → {err.suggestion}")
            lines.append("")

    # Warnings
    if result.warnings and not quiet:
        lines.append(f"  ⚠️  WARNINGS ({len(result.warnings)}):")
        lines.append("  " + "-" * 68)
        for i, warn in enumerate(result.warnings, 1):
            lines.append(f"  [{i}] [{warn.code}] {warn.field}")
            lines.append(f"      {warn.message}")
            if warn.suggestion:
                lines.append(f"      → {warn.suggestion}")
            lines.append("")

    # Summary
    lines.append("  " + "=" * 68)
    if result.is_valid:
        lines.append("  ✅ VALIDATION PASSED")
        if result.warnings:
            lines.append(f"     ({len(result.warnings)} warning(s) — review above)")
    else:
        lines.append(f"  ❌ VALIDATION FAILED — {len(result.errors)} error(s) must be fixed")
    lines.append("  " + "=" * 68)

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="ISO 4217 Currency Registry — Comprehensive Validator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python tools/validate.py                          # Validate default registry
  python tools/validate.py --registry custom.json   # Validate specific file
  python tools/validate.py --quiet                  # Only show errors
  python tools/validate.py --json                   # JSON output for CI/CD
  python tools/validate.py --schema custom.json     # Use custom schema
  python tools/validate.py --allow-partial          # Allow partial ISO coverage (e.g. v1.0.0)
  python tools/validate.py --no-schema              # Skip the schema layer on purpose
        """
    )

    parser.add_argument(
        "--registry", "-r",
        type=Path,
        default=None,
        help="Path to iso4217.json (default: iso4217.json in project root)"
    )
    schema_group = parser.add_mutually_exclusive_group()
    schema_group.add_argument(
        "--schema", "-s",
        type=Path,
        default=None,
        help="Path to schema.json (default: schema.json in same directory as registry)"
    )
    schema_group.add_argument(
        "--no-schema",
        action="store_true",
        help=(
            "Skip the schema layer on purpose. Without this flag a missing schema.json (exit 2) or a missing "
            "jsonschema package (exit 3) stops the run, because a check that cannot run must not pass."
        )
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress warnings, only show errors"
    )
    parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output results as JSON (useful for CI/CD integration)"
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help=(
            "Downgrade the active-currency-count-below-minimum error to a "
            f"warning (still errors if below {WARN_ACTIVE_CURRENCIES} via the "
            "separate low-count warning). Use for intentional partial "
            f"releases (e.g. v1.0.0's 61 currencies, below the {MIN_ACTIVE_CURRENCIES} "
            "expected for full ISO 4217 coverage) so CI can pass while the "
            "gap is still visibly flagged rather than silently ignored."
        )
    )

    args = parser.parse_args()

    # Resolve paths
    if args.registry:
        registry_path = args.registry.resolve()
    else:
        # Default: find iso4217.json relative to this script
        script_dir = Path(__file__).resolve().parent
        registry_path = (script_dir.parent / "iso4217.json").resolve()

    if not registry_path.exists():
        print(f"FATAL: Registry not found at {registry_path}", file=sys.stderr)
        print("Use --registry to specify the path.", file=sys.stderr)
        sys.exit(2)

    # Run validation
    result = validate(registry_path, args.schema, allow_partial=args.allow_partial,
                      skip_schema=args.no_schema)

    # Output
    output = format_result(result, quiet=args.quiet, json_output=args.json)
    print(output)

    # Exit code
    if result.is_valid:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    # Check Python version
    if sys.version_info < REQUIRED_PYTHON:
        print(f"FATAL: Python {REQUIRED_PYTHON[0]}.{REQUIRED_PYTHON[1]}+ required. You have {sys.version}.",
              file=sys.stderr)
        sys.exit(2)

    main()