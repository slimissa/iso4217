//! ISO 4217 Currency Registry — Rust Crate
//!
//! A zero-dependency Rust interface to the canonical ISO 4217 currency registry.
//! Provides `Currency` and `CurrencyRegistry` types with minor/major unit
//! conversion, peg information access, and country relationship lookup.
//!
//! The registry data is embedded at compile time via `include_str!()`.
//! No file I/O at runtime. No network calls. No dependencies beyond `serde`
//! and `serde_json` for JSON parsing.
//!
//! # Quick Start
//!
//! ```rust
//! use iso4217::CurrencyRegistry;
//!
//! let registry = CurrencyRegistry::load().expect("Failed to load registry");
//! let usd = registry.active("USD").expect("USD not found");
//!
//! assert_eq!(usd.code, "USD");
//! assert_eq!(usd.minor_units, Some(2));
//! assert_eq!(usd.to_minor(100.50), 10050);
//! assert_eq!(usd.format(100.50), "$100.50");
//!
//! // Find all currencies pegged to USD
//! for c in registry.pegged_to("USD") {
//!     println!("{} pegged at {} since {}",
//!         c.code,
//!         c.peg_rate.unwrap_or(0.0),
//!         c.pegged_since.as_deref().unwrap_or("unknown")
//!     );
//! }
//! ```
//!
//! License: Apache 2.0

use serde::Deserialize;
use std::collections::HashMap;
use std::fmt;

// ---------------------------------------------------------------------------
// Embedded registry data
// ---------------------------------------------------------------------------

/// The canonical iso4217.json file, embedded at compile time.
///
/// This means the crate has zero runtime dependencies on file I/O.
/// The registry data lives in the binary.
const REGISTRY_JSON: &str = include_str!("../iso4217.json");

// ---------------------------------------------------------------------------
// Raw JSON structures (private — used only for deserialization)
// ---------------------------------------------------------------------------

#[derive(Debug, Deserialize)]
struct RawRegistry {
    meta: Option<RawMeta>,
    source: Option<RawSource>,
    currencies: Option<RawCurrencies>,
    non_iso: Option<RawNonIso>,
    /// v2.0.0 (ADR 0018): the codes ISO never listed, a top-level list beside `non_iso`.
    historical_non_iso: Option<Vec<RawCurrency>>,
}

#[derive(Debug, Deserialize)]
struct RawMeta {
    version: Option<String>,
    updated: Option<String>,
}

#[derive(Debug, Deserialize)]
struct RawSource {
    last_amendment_applied: Option<u32>,
    last_amendment_date: Option<String>,
}

#[derive(Debug, Deserialize)]
struct RawCurrencies {
    active: Option<Vec<RawCurrency>>,
    withdrawn: Option<Vec<RawCurrency>>,
}
#[derive(Debug, Deserialize, Clone)]
struct RawCurrency {
    code: String,
    // 2.0.0 C1: an explicit null (XFU, SIX amendment 157) stays None; an absent field (non-ISO) keeps its old default "".
    #[serde(default = "some_empty_string")]
    numeric: Option<String>,
    name: String,
    #[serde(default)]
    iso_name: Option<String>,
    minor_units: Option<u8>,
    #[serde(default)]
    symbol: Option<String>,
    #[serde(default)]
    entity: String,
    // v2.0.0 B: an explicit null (List One's X-codes) stays None; an absent field keeps its old default, "".
    #[serde(default = "some_empty_string")]
    central_bank: Option<String>,
    // Peg fields
    pegged_to: Option<String>,
    peg_type: Option<String>,
    pegged_since: Option<String>,
    peg_rate: Option<f64>,
    peg_band_pct: Option<f64>,
    // v2.0.0 B: an explicit null (List One's X-codes) stays None; an absent field keeps its old default, false.
    #[serde(default = "some_false")]
    is_independent: Option<bool>,
    // Optional fields
    note: Option<String>,
    #[serde(default)]
    countries: Vec<RawCountry>,
    // Withdrawn fields (2.0.0: withdrawn_date removed; read legal_tender_end)
    replaced_by: Option<String>,
    conversion_rate: Option<f64>,
    conversion_rate_source: Option<String>, // 2.0.0 C3
    legal_tender_applicable: Option<bool>,  // 2.0.0 C4
    succession: Option<String>,             // 2.0.0 C6
    // Non-ISO fields
    #[serde(rename = "type")]
    currency_type: Option<String>,
    market_cap_rank: Option<u32>,
    peg_mechanism: Option<String>,
    // v1.6.0 fields
    classification: Option<String>,
    numeric_reused: Option<bool>,
    source_url: Option<String>,
    code_lifetime: Option<RawCodeLifetime>,
    // v2.0.0 fields (ADR 0018)
    iso_withdrawn: Option<IsoWithdrawn>,
    iso_entries: Option<Vec<IsoEntry>>,
    legal_tender_end: Option<String>,
    legal_tender_end_source: Option<String>,
    recheck_date: Option<String>,
    synthetic: Option<bool>,
    iso_equivalent: Option<String>,
    origin: Option<Origin>,
}

#[derive(Debug, Deserialize, Clone)]
struct RawCodeLifetime {
    from: Option<String>,
    to: Option<String>,
}

#[derive(Debug, Deserialize)]
struct RawNonIso {
    cryptocurrencies: Option<Vec<RawCurrency>>,
    stablecoins: Option<Vec<RawCurrency>>,
    commodities: Option<Vec<RawCurrency>>,
    special_purpose: Option<Vec<RawCurrency>>,
}

#[derive(Debug, Deserialize, Clone)]
struct RawCountry {
    code: String,
    #[serde(default)]
    name: String,
    #[serde(default)]
    relationship: String,
}

// ---------------------------------------------------------------------------
// Public types
// ---------------------------------------------------------------------------

/// A country or territory where a currency is used.
#[derive(Debug, Clone)]
pub struct Country {
    /// ISO 3166-1 alpha-2 country code (e.g., "US", "FR").
    pub code: String,
    /// Human-readable country or territory name.
    pub name: String,
    /// Relationship to the currency: "issuing", "adopting", "territory",
    /// "parallel", or "local_issue".
    pub relationship: String,
}

impl From<RawCountry> for Country {
    fn from(raw: RawCountry) -> Self {
        Country {
            code: raw.code,
            name: raw.name,
            relationship: raw.relationship,
        }
    }
}

/// Represents a single currency from the ISO 4217 registry.
///
/// Provides read-only access to all currency properties plus convenience
/// methods for converting between major and minor currency units.
///
/// # Examples
///
/// ```rust
/// # use iso4217::CurrencyRegistry;
/// # let registry = CurrencyRegistry::load().unwrap();
/// let usd = registry.active("USD").unwrap();
/// assert_eq!(usd.to_minor(100.50), 10050);
/// assert_eq!(usd.from_minor(10050), 100.5);
/// println!("{}", usd.format(100.50)); // "$100.50"
/// ```
#[derive(Debug, Clone)]
pub struct Currency {
    /// ISO 4217 alphabetic currency code (e.g., "USD").
    pub code: String,
    /// ISO 4217 numeric currency code as a 3-digit string (e.g., "840"). `None` where a primary source shows the code
    /// had none (2.0.0: XFU, SIX amendment 157), as in Python, JavaScript and Go; `Some("")` for a non-ISO entry.
    pub numeric: Option<String>,
    /// The registry's common English name of the currency (e.g., "Japanese Yen"); ISO's own name is `iso_name`.
    pub name: String,
    /// ISO's name for the code (v2.0.0): List One's CcyNm for an active code, the latest List Three row's for a
    /// withdrawn one (e.g. "Yen"). `None` for non-ISO and historical_non_iso entries, which ISO does not name.
    pub iso_name: Option<String>,
    /// Number of decimal places for the minor currency unit.
    ///
    /// 0 = no subdivision (JPY, KRW).
    /// 2 = standard cents/pence (USD, EUR).
    /// 3 = dinar subdivisions (KWD, BHD, OMR, JOD, TND, LYD, IQD).
    /// 8 = Bitcoin. 18 = Ethereum.
    ///
    /// `None` = unknown: a withdrawn code whose minor unit no source gives (since v2.0.0, AYM).
    /// [`Currency::try_to_minor`], [`Currency::try_from_minor`] and [`Currency::try_format`] return
    /// [`MinorError::UnknownMinorUnits`] for it; `to_minor`, `from_minor` and `format` panic.
    pub minor_units: Option<u8>,
    /// Primary display symbol, or `None` when no source states one (since v2.0.0; never the empty string).
    /// [`Currency::format`] prints the code in its place.
    pub symbol: Option<String>,
    /// Issuing entity or monetary authority.
    pub entity: String,
    /// Official name of the central bank. `None` where the registry states none (since v2.0.0, List One's X-codes);
    /// an entry without the field (withdrawn, non-ISO) has `Some("")` as before.
    pub central_bank: Option<String>,
    /// The currency or basket this currency is pegged to, or `None` if floating.
    pub pegged_to: Option<String>,
    /// How to interpret `pegged_to`.
    ///
    /// - `"single"`: `pegged_to` is a parseable ISO 4217 code (e.g. AED -> `"USD"`).
    /// - `"basket"`: `pegged_to` is a free-text description of a weighted
    ///   basket peg (e.g. MAD -> `"EUR+USD basket"`).
    /// - `"undisclosed"`: pegged, but the peg mechanism/composition is not
    ///   public (e.g. KWD -> `"Currency basket"`).
    /// - `None`: not pegged.
    ///
    /// Do not assume `pegged_to` is a parseable currency code without
    /// checking `peg_type.as_deref() == Some("single")` first.
    pub peg_type: Option<String>,
    /// Date the peg was established (ISO 8601), or `None`.
    pub pegged_since: Option<String>,
    /// Official peg rate (units of this currency per 1 unit of anchor), or `None`.
    pub peg_rate: Option<f64>,
    /// Allowed deviation from the peg as a percentage. 0.0 = fixed peg.
    pub peg_band_pct: Option<f64>,
    /// `Some(true)` if the currency floats independently; `Some(false)` if hard-pegged. `None` where it does not apply
    /// and no source states it (since v2.0.0, List One's X-codes); an entry without the field (withdrawn, non-ISO) has
    /// `Some(false)` as before.
    pub is_independent: Option<bool>,
    /// Optional note for special cases or market conventions.
    pub note: Option<String>,
    /// Countries and territories where this currency is primary legal tender.
    pub countries: Vec<Country>,
    /// Replacement currency code, or `None` (active currencies; AYM, which List Three gives none).
    pub replaced_by: Option<String>,
    /// Official conversion rate, or `None` where no source states one (ADR 0018: never a placeholder).
    pub conversion_rate: Option<f64>,
    /// URL of the text that fixes `conversion_rate` (EUR-Lex for an EU regulation), or `None`: `None` wherever
    /// `conversion_rate` is `None`, and where the rate's source is not yet quoted (2.0.0 C3, ADR 0018).
    pub conversion_rate_source: Option<String>,
    /// `Some(false)` for a code that was never notes or coins (a funds code, an account, a unit of account): its
    /// `legal_tender_end` is `None` because there is no such day. Withdrawn and historical_non_iso only; `None`
    /// elsewhere (2.0.0 C4, ADR 0018).
    pub legal_tender_applicable: Option<bool>,
    /// `Some("renaming")` (the same currency under a new code, no exchange of notes and coins: `legal_tender_end` is
    /// `None` and `conversion_rate` 1), `Some("replacement")` (a new unit at a quoted ratio, old notes exchanged or carried on) or
    /// `None`: not established. Withdrawn and historical_non_iso only; `None` elsewhere (2.0.0 C6, ADR 0018).
    pub succession: Option<String>,
    /// Type for non-ISO currencies ("cryptocurrency", "stablecoin", etc.).
    pub currency_type: Option<String>,
    /// Market cap rank (crypto/stablecoins only).
    pub market_cap_rank: Option<u32>,
    /// Peg mechanism for stablecoins (e.g., "Fiat-collateralized").
    pub peg_mechanism: Option<String>,
    /// Classification of active currencies: "circulating", "fund",
    /// "settlement", "indexation", or (v2.0.0, ADR 0003 Amendment 1) one of
    /// List One's X-code values: "precious_metal", "supranational_unit",
    /// "bond_market_unit", "testing", "no_currency". None for withdrawn entries.
    pub classification: Option<String>,
    /// True when this active currency's numeric code also appears on a
    /// withdrawn entry.
    pub numeric_reused: Option<bool>,
    /// URL of the entry's primary source.
    pub source_url: Option<String>,
    /// The withdrawn code's full valid range.
    pub code_lifetime: Option<CodeLifetime>,
    /// What ISO's List Three says (ADR 0018, v2.0.0); `None` for active, non-ISO and historical_non_iso entries. Not a
    /// legal-tender date.
    pub iso_withdrawn: Option<IsoWithdrawn>,
    /// Every List Three entry for the code, in List Three's order; `None` where List Three does not list it.
    pub iso_entries: Option<Vec<IsoEntry>>,
    /// The last legal-tender day (YYYY-MM-DD) an issuer source states, or `None` (v2.0.0).
    pub legal_tender_end: Option<String>,
    /// URL of the issuer document that states `legal_tender_end`, or `None` (v2.0.0).
    pub legal_tender_end_source: Option<String>,
    /// The day a `None` `legal_tender_end` is looked at again (YYYY-MM-DD), or `None` (v2.0.0).
    pub recheck_date: Option<String>,
    /// historical_non_iso only: `true` for an identifier this registry made up (MXN_OLD, ADR 0001).
    pub synthetic: Option<bool>,
    /// historical_non_iso only: the ISO code a synthetic identifier stands for (MXN_OLD: `"MXP"`).
    pub iso_equivalent: Option<String>,
    /// historical_non_iso only: where the code comes from.
    pub origin: Option<Origin>,
}

/// What ISO's List Three says about a withdrawn code (ADR 0018, v2.0.0). Months are YYYY-MM.
#[derive(Debug, Clone, Deserialize, PartialEq, Eq)]
pub struct IsoWithdrawn {
    /// WthdrwlDt as List Three writes it.
    pub text: String,
    /// First month it covers.
    pub from: String,
    /// Last month it covers.
    pub to: String,
    /// List Three's publication date.
    pub list_published: String,
}

/// One List Three entry for a code (ADR 0018, v2.0.0). `numeric` is `None` where List Three gives none.
#[derive(Debug, Clone, Deserialize, PartialEq, Eq)]
pub struct IsoEntry {
    /// The entity, as List Three writes it.
    pub entity: String,
    /// The numeric code, or `None`.
    pub numeric: Option<String>,
    /// WthdrwlDt for this entry.
    pub text: String,
}

/// Where a historical_non_iso code comes from (ADR 0018, v2.0.0). `cldr` is set for a code Unicode CLDR lists.
#[derive(Debug, Clone, Deserialize, PartialEq, Eq)]
pub struct Origin {
    /// One short line on where the code comes from.
    pub text: String,
    /// A public URL that shows the code's existence; never iso.org.
    pub source: String,
    /// What Unicode CLDR says of the code, at a pinned release tag.
    pub cldr: Option<OriginCldr>,
}

/// What Unicode CLDR says of a code it lists (v2.0.0).
#[derive(Debug, Clone, Deserialize, PartialEq, Eq)]
pub struct OriginCldr {
    /// The type element's description in CLDR's common/bcp47/currency.xml.
    pub description: String,
    /// The region of the currency element in CLDR's supplementalData.xml.
    pub region: String,
    /// The currency element's `from`, as CLDR gives it.
    pub from: Option<String>,
    /// The currency element's `to`, as CLDR gives it.
    pub to: Option<String>,
    /// URL of that element at the pinned CLDR release tag.
    pub dates_source: String,
}

/// The valid range of a withdrawn code.
#[derive(Debug, Clone)]
pub struct CodeLifetime {
    /// ISO assignment date, or None when undocumented.
    pub from: Option<String>,
    /// End of the code's lifetime (ADR 0006 Amendment 1, v2.0.0): ISO's month (YYYY-MM) for a withdrawn code; the
    /// source's end, or `None`, for a historical_non_iso code.
    pub to: Option<String>,
}

/// Why [`Currency::try_to_minor`] could not return a number (ADR 0013,
/// `docs/decisions/wrapper-numeric-contract.md`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MinorError {
    /// The amount is NaN or infinite.
    NonFinite,
    /// The amount, scaled to minor units and rounded, does not fit in an `i64` (`|result| >= 2^63`), or scaling it
    /// overflowed `f64`. The message says "amount too large".
    Overflow,
    /// The currency's minor unit is unknown (`minor_units` is `None`, since v2.0.0). The message says "no known
    /// minor unit".
    UnknownMinorUnits,
}

impl fmt::Display for MinorError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            MinorError::NonFinite => write!(f, "amount is not a finite number"),
            MinorError::Overflow => write!(f, "amount too large for i64 minor units"),
            MinorError::UnknownMinorUnits => write!(f, "no known minor unit"),
        }
    }
}

impl std::error::Error for MinorError {}

/// `10^n`, exact as an `f64` for `n <= 22`. Every wrapper takes `10^n` from the same exact table, so the one
/// floating-point multiplication in the conversion is the same in all four languages.
const POW10_EXACT: [f64; 23] = [
    1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16,
    1e17, 1e18, 1e19, 1e20, 1e21, 1e22,
];

/// `2^63`: a rounded amount whose magnitude is at or above it cannot be returned as an `i64`.
const I64_LIMIT: f64 = 9_223_372_036_854_775_808.0;

impl Currency {
    /// `true` if this currency is pegged to something.
    pub fn is_pegged(&self) -> bool {
        self.pegged_to.is_some()
    }

    /// Returns countries that are the sovereign issuer of this currency.
    pub fn issuing_countries(&self) -> Vec<&Country> {
        self.countries
            .iter()
            .filter(|c| c.relationship == "issuing")
            .collect()
    }

    /// Returns countries that use this currency without being the issuer.
    pub fn adopting_countries(&self) -> Vec<&Country> {
        self.countries
            .iter()
            .filter(|c| c.relationship == "adopting")
            .collect()
    }

    /// `x * 10^n` rounded half away from zero, as an integer-valued `f64`.
    ///
    /// The product is one IEEE-double multiplication; the round is exact (`p - trunc(p)` is exact for doubles), so
    /// there is no `floor(x + 0.5)` and no `as i64` cast of an out-of-range float. The int64 bound is not applied here.
    fn round_scaled(&self, x: f64) -> Result<f64, MinorError> {
        let n = self.known_minor_units()?;
        if !x.is_finite() {
            return Err(MinorError::NonFinite);
        }
        let scale = POW10_EXACT.get(n as usize).ok_or(MinorError::Overflow)?;
        let p = x * scale;
        if !p.is_finite() {
            return Err(MinorError::Overflow);
        }
        let mut r = p.trunc();
        if (p - r).abs() >= 0.5 {
            r += p.signum();
        }
        Ok(r)
    }

    /// The minor unit, or [`MinorError::UnknownMinorUnits`] when it is unknown.
    fn known_minor_units(&self) -> Result<u8, MinorError> {
        self.minor_units.ok_or(MinorError::UnknownMinorUnits)
    }

    /// Convert a major currency amount to minor units, rounding half away from zero, and return an error instead of
    /// a wrong number: [`MinorError::UnknownMinorUnits`] when `minor_units` is `None`, [`MinorError::NonFinite`] for
    /// NaN and infinity, [`MinorError::Overflow`] when the result does not fit in an `i64`.
    ///
    /// # Examples
    ///
    /// ```rust
    /// # use iso4217::{CurrencyRegistry, MinorError};
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// # let usd = registry.active("USD").unwrap();
    /// assert_eq!(usd.try_to_minor(100.50), Ok(10050));
    /// assert_eq!(usd.try_to_minor(1e17), Err(MinorError::Overflow));
    /// assert_eq!(usd.try_to_minor(f64::NAN), Err(MinorError::NonFinite));
    /// ```
    pub fn try_to_minor(&self, major_amount: f64) -> Result<i64, MinorError> {
        let r = self.round_scaled(major_amount)?;
        if r.abs() >= I64_LIMIT {
            return Err(MinorError::Overflow);
        }
        Ok(r as i64)
    }

    /// Convert a major currency amount to minor units.
    ///
    /// # Examples
    ///
    /// ```rust
    /// # use iso4217::CurrencyRegistry;
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// # let usd = registry.active("USD").unwrap();
    /// # let jpy = registry.active("JPY").unwrap();
    /// # let kwd = registry.active("KWD").unwrap();
    /// # let btc = registry.non_iso("BTC").unwrap();
    /// assert_eq!(usd.to_minor(100.50), 10050);
    /// assert_eq!(jpy.to_minor(500.0), 500);
    /// assert_eq!(kwd.to_minor(1.500), 1500);
    /// assert_eq!(btc.to_minor(0.000_000_01), 1);
    /// ```
    ///
    /// # Panics
    ///
    /// Panics if `major_amount` is NaN, infinite, or too large for an `i64` amount of minor units (the message says
    /// "amount too large"), and if the minor unit is unknown. Use [`Currency::try_to_minor`] to receive an error
    /// instead.
    pub fn to_minor(&self, major_amount: f64) -> i64 {
        match self.try_to_minor(major_amount) {
            Ok(minor) => minor,
            Err(MinorError::UnknownMinorUnits) => panic!("{} has no known minor unit", self.code),
            Err(MinorError::NonFinite) => panic!("Cannot convert NaN or infinity to minor units"),
            Err(e) => panic!("Cannot convert {} to minor units: {}", major_amount, e),
        }
    }

    /// Convert minor units to a major currency amount.
    ///
    /// # Examples
    ///
    /// ```rust
    /// # use iso4217::CurrencyRegistry;
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// # let usd = registry.active("USD").unwrap();
    /// # let jpy = registry.active("JPY").unwrap();
    /// assert_eq!(usd.from_minor(10050), 100.5);
    /// assert_eq!(jpy.from_minor(500), 500.0);
    /// ```
    ///
    /// # Panics
    ///
    /// Panics if the minor unit is unknown (`minor_units` is `None`). Use [`Currency::try_from_minor`] to receive an
    /// error instead.
    pub fn from_minor(&self, minor_amount: i64) -> f64 {
        match self.try_from_minor(minor_amount) {
            Ok(v) => v,
            Err(_) => panic!("{} has no known minor unit", self.code),
        }
    }

    /// Convert minor units to a major currency amount, or return [`MinorError::UnknownMinorUnits`] when the minor
    /// unit is unknown (since v2.0.0).
    pub fn try_from_minor(&self, minor_amount: i64) -> Result<f64, MinorError> {
        let factor = 10_f64.powi(self.known_minor_units()? as i32);
        Ok(minor_amount as f64 / factor)
    }

    /// Format a major currency amount with the currency symbol.
    ///
    /// The amount is rounded exactly as [`Currency::to_minor`] rounds it (half away from zero) and its digits are
    /// printed from that rounded value, so `format` and `to_minor` cannot disagree. It never panics: NaN is `nan`,
    /// infinity (or an amount whose scaled value overflows `f64`) is `inf` or `-inf` after the symbol. Fractional
    /// currencies get comma thousands separators; 0-decimal currencies print ungrouped (ADR 0013, D5 and D6). A
    /// currency without a symbol (`symbol` is `None`) prints its code in the symbol's place, with no space: XAD 1000 is
    /// `XAD1,000.00` (v2.0.0; the same in all four wrappers).
    ///
    /// # Examples
    ///
    /// ```rust
    /// # use iso4217::CurrencyRegistry;
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// # let usd = registry.active("USD").unwrap();
    /// # let jpy = registry.active("JPY").unwrap();
    /// assert_eq!(usd.format(100.50), "$100.50");
    /// assert_eq!(usd.format(1000.00), "$1,000.00");
    /// assert_eq!(jpy.format(500.0), "¥500");
    /// assert_eq!(usd.format(f64::NAN), "$nan");
    /// ```
    ///
    /// # Panics
    ///
    /// Panics if the minor unit is unknown (`minor_units` is `None`), for any amount. Use [`Currency::try_format`] to
    /// receive an error instead.
    pub fn format(&self, major_amount: f64) -> String {
        match self.try_format(major_amount) {
            Ok(s) => s,
            Err(_) => panic!("{} has no known minor unit", self.code),
        }
    }

    /// [`Currency::format`], but returns [`MinorError::UnknownMinorUnits`] when the minor unit is unknown (since
    /// v2.0.0) instead of panicking. For a known minor unit it returns `Ok` of exactly what `format` returns.
    pub fn try_format(&self, major_amount: f64) -> Result<String, MinorError> {
        let n = self.known_minor_units()? as usize;
        let symbol = self.symbol.as_deref().unwrap_or(&self.code);
        let infinity = |negative: bool| format!("{}{}inf", symbol, if negative { "-" } else { "" });
        if major_amount.is_nan() {
            return Ok(format!("{}nan", symbol));
        }
        if major_amount.is_infinite() {
            return Ok(infinity(major_amount < 0.0));
        }
        let r = match self.round_scaled(major_amount) {
            Ok(r) => r,
            // a finite amount whose scaled value overflows f64
            Err(_) => return Ok(infinity(major_amount < 0.0)),
        };
        // Sign comes from the sign bit of the amount when there are decimals, and from the rounded value when there
        // are none: a negative amount that rounds to zero prints "$-0.00" but "¥0" (today's behavior in all four).
        let negative =
            (major_amount.is_sign_negative() && (n > 0 || r != 0.0)) || (n == 0 && r < 0.0);
        let mut digits = format!("{:.0}", r.abs()); // exact digits of an integer-valued f64
        if n > 0 {
            if digits.len() < n + 1 {
                digits = format!("{}{}", "0".repeat(n + 1 - digits.len()), digits);
            }
            let split = digits.len() - n;
            digits = format!("{}.{}", group_thousands(&digits[..split]), &digits[split..]);
        }
        Ok(format!(
            "{}{}{}",
            symbol,
            if negative { "-" } else { "" },
            digits
        ))
    }
}

/// Inserts a comma every three digits, counting from the right. Rust's standard formatting has no grouping flag.
fn group_thousands(digits: &str) -> String {
    let n = digits.len();
    let mut grouped = String::with_capacity(n + n / 3);
    for (i, digit) in digits.chars().enumerate() {
        if i > 0 && (n - i) % 3 == 0 {
            grouped.push(',');
        }
        grouped.push(digit);
    }
    grouped
}

impl fmt::Display for Currency {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "{} — {} (minor_units={})",
            self.code,
            self.name,
            self.minor_units
                .map_or_else(|| "null".to_string(), |n| n.to_string())
        )
    }
}

impl From<RawCurrency> for Currency {
    fn from(raw: RawCurrency) -> Self {
        Currency {
            code: raw.code,
            numeric: raw.numeric,
            name: raw.name,
            iso_name: raw.iso_name,
            minor_units: raw.minor_units,
            symbol: raw.symbol,
            entity: raw.entity,
            central_bank: raw.central_bank,
            pegged_to: raw.pegged_to,
            peg_type: raw.peg_type,
            pegged_since: raw.pegged_since,
            peg_rate: raw.peg_rate,
            peg_band_pct: raw.peg_band_pct,
            is_independent: raw.is_independent,
            note: raw.note,
            countries: raw.countries.into_iter().map(Country::from).collect(),
            replaced_by: raw.replaced_by,
            conversion_rate: raw.conversion_rate,
            conversion_rate_source: raw.conversion_rate_source,
            legal_tender_applicable: raw.legal_tender_applicable,
            succession: raw.succession,
            currency_type: raw.currency_type,
            market_cap_rank: raw.market_cap_rank,
            peg_mechanism: raw.peg_mechanism,
            classification: raw.classification,
            numeric_reused: raw.numeric_reused,
            source_url: raw.source_url,
            code_lifetime: raw.code_lifetime.map(|l| CodeLifetime {
                from: l.from,
                to: l.to,
            }),
            iso_withdrawn: raw.iso_withdrawn,
            iso_entries: raw.iso_entries,
            legal_tender_end: raw.legal_tender_end,
            legal_tender_end_source: raw.legal_tender_end_source,
            recheck_date: raw.recheck_date,
            synthetic: raw.synthetic,
            iso_equivalent: raw.iso_equivalent,
            origin: raw.origin,
        }
    }
}

// ---------------------------------------------------------------------------
// CurrencyRegistry
// ---------------------------------------------------------------------------

/// Summary statistics for the registry.
#[derive(Debug, Clone)]
pub struct RegistrySummary {
    /// Semantic version of the registry data.
    pub version: String,
    /// Date the registry was last updated (ISO 8601).
    pub updated: String,
    /// Most recent ISO 4217 amendment number applied.
    pub amendment: u32,
    /// Number of active ISO 4217 currencies.
    pub active_currencies: usize,
    /// Number of withdrawn ISO 4217 currencies.
    pub withdrawn_currencies: usize,
    /// Number of non-ISO currencies.
    pub non_iso_currencies: usize,
    /// Number of active currencies that are pegged.
    pub pegged_currencies: usize,
    /// Number of active currencies that float independently.
    pub independent_currencies: usize,
    /// Distribution of minor_units values across active currencies.
    pub minor_units_distribution: HashMap<u8, usize>,
}

/// The main registry interface for looking up ISO 4217 currencies.
///
// ---------------------------------------------------------------------------
// Registry data validation (v1.9.0, F13)
// ---------------------------------------------------------------------------
// One strict pass over the parsed serde_json::Value, before any typed decoding. The same contract is implemented in
// the Python, JavaScript and Go wrappers and tested against tests/cross_language_consistency.json
// ("malformed_registry_tests"). The rules are in docs/WRAPPER_VALIDATION.md.
//
// Malformed data is reported as `Err(String)` whose text starts with `malformed registry data: ` followed by the
// JSON path and the reason.

const MAX_MINOR_UNITS: i64 = 36;

const STRING_FIELDS: [&str; 19] = [
    "numeric",
    "symbol",
    "entity",
    "central_bank",
    "pegged_to",
    "peg_type",
    "pegged_since",
    "note",
    "replaced_by",
    "type",
    "peg_mechanism",
    "classification",
    "source_url",
    "legal_tender_end",
    "legal_tender_end_source",
    "recheck_date",
    "iso_equivalent",
    "conversion_rate_source",
    "succession",
];
const NUMBER_FIELDS: [&str; 3] = ["peg_rate", "peg_band_pct", "conversion_rate"];
const INTEGER_FIELDS: [&str; 1] = ["market_cap_rank"];
const BOOLEAN_FIELDS: [&str; 4] = [
    "is_independent",
    "numeric_reused",
    "synthetic",
    "legal_tender_applicable",
];
/// v2.0.0 (ADR 0018): objects whose members are strings when present and not null (item 8 of docs/WRAPPER_VALIDATION.md).
const OBJECT_FIELDS: [(&str, &[&str]); 2] = [
    ("iso_withdrawn", &["text", "from", "to", "list_published"]),
    ("origin", &["text", "source"]),
];

type JsonMap = serde_json::Map<String, serde_json::Value>;

fn json_kind(v: &serde_json::Value) -> &'static str {
    match v {
        serde_json::Value::Null => "null",
        serde_json::Value::Bool(_) => "boolean",
        serde_json::Value::Number(_) => "number",
        serde_json::Value::String(_) => "string",
        serde_json::Value::Array(_) => "array",
        serde_json::Value::Object(_) => "object",
    }
}

fn malformed(path: &str, reason: &str) -> String {
    format!("malformed registry data: {}: {}", path, reason)
}

fn check_kind(v: &serde_json::Value, kind: &str, path: &str) -> Result<(), String> {
    let ok = match kind {
        "string" => v.is_string(),
        "number" => v.is_number(),
        "integer" => v.is_i64() || v.is_u64(),
        "boolean" => v.is_boolean(),
        "array" => v.is_array(),
        _ => v.is_object(),
    };
    if ok {
        Ok(())
    } else {
        Err(malformed(
            path,
            &format!("expected {}, got {}", kind, json_kind(v)),
        ))
    }
}

fn check_optional(obj: &JsonMap, key: &str, kind: &str, path: &str) -> Result<(), String> {
    match obj.get(key) {
        Some(v) if !v.is_null() => check_kind(v, kind, &format!("{}.{}", path, key)),
        _ => Ok(()),
    }
}

fn require<'a>(
    obj: &'a JsonMap,
    key: &str,
    kind: &str,
    path: &str,
) -> Result<&'a serde_json::Value, String> {
    let full = format!("{}.{}", path, key);
    let v = obj
        .get(key)
        .ok_or_else(|| malformed(&full, "required field is missing"))?;
    check_kind(v, kind, &full)?;
    Ok(v)
}

/// `minor_units_nullable` is true for `currencies.withdrawn` and `historical_non_iso`, where a null `minor_units` means
/// that no source gives the minor unit (v2.0.0, AYM); `lifetime_to_nullable` is true for `historical_non_iso`, where
/// `code_lifetime.to` is null when the record's source states no end.
fn some_false() -> Option<bool> {
    Some(false)
}

fn some_empty_string() -> Option<String> {
    Some(String::new())
}

/// True for an entry with a classification other than circulating, indexation or settlement: one of List One's X-codes,
/// whose active entry may have `minor_units` null (v2.0.0 B, item 4 of docs/WRAPPER_VALIDATION.md). An entry with no
/// classification is not one.
fn is_x_code(entry: &serde_json::Value) -> bool {
    matches!(entry.get("classification").and_then(|c| c.as_str()),
             Some(c) if !matches!(c, "circulating" | "indexation" | "settlement"))
}

fn validate_entry(
    entry: &serde_json::Value,
    path: &str,
    minor_units_nullable: bool,
    lifetime_to_nullable: bool,
) -> Result<(), String> {
    check_kind(entry, "object", path)?;
    let obj = entry.as_object().expect("checked above");
    let code = require(obj, "code", "string", path)?;
    require(obj, "name", "string", path)?;
    let minor_units = match obj.get("minor_units") {
        Some(v) if v.is_null() && minor_units_nullable => v,
        _ => require(obj, "minor_units", "integer", path)?,
    };
    if code.as_str() == Some("") {
        return Err(malformed(&format!("{}.code", path), "must not be empty"));
    }
    match minor_units.as_i64() {
        _ if minor_units.is_null() => {}
        Some(n) if (0..=MAX_MINOR_UNITS).contains(&n) => {}
        _ => {
            return Err(malformed(
                &format!("{}.minor_units", path),
                &format!(
                    "expected an integer from 0 to {}, got {}",
                    MAX_MINOR_UNITS, minor_units
                ),
            ))
        }
    }
    for key in STRING_FIELDS {
        check_optional(obj, key, "string", path)?;
    }
    for key in NUMBER_FIELDS {
        check_optional(obj, key, "number", path)?;
    }
    for key in INTEGER_FIELDS {
        check_optional(obj, key, "integer", path)?;
    }
    for key in BOOLEAN_FIELDS {
        check_optional(obj, key, "boolean", path)?;
    }
    check_optional(obj, "countries", "array", path)?;
    if let Some(countries) = obj.get("countries").and_then(|v| v.as_array()) {
        for (i, country) in countries.iter().enumerate() {
            let cpath = format!("{}.countries[{}]", path, i);
            check_kind(country, "object", &cpath)?;
            let cobj = country.as_object().expect("checked above");
            require(cobj, "code", "string", &cpath)?;
            check_optional(cobj, "name", "string", &cpath)?;
            check_optional(cobj, "relationship", "string", &cpath)?;
        }
    }
    for (key, members) in OBJECT_FIELDS {
        check_optional(obj, key, "object", path)?;
        if let Some(inner) = obj.get(key).and_then(|v| v.as_object()) {
            for member in members.iter() {
                check_optional(inner, member, "string", &format!("{}.{}", path, key))?;
            }
        }
    }
    check_optional(obj, "iso_entries", "array", path)?;
    if let Some(entries) = obj.get("iso_entries").and_then(|v| v.as_array()) {
        for (i, e) in entries.iter().enumerate() {
            let epath = format!("{}.iso_entries[{}]", path, i);
            check_kind(e, "object", &epath)?;
            let eobj = e.as_object().expect("checked above");
            for member in ["entity", "numeric", "text"] {
                check_optional(eobj, member, "string", &epath)?;
            }
        }
    }
    check_optional(obj, "code_lifetime", "object", path)?;
    if let Some(life) = obj.get("code_lifetime").and_then(|v| v.as_object()) {
        let lpath = format!("{}.code_lifetime", path);
        match life.get("to") {
            Some(v) if v.is_null() && lifetime_to_nullable => {}
            _ => {
                require(life, "to", "string", &lpath)?;
            }
        }
        check_optional(life, "from", "string", &lpath)?;
    }
    Ok(())
}

/// Entry fields whose explicit null is kept through `drop_null_fields` (v2.0.0 B): for these, null (List One's X-codes:
/// not stated) and absent (withdrawn and non-ISO entries: the old default, "" or false) mean different things. 2.0.0 C1
/// adds `numeric`: null on XFU (SIX amendment 157 shows none), absent on non-ISO entries.
const NULL_IS_NOT_ABSENT: [&str; 3] = ["central_bank", "is_independent", "numeric"];

/// The contract treats a null optional entry field as absent. serde would reject `null` for a field typed as a
/// plain `Vec`, so nulls are dropped from the entries before typed decoding (the other wrappers treat them as absent
/// by construction).
fn drop_null_fields(root: &mut serde_json::Value) {
    let lists: [(&str, &[&str]); 2] = [
        ("currencies", &["active", "withdrawn"]),
        (
            "non_iso",
            &[
                "cryptocurrencies",
                "stablecoins",
                "commodities",
                "special_purpose",
            ],
        ),
    ];
    if let Some(list) = root
        .get_mut("historical_non_iso")
        .and_then(|v| v.as_array_mut())
    {
        for entry in list {
            if let Some(obj) = entry.as_object_mut() {
                obj.retain(|k, v| !v.is_null() || NULL_IS_NOT_ABSENT.contains(&k.as_str()));
            }
        }
    }
    for (section, keys) in lists {
        if let Some(group) = root.get_mut(section).and_then(|v| v.as_object_mut()) {
            for key in keys {
                if let Some(list) = group.get_mut(*key).and_then(|v| v.as_array_mut()) {
                    for entry in list {
                        if let Some(obj) = entry.as_object_mut() {
                            obj.retain(|k, v| {
                                !v.is_null() || NULL_IS_NOT_ABSENT.contains(&k.as_str())
                            });
                        }
                    }
                }
            }
        }
    }
}

/// Checks the parsed JSON against the contract in docs/WRAPPER_VALIDATION.md.
fn validate_registry_data(root: &serde_json::Value) -> Result<(), String> {
    check_kind(root, "object", "$")?;
    let obj = root.as_object().expect("checked above");
    for section in ["meta", "source", "currencies", "non_iso"] {
        if let Some(v) = obj.get(section) {
            check_kind(v, "object", &format!("$.{}", section))?;
        }
    }
    let empty = JsonMap::new();
    let meta = obj
        .get("meta")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);
    let source = obj
        .get("source")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);
    check_optional(meta, "version", "string", "$.meta")?;
    check_optional(meta, "updated", "string", "$.meta")?;
    check_optional(source, "last_amendment_applied", "integer", "$.source")?;
    check_optional(source, "last_amendment_date", "string", "$.source")?;
    let lists: [(&str, &[&str]); 2] = [
        ("currencies", &["active", "withdrawn"]),
        (
            "non_iso",
            &[
                "cryptocurrencies",
                "stablecoins",
                "commodities",
                "special_purpose",
            ],
        ),
    ];
    for (section, keys) in lists {
        let group = obj
            .get(section)
            .and_then(|v| v.as_object())
            .unwrap_or(&empty);
        for key in keys {
            if let Some(list) = group.get(*key) {
                let lpath = format!("$.{}.{}", section, key);
                check_kind(list, "array", &lpath)?;
                for (i, entry) in list.as_array().expect("checked above").iter().enumerate() {
                    validate_entry(
                        entry,
                        &format!("{}[{}]", lpath, i),
                        *key == "withdrawn" || (*key == "active" && is_x_code(entry)),
                        false,
                    )?;
                }
            }
        }
    }
    // v2.0.0 (ADR 0018): the codes ISO never listed, a top-level array.
    if let Some(list) = obj.get("historical_non_iso") {
        check_kind(list, "array", "$.historical_non_iso")?;
        for (i, entry) in list.as_array().expect("checked above").iter().enumerate() {
            validate_entry(entry, &format!("$.historical_non_iso[{}]", i), true, true)?;
        }
    }
    Ok(())
}

/// Loads the canonical iso4217.json data at compile time via `include_str!()`.
/// Provides lookup methods for active, withdrawn, and non-ISO currencies.
///
/// # Examples
///
/// ```rust
/// # use iso4217::CurrencyRegistry;
/// let registry = CurrencyRegistry::load().unwrap();
/// let usd = registry.active("USD").unwrap();
/// let pegged = registry.pegged_to("USD");
///
/// for c in registry.all_active() {
///     println!("{}", c);
/// }
/// ```
#[derive(Debug)]
pub struct CurrencyRegistry {
    version: String,
    updated: String,
    amendment: u32,
    amendment_date: String,
    active: HashMap<String, Currency>,
    withdrawn: HashMap<String, Currency>,
    non_iso: HashMap<String, Currency>,
    historical_non_iso: HashMap<String, Currency>,
    all: HashMap<String, Currency>,
    // File order beside each map (lookup stays O(1) in the map; collections walk the order). Each code is listed once, at
    // the position of its first entry; the map holds the entry that wins (ADR 0015, D3), the same as Python's dict.
    active_order: Vec<String>,
    withdrawn_order: Vec<String>,
    non_iso_order: Vec<String>,
    historical_non_iso_order: Vec<String>,
    all_order: Vec<String>,
}

/// Inserts `currency` under `code`, recording the code in `order` the first time it is seen. A repeated code keeps its
/// first position and takes the later entry (ADR 0015, D3).
fn insert_in_order(
    map: &mut HashMap<String, Currency>,
    order: &mut Vec<String>,
    code: String,
    currency: Currency,
) {
    if !map.contains_key(&code) {
        order.push(code.clone());
    }
    map.insert(code, currency);
}

impl CurrencyRegistry {
    /// Load the registry from the embedded JSON data.
    ///
    /// This parses the JSON at call time. The data is embedded in the binary
    /// at compile time — no file I/O, no network calls.
    ///
    /// # Errors
    ///
    /// Returns `Err` if the embedded JSON is malformed: not valid JSON, or outside the
    /// contract in docs/WRAPPER_VALIDATION.md. The text starts with
    /// `malformed registry data: ` followed by the JSON path and the reason. This should
    /// never happen with a valid registry file, but is surfaced for safety.
    pub fn load() -> Result<Self, String> {
        Self::load_from_str(REGISTRY_JSON)
    }

    /// Builds a registry from JSON text: generic parse, strict validation, typed decoding.
    fn load_from_str(json: &str) -> Result<Self, String> {
        let mut value: serde_json::Value = serde_json::from_str(json)
            .map_err(|e| format!("malformed registry data: $: invalid JSON: {}", e))?;
        validate_registry_data(&value)?;
        drop_null_fields(&mut value);
        let raw: RawRegistry = serde_json::from_value(value)
            .map_err(|e| format!("malformed registry data: $: {}", e))?;

        let mut active = HashMap::new();
        let mut withdrawn = HashMap::new();
        let mut non_iso = HashMap::new();
        let mut all = HashMap::new();
        let mut active_order = Vec::new();
        let mut withdrawn_order = Vec::new();
        let mut non_iso_order = Vec::new();
        let mut historical_non_iso = HashMap::new();
        let mut historical_non_iso_order = Vec::new();
        let mut all_order = Vec::new();

        // Active currencies
        if let Some(ref currencies) = raw.currencies {
            if let Some(ref active_list) = currencies.active {
                for c in active_list {
                    let code = c.code.clone();
                    let currency = Currency::from(c.clone());
                    insert_in_order(&mut active, &mut active_order, code, currency);
                }
            }

            // Withdrawn currencies
            if let Some(ref withdrawn_list) = currencies.withdrawn {
                for c in withdrawn_list {
                    let code = c.code.clone();
                    let currency = Currency::from(c.clone());
                    insert_in_order(&mut withdrawn, &mut withdrawn_order, code, currency);
                }
            }
        }

        // Non-ISO currencies
        if let Some(ref non_iso_data) = raw.non_iso {
            let categories: Vec<&Option<Vec<RawCurrency>>> = vec![
                &non_iso_data.cryptocurrencies,
                &non_iso_data.stablecoins,
                &non_iso_data.commodities,
                &non_iso_data.special_purpose,
            ];

            for category in categories {
                if let Some(list) = category {
                    for c in list {
                        let code = c.code.clone();
                        let currency = Currency::from(c.clone());
                        insert_in_order(&mut non_iso, &mut non_iso_order, code, currency);
                    }
                }
            }
        }

        // Codes ISO never listed (ADR 0018, v2.0.0): a top-level list, beside non_iso.
        if let Some(ref list) = raw.historical_non_iso {
            for c in list {
                let code = c.code.clone();
                let currency = Currency::from(c.clone());
                insert_in_order(
                    &mut historical_non_iso,
                    &mut historical_non_iso_order,
                    code,
                    currency,
                );
            }
        }

        // currency() resolves in the documented order, active then withdrawn then non-ISO then historical_non_iso, and the
        // earliest section wins (ADR 0015, D1 and Amendment 2). Within a section the last entry for a code wins and the
        // collection has one entry per code (D3). The sections are walked in file order, so all_currencies() lists them
        // in that order too.
        for (section, order) in [
            (&active, &active_order),
            (&withdrawn, &withdrawn_order),
            (&non_iso, &non_iso_order),
            (&historical_non_iso, &historical_non_iso_order),
        ] {
            for code in order.iter() {
                let currency = &section[code];
                if !all.contains_key(code) {
                    all_order.push(code.clone());
                }
                all.entry(code.clone()).or_insert_with(|| currency.clone());
            }
        }

        let version = raw
            .meta
            .as_ref()
            .and_then(|m| m.version.clone())
            .unwrap_or_else(|| "unknown".to_string());

        let updated = raw
            .meta
            .as_ref()
            .and_then(|m| m.updated.clone())
            .unwrap_or_else(|| "unknown".to_string());

        let amendment = raw
            .source
            .as_ref()
            .and_then(|s| s.last_amendment_applied)
            .unwrap_or(0);

        let amendment_date = raw
            .source
            .as_ref()
            .and_then(|s| s.last_amendment_date.clone())
            .unwrap_or_else(|| "unknown".to_string());

        Ok(CurrencyRegistry {
            version,
            updated,
            amendment,
            amendment_date,
            active,
            withdrawn,
            non_iso,
            historical_non_iso,
            all,
            active_order,
            withdrawn_order,
            non_iso_order,
            historical_non_iso_order,
            all_order,
        })
    }

    // -- Metadata -----------------------------------------------------------

    /// Semantic version of the registry data.
    pub fn version(&self) -> &str {
        &self.version
    }

    /// Date the registry was last updated (ISO 8601).
    pub fn updated(&self) -> &str {
        &self.updated
    }

    /// Most recent ISO 4217 amendment number applied.
    pub fn amendment(&self) -> u32 {
        self.amendment
    }

    /// Date of the most recent amendment applied.
    pub fn amendment_date(&self) -> &str {
        &self.amendment_date
    }

    // -- Lookup methods -----------------------------------------------------

    /// Look up any currency by code (case-insensitive).
    ///
    /// Searches active, withdrawn, non-ISO and historical_non_iso currencies in that order. A code in more than one section
    /// resolves to the first of: active, withdrawn, non-ISO, historical_non_iso. Within one section a repeated code keeps
    /// its last entry. A code that left `withdrawn` for historical_non_iso in v2.0.0 (MXN_OLD, MCF, ...) is still
    /// found here (ADR 0018).
    pub fn currency(&self, code: &str) -> Option<&Currency> {
        self.all.get(&code.to_uppercase())
    }

    /// Look up an active ISO 4217 currency by code (case-insensitive).
    pub fn active(&self, code: &str) -> Option<&Currency> {
        self.active.get(&code.to_uppercase())
    }

    /// Look up a withdrawn ISO 4217 currency by code (case-insensitive).
    pub fn withdrawn(&self, code: &str) -> Option<&Currency> {
        self.withdrawn.get(&code.to_uppercase())
    }

    /// Look up a non-ISO currency by code (case-insensitive).
    pub fn non_iso(&self, code: &str) -> Option<&Currency> {
        self.non_iso.get(&code.to_uppercase())
    }

    /// Look up a code ISO never listed (ADR 0018, v2.0.0), case-insensitive: MXN_OLD and the codes Unicode CLDR lists.
    pub fn historical_non_iso(&self, code: &str) -> Option<&Currency> {
        self.historical_non_iso.get(&code.to_uppercase())
    }

    // -- Collection accessors -----------------------------------------------
    //
    // Every collection is in file order: the order of the entries in iso4217.json, section by section, one entry per code
    // (ADR 0015). The same order as the Python, JavaScript and Go wrappers.

    /// The active currencies in file order. Every filter below starts from this order.
    fn active_in_order(&self) -> impl Iterator<Item = &Currency> + '_ {
        self.active_order.iter().map(move |code| &self.active[code])
    }

    /// Return all active ISO 4217 currencies, in file order.
    pub fn all_active(&self) -> Vec<&Currency> {
        self.active_in_order().collect()
    }

    /// Return all withdrawn ISO 4217 currencies, in file order.
    pub fn all_withdrawn(&self) -> Vec<&Currency> {
        self.withdrawn_order
            .iter()
            .map(|code| &self.withdrawn[code])
            .collect()
    }

    /// Return all non-ISO currencies, in file order (cryptocurrencies, stablecoins, commodities, special purpose).
    pub fn all_non_iso(&self) -> Vec<&Currency> {
        self.non_iso_order
            .iter()
            .map(|code| &self.non_iso[code])
            .collect()
    }

    /// Return the codes ISO never listed (ADR 0018, v2.0.0), in file order.
    pub fn all_historical_non_iso(&self) -> Vec<&Currency> {
        self.historical_non_iso_order
            .iter()
            .map(|code| &self.historical_non_iso[code])
            .collect()
    }

    /// Return all currencies across all categories: active, then withdrawn, then non-ISO, then historical_non_iso, each in
    /// file order, one entry per code (a code in more than one section appears once, where its earliest section lists it).
    pub fn all_currencies(&self) -> Vec<&Currency> {
        self.all_order.iter().map(|code| &self.all[code]).collect()
    }

    // -- Filtering ----------------------------------------------------------

    /// Find all active currencies pegged to a specific anchor currency.
    ///
    /// Only currencies with `peg_type == Some("single")` are considered — a
    /// currency pegged to a basket or an undisclosed mix (e.g. MAD's
    /// `"EUR+USD basket"`) is not "pegged to USD" just because `"USD"`
    /// appears in its `pegged_to` description, even though the anchor is a
    /// component of the basket. Use [`all_active`](Self::all_active) and
    /// inspect `peg_type`/`pegged_to` directly for basket-aware search.
    ///
    /// ```rust
    /// # use iso4217::CurrencyRegistry;
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// let usd_pegged = registry.pegged_to("USD");
    /// for c in usd_pegged {
    ///     println!("{} is pegged to USD", c.code);
    /// }
    /// ```
    pub fn pegged_to(&self, anchor_code: &str) -> Vec<&Currency> {
        let anchor = anchor_code.to_uppercase();
        self.active_in_order()
            .filter(|c| {
                c.peg_type.as_deref() == Some("single")
                    && c.pegged_to
                        .as_ref()
                        .map(|p| p.to_uppercase() == anchor)
                        .unwrap_or(false)
            })
            .collect()
    }

    /// Return all active currencies that are independently floating.
    pub fn independent(&self) -> Vec<&Currency> {
        self.active_in_order()
            .filter(|c| c.is_independent == Some(true))
            .collect()
    }

    /// Find all active currencies with a specific number of minor units.
    ///
    /// ```rust
    /// # use iso4217::CurrencyRegistry;
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// let three_decimal = registry.with_minor_units(3);
    /// // Returns BHD, JOD, KWD, LYD, OMR, TND, IQD
    /// ```
    pub fn with_minor_units(&self, n: u8) -> Vec<&Currency> {
        self.active_in_order()
            .filter(|c| c.minor_units == Some(n))
            .collect()
    }

    /// Find all active currencies where a country is the issuer.
    pub fn issued_by(&self, country_code: &str) -> Vec<&Currency> {
        let code = country_code.to_uppercase();
        self.active_in_order()
            .filter(|c| {
                c.countries
                    .iter()
                    .any(|country| country.code == code && country.relationship == "issuing")
            })
            .collect()
    }

    /// Find all active currencies used in a country (any relationship).
    pub fn used_in(&self, country_code: &str) -> Vec<&Currency> {
        let code = country_code.to_uppercase();
        self.active_in_order()
            .filter(|c| c.countries.iter().any(|country| country.code == code))
            .collect()
    }

    /// Find all active currencies with the given classification.
    ///
    /// `cls` is one of `"circulating"`, `"fund"`, `"settlement"`, `"indexation"`,
    /// `"precious_metal"`, `"supranational_unit"`, `"bond_market_unit"`, `"testing"`
    /// or `"no_currency"` (ADR 0003 and its Amendment 1). Returns an empty `Vec` if none match.
    ///
    /// ```rust
    /// # use iso4217::CurrencyRegistry;
    /// # let registry = CurrencyRegistry::load().unwrap();
    /// let funds = registry.by_classification("fund");
    /// assert!(!funds.is_empty());
    /// ```
    pub fn by_classification(&self, cls: &str) -> Vec<&Currency> {
        self.active_in_order()
            .filter(|c| c.classification.as_deref() == Some(cls))
            .collect()
    }

    // -- Statistics ---------------------------------------------------------

    /// Number of active ISO 4217 currencies.
    pub fn active_count(&self) -> usize {
        self.active.len()
    }

    /// Number of withdrawn ISO 4217 currencies.
    pub fn withdrawn_count(&self) -> usize {
        self.withdrawn.len()
    }

    /// Number of non-ISO currencies.
    pub fn non_iso_count(&self) -> usize {
        self.non_iso.len()
    }

    /// Number of active currencies that are pegged.
    pub fn pegged_count(&self) -> usize {
        self.active.values().filter(|c| c.is_pegged()).count()
    }

    /// Number of active currencies that float independently.
    pub fn independent_count(&self) -> usize {
        self.active
            .values()
            .filter(|c| c.is_independent == Some(true))
            .count()
    }

    /// Return a summary with registry statistics.
    pub fn summary(&self) -> RegistrySummary {
        let mut minor_units_distribution = HashMap::new();
        for c in self.active.values() {
            if let Some(n) = c.minor_units {
                *minor_units_distribution.entry(n).or_insert(0) += 1;
            }
        }

        RegistrySummary {
            version: self.version.clone(),
            updated: self.updated.clone(),
            amendment: self.amendment,
            active_currencies: self.active.len(),
            withdrawn_currencies: self.withdrawn.len(),
            non_iso_currencies: self.non_iso.len(),
            pegged_currencies: self.pegged_count(),
            independent_currencies: self.independent_count(),
            minor_units_distribution,
        }
    }

    // -- Existence check ----------------------------------------------------

    /// Check if a currency code exists in the registry (any category).
    pub fn contains(&self, code: &str) -> bool {
        self.all.contains_key(&code.to_uppercase())
    }

    // -- Iteration ----------------------------------------------------------

    /// Iterate over all active currencies, in file order.
    pub fn iter(&self) -> impl Iterator<Item = &Currency> + '_ {
        self.active_in_order()
    }
}

impl fmt::Display for CurrencyRegistry {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "CurrencyRegistry(version={}, active={}, withdrawn={}, non_iso={})",
            self.version,
            self.active.len(),
            self.withdrawn.len(),
            self.non_iso.len()
        )
    }
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    fn registry() -> CurrencyRegistry {
        CurrencyRegistry::load().expect("Failed to load registry")
    }

    #[test]
    fn malformed_registry_fixture_is_rejected_with_the_prefix_and_the_path() {
        let raw = std::fs::read_to_string("../../tests/cross_language_consistency.json")
            .expect("failed to read fixture");
        let fixture: serde_json::Value =
            serde_json::from_str(&raw).expect("failed to parse fixture");
        let tests = &fixture["malformed_registry_tests"];
        let malformed = tests["malformed"].as_array().expect("malformed list");
        assert!(
            malformed.len() >= 30,
            "fixture has only {} malformed cases",
            malformed.len()
        );
        for case in malformed {
            let id = case["id"].as_str().unwrap();
            let path = case["path"].as_str().unwrap();
            let text = serde_json::to_string(&case["registry"]).unwrap();
            match CurrencyRegistry::load_from_str(&text) {
                Ok(_) => panic!("{}: the registry was accepted", id),
                Err(msg) => {
                    assert!(
                        msg.starts_with("malformed registry data: "),
                        "{}: {}",
                        id,
                        msg
                    );
                    assert!(
                        msg.contains(path),
                        "{}: expected path {} in: {}",
                        id,
                        path,
                        msg
                    );
                }
            }
        }
    }

    #[test]
    fn valid_fixture_registries_are_accepted() {
        let raw = std::fs::read_to_string("../../tests/cross_language_consistency.json")
            .expect("failed to read fixture");
        let fixture: serde_json::Value =
            serde_json::from_str(&raw).expect("failed to parse fixture");
        for case in fixture["malformed_registry_tests"]["valid"]
            .as_array()
            .expect("valid list")
        {
            let text = serde_json::to_string(&case["registry"]).unwrap();
            if let Err(msg) = CurrencyRegistry::load_from_str(&text) {
                panic!("{}: {}", case["id"], msg);
            }
        }
    }

    // v2.0.0: a withdrawn record may have minor_units null (no source gives it, AYM). The value is None, the try_
    // conversions return MinorError::UnknownMinorUnits, and the plain ones panic instead of guessing a scale.
    fn unknown_minor_units_registry() -> CurrencyRegistry {
        CurrencyRegistry::load_from_str(
            r#"{"currencies": {"withdrawn": [{"code": "ZZZ", "name": "Z", "minor_units": null}]}}"#,
        )
        .expect("a withdrawn null minor_units must load")
    }

    #[test]
    fn a_withdrawn_null_minor_unit_is_none_and_try_conversions_fail() {
        let reg = unknown_minor_units_registry();
        let z = reg.withdrawn("ZZZ").expect("ZZZ");
        assert_eq!(z.minor_units, None);
        assert_eq!(z.try_to_minor(1.0), Err(MinorError::UnknownMinorUnits));
        assert_eq!(z.try_to_minor(f64::NAN), Err(MinorError::UnknownMinorUnits));
        assert_eq!(z.try_from_minor(1), Err(MinorError::UnknownMinorUnits));
        assert_eq!(z.try_format(1.0), Err(MinorError::UnknownMinorUnits));
        assert_eq!(z.try_format(f64::NAN), Err(MinorError::UnknownMinorUnits));
        assert_eq!(
            MinorError::UnknownMinorUnits.to_string(),
            "no known minor unit"
        );
        assert!(z.to_string().contains("minor_units=null"));
    }

    #[test]
    #[should_panic(expected = "ZZZ has no known minor unit")]
    fn to_minor_panics_on_an_unknown_minor_unit() {
        unknown_minor_units_registry()
            .withdrawn("ZZZ")
            .unwrap()
            .to_minor(1.0);
    }

    #[test]
    #[should_panic(expected = "ZZZ has no known minor unit")]
    fn from_minor_panics_on_an_unknown_minor_unit() {
        unknown_minor_units_registry()
            .withdrawn("ZZZ")
            .unwrap()
            .from_minor(1);
    }

    #[test]
    #[should_panic(expected = "ZZZ has no known minor unit")]
    fn format_panics_on_an_unknown_minor_unit() {
        unknown_minor_units_registry()
            .withdrawn("ZZZ")
            .unwrap()
            .format(1.0);
    }

    #[test]
    fn an_active_null_minor_unit_is_still_malformed() {
        let err = CurrencyRegistry::load_from_str(
            r#"{"currencies": {"active": [{"code": "ZZZ", "name": "Z", "minor_units": null}]}}"#,
        )
        .unwrap_err();
        assert!(
            err.contains("$.currencies.active[0].minor_units"),
            "{}",
            err
        );
    }

    #[test]
    fn invalid_json_is_a_malformed_registry_error() {
        let err = CurrencyRegistry::load_from_str("{").unwrap_err();
        assert!(
            err.starts_with("malformed registry data: $: invalid JSON"),
            "{}",
            err
        );
    }

    #[test]
    fn test_load_registry() {
        let reg = registry();
        assert!(!reg.version().is_empty());
        assert!(reg.active_count() > 50, "Expected >50 active currencies");
        assert!(reg.withdrawn_count() > 0, "Expected withdrawn currencies");
    }

    #[test]
    fn test_lookup_usd() {
        let reg = registry();
        let usd = reg.active("USD").expect("USD should exist");
        assert_eq!(usd.code, "USD");
        assert_eq!(usd.numeric.as_deref(), Some("840"));
        assert_eq!(usd.minor_units, Some(2));
        assert_eq!(usd.name, "US Dollar");
        assert_eq!(usd.is_independent, Some(true));
        assert!(!usd.is_pegged());
    }

    #[test]
    fn test_lookup_case_insensitive() {
        let reg = registry();
        assert!(reg.active("usd").is_some());
        assert!(reg.active("Usd").is_some());
        assert!(reg.active("USD").is_some());
    }

    #[test]
    fn test_lookup_jpy() {
        let reg = registry();
        let jpy = reg.active("JPY").expect("JPY should exist");
        assert_eq!(jpy.minor_units, Some(0));
        assert_eq!(jpy.to_minor(500.0), 500);
        assert_eq!(jpy.from_minor(500), 500.0);
    }

    #[test]
    fn test_lookup_kwd() {
        let reg = registry();
        let kwd = reg.active("KWD").expect("KWD should exist");
        assert_eq!(kwd.minor_units, Some(3));
        assert_eq!(kwd.to_minor(1.500), 1500);
        assert_eq!(kwd.from_minor(1500), 1.5);
    }

    #[test]
    fn test_to_minor_usd() {
        let reg = registry();
        let usd = reg.active("USD").unwrap();
        assert_eq!(usd.to_minor(100.50), 10050);
        assert_eq!(usd.to_minor(0.01), 1);
        assert_eq!(usd.to_minor(0.00), 0);
    }

    #[test]
    fn test_from_minor_usd() {
        let reg = registry();
        let usd = reg.active("USD").unwrap();
        assert_eq!(usd.from_minor(10050), 100.5);
        assert_eq!(usd.from_minor(1), 0.01);
    }

    #[test]
    #[should_panic(expected = "Cannot convert NaN")]
    fn test_to_minor_nan_panics() {
        let reg = registry();
        let usd = reg.active("USD").unwrap();
        usd.to_minor(f64::NAN);
    }

    #[test]
    #[should_panic(expected = "Cannot convert NaN")]
    fn test_to_minor_infinity_panics() {
        let reg = registry();
        let usd = reg.active("USD").unwrap();
        usd.to_minor(f64::INFINITY);
    }

    #[test]
    fn test_format_usd() {
        let reg = registry();
        let usd = reg.active("USD").unwrap();
        assert_eq!(usd.format(100.50), "$100.50");
        assert_eq!(usd.format(0.99), "$0.99");
        assert_eq!(usd.format(1000.00), "$1,000.00");
    }

    #[test]
    fn test_format_jpy() {
        let reg = registry();
        let jpy = reg.active("JPY").unwrap();
        assert_eq!(jpy.format(500.0), "¥500");
    }

    #[test]
    fn test_pegged_currencies() {
        let reg = registry();
        let usd_pegged = reg.pegged_to("USD");
        // AED, SAR, QAR, JOD, BHD, OMR, HKD should all be pegged to USD
        assert!(!usd_pegged.is_empty());
        let codes: Vec<&str> = usd_pegged.iter().map(|c| c.code.as_str()).collect();
        assert!(codes.contains(&"AED"));
        assert!(codes.contains(&"SAR"));
    }

    #[test]
    fn test_aed_peg() {
        let reg = registry();
        let aed = reg.active("AED").unwrap();
        assert_eq!(aed.pegged_to.as_deref(), Some("USD"));
        assert_eq!(aed.is_independent, Some(false));
        assert!(aed.is_pegged());
        assert_eq!(aed.peg_rate, Some(3.6725));
    }

    #[test]
    fn test_dkk_peg() {
        let reg = registry();
        let dkk = reg.active("DKK").unwrap();
        assert_eq!(dkk.pegged_to.as_deref(), Some("EUR"));
        assert_eq!(dkk.peg_band_pct, Some(2.25));
    }

    #[test]
    fn test_withdrawn_dem() {
        let reg = registry();
        let dem = reg.withdrawn("DEM").expect("DEM should exist");
        assert_eq!(dem.name, "German Mark");
        assert_eq!(dem.replaced_by.as_deref(), Some("EUR"));
        assert_eq!(dem.conversion_rate, Some(1.95583));
    }

    #[test]
    fn test_non_iso_btc() {
        let reg = registry();
        let btc = reg.non_iso("BTC").expect("BTC should exist");
        assert_eq!(btc.minor_units, Some(8));
        assert_eq!(btc.to_minor(0.000_000_01), 1);
    }

    #[test]
    fn test_contains() {
        let reg = registry();
        assert!(reg.contains("USD"));
        assert!(reg.contains("usd"));
        assert!(!reg.contains("QQQ")); // XXX is an active ISO code since v2.0.0
    }

    #[test]
    fn test_with_minor_units() {
        let reg = registry();
        let three = reg.with_minor_units(3);
        let codes: Vec<&str> = three.iter().map(|c| c.code.as_str()).collect();
        assert!(codes.contains(&"KWD"));
        assert!(codes.contains(&"BHD"));
        assert!(codes.contains(&"OMR"));
        assert!(codes.contains(&"JOD"));
        assert!(codes.contains(&"TND"));
        assert!(codes.contains(&"LYD"));
        assert!(codes.contains(&"IQD"));
    }

    #[test]
    fn test_independent() {
        let reg = registry();
        let independent = reg.independent();
        let codes: Vec<&str> = independent.iter().map(|c| c.code.as_str()).collect();
        assert!(codes.contains(&"USD"));
        assert!(codes.contains(&"EUR"));
        assert!(codes.contains(&"JPY"));
        // Pegged currencies should not be in independent list
        assert!(!codes.contains(&"AED"));
    }

    #[test]
    fn test_summary() {
        let reg = registry();
        let summary = reg.summary();
        assert_eq!(summary.active_currencies, reg.active_count());
        assert!(summary.pegged_currencies > 0);
        assert!(summary.independent_currencies > 0);
        assert!(summary.minor_units_distribution.contains_key(&2));
    }

    #[test]
    fn test_issuing_countries() {
        let reg = registry();
        let chf = reg.active("CHF").unwrap();
        let issuing = chf.issuing_countries();
        assert_eq!(issuing.len(), 1);
        assert_eq!(issuing[0].code, "CH");
        assert_eq!(issuing[0].relationship, "issuing");
    }

    #[test]
    fn test_adopting_countries() {
        let reg = registry();
        let usd = reg.active("USD").unwrap();
        let adopting = usd.adopting_countries();
        let codes: Vec<&str> = adopting.iter().map(|c| c.code.as_str()).collect();
        assert!(codes.contains(&"EC")); // Ecuador
        assert!(codes.contains(&"PA")); // Panama
        assert!(codes.contains(&"SV")); // El Salvador
    }

    // -----------------------------------------------------------------
    // Cross-language consistency (issue #4)
    //
    // Ports tests/cross_language_consistency.json — the same file
    // tests/test_wrappers.py checks for the Python wrapper — so a
    // divergence between wrappers shows up here instead of only in
    // Python. Path is relative to the crate root (wrappers/rust), which
    // is `cargo test`'s working directory.
    // -----------------------------------------------------------------

    #[derive(Deserialize)]
    struct ClcConversion {
        major: f64,
        minor: i64,
        #[serde(default)]
        lossy: bool,
    }

    #[derive(Deserialize)]
    struct ClcFormatting {
        major: f64,
        formatted: String,
    }

    #[derive(Deserialize)]
    struct ClcTestVector {
        code: String,
        minor_units: u8,
        #[serde(default)]
        is_independent: Option<bool>,
        #[serde(default)]
        is_pegged: Option<bool>,
        #[serde(default)]
        pegged_to: Option<String>,
        #[serde(default)]
        peg_type: Option<String>,
        #[serde(default)]
        peg_rate: Option<f64>,
        #[serde(default)]
        peg_band_pct: Option<f64>,
        #[serde(default)]
        withdrawn: bool,
        #[serde(default)]
        replaced_by: Option<String>,
        #[serde(default)]
        conversion_rate: Option<f64>,
        #[serde(default)]
        conversions: Vec<ClcConversion>,
        #[serde(default)]
        formatting: Vec<ClcFormatting>,
    }

    #[derive(Deserialize)]
    struct ClcLookupTest {
        method: String,
        lookups: Vec<String>,
        #[serde(default)]
        expected_code: Option<String>,
        #[serde(default)]
        expected_null: bool,
    }

    #[derive(Deserialize)]
    #[serde(untagged)]
    enum ClcArgument {
        Str(String),
        Num(f64),
    }

    #[derive(Deserialize)]
    struct ClcFilterTest {
        method: String,
        #[serde(default)]
        argument: Option<ClcArgument>,
        #[serde(default)]
        expected_contains: Vec<String>,
        #[serde(default)]
        expected_not_contains: Vec<String>,
    }

    #[derive(Deserialize)]
    struct ClcSummaryTest {
        expected_keys: Vec<String>,
    }

    #[derive(Deserialize)]
    struct CrossLanguageConsistency {
        test_vectors: Vec<ClcTestVector>,
        #[serde(default)]
        lookup_tests: Vec<ClcLookupTest>,
        #[serde(default)]
        filter_tests: Vec<ClcFilterTest>,
        #[serde(default)]
        summary_tests: Vec<ClcSummaryTest>,
    }

    fn load_consistency_vectors() -> CrossLanguageConsistency {
        let raw = std::fs::read_to_string("../../tests/cross_language_consistency.json")
            .expect("failed to read cross_language_consistency.json");
        serde_json::from_str(&raw).expect("failed to parse cross_language_consistency.json")
    }

    // Rust-idiom translation of the JSON's "method" field for lookup_tests.
    // Method names ("active", "withdrawn", "currency") happen to already
    // be valid Rust identifiers, but Rust has no dynamic dispatch by
    // string, so this is an explicit match rather than reflection.
    fn clc_lookup<'a>(reg: &'a CurrencyRegistry, method: &str, code: &str) -> Option<&'a Currency> {
        match method {
            "active" => reg.active(code),
            "withdrawn" => reg.withdrawn(code),
            "currency" => reg.currency(code),
            other => panic!("no Rust mapping for lookup method '{other}'"),
        }
    }

    // Rust-idiom translation of the JSON's "method" field for filter_tests
    // ("pegged_to", "with_minor_units", "independent").
    fn clc_filter<'a>(reg: &'a CurrencyRegistry, test: &ClcFilterTest) -> Vec<&'a Currency> {
        match test.method.as_str() {
            "pegged_to" => {
                let arg = match &test.argument {
                    Some(ClcArgument::Str(s)) => s,
                    _ => panic!("pegged_to argument is not a string"),
                };
                reg.pegged_to(arg)
            }
            "with_minor_units" => {
                let arg = match &test.argument {
                    Some(ClcArgument::Num(n)) => *n as u8,
                    _ => panic!("with_minor_units argument is not a number"),
                };
                reg.with_minor_units(arg)
            }
            "independent" => reg.independent(),
            "by_classification" => {
                let arg = match &test.argument {
                    Some(ClcArgument::Str(s)) => s,
                    _ => panic!("by_classification argument is not a string"),
                };
                reg.by_classification(arg)
            }
            other => panic!("no Rust mapping for filter method '{other}'"),
        }
    }

    // RegistrySummary's field names are already snake_case and match the
    // JSON's expected_keys verbatim (unlike Go's PascalCase field names
    // requiring a json-tag reflection check, or JS's intentionally
    // camelCase summary() requiring a key-name map — see those wrappers'
    // tests for that divergence). Because Rust field access is checked at
    // compile time, listing the real field names here means a rename that
    // breaks this contract fails the build, not just this assertion.
    fn clc_summary_has_key(key: &str) -> bool {
        matches!(
            key,
            "version"
                | "updated"
                | "active_currencies"
                | "withdrawn_currencies"
                | "non_iso_currencies"
                | "pegged_currencies"
                | "independent_currencies"
                | "minor_units_distribution"
        )
    }

    #[test]
    fn test_cross_language_consistency_conversion_vectors() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found in registry", v.code));
            for conv in &v.conversions {
                let result = c.to_minor(conv.major);
                assert_eq!(
                    result, conv.minor,
                    "{}.to_minor({}) = {}, expected {}",
                    v.code, conv.major, result, conv.minor
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_conversion_round_trip() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found in registry", v.code));
            for conv in &v.conversions {
                // "lossy" entries are rounding-boundary values not exactly
                // representable in integer minor units (e.g. USD 100.005
                // rounds to 10001, whose true inverse is 100.01, not the
                // original 100.005).
                if conv.lossy {
                    continue;
                }
                let back = c.from_minor(conv.minor);
                assert_eq!(
                    back, conv.major,
                    "{} round-trip failed: {} -> {} -> {}",
                    v.code, conv.major, conv.minor, back
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_conversion_handles_zero() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found", v.code));
            assert_eq!(c.to_minor(0.0), 0, "{}.to_minor(0.0) should be 0", v.code);
            assert_eq!(
                c.from_minor(0),
                0.0,
                "{}.from_minor(0) should be 0.0",
                v.code
            );
        }
    }

    #[test]
    fn test_cross_language_consistency_formatting_vectors() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found in registry", v.code));
            for fmt_vec in &v.formatting {
                let result = c.format(fmt_vec.major);
                assert_eq!(
                    result, fmt_vec.formatted,
                    "{}.format({}) = '{}', expected '{}'",
                    v.code, fmt_vec.major, result, fmt_vec.formatted
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_minor_units_values() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found", v.code));
            assert_eq!(
                c.minor_units,
                Some(v.minor_units),
                "{}.minor_units = {:?}, expected {}",
                v.code,
                c.minor_units,
                v.minor_units
            );
        }
    }

    #[test]
    fn test_cross_language_consistency_peg_properties() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found", v.code));

            if let Some(expected) = v.is_independent {
                assert_eq!(
                    c.is_independent,
                    Some(expected),
                    "{}.is_independent = {:?}, expected {}",
                    v.code,
                    c.is_independent,
                    expected
                );
            }
            if let Some(expected) = v.is_pegged {
                assert_eq!(
                    c.is_pegged(),
                    expected,
                    "{}.is_pegged() = {}, expected {}",
                    v.code,
                    c.is_pegged(),
                    expected
                );
            }
            if let Some(expected) = &v.pegged_to {
                assert_eq!(
                    c.pegged_to.as_deref(),
                    Some(expected.as_str()),
                    "{}.pegged_to mismatch",
                    v.code
                );
            }
            if let Some(expected) = &v.peg_type {
                assert_eq!(
                    c.peg_type.as_deref(),
                    Some(expected.as_str()),
                    "{}.peg_type mismatch",
                    v.code
                );
            }
            if let Some(expected) = v.peg_rate {
                assert_eq!(c.peg_rate, Some(expected), "{}.peg_rate mismatch", v.code);
            }
            if let Some(expected) = v.peg_band_pct {
                assert_eq!(
                    c.peg_band_pct,
                    Some(expected),
                    "{}.peg_band_pct mismatch",
                    v.code
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_withdrawn_properties() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            if !v.withdrawn {
                continue;
            }
            let c = reg
                .currency(&v.code)
                .unwrap_or_else(|| panic!("{} not found", v.code));
            if let Some(expected) = &v.replaced_by {
                assert_eq!(
                    c.replaced_by.as_deref(),
                    Some(expected.as_str()),
                    "{}.replaced_by mismatch",
                    v.code
                );
            }
            if let Some(expected) = v.conversion_rate {
                assert_eq!(
                    c.conversion_rate,
                    Some(expected),
                    "{}.conversion_rate mismatch",
                    v.code
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_case_insensitive_lookup() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for t in &vectors.lookup_tests {
            if t.expected_null {
                for code in &t.lookups {
                    let result = clc_lookup(&reg, &t.method, code);
                    assert!(
                        result.is_none(),
                        "{}('{}') should return None",
                        t.method,
                        code
                    );
                }
            } else {
                let expected_code = t.expected_code.as_deref().expect("expected_code missing");
                for code in &t.lookups {
                    let result = clc_lookup(&reg, &t.method, code);
                    let result =
                        result.unwrap_or_else(|| panic!("{}('{}') returned None", t.method, code));
                    assert_eq!(
                        result.code, expected_code,
                        "{}('{}').code mismatch",
                        t.method, code
                    );
                }
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_filter_vectors() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for t in &vectors.filter_tests {
            let results = clc_filter(&reg, t);
            let result_codes: std::collections::HashSet<&str> =
                results.iter().map(|c| c.code.as_str()).collect();

            for expected in &t.expected_contains {
                assert!(
                    result_codes.contains(expected.as_str()),
                    "{}() should contain {}",
                    t.method,
                    expected
                );
            }
            for excluded in &t.expected_not_contains {
                assert!(
                    !result_codes.contains(excluded.as_str()),
                    "{}() should NOT contain {}",
                    t.method,
                    excluded
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_summary_has_expected_keys() {
        let vectors = load_consistency_vectors();
        for t in &vectors.summary_tests {
            for key in &t.expected_keys {
                assert!(
                    clc_summary_has_key(key),
                    "RegistrySummary missing field '{}'",
                    key
                );
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_registry_contains_all_test_vector_codes() {
        let reg = registry();
        let vectors = load_consistency_vectors();
        for v in &vectors.test_vectors {
            assert!(
                reg.currency(&v.code).is_some(),
                "{} from test vectors not found in registry",
                v.code
            );
        }
    }

    #[test]
    fn test_cross_language_consistency_negative_amounts() {
        let reg = registry();
        let usd = reg.currency("USD").unwrap();
        assert_eq!(usd.to_minor(-100.50), -10050);
        assert_eq!(usd.to_minor(-0.01), -1);
        assert_eq!(usd.from_minor(-10050), -100.5);
        assert_eq!(usd.from_minor(-1), -0.01);
    }

    #[derive(Deserialize)]
    struct ClcClassificationBlock {
        #[serde(default)]
        expected: Option<std::collections::HashMap<String, String>>,
        #[serde(default)]
        method: Option<String>,
        #[serde(default)]
        argument: Option<ClcArgument>,
        #[serde(default)]
        expected_contains: Vec<String>,
        #[serde(default)]
        expected_not_contains: Vec<String>,
    }

    #[derive(Deserialize)]
    struct ClcClassificationFile {
        #[serde(default)]
        classification_tests: Vec<ClcClassificationBlock>,
    }

    fn load_classification_vectors() -> ClcClassificationFile {
        let raw = std::fs::read_to_string("../../tests/cross_language_consistency.json")
            .expect("failed to read fixture");
        serde_json::from_str(&raw).expect("failed to parse fixture")
    }

    #[test]
    fn test_cross_language_consistency_classification_values() {
        let reg = registry();
        let v = load_classification_vectors();
        for block in &v.classification_tests {
            if let Some(expected) = &block.expected {
                for (code, expected_cls) in expected {
                    let c = reg
                        .currency(code)
                        .unwrap_or_else(|| panic!("{} not found", code));
                    assert_eq!(
                        c.classification.as_deref(),
                        Some(expected_cls.as_str()),
                        "{} classification mismatch",
                        code
                    );
                }
            }
        }
    }

    #[test]
    fn test_cross_language_consistency_by_classification() {
        let reg = registry();
        let v = load_classification_vectors();
        for block in &v.classification_tests {
            if block.method.as_deref() != Some("by_classification") {
                continue;
            }
            let arg = match &block.argument {
                Some(ClcArgument::Str(s)) => s,
                _ => panic!("by_classification argument is not a string"),
            };
            let results = reg.by_classification(arg);
            let codes: std::collections::HashSet<&str> =
                results.iter().map(|c| c.code.as_str()).collect();
            for expected in &block.expected_contains {
                assert!(
                    codes.contains(expected.as_str()),
                    "by_classification({}) should contain {}",
                    arg,
                    expected
                );
            }
            for excluded in &block.expected_not_contains {
                assert!(
                    !codes.contains(excluded.as_str()),
                    "by_classification({}) should NOT contain {}",
                    arg,
                    excluded
                );
            }
        }
    }
}

// The wrapper lookup contract (ADR 0015, docs/decisions/wrapper-lookup-contract.md): every vector in the `lookup_contract` group
// of tests/cross_language_consistency.json must hold in this wrapper. The same file is read by the Python, JavaScript and Go
// suites. A `&str` cannot be null or a non-string, so the group's invalid_input vectors do not apply here; the test asserts the
// group says so.
#[cfg(test)]
mod lookup_contract {
    use super::*;

    #[test]
    fn lookup_contract() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../tests/cross_language_consistency.json"
        );
        let fixture: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let lc = fixture
            .get("lookup_contract")
            .expect("tests/cross_language_consistency.json has no lookup_contract group");
        let applies: Vec<&str> = lc["invalid_input"]["applies_to"]
            .as_array()
            .unwrap()
            .iter()
            .map(|v| v.as_str().unwrap())
            .collect();
        assert!(
            !applies.contains(&"rust"),
            "invalid_input cannot apply to Rust: a &str is never null or a non-string"
        );

        let mut vectors = 0;
        for group in ["precedence", "duplicates"] {
            for case in lc[group].as_array().unwrap() {
                let id = case["id"].as_str().unwrap();
                let registry = CurrencyRegistry::load_from_str(&case["registry"].to_string())
                    .unwrap_or_else(|e| panic!("{}: registry did not load: {}", id, e));
                for lk in case["lookups"].as_array().unwrap() {
                    vectors += 1;
                    let code = lk["code"].as_str().unwrap();
                    let method = lk["method"].as_str().unwrap();
                    let found = match method {
                        "currency" => registry.currency(code),
                        "active" => registry.active(code),
                        "withdrawn" => registry.withdrawn(code),
                        "non_iso" => registry.non_iso(code),
                        other => panic!("{}: unknown method {}", id, other),
                    };
                    let expected = lk["expected_name"].as_str().unwrap();
                    assert_eq!(
                        found.map(|c| c.name.as_str()),
                        Some(expected),
                        "{}: {}({})",
                        id,
                        method,
                        code
                    );
                }
                if let Some(n) = case.get("expected_active_count") {
                    vectors += 1;
                    assert_eq!(
                        registry.all_active().len() as u64,
                        n.as_u64().unwrap(),
                        "{}: all_active()",
                        id
                    );
                }
            }
        }
        assert_eq!(
            vectors as u64,
            lc["vector_count"].as_u64().unwrap(),
            "the fixture's vector_count"
        );
        println!("LOOKUP_CONTRACT rust vectors={}", vectors);
    }
}

// Collection order (v1.9.6): every collection is in file order, the order of the entries in iso4217.json, section by section,
// one entry per code (ADR 0015). The expected orders are read from the embedded JSON itself, not from the wrapper.
#[cfg(test)]
mod collection_order {
    use super::*;

    fn json() -> serde_json::Value {
        serde_json::from_str(REGISTRY_JSON).unwrap()
    }

    fn codes(list: &serde_json::Value) -> Vec<String> {
        list.as_array()
            .map(|a| {
                a.iter()
                    .map(|c| c["code"].as_str().unwrap().to_string())
                    .collect()
            })
            .unwrap_or_default()
    }

    /// One entry per code, at the position of its first entry.
    fn first_seen(all: Vec<String>) -> Vec<String> {
        let mut out: Vec<String> = Vec::new();
        for code in all {
            if !out.contains(&code) {
                out.push(code);
            }
        }
        out
    }

    fn expected_active() -> Vec<String> {
        first_seen(codes(&json()["currencies"]["active"]))
    }

    fn expected_withdrawn() -> Vec<String> {
        first_seen(codes(&json()["currencies"]["withdrawn"]))
    }

    fn expected_non_iso() -> Vec<String> {
        let j = json();
        let mut all = Vec::new();
        for cat in [
            "cryptocurrencies",
            "stablecoins",
            "commodities",
            "special_purpose",
        ] {
            all.extend(codes(&j["non_iso"][cat]));
        }
        first_seen(all)
    }

    fn expected_historical_non_iso() -> Vec<String> {
        first_seen(codes(&json()["historical_non_iso"]))
    }

    /// v2.0.0: historical_non_iso comes last (ADR 0015 Amendment 2).
    fn expected_all() -> Vec<String> {
        let mut all = expected_active();
        all.extend(expected_withdrawn());
        all.extend(expected_non_iso());
        all.extend(expected_historical_non_iso());
        first_seen(all)
    }

    fn expected_pegged_to(anchor: &str) -> Vec<String> {
        let j = json();
        let mut out = Vec::new();
        for c in j["currencies"]["active"].as_array().unwrap() {
            if c["peg_type"].as_str() == Some("single")
                && c["pegged_to"].as_str().map(|p| p.to_uppercase()) == Some(anchor.to_string())
            {
                out.push(c["code"].as_str().unwrap().to_string());
            }
        }
        first_seen(out)
    }

    fn got(list: Vec<&Currency>) -> Vec<String> {
        list.iter().map(|c| c.code.clone()).collect()
    }

    fn assert_first_last_and_all(name: &str, got: Vec<String>, want: Vec<String>) {
        assert!(
            !want.is_empty(),
            "{}: the JSON gives an empty expectation",
            name
        );
        assert_eq!(got.first(), want.first(), "{}: first code", name);
        assert_eq!(got.last(), want.last(), "{}: last code", name);
        assert_eq!(got, want, "{}: full order", name);
    }

    #[test]
    fn all_active_is_in_file_order() {
        assert_first_last_and_all(
            "all_active",
            got(CurrencyRegistry::load().unwrap().all_active()),
            expected_active(),
        );
    }

    #[test]
    fn all_withdrawn_is_in_file_order() {
        assert_first_last_and_all(
            "all_withdrawn",
            got(CurrencyRegistry::load().unwrap().all_withdrawn()),
            expected_withdrawn(),
        );
    }

    #[test]
    fn all_non_iso_is_in_file_order() {
        assert_first_last_and_all(
            "all_non_iso",
            got(CurrencyRegistry::load().unwrap().all_non_iso()),
            expected_non_iso(),
        );
    }

    #[test]
    fn all_historical_non_iso_is_in_file_order() {
        assert_first_last_and_all(
            "all_historical_non_iso",
            got(CurrencyRegistry::load().unwrap().all_historical_non_iso()),
            expected_historical_non_iso(),
        );
    }

    #[test]
    fn all_currencies_is_active_then_withdrawn_then_non_iso_then_historical_in_file_order() {
        assert_first_last_and_all(
            "all_currencies",
            got(CurrencyRegistry::load().unwrap().all_currencies()),
            expected_all(),
        );
    }

    #[test]
    fn pegged_to_is_in_file_order() {
        let r = CurrencyRegistry::load().unwrap();
        for anchor in ["USD", "EUR", "XAF"] {
            let want = expected_pegged_to(anchor);
            if want.is_empty() {
                assert!(r.pegged_to(anchor).is_empty(), "pegged_to({})", anchor);
                continue;
            }
            assert_first_last_and_all(
                &format!("pegged_to({})", anchor),
                got(r.pegged_to(anchor)),
                want,
            );
        }
    }

    #[test]
    fn every_filter_and_iter_keep_file_order() {
        let r = CurrencyRegistry::load().unwrap();
        let active = expected_active();
        let subsequence = |name: &str, list: Vec<&Currency>| {
            let positions: Vec<usize> = list
                .iter()
                .map(|c| active.iter().position(|a| *a == c.code).unwrap())
                .collect();
            assert!(!positions.is_empty(), "{}: empty", name);
            assert!(
                positions.windows(2).all(|w| w[0] < w[1]),
                "{}: not in file order: {:?}",
                name,
                got(list)
            );
        };
        subsequence("independent", r.independent());
        subsequence("with_minor_units(2)", r.with_minor_units(2));
        subsequence("issued_by(FR)", r.issued_by("FR"));
        subsequence("used_in(FR)", r.used_in("FR"));
        subsequence(
            "by_classification(circulating)",
            r.by_classification("circulating"),
        );
        assert_eq!(
            r.iter().map(|c| c.code.clone()).collect::<Vec<_>>(),
            active,
            "iter()"
        );
    }

    #[test]
    fn a_repeated_code_keeps_its_first_position_and_its_last_entry() {
        let r = CurrencyRegistry::load_from_str(
            r#"{"currencies": {"active": [
                {"code": "FFF", "name": "first", "minor_units": 2},
                {"code": "GGG", "name": "g", "minor_units": 2},
                {"code": "FFF", "name": "second", "minor_units": 2}],
              "withdrawn": [{"code": "GGG", "name": "w", "minor_units": 2}, {"code": "WWW", "name": "w2", "minor_units": 2}]}}"#,
        )
        .unwrap();
        assert_eq!(got(r.all_active()), vec!["FFF", "GGG"]);
        assert_eq!(r.all_active()[0].name, "second");
        assert_eq!(got(r.all_currencies()), vec!["FFF", "GGG", "WWW"]);
        assert_eq!(r.all_currencies()[1].name, "g", "the earliest section wins");
    }
}

// The `adr0018_fields` group of tests/cross_language_consistency.json (v2.0.0; ADR 0018, ADR 0015 Amendment 2): every
// record is found where the fixture says, every field reads the value given (null as None), and converting an amount whose
// minor unit is unknown returns MinorError::UnknownMinorUnits. The same file is read by the Python, JavaScript and Go
// suites.
#[cfg(test)]
mod adr0018_fields_fixture {
    use super::*;
    use serde_json::{json, Value};

    fn s(v: &Option<String>) -> Value {
        v.as_ref().map_or(Value::Null, |x| json!(x))
    }

    fn rust_fields(c: &Currency) -> serde_json::Map<String, Value> {
        let iso = c.iso_withdrawn.as_ref();
        let origin = c.origin.as_ref();
        let mut m = serde_json::Map::new();
        m.insert(
            "minor_units".into(),
            c.minor_units.map_or(Value::Null, |n| json!(n)),
        );
        m.insert("replaced_by".into(), s(&c.replaced_by));
        m.insert(
            "conversion_rate".into(),
            c.conversion_rate.map_or(Value::Null, |r| json!(r)),
        );
        m.insert("legal_tender_end".into(), s(&c.legal_tender_end));
        m.insert(
            "legal_tender_end_source".into(),
            s(&c.legal_tender_end_source),
        );
        m.insert("recheck_date".into(), s(&c.recheck_date));
        m.insert(
            "iso_withdrawn_text".into(),
            iso.map_or(Value::Null, |i| json!(i.text)),
        );
        m.insert(
            "iso_withdrawn_to".into(),
            iso.map_or(Value::Null, |i| json!(i.to)),
        );
        m.insert(
            "code_lifetime_to".into(),
            c.code_lifetime.as_ref().map_or(Value::Null, |l| s(&l.to)),
        );
        m.insert(
            "synthetic".into(),
            c.synthetic.map_or(Value::Null, |b| json!(b)),
        );
        m.insert("iso_equivalent".into(), s(&c.iso_equivalent));
        m.insert(
            "origin_text".into(),
            origin.map_or(Value::Null, |o| json!(o.text)),
        );
        m.insert(
            "origin_source".into(),
            origin.map_or(Value::Null, |o| json!(o.source)),
        );
        m.insert("iso_name".into(), s(&c.iso_name));
        // 2.0.0 C1: None for XFU (SIX amendment 157), owner decision of 2026-12-08.
        m.insert("numeric".into(), s(&c.numeric));
        // 2.0.0 C3: None where unset.
        m.insert(
            "conversion_rate_source".into(),
            s(&c.conversion_rate_source),
        );
        // 2.0.0 C4: None on active and non-ISO entries.
        m.insert(
            "legal_tender_applicable".into(),
            c.legal_tender_applicable.map_or(Value::Null, |b| json!(b)),
        );
        // 2.0.0 C6: None on active and non-ISO entries, and where not established.
        m.insert("succession".into(), s(&c.succession));
        m
    }

    /// JSON numbers compare by value: 2 and 2.0 are the same minor unit or rate.
    fn same(a: &Value, b: &Value) -> bool {
        match (a.as_f64(), b.as_f64()) {
            (Some(x), Some(y)) => x == y,
            _ => a == b,
        }
    }

    #[test]
    fn adr0018_fields() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../tests/cross_language_consistency.json"
        );
        let fixture: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let g = fixture
            .get("adr0018_fields")
            .expect("tests/cross_language_consistency.json has no adr0018_fields group");
        let r = CurrencyRegistry::load().unwrap();
        let mut vectors: u64 = 0;
        for rec in g["records"].as_array().unwrap() {
            let code = rec["code"].as_str().unwrap();
            let section = rec["section"].as_str().unwrap();
            vectors += 1;
            let c = r
                .currency(code)
                .unwrap_or_else(|| panic!("{}: currency() did not find it", code));
            for (name, found) in [
                ("active", r.active(code).is_some()),
                ("withdrawn", r.withdrawn(code).is_some()),
                ("non_iso", r.non_iso(code).is_some()),
                ("historical_non_iso", r.historical_non_iso(code).is_some()),
            ] {
                vectors += 1;
                assert_eq!(found, name == section, "{}: {} found={}", code, name, found);
            }
            let got = rust_fields(c);
            for name in g["fields"].as_array().unwrap() {
                let name = name.as_str().unwrap();
                vectors += 1;
                assert!(
                    same(&got[name], &rec["fields"][name]),
                    "{}.{} = {}, expected {}",
                    code,
                    name,
                    got[name],
                    rec["fields"][name]
                );
            }
        }
        let u = &g["unknown_minor_units"];
        let code = u["code"].as_str().unwrap();
        let amount = u["amount"].as_f64().unwrap();
        let c = r.currency(code).unwrap();
        for call in u["calls"].as_array().unwrap() {
            vectors += 1;
            let err = match call.as_str().unwrap() {
                "to_minor" => c.try_to_minor(amount).err(),
                "from_minor" => c.try_from_minor(amount as i64).err(),
                "format" => c.try_format(amount).err(),
                other => panic!("unknown call {}", other),
            };
            assert_eq!(
                err,
                Some(MinorError::UnknownMinorUnits),
                "{}.{}",
                code,
                call
            );
            assert_eq!(
                format!("{} has {}", code, err.unwrap()),
                u["message"].as_str().unwrap()
            );
        }
        assert_eq!(
            vectors,
            g["vector_count"].as_u64().unwrap(),
            "the fixture's vector_count"
        );
        println!("ADR0018_FIELDS rust vectors={}", vectors);
    }
}

// List One's X-codes as active ISO codes (v2.0.0 B; ADR 0018 decision 1, ADR 0003 Amendment 1): the `x_codes` group of
// tests/cross_language_consistency.json. Every record is found by currency() and active() only, every field reads the value
// given (null as None), a currency without a symbol formats with its code, and converting an amount whose minor unit is
// unknown is an error. The same group is read by the Python, JavaScript and Go suites.
#[cfg(test)]
mod x_codes_fixture {
    use super::*;
    use serde_json::{json, Value};

    fn s(v: &Option<String>) -> Value {
        v.as_ref().map_or(Value::Null, |x| json!(x))
    }

    fn rust_fields(c: &Currency) -> serde_json::Map<String, Value> {
        let mut m = serde_json::Map::new();
        m.insert("numeric".into(), json!(c.numeric));
        m.insert("name".into(), json!(c.name));
        m.insert("classification".into(), s(&c.classification));
        m.insert(
            "minor_units".into(),
            c.minor_units.map_or(Value::Null, |n| json!(n)),
        );
        m.insert("symbol".into(), s(&c.symbol));
        m.insert("central_bank".into(), s(&c.central_bank));
        m.insert(
            "is_independent".into(),
            c.is_independent.map_or(Value::Null, |b| json!(b)),
        );
        m.insert("country_count".into(), json!(c.countries.len()));
        m.insert("iso_name".into(), s(&c.iso_name));
        m
    }

    /// JSON numbers compare by value: 2 and 2.0 are the same minor unit.
    fn same(a: &Value, b: &Value) -> bool {
        match (a.as_f64(), b.as_f64()) {
            (Some(x), Some(y)) => x == y,
            _ => a == b,
        }
    }

    #[test]
    fn x_codes() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../tests/cross_language_consistency.json"
        );
        let fixture: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let g = fixture
            .get("x_codes")
            .expect("tests/cross_language_consistency.json has no x_codes group");
        let r = CurrencyRegistry::load().unwrap();
        let mut vectors: u64 = 0;
        for rec in g["records"].as_array().unwrap() {
            let code = rec["code"].as_str().unwrap();
            let section = rec["section"].as_str().unwrap();
            vectors += 1;
            let c = r
                .currency(code)
                .unwrap_or_else(|| panic!("{}: currency() did not find it", code));
            for (name, found) in [
                ("active", r.active(code).is_some()),
                ("withdrawn", r.withdrawn(code).is_some()),
                ("non_iso", r.non_iso(code).is_some()),
                ("historical_non_iso", r.historical_non_iso(code).is_some()),
            ] {
                vectors += 1;
                assert_eq!(found, name == section, "{}: {} found={}", code, name, found);
            }
            let got = rust_fields(c);
            for name in g["fields"].as_array().unwrap() {
                let name = name.as_str().unwrap();
                vectors += 1;
                assert!(
                    same(&got[name], &rec["fields"][name]),
                    "{}.{} = {}, expected {}",
                    code,
                    name,
                    got[name],
                    rec["fields"][name]
                );
            }
        }
        for v in g["format"].as_array().unwrap() {
            vectors += 1;
            let code = v["code"].as_str().unwrap();
            let got = r
                .currency(code)
                .unwrap()
                .format(v["amount"].as_f64().unwrap());
            assert_eq!(got, v["formatted"].as_str().unwrap(), "{}.format", code);
        }
        let u = &g["unknown_minor_units"];
        let amount = u["amount"].as_f64().unwrap();
        for code in u["codes"].as_array().unwrap() {
            let code = code.as_str().unwrap();
            vectors += 1;
            let c = r.currency(code).unwrap();
            let err = match u["call"].as_str().unwrap() {
                "to_minor" => c.try_to_minor(amount).err(),
                "from_minor" => c.try_from_minor(amount as i64).err(),
                "format" => c.try_format(amount).err(),
                other => panic!("unknown call {}", other),
            };
            assert_eq!(err, Some(MinorError::UnknownMinorUnits), "{}", code);
            assert_eq!(
                format!("{} has {}", code, err.unwrap()),
                u["message"].as_str().unwrap().replace("{code}", code)
            );
        }
        assert_eq!(
            vectors,
            g["vector_count"].as_u64().unwrap(),
            "the fixture's vector_count"
        );
        println!("X_CODES rust vectors={}", vectors);
    }
}

// Collection order across the four wrappers (v1.9.6, ADR 0015): every list in the `collection_order` group of
// tests/cross_language_consistency.json must be returned by this wrapper in exactly that order. The same group is read by the
// Python, JavaScript and Go suites, so the four outputs are identical.
#[cfg(test)]
mod collection_order_fixture {
    use super::*;

    #[test]
    fn collection_order() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../tests/cross_language_consistency.json"
        );
        let fixture: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let co = fixture
            .get("collection_order")
            .expect("tests/cross_language_consistency.json has no collection_order group");
        let mut cases = vec![("shipped".to_string(), co["shipped"].clone())];
        for case in co["synthetic"]
            .as_array()
            .expect("collection_order has no synthetic cases")
        {
            cases.push((case["id"].as_str().unwrap().to_string(), case.clone()));
        }

        let codes =
            |list: Vec<&Currency>| -> Vec<String> { list.iter().map(|c| c.code.clone()).collect() };
        let want = |v: &serde_json::Value| -> Vec<String> {
            v.as_array()
                .unwrap()
                .iter()
                .map(|c| c.as_str().unwrap().to_string())
                .collect()
        };
        let mut vectors = 0;
        for (id, case) in cases {
            let registry = if case["registry"].as_str() == Some("shipped") {
                CurrencyRegistry::load().unwrap()
            } else {
                CurrencyRegistry::load_from_str(&case["registry"].to_string())
                    .unwrap_or_else(|e| panic!("{}: registry did not load: {}", id, e))
            };
            for (method, expected) in case["collections"].as_object().unwrap() {
                vectors += 1;
                let got = match method.as_str() {
                    "all_active" => codes(registry.all_active()),
                    "all_withdrawn" => codes(registry.all_withdrawn()),
                    "all_non_iso" => codes(registry.all_non_iso()),
                    "all_historical_non_iso" => codes(registry.all_historical_non_iso()),
                    "all_currencies" => codes(registry.all_currencies()),
                    other => panic!("{}: unknown collection {}", id, other),
                };
                assert_eq!(got, want(expected), "{}: {}", id, method);
            }
            for (anchor, expected) in case["pegged_to"].as_object().unwrap() {
                vectors += 1;
                assert_eq!(
                    codes(registry.pegged_to(anchor)),
                    want(expected),
                    "{}: pegged_to({})",
                    id,
                    anchor
                );
            }
        }
        assert_eq!(
            vectors as u64,
            co["vector_count"].as_u64().unwrap(),
            "the fixture's vector_count"
        );
        println!("COLLECTION_ORDER rust vectors={}", vectors);
    }
}

// A withdrawn code without a symbol (2.0.0 C10, owner decision P3): the `withdrawn_format` group of
// tests/cross_language_consistency.json. Its symbol is None and format() prints the code in its place (README). The same
// group is read by the Python, JavaScript and Go suites.
#[cfg(test)]
mod withdrawn_format_fixture {
    use super::*;
    use serde_json::Value;

    #[test]
    fn withdrawn_format() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../tests/cross_language_consistency.json"
        );
        let fixture: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let g = fixture
            .get("withdrawn_format")
            .expect("tests/cross_language_consistency.json has no withdrawn_format group");
        let r = CurrencyRegistry::load().unwrap();
        let vectors = g["format"].as_array().unwrap();
        assert!(!vectors.is_empty());
        for v in vectors {
            let code = v["code"].as_str().unwrap();
            let c = r
                .withdrawn(code)
                .unwrap_or_else(|| panic!("{}: withdrawn() did not find it", code));
            assert!(c.symbol.is_none(), "{}: symbol should be None", code);
            assert_eq!(
                c.format(v["amount"].as_f64().unwrap()),
                v["formatted"].as_str().unwrap(),
                "{}.format",
                code
            );
        }
    }
}

// 2.0.0 R1 (owner decision D2): the `active_non_iso_format` group of tests/cross_language_consistency.json. An active or
// non_iso code whose symbol is None formats with its code in the symbol's place.
#[cfg(test)]
mod active_non_iso_format_fixture {
    use super::*;
    use serde_json::Value;

    #[test]
    fn active_non_iso_format() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../tests/cross_language_consistency.json"
        );
        let fixture: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let g = fixture
            .get("active_non_iso_format")
            .expect("tests/cross_language_consistency.json has no active_non_iso_format group");
        let r = CurrencyRegistry::load().unwrap();
        let vectors = g["format"].as_array().unwrap();
        assert!(!vectors.is_empty());
        for v in vectors {
            let code = v["code"].as_str().unwrap();
            let c = match v["section"].as_str().unwrap() {
                "active" => r.active(code),
                "non_iso" => r.non_iso(code),
                other => panic!("{}: unknown section {}", code, other),
            }
            .unwrap_or_else(|| panic!("{}: not found", code));
            assert!(c.symbol.is_none(), "{}: symbol should be None", code);
            assert_eq!(
                c.format(v["amount"].as_f64().unwrap()),
                v["formatted"].as_str().unwrap(),
                "{}.format",
                code
            );
        }
    }
}
