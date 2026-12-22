// Package iso4217 provides a zero-dependency Go interface to the canonical
// ISO 4217 currency registry.
//
// Provides Currency and CurrencyRegistry types with minor/major unit
// conversion, peg information access, and country relationship lookup.
//
// The registry data is embedded at compile time via embed.FS.
// No file I/O at runtime. No network calls. No dependencies beyond the
// standard library.
//
// Usage:
//
//	package main
//
//	import (
//	    "fmt"
//	    "github.com/slimissa/iso4217-go"
//	)
//
//	func main() {
//	    registry, err := iso4217.Load()
//	    if err != nil {
//	        panic(err)
//	    }
//
//	    usd := registry.Active("USD")
//	    fmt.Println(usd.ToMinor(100.50))  // 10050
//	    fmt.Println(usd.Format(100.50))   // "$100.50"
//
//	    for _, c := range registry.PeggedTo("USD") {
//	        fmt.Printf("%s pegged at %v since %s\n",
//	            c.Code, c.PegRate, c.PeggedSince)
//	    }
//	}
//
// License: Apache 2.0
package iso4217

import (
	_ "embed"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"strconv"
	"strings"
	"sync"
)

//go:embed iso4217.json
var registryJSON []byte

// ---------------------------------------------------------------------------
// Raw JSON structures (private — used only for unmarshaling)
// ---------------------------------------------------------------------------

type rawRegistry struct {
	Meta       *rawMeta       `json:"meta"`
	Source     *rawSource     `json:"source"`
	Currencies *rawCurrencies `json:"currencies"`
	NonISO     *rawNonISO     `json:"non_iso"`
	// v2.0.0 (ADR 0018): the codes ISO never listed, a top-level list beside non_iso.
	HistoricalNonISO []rawCurrency `json:"historical_non_iso"`
}

type rawMeta struct {
	Version *string `json:"version"`
	Updated *string `json:"updated"`
}

type rawSource struct {
	LastAmendmentApplied *int    `json:"last_amendment_applied"`
	LastAmendmentDate    *string `json:"last_amendment_date"`
}

type rawCurrencies struct {
	Active    []rawCurrency `json:"active"`
	Withdrawn []rawCurrency `json:"withdrawn"`
}

type rawNonISO struct {
	Cryptocurrencies []rawCurrency `json:"cryptocurrencies"`
	Stablecoins      []rawCurrency `json:"stablecoins"`
	Commodities      []rawCurrency `json:"commodities"`
	SpecialPurpose   []rawCurrency `json:"special_purpose"`
}

type rawCurrency struct {
	Code          string       `json:"code"`
	Numeric       optString    `json:"numeric"`
	Name          string       `json:"name"`
	IsoName       *string      `json:"iso_name"`
	MinorUnits    *int         `json:"minor_units"`
	Symbol        *string      `json:"symbol"`
	Entity        string       `json:"entity"`
	CentralBank   optString    `json:"central_bank"`
	PeggedTo      *string      `json:"pegged_to"`
	PegType       *string      `json:"peg_type"`
	PeggedSince   *string      `json:"pegged_since"`
	PegRate       *float64     `json:"peg_rate"`
	PegBandPct    *float64     `json:"peg_band_pct"`
	IsIndependent optBool      `json:"is_independent"`
	Note          *string      `json:"note"`
	Countries     []rawCountry `json:"countries"`
	// Withdrawn fields (2.0.0: withdrawn_date removed; read LegalTenderEnd)
	ReplacedBy            *string  `json:"replaced_by"`
	ConversionRate        *float64 `json:"conversion_rate"`
	ConversionRateSource  *string  `json:"conversion_rate_source"`  // 2.0.0 C3
	LegalTenderApplicable *bool    `json:"legal_tender_applicable"` // 2.0.0 C4
	Succession            *string  `json:"succession"`              // 2.0.0 C6
	// Non-ISO fields
	Type          *string `json:"type"`
	MarketCapRank *int    `json:"market_cap_rank"`
	PegMechanism  *string `json:"peg_mechanism"`
	// v1.6.0 fields
	Classification *string          `json:"classification"`
	NumericReused  *bool            `json:"numeric_reused"`
	SourceURL      *string          `json:"source_url"`
	CodeLifetime   *RawCodeLifetime `json:"code_lifetime"`
	// v2.0.0 fields (ADR 0018)
	IsoWithdrawn         *IsoWithdrawn `json:"iso_withdrawn"`
	IsoEntries           []IsoEntry    `json:"iso_entries"`
	LegalTenderEnd       *string       `json:"legal_tender_end"`
	LegalTenderEndSource *string       `json:"legal_tender_end_source"`
	RecheckDate          *string       `json:"recheck_date"`
	Synthetic            *bool         `json:"synthetic"`
	IsoEquivalent        *string       `json:"iso_equivalent"`
	Origin               *Origin       `json:"origin"`
}

type RawCodeLifetime struct {
	From *string `json:"from"`
	To   *string `json:"to"`
}

type rawCountry struct {
	Code         string `json:"code"`
	Name         string `json:"name"`
	Relationship string `json:"relationship"`
}

// ---------------------------------------------------------------------------
// Public types
// ---------------------------------------------------------------------------

// Country represents a country or territory where a currency is used.
type Country struct {
	// ISO 3166-1 alpha-2 country code (e.g., "US", "FR").
	Code string `json:"code"`
	// Human-readable country or territory name.
	Name string `json:"name"`
	// Relationship to the currency: "issuing", "adopting", "territory",
	// "parallel", or "local_issue".
	Relationship string `json:"relationship"`
}

// Currency represents a single currency from the ISO 4217 registry.
//
// Provides read-only access to all currency properties plus convenience
// methods for converting between major and minor currency units.
type Currency struct {
	// ISO 4217 alphabetic currency code (e.g., "USD").
	Code string `json:"code"`
	// ISO 4217 numeric currency code as a 3-digit string (e.g., "840"). Nil where a primary source shows the code had
	// none (2.0.0: XFU, SIX amendment 157), as in Python, JavaScript and Rust; "" for a non-ISO entry, which has none.
	Numeric *string `json:"numeric"`
	// The registry's common English name of the currency (e.g., "Japanese Yen"); ISO's own name is IsoName.
	Name string `json:"name"`
	// ISO's name for the code (v2.0.0): List One's CcyNm for an active code, the latest List Three row's for a
	// withdrawn one (e.g. "Yen"). Nil for non-ISO and historical_non_iso entries, which ISO does not name.
	IsoName *string `json:"iso_name"`
	// Number of decimal places for the minor currency unit.
	//
	// 0 = no subdivision (JPY, KRW).
	// 2 = standard cents/pence (USD, EUR).
	// 3 = dinar subdivisions (KWD, BHD, OMR, JOD, TND, LYD, IQD).
	// 8 = Bitcoin. 18 = Ethereum.
	//
	// nil = unknown: a withdrawn code whose minor unit no source gives (since v2.0.0, AYM). ToMinorChecked,
	// FromMinorChecked and FormatChecked return ErrUnknownMinorUnits for it; ToMinor, FromMinor and Format panic.
	MinorUnits *int `json:"minor_units"`
	// Primary display symbol, or nil when no source states one (since v2.0.0; never ""). Format prints the code in
	// its place.
	Symbol *string `json:"symbol"`
	// Issuing entity or monetary authority.
	Entity string `json:"entity"`
	// Official name of the central bank. Nil where the registry states none (since v2.0.0, List One's X-codes); an
	// entry without the field (withdrawn, non-ISO) has "" as before.
	CentralBank *string `json:"central_bank"`
	// The currency or basket this currency is pegged to, or nil if floating.
	PeggedTo *string `json:"pegged_to"`
	// How to interpret PeggedTo: "single" (a parseable ISO 4217 code, e.g.
	// AED -> "USD"), "basket" (free-text weighted-basket description, e.g.
	// MAD -> "EUR+USD basket"), "undisclosed" (pegged but mechanism not
	// public, e.g. KWD -> "Currency basket"), or nil if not pegged.
	//
	// Do not assume PeggedTo is a parseable currency code without checking
	// PegType != nil && *PegType == "single" first.
	PegType *string `json:"peg_type"`
	// Date the peg was established (ISO 8601), or nil.
	PeggedSince *string `json:"pegged_since"`
	// Official peg rate (units of this currency per 1 unit of anchor), or nil.
	PegRate *float64 `json:"peg_rate"`
	// Allowed deviation from the peg as a percentage. 0.0 = fixed peg.
	PegBandPct *float64 `json:"peg_band_pct"`
	// True if the currency floats independently; false if hard-pegged. Nil where it does not apply and no source states
	// it (since v2.0.0, List One's X-codes); an entry without the field (withdrawn, non-ISO) has false as before.
	IsIndependent *bool `json:"is_independent"`
	// Optional note for special cases or market conventions.
	Note *string `json:"note"`
	// Countries and territories where this currency is primary legal tender.
	Countries []Country `json:"countries"`
	// Replacement currency code, or nil (active currencies; AYM, which List Three gives none).
	ReplacedBy *string `json:"replaced_by,omitempty"`
	// Official conversion rate, or nil where no source states one (ADR 0018: never a placeholder).
	ConversionRate *float64 `json:"conversion_rate,omitempty"`
	// ConversionRateSource is the URL of the text that fixes ConversionRate (EUR-Lex for an EU regulation), or nil:
	// nil wherever ConversionRate is nil, and where the rate's source is not yet quoted (2.0.0 C3, ADR 0018).
	ConversionRateSource *string `json:"conversion_rate_source,omitempty"`
	// LegalTenderApplicable is false for a code that was never notes or coins (a funds code, an account, a unit of
	// account): its LegalTenderEnd is nil because there is no such day. Withdrawn and historical_non_iso only; nil
	// elsewhere (2.0.0 C4, ADR 0018).
	LegalTenderApplicable *bool `json:"legal_tender_applicable,omitempty"`
	// Succession is "renaming" (the same currency under a new code, no exchange of notes and coins: LegalTenderEnd
	// is nil and ConversionRate 1), "replacement" (a new unit at a quoted ratio, old notes exchanged or carried on) or nil:
	// not established. Withdrawn and historical_non_iso only; nil elsewhere (2.0.0 C6, ADR 0018).
	Succession *string `json:"succession,omitempty"`
	// IsoWithdrawn is what ISO's List Three says (ADR 0018, v2.0.0); nil for active, non-ISO and historical_non_iso
	// entries. Not a legal-tender date.
	IsoWithdrawn *IsoWithdrawn `json:"iso_withdrawn,omitempty"`
	// IsoEntries is every List Three entry for the code, in List Three's order; nil where List Three does not list it.
	IsoEntries []IsoEntry `json:"iso_entries,omitempty"`
	// LegalTenderEnd is the last legal-tender day (YYYY-MM-DD) an issuer source states, or nil (v2.0.0).
	LegalTenderEnd *string `json:"legal_tender_end,omitempty"`
	// LegalTenderEndSource is the URL of the issuer document that states LegalTenderEnd, or nil (v2.0.0).
	LegalTenderEndSource *string `json:"legal_tender_end_source,omitempty"`
	// RecheckDate is the day a nil LegalTenderEnd is looked at again (YYYY-MM-DD), or nil (v2.0.0).
	RecheckDate *string `json:"recheck_date,omitempty"`
	// Synthetic is true for an identifier this registry made up (MXN_OLD, ADR 0001); historical_non_iso only.
	Synthetic *bool `json:"synthetic,omitempty"`
	// IsoEquivalent is the ISO code a synthetic identifier stands for (MXN_OLD: "MXP"); historical_non_iso only.
	IsoEquivalent *string `json:"iso_equivalent,omitempty"`
	// Origin is where a historical_non_iso code comes from; nil elsewhere.
	Origin *Origin `json:"origin,omitempty"`
	// Type for non-ISO currencies ("cryptocurrency", "stablecoin", etc.).
	Type *string `json:"type,omitempty"`
	// Market cap rank (crypto/stablecoins only).
	MarketCapRank *int `json:"market_cap_rank,omitempty"`
	// Peg mechanism for stablecoins (e.g., "Fiat-collateralized").
	PegMechanism *string `json:"peg_mechanism,omitempty"`
	// Classification of active currencies: "circulating", "fund",
	// "settlement", "indexation", or (v2.0.0, ADR 0003 Amendment 1) one of
	// List One's X-code values: "precious_metal", "supranational_unit",
	// "bond_market_unit", "testing", "no_currency". Nil for withdrawn entries.
	Classification *string `json:"classification,omitempty"`
	// NumericReused is true when this active currency's numeric code
	// also appears on a withdrawn entry.
	NumericReused *bool `json:"numeric_reused,omitempty"`
	// SourceURL is the URL of the entry's primary source.
	SourceURL *string `json:"source_url,omitempty"`
	// CodeLifetime is the withdrawn code's full valid range.
	CodeLifetime *CodeLifetime `json:"code_lifetime,omitempty"`
}

// CodeLifetime represents the valid range of a withdrawn code.
type CodeLifetime struct {
	// From is the ISO assignment date, or nil when undocumented.
	From *string `json:"from"`
	// To is the end of the code's lifetime (ADR 0006 Amendment 1, v2.0.0): ISO's month (YYYY-MM) for a withdrawn code;
	// the source's end, or nil, for a historical_non_iso code.
	To *string `json:"to"`
}

// IsoWithdrawn is what ISO's List Three says about a withdrawn code (ADR 0018, v2.0.0). Months are YYYY-MM.
type IsoWithdrawn struct {
	Text          string `json:"text"`
	From          string `json:"from"`
	To            string `json:"to"`
	ListPublished string `json:"list_published"`
}

// IsoEntry is one List Three entry for a code (ADR 0018, v2.0.0). Numeric is nil where List Three gives none.
type IsoEntry struct {
	Entity  string  `json:"entity"`
	Numeric *string `json:"numeric"`
	Text    string  `json:"text"`
}

// Origin is where a historical_non_iso code comes from (ADR 0018, v2.0.0). Cldr is set for a code Unicode CLDR lists.
type Origin struct {
	Text   string      `json:"text"`
	Source string      `json:"source"`
	Cldr   *OriginCldr `json:"cldr,omitempty"`
}

// OriginCldr is what Unicode CLDR says of a code it lists, at a pinned release tag (v2.0.0).
type OriginCldr struct {
	Description string  `json:"description"`
	Region      string  `json:"region"`
	From        *string `json:"from"`
	To          *string `json:"to"`
	DatesSource string  `json:"dates_source"`
}

// IsPegged returns true if this currency is pegged to something.
func (c *Currency) IsPegged() bool {
	return c.PeggedTo != nil
}

// IssuingCountries returns countries that are the sovereign issuer
// of this currency.
func (c *Currency) IssuingCountries() []Country {
	var result []Country
	for _, country := range c.Countries {
		if country.Relationship == "issuing" {
			result = append(result, country)
		}
	}
	return result
}

// AdoptingCountries returns countries that use this currency without
// being the issuer (dollarized, euroized, etc.).
func (c *Currency) AdoptingCountries() []Country {
	var result []Country
	for _, country := range c.Countries {
		if country.Relationship == "adopting" {
			result = append(result, country)
		}
	}
	return result
}

// Errors returned by ToMinorChecked (ADR 0013, docs/decisions/wrapper-numeric-contract.md).
var (
	// ErrNonFinite is returned for a NaN or infinite amount.
	ErrNonFinite = errors.New("amount is not a finite number")
	// ErrOverflow is returned when the amount, scaled to minor units and rounded, does not fit in an int64
	// (|result| >= 2^63), or when scaling it overflows float64. The message says "amount too large".
	ErrOverflow = errors.New("amount too large for int64 minor units")
	// ErrUnknownMinorUnits is returned when the currency's minor unit is unknown (MinorUnits is nil, since v2.0.0).
	// The message says "<CODE> has no known minor unit".
	ErrUnknownMinorUnits = errors.New("no known minor unit")
)

// knownMinorUnits returns the minor unit, or an error wrapping ErrUnknownMinorUnits when it is unknown.
func (c *Currency) knownMinorUnits() (int, error) {
	if c.MinorUnits == nil {
		return 0, fmt.Errorf("%s has %w", c.Code, ErrUnknownMinorUnits)
	}
	return *c.MinorUnits, nil
}

// pow10Exact[n] is 10^n, exact as a float64 for n <= 22. Every wrapper takes 10^n from the same exact table, so the
// one floating-point multiplication in the conversion is the same in all four languages.
var pow10Exact = [...]float64{
	1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11,
	1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22,
}

// int64Limit is 2^63: a rounded amount whose magnitude is at or above it cannot be returned as int64.
const int64Limit = 9223372036854775808.0

// roundScaled returns x*10^n rounded half away from zero, as an integer-valued float64.
//
// The product is one IEEE-double multiplication; the round is exact (p-trunc(p) is exact for doubles), so there is no
// floor(x+0.5) and no int64 conversion of an out-of-range float. It returns ErrNonFinite for NaN and infinite x and
// ErrOverflow when the product itself overflows float64. It does not apply the int64 bound.
func (c *Currency) roundScaled(x float64) (float64, error) {
	n, err := c.knownMinorUnits()
	if err != nil {
		return 0, err
	}
	if math.IsNaN(x) || math.IsInf(x, 0) {
		return 0, ErrNonFinite
	}
	if n < 0 || n >= len(pow10Exact) {
		return 0, fmt.Errorf("minor units %d is outside 0..%d", n, len(pow10Exact)-1)
	}
	p := x * pow10Exact[n]
	if math.IsInf(p, 0) {
		return 0, ErrOverflow
	}
	r := math.Trunc(p)
	if math.Abs(p-r) >= 0.5 {
		r += math.Copysign(1, p)
	}
	return r, nil
}

// ToMinorChecked converts a major currency amount to minor units, rounding half away from zero, and returns an error
// instead of a wrong number: ErrUnknownMinorUnits when MinorUnits is nil, ErrNonFinite for NaN and infinity,
// ErrOverflow when the result does not fit in an int64. Test with errors.Is.
func (c *Currency) ToMinorChecked(majorAmount float64) (int64, error) {
	if _, err := c.knownMinorUnits(); err != nil {
		return 0, err
	}
	r, err := c.roundScaled(majorAmount)
	if err != nil {
		return 0, fmt.Errorf("cannot convert %v to minor units: %w", majorAmount, err)
	}
	if math.Abs(r) >= int64Limit {
		return 0, fmt.Errorf("cannot convert %v to minor units: %w", majorAmount, ErrOverflow)
	}
	return int64(r), nil
}

// ToMinor converts a major currency amount to minor units.
//
// Examples:
//
//	usd.ToMinor(100.50)       // 10050
//	jpy.ToMinor(500.0)        // 500
//	kwd.ToMinor(1.500)        // 1500
//	btc.ToMinor(0.000_000_01) // 1
//
// Panics if majorAmount is NaN, infinite, or too large for an int64 amount of minor units (the panic value is a string
// containing "amount too large"), and if the minor unit is unknown. Use ToMinorChecked to receive an error instead.
func (c *Currency) ToMinor(majorAmount float64) int64 {
	m, err := c.ToMinorChecked(majorAmount)
	if err != nil {
		panic(fmt.Sprintf("Cannot convert %v to minor units: %v", majorAmount, err))
	}
	return m
}

// FromMinor converts minor units to a major currency amount.
//
// Examples:
//
//	usd.FromMinor(10050)  // 100.5
//	jpy.FromMinor(500)    // 500.0
//
// Panics if the minor unit is unknown (MinorUnits is nil). Use FromMinorChecked to receive an error instead.
func (c *Currency) FromMinor(minorAmount int64) float64 {
	v, err := c.FromMinorChecked(minorAmount)
	if err != nil {
		panic(err.Error())
	}
	return v
}

// FromMinorChecked converts minor units to a major currency amount, or returns an error wrapping
// ErrUnknownMinorUnits when the minor unit is unknown (since v2.0.0).
func (c *Currency) FromMinorChecked(minorAmount int64) (float64, error) {
	n, err := c.knownMinorUnits()
	if err != nil {
		return 0, err
	}
	factor := math.Pow(10, float64(n))
	return float64(minorAmount) / factor, nil
}

// Format returns a major currency amount formatted with the currency symbol.
//
// The amount is rounded exactly as ToMinor rounds it (half away from zero) and its digits are printed from that
// rounded value, so Format and ToMinor cannot disagree. It never panics: NaN is "nan", infinity (or an amount whose
// scaled value overflows float64) is "inf" or "-inf" after the symbol. 2-decimal and other fractional currencies get
// comma thousands separators; 0-decimal currencies print ungrouped (ADR 0013, D5, D6). A currency without a symbol
// (Symbol is nil) prints its code in the symbol's place, with no space: XAD 1000 is "XAD1,000.00" (v2.0.0; the same
// in all four wrappers).
//
// Examples:
//
//	usd.Format(100.50)   // "$100.50"
//	usd.Format(1000.00)  // "$1,000.00"
//	jpy.Format(500.0)    // "¥500"
//	usd.Format(math.NaN()) // "$nan"
//
// Panics if the minor unit is unknown (MinorUnits is nil), for any amount. Use FormatChecked to receive an error
// instead.
func (c *Currency) Format(majorAmount float64) string {
	s, err := c.FormatChecked(majorAmount)
	if err != nil {
		panic(err.Error())
	}
	return s
}

// FormatChecked is Format, but returns an error wrapping ErrUnknownMinorUnits when the minor unit is unknown (since
// v2.0.0) instead of panicking. For a known minor unit it returns exactly what Format returns and a nil error.
func (c *Currency) FormatChecked(majorAmount float64) (string, error) {
	n, err := c.knownMinorUnits()
	if err != nil {
		return "", err
	}
	symbol := c.Code
	if c.Symbol != nil {
		symbol = *c.Symbol
	}
	switch {
	case math.IsNaN(majorAmount):
		return symbol + "nan", nil
	case math.IsInf(majorAmount, 1):
		return symbol + "inf", nil
	case math.IsInf(majorAmount, -1):
		return symbol + "-inf", nil
	}
	r, err := c.roundScaled(majorAmount)
	if err != nil { // a finite amount whose scaled value overflows float64
		if majorAmount < 0 {
			return symbol + "-inf", nil
		}
		return symbol + "inf", nil
	}
	// Sign comes from the sign bit of the amount when there are decimals, and from the rounded value when there are
	// none: a negative amount that rounds to zero prints "$-0.00" but "¥0" (today's behavior in all four wrappers).
	negative := (math.Signbit(majorAmount) && (n > 0 || r != 0)) || (n == 0 && r < 0)
	digits := strconv.FormatFloat(math.Abs(r), 'f', 0, 64) // exact digits of an integer-valued float64
	if n > 0 {
		if len(digits) < n+1 {
			digits = strings.Repeat("0", n+1-len(digits)) + digits
		}
		digits = groupThousands(digits[:len(digits)-n]) + "." + digits[len(digits)-n:]
	}
	if negative {
		return symbol + "-" + digits, nil
	}
	return symbol + digits, nil
}

// groupThousands inserts a comma every three digits, counting from the right. Go's fmt has no grouping verb.
func groupThousands(digits string) string {
	var b strings.Builder
	for i, d := range digits {
		if i > 0 && (len(digits)-i)%3 == 0 {
			b.WriteByte(',')
		}
		b.WriteRune(d)
	}
	return b.String()
}

// String returns a human-readable string representation.
func (c *Currency) String() string {
	if c.MinorUnits == nil {
		return fmt.Sprintf("%s — %s (minor_units=null)", c.Code, c.Name)
	}
	return fmt.Sprintf("%s — %s (minor_units=%d)", c.Code, c.Name, *c.MinorUnits)
}

// ---------------------------------------------------------------------------
// RegistrySummary
// ---------------------------------------------------------------------------

// RegistrySummary contains summary statistics for the registry.
type RegistrySummary struct {
	// Semantic version of the registry data.
	Version string `json:"version"`
	// Date the registry was last updated (ISO 8601).
	Updated string `json:"updated"`
	// Most recent ISO 4217 amendment number applied.
	Amendment int `json:"amendment"`
	// Number of active ISO 4217 currencies.
	ActiveCurrencies int `json:"active_currencies"`
	// Number of withdrawn ISO 4217 currencies.
	WithdrawnCurrencies int `json:"withdrawn_currencies"`
	// Number of non-ISO currencies.
	NonISOCurrencies int `json:"non_iso_currencies"`
	// Number of active currencies that are pegged.
	PeggedCurrencies int `json:"pegged_currencies"`
	// Number of active currencies that float independently.
	IndependentCurrencies int `json:"independent_currencies"`
	// Distribution of minor_units values across active currencies. A code whose minor unit is unknown (since v2.0.0,
	// the X-codes List One gives "N.A." for) is not counted, in all four wrappers.
	MinorUnitsDistribution map[int]int `json:"minor_units_distribution"`
}

// ---------------------------------------------------------------------------
// CurrencyRegistry
// ---------------------------------------------------------------------------

// CurrencyRegistry is the main registry interface for looking up
// ISO 4217 currencies.
//
// Loads the canonical iso4217.json data at compile time via go:embed.
// Provides lookup methods for active, withdrawn, and non-ISO currencies.
type CurrencyRegistry struct {
	version       string
	updated       string
	amendment     int
	amendmentDate string
	active        map[string]*Currency
	withdrawn     map[string]*Currency
	nonISO        map[string]*Currency
	historical    map[string]*Currency
	all           map[string]*Currency
	// File order beside each map (lookup stays O(1) in the map; collections walk the order). Each code is listed once, at
	// the position of its first entry; the map holds the entry that wins (ADR 0015, D3), the same as Python's dict.
	activeOrder     []string
	withdrawnOrder  []string
	nonISOOrder     []string
	historicalOrder []string
	allOrder        []string
}

// insertInOrder stores c under code, recording the code in order the first time it is seen. A repeated code keeps its
// first position and takes the later entry (ADR 0015, D3).
func insertInOrder(m map[string]*Currency, order *[]string, code string, c *Currency) {
	if _, seen := m[code]; !seen {
		*order = append(*order, code)
	}
	m[code] = c
}

var (
	loadOnce sync.Once
	registry *CurrencyRegistry
	loadErr  error
)

// ---------------------------------------------------------------------------
// Registry data validation (v1.9.0, F13)
// ---------------------------------------------------------------------------
// One strict pass over the generic parsed JSON, before any typed decoding. The same contract is implemented in the
// Python, JavaScript and Rust wrappers and tested against tests/cross_language_consistency.json
// ("malformed_registry_tests"). The rules are in docs/WRAPPER_VALIDATION.md.

// ErrMalformedRegistry is wrapped by every error Load returns for malformed registry data. The message reads
// "malformed registry data: <JSON path>: <reason>". Test for it with errors.Is.
var ErrMalformedRegistry = errors.New("malformed registry data")

const maxMinorUnits = 36

var (
	stringFields  = []string{"numeric", "symbol", "entity", "central_bank", "pegged_to", "peg_type", "pegged_since", "note", "replaced_by", "type", "peg_mechanism", "classification", "source_url", "legal_tender_end", "legal_tender_end_source", "recheck_date", "iso_equivalent", "conversion_rate_source", "succession"}
	numberFields  = []string{"peg_rate", "peg_band_pct", "conversion_rate"}
	integerFields = []string{"market_cap_rank"}
	booleanFields = []string{"is_independent", "numeric_reused", "synthetic", "legal_tender_applicable"}
	// v2.0.0 (ADR 0018): objects whose members are strings when present and not null (item 8 of docs/WRAPPER_VALIDATION.md).
	objectFields = []struct {
		key     string
		members []string
	}{
		{"iso_withdrawn", []string{"text", "from", "to", "list_published"}},
		{"origin", []string{"text", "source"}},
	}
	entryLists = []struct {
		section string
		keys    []string
	}{
		{"currencies", []string{"active", "withdrawn"}},
		{"non_iso", []string{"cryptocurrencies", "stablecoins", "commodities", "special_purpose"}},
	}
)

func malformed(path, reason string) error {
	return fmt.Errorf("%w: %s: %s", ErrMalformedRegistry, path, reason)
}

func jsonKind(v interface{}) string {
	switch v.(type) {
	case nil:
		return "null"
	case bool:
		return "boolean"
	case float64:
		return "number"
	case string:
		return "string"
	case []interface{}:
		return "array"
	}
	return "object"
}

func kindOK(v interface{}, kind string) bool {
	switch kind {
	case "string":
		_, ok := v.(string)
		return ok
	case "number":
		_, ok := v.(float64)
		return ok
	case "integer":
		f, ok := v.(float64)
		return ok && f == math.Trunc(f)
	case "boolean":
		_, ok := v.(bool)
		return ok
	case "array":
		_, ok := v.([]interface{})
		return ok
	}
	_, ok := v.(map[string]interface{})
	return ok
}

func checkKind(v interface{}, kind, path string) error {
	if !kindOK(v, kind) {
		return malformed(path, fmt.Sprintf("expected %s, got %s", kind, jsonKind(v)))
	}
	return nil
}

func checkOptional(obj map[string]interface{}, key, kind, path string) error {
	if v, ok := obj[key]; ok && v != nil {
		return checkKind(v, kind, path+"."+key)
	}
	return nil
}

func checkOptionalAll(obj map[string]interface{}, keys []string, kind, path string) error {
	for _, k := range keys {
		if err := checkOptional(obj, k, kind, path); err != nil {
			return err
		}
	}
	return nil
}

// isXCode is true for an entry with a classification other than circulating, indexation or settlement: one of List
// One's X-codes, whose active entry may have minor_units null (v2.0.0 B, item 4 of docs/WRAPPER_VALIDATION.md). An
// entry with no classification is not one.
func isXCode(v interface{}) bool {
	entry, ok := v.(map[string]interface{})
	if !ok {
		return false
	}
	cls, ok := entry["classification"].(string)
	return ok && cls != "circulating" && cls != "indexation" && cls != "settlement"
}

// validateEntry checks one entry. minorUnitsNullable is true for currencies.withdrawn and historical_non_iso, where a null
// minor_units means that no source gives the minor unit (v2.0.0, AYM); lifetimeToNullable is true for historical_non_iso,
// where code_lifetime.to is null when the record's source states no end.
func validateEntry(v interface{}, path string, minorUnitsNullable, lifetimeToNullable bool) error {
	if err := checkKind(v, "object", path); err != nil {
		return err
	}
	entry := v.(map[string]interface{})
	for _, req := range [][2]string{{"code", "string"}, {"name", "string"}, {"minor_units", "integer"}} {
		val, ok := entry[req[0]]
		if !ok {
			return malformed(path+"."+req[0], "required field is missing")
		}
		if req[0] == "minor_units" && minorUnitsNullable && val == nil {
			continue
		}
		if err := checkKind(val, req[1], path+"."+req[0]); err != nil {
			return err
		}
	}
	if entry["code"].(string) == "" {
		return malformed(path+".code", "must not be empty")
	}
	if mu, ok := entry["minor_units"].(float64); ok && (mu < 0 || mu > maxMinorUnits) {
		return malformed(path+".minor_units", fmt.Sprintf("expected an integer from 0 to %d, got %v", maxMinorUnits, mu))
	}
	for _, group := range []struct {
		keys []string
		kind string
	}{{stringFields, "string"}, {numberFields, "number"}, {integerFields, "integer"}, {booleanFields, "boolean"}} {
		if err := checkOptionalAll(entry, group.keys, group.kind, path); err != nil {
			return err
		}
	}
	if err := checkOptional(entry, "countries", "array", path); err != nil {
		return err
	}
	if countries, ok := entry["countries"].([]interface{}); ok {
		for i, cv := range countries {
			cpath := fmt.Sprintf("%s.countries[%d]", path, i)
			if err := checkKind(cv, "object", cpath); err != nil {
				return err
			}
			country := cv.(map[string]interface{})
			code, ok := country["code"]
			if !ok {
				return malformed(cpath+".code", "required field is missing")
			}
			if err := checkKind(code, "string", cpath+".code"); err != nil {
				return err
			}
			if err := checkOptionalAll(country, []string{"name", "relationship"}, "string", cpath); err != nil {
				return err
			}
		}
	}
	for _, of := range objectFields {
		if err := checkOptional(entry, of.key, "object", path); err != nil {
			return err
		}
		if obj, ok := entry[of.key].(map[string]interface{}); ok {
			if err := checkOptionalAll(obj, of.members, "string", path+"."+of.key); err != nil {
				return err
			}
		}
	}
	if err := checkOptional(entry, "iso_entries", "array", path); err != nil {
		return err
	}
	if entries, ok := entry["iso_entries"].([]interface{}); ok {
		for i, ev := range entries {
			epath := fmt.Sprintf("%s.iso_entries[%d]", path, i)
			if err := checkKind(ev, "object", epath); err != nil {
				return err
			}
			if err := checkOptionalAll(ev.(map[string]interface{}), []string{"entity", "numeric", "text"}, "string", epath); err != nil {
				return err
			}
		}
	}
	if err := checkOptional(entry, "code_lifetime", "object", path); err != nil {
		return err
	}
	if life, ok := entry["code_lifetime"].(map[string]interface{}); ok {
		lpath := path + ".code_lifetime"
		to, present := life["to"]
		if !present {
			return malformed(lpath+".to", "required field is missing")
		}
		if !(lifetimeToNullable && to == nil) {
			if err := checkKind(to, "string", lpath+".to"); err != nil {
				return err
			}
		}
		if err := checkOptional(life, "from", "string", lpath); err != nil {
			return err
		}
	}
	return nil
}

// validateRegistryData checks the generic parsed JSON against the contract in docs/WRAPPER_VALIDATION.md.
func validateRegistryData(v interface{}) error {
	if err := checkKind(v, "object", "$"); err != nil {
		return err
	}
	root := v.(map[string]interface{})
	for _, section := range []string{"meta", "source", "currencies", "non_iso"} {
		if val, ok := root[section]; ok {
			if err := checkKind(val, "object", "$."+section); err != nil {
				return err
			}
		}
	}
	meta, _ := root["meta"].(map[string]interface{})
	source, _ := root["source"].(map[string]interface{})
	if err := checkOptionalAll(meta, []string{"version", "updated"}, "string", "$.meta"); err != nil {
		return err
	}
	if err := checkOptional(source, "last_amendment_applied", "integer", "$.source"); err != nil {
		return err
	}
	if err := checkOptional(source, "last_amendment_date", "string", "$.source"); err != nil {
		return err
	}
	for _, list := range entryLists {
		group, _ := root[list.section].(map[string]interface{})
		for _, key := range list.keys {
			val, ok := group[key]
			if !ok {
				continue
			}
			path := "$." + list.section + "." + key
			if err := checkKind(val, "array", path); err != nil {
				return err
			}
			for i, e := range val.([]interface{}) {
				nullable := key == "withdrawn" || (key == "active" && isXCode(e))
				if err := validateEntry(e, fmt.Sprintf("%s[%d]", path, i), nullable, false); err != nil {
					return err
				}
			}
		}
	}
	// v2.0.0 (ADR 0018): the codes ISO never listed, a top-level array.
	if val, ok := root["historical_non_iso"]; ok {
		if err := checkKind(val, "array", "$.historical_non_iso"); err != nil {
			return err
		}
		for i, e := range val.([]interface{}) {
			if err := validateEntry(e, fmt.Sprintf("$.historical_non_iso[%d]", i), true, true); err != nil {
				return err
			}
		}
	}
	return nil
}

// Load returns the singleton CurrencyRegistry, loading it from the
// embedded JSON data on first call. Subsequent calls return the cached
// instance.
//
// The registry data is embedded in the binary at compile time — no file I/O,
// no network calls. Malformed data returns an error wrapping ErrMalformedRegistry.
func Load() (*CurrencyRegistry, error) {
	loadOnce.Do(func() {
		registry, loadErr = loadRegistry()
	})
	return registry, loadErr
}

// MustLoad is like Load but panics if the registry cannot be loaded.
// Useful for package-level initialization where a failure is fatal.
func MustLoad() *CurrencyRegistry {
	r, err := Load()
	if err != nil {
		panic(fmt.Sprintf("iso4217: failed to load registry: %v", err))
	}
	return r
}

func loadRegistry() (*CurrencyRegistry, error) {
	return loadRegistryFrom(registryJSON)
}

// loadRegistryFrom builds a registry from JSON bytes: generic parse, strict validation, then typed decoding.
func loadRegistryFrom(data []byte) (*CurrencyRegistry, error) {
	var generic interface{}
	if err := json.Unmarshal(data, &generic); err != nil {
		return nil, fmt.Errorf("%w: $: invalid JSON: %v", ErrMalformedRegistry, err)
	}
	if err := validateRegistryData(generic); err != nil {
		return nil, err
	}
	var raw rawRegistry
	if err := json.Unmarshal(data, &raw); err != nil {
		return nil, fmt.Errorf("%w: $: %v", ErrMalformedRegistry, err)
	}

	r := &CurrencyRegistry{
		active:     make(map[string]*Currency),
		withdrawn:  make(map[string]*Currency),
		nonISO:     make(map[string]*Currency),
		historical: make(map[string]*Currency),
		all:        make(map[string]*Currency),
	}

	// Metadata
	if raw.Meta != nil {
		if raw.Meta.Version != nil {
			r.version = *raw.Meta.Version
		}
		if raw.Meta.Updated != nil {
			r.updated = *raw.Meta.Updated
		}
	}
	if r.version == "" {
		r.version = "unknown"
	}
	if r.updated == "" {
		r.updated = "unknown"
	}

	if raw.Source != nil {
		if raw.Source.LastAmendmentApplied != nil {
			r.amendment = *raw.Source.LastAmendmentApplied
		}
		if raw.Source.LastAmendmentDate != nil {
			r.amendmentDate = *raw.Source.LastAmendmentDate
		}
	}
	if r.amendmentDate == "" {
		r.amendmentDate = "unknown"
	}

	// Active currencies
	if raw.Currencies != nil {
		for _, c := range raw.Currencies.Active {
			currency := newCurrency(c)
			insertInOrder(r.active, &r.activeOrder, strings.ToUpper(currency.Code), currency)
		}

		// Withdrawn currencies
		for _, c := range raw.Currencies.Withdrawn {
			currency := newCurrency(c)
			insertInOrder(r.withdrawn, &r.withdrawnOrder, strings.ToUpper(currency.Code), currency)
		}
	}

	// Non-ISO currencies
	if raw.NonISO != nil {
		addNonISO := func(currencies []rawCurrency) {
			for _, c := range currencies {
				currency := newCurrency(c)
				insertInOrder(r.nonISO, &r.nonISOOrder, strings.ToUpper(currency.Code), currency)
			}
		}

		addNonISO(raw.NonISO.Cryptocurrencies)
		addNonISO(raw.NonISO.Stablecoins)
		addNonISO(raw.NonISO.Commodities)
		addNonISO(raw.NonISO.SpecialPurpose)
	}

	// Codes ISO never listed (ADR 0018, v2.0.0): a top-level list, beside non_iso.
	for _, c := range raw.HistoricalNonISO {
		currency := newCurrency(c)
		insertInOrder(r.historical, &r.historicalOrder, strings.ToUpper(currency.Code), currency)
	}

	// Currency() resolves in the documented order, active then withdrawn then non-ISO then historical_non_iso, and the
	// earliest section wins (ADR 0015, D1 and Amendment 2). Within a section the last entry for a code wins and the
	// collection has one entry per code (D3). The sections are walked in file order, so AllCurrencies() lists them in that
	// order too.
	sections := []struct {
		m     map[string]*Currency
		order []string
	}{{r.active, r.activeOrder}, {r.withdrawn, r.withdrawnOrder}, {r.nonISO, r.nonISOOrder}, {r.historical, r.historicalOrder}}
	for _, section := range sections {
		for _, code := range section.order {
			c := section.m[code]
			if _, taken := r.all[code]; !taken {
				r.all[code] = c
				r.allOrder = append(r.allOrder, code)
			}
		}
	}

	return r, nil
}

// optBool and optString tell a field that is absent from one that is null (v2.0.0 B). encoding/json calls
// UnmarshalJSON only for a field that is present, null included, so `set` is false exactly when the field is absent.
type optBool struct {
	set bool
	v   *bool
}

func (o *optBool) UnmarshalJSON(b []byte) error {
	o.set = true
	if string(b) == "null" {
		return nil
	}
	var v bool
	if err := json.Unmarshal(b, &v); err != nil {
		return err
	}
	o.v = &v
	return nil
}

type optString struct {
	set bool
	v   *string
}

func (o *optString) UnmarshalJSON(b []byte) error {
	o.set = true
	if string(b) == "null" {
		return nil
	}
	var v string
	if err := json.Unmarshal(b, &v); err != nil {
		return err
	}
	o.v = &v
	return nil
}

// orDefault keeps an explicit null as nil (List One's X-codes, v2.0.0 B) and gives an absent field its old default.
func (o optBool) orDefault(d bool) *bool {
	if !o.set {
		return &d
	}
	return o.v
}

func (o optString) orDefault(d string) *string {
	if !o.set {
		return &d
	}
	return o.v
}

func newCurrency(raw rawCurrency) *Currency {

	return &Currency{
		Code:                  raw.Code,
		Numeric:               raw.Numeric.orDefault(""),
		Name:                  raw.Name,
		IsoName:               raw.IsoName,
		MinorUnits:            raw.MinorUnits,
		Symbol:                raw.Symbol,
		Entity:                raw.Entity,
		CentralBank:           raw.CentralBank.orDefault(""),
		PeggedTo:              raw.PeggedTo,
		PegType:               raw.PegType,
		PeggedSince:           raw.PeggedSince,
		PegRate:               raw.PegRate,
		PegBandPct:            raw.PegBandPct,
		IsIndependent:         raw.IsIndependent.orDefault(false),
		Note:                  raw.Note,
		Countries:             convertCountries(raw.Countries),
		ReplacedBy:            raw.ReplacedBy,
		ConversionRate:        raw.ConversionRate,
		ConversionRateSource:  raw.ConversionRateSource,
		LegalTenderApplicable: raw.LegalTenderApplicable,
		Succession:            raw.Succession,
		Type:                  raw.Type,
		MarketCapRank:         raw.MarketCapRank,
		PegMechanism:          raw.PegMechanism,
		Classification:        raw.Classification,
		NumericReused:         raw.NumericReused,
		SourceURL:             raw.SourceURL,
		CodeLifetime:          convertCodeLifetime(raw.CodeLifetime),
		IsoWithdrawn:          raw.IsoWithdrawn,
		IsoEntries:            raw.IsoEntries,
		LegalTenderEnd:        raw.LegalTenderEnd,
		LegalTenderEndSource:  raw.LegalTenderEndSource,
		RecheckDate:           raw.RecheckDate,
		Synthetic:             raw.Synthetic,
		IsoEquivalent:         raw.IsoEquivalent,
		Origin:                raw.Origin,
	}
}

func convertCountries(raw []rawCountry) []Country {
	countries := make([]Country, len(raw))
	for i, rc := range raw {
		countries[i] = Country{
			Code:         rc.Code,
			Name:         rc.Name,
			Relationship: rc.Relationship,
		}
	}
	return countries
}

func convertCodeLifetime(raw *RawCodeLifetime) *CodeLifetime {
	if raw == nil {
		return nil
	}
	return &CodeLifetime{
		From: raw.From,
		To:   raw.To,
	}
}

// ---------------------------------------------------------------------------
// Metadata
// ---------------------------------------------------------------------------

// Version returns the semantic version of the registry data.
func (r *CurrencyRegistry) Version() string {
	return r.version
}

// Updated returns the date the registry was last updated (ISO 8601).
func (r *CurrencyRegistry) Updated() string {
	return r.updated
}

// Amendment returns the most recent ISO 4217 amendment number applied.
func (r *CurrencyRegistry) Amendment() int {
	return r.amendment
}

// AmendmentDate returns the date of the most recent amendment applied.
func (r *CurrencyRegistry) AmendmentDate() string {
	return r.amendmentDate
}

// ---------------------------------------------------------------------------
// Lookup methods
// ---------------------------------------------------------------------------

// Currency looks up any currency by code (case-insensitive).
// Searches active, withdrawn, non-ISO and historical_non_iso currencies. A code in more than one section resolves to the
// first of: active, withdrawn, non-ISO, historical_non_iso. Within one section a repeated code keeps its last entry. A
// code that left withdrawn for historical_non_iso in v2.0.0 (MXN_OLD, MCF, ...) is still found here (ADR 0018).
func (r *CurrencyRegistry) Currency(code string) *Currency {
	return r.all[strings.ToUpper(code)]
}

// Active looks up an active ISO 4217 currency by code (case-insensitive).
func (r *CurrencyRegistry) Active(code string) *Currency {
	return r.active[strings.ToUpper(code)]
}

// Withdrawn looks up a withdrawn ISO 4217 currency by code (case-insensitive).
func (r *CurrencyRegistry) Withdrawn(code string) *Currency {
	return r.withdrawn[strings.ToUpper(code)]
}

// NonISO looks up a non-ISO currency by code (case-insensitive).
func (r *CurrencyRegistry) NonISO(code string) *Currency {
	return r.nonISO[strings.ToUpper(code)]
}

// HistoricalNonISO looks up a code ISO never listed (ADR 0018, v2.0.0), case-insensitive: MXN_OLD and the codes Unicode
// CLDR lists. Currency() finds these codes too, after every other section.
func (r *CurrencyRegistry) HistoricalNonISO(code string) *Currency {
	return r.historical[strings.ToUpper(code)]
}

// ---------------------------------------------------------------------------
// Collection accessors
// ---------------------------------------------------------------------------

// Every collection is in file order: the order of the entries in iso4217.json, section by section, one entry per code
// (ADR 0015). The same order as the Python, JavaScript and Rust wrappers. A Go map has no order, so each walks its order
// slice and reads the map.

func inOrder(m map[string]*Currency, order []string) []*Currency {
	result := make([]*Currency, 0, len(order))
	for _, code := range order {
		result = append(result, m[code])
	}
	return result
}

// AllActive returns all active ISO 4217 currencies, in file order.
func (r *CurrencyRegistry) AllActive() []*Currency {
	return inOrder(r.active, r.activeOrder)
}

// AllWithdrawn returns all withdrawn ISO 4217 currencies, in file order.
func (r *CurrencyRegistry) AllWithdrawn() []*Currency {
	return inOrder(r.withdrawn, r.withdrawnOrder)
}

// AllNonISO returns all non-ISO currencies, in file order (cryptocurrencies, stablecoins, commodities, special purpose).
func (r *CurrencyRegistry) AllNonISO() []*Currency {
	return inOrder(r.nonISO, r.nonISOOrder)
}

// AllHistoricalNonISO returns the codes ISO never listed (ADR 0018, v2.0.0), in file order.
func (r *CurrencyRegistry) AllHistoricalNonISO() []*Currency {
	return inOrder(r.historical, r.historicalOrder)
}

// AllCurrencies returns all currencies across all categories: active, then withdrawn, then non-ISO, then
// historical_non_iso, each in file order, one entry per code (a code in more than one section appears once, where its
// earliest section lists it).
func (r *CurrencyRegistry) AllCurrencies() []*Currency {
	return inOrder(r.all, r.allOrder)
}

// ---------------------------------------------------------------------------
// Filtering
// ---------------------------------------------------------------------------

// PeggedTo returns all active currencies pegged to a specific anchor currency.
//
// Only currencies with PegType == "single" are considered — a currency
// pegged to a basket or an undisclosed mix (e.g. MAD's "EUR+USD basket")
// is not "pegged to USD" just because "USD" appears in its PeggedTo
// description, even though the anchor is a component of the basket.
// Use AllActive and inspect PegType/PeggedTo directly for basket-aware search.
func (r *CurrencyRegistry) PeggedTo(anchorCode string) []*Currency {
	anchor := strings.ToUpper(anchorCode)
	var result []*Currency
	for _, c := range r.AllActive() {
		if c.PegType != nil && *c.PegType == "single" &&
			c.PeggedTo != nil && strings.ToUpper(*c.PeggedTo) == anchor {
			result = append(result, c)
		}
	}
	return result
}

// Independent returns all active currencies that are independently floating.
func (r *CurrencyRegistry) Independent() []*Currency {
	var result []*Currency
	for _, c := range r.AllActive() {
		if c.IsIndependent != nil && *c.IsIndependent {
			result = append(result, c)
		}
	}
	return result
}

// WithMinorUnits returns all active currencies with a specific number
// of minor units.
func (r *CurrencyRegistry) WithMinorUnits(n int) []*Currency {
	var result []*Currency
	for _, c := range r.AllActive() {
		if c.MinorUnits != nil && *c.MinorUnits == n {
			result = append(result, c)
		}
	}
	return result
}

// IssuedBy returns all active currencies where a country is the issuer.
func (r *CurrencyRegistry) IssuedBy(countryCode string) []*Currency {
	code := strings.ToUpper(countryCode)
	var result []*Currency
	for _, c := range r.AllActive() {
		for _, country := range c.Countries {
			if country.Code == code && country.Relationship == "issuing" {
				result = append(result, c)
				break
			}
		}
	}
	return result
}

// UsedIn returns all active currencies used in a country (any relationship).
func (r *CurrencyRegistry) UsedIn(countryCode string) []*Currency {
	code := strings.ToUpper(countryCode)
	var result []*Currency
	for _, c := range r.AllActive() {
		for _, country := range c.Countries {
			if country.Code == code {
				result = append(result, c)
				break
			}
		}
	}
	return result
}

// ByClassification returns all active currencies with the given
// classification ("circulating", "fund", "settlement", "indexation", "precious_metal", "supranational_unit",
// "bond_market_unit", "testing", "no_currency"; ADR 0003 and its Amendment 1).
//
// Returns an empty slice if none match, or if the registry predates
// v1.6.0 and no entry carries a classification field.
func (r *CurrencyRegistry) ByClassification(cls string) []*Currency {
	var result []*Currency
	for _, c := range r.AllActive() {
		if c.Classification != nil && *c.Classification == cls {
			result = append(result, c)
		}
	}
	return result
}

// ---------------------------------------------------------------------------
// Statistics
// ---------------------------------------------------------------------------

// ActiveCount returns the number of active ISO 4217 currencies.
func (r *CurrencyRegistry) ActiveCount() int {
	return len(r.active)
}

// WithdrawnCount returns the number of withdrawn ISO 4217 currencies.
func (r *CurrencyRegistry) WithdrawnCount() int {
	return len(r.withdrawn)
}

// NonISOCount returns the number of non-ISO currencies.
func (r *CurrencyRegistry) NonISOCount() int {
	return len(r.nonISO)
}

// PeggedCount returns the number of active currencies that are pegged.
func (r *CurrencyRegistry) PeggedCount() int {
	count := 0
	for _, c := range r.active {
		if c.IsPegged() {
			count++
		}
	}
	return count
}

// IndependentCount returns the number of active currencies that float independently.
func (r *CurrencyRegistry) IndependentCount() int {
	count := 0
	for _, c := range r.active {
		if c.IsIndependent != nil && *c.IsIndependent {
			count++
		}
	}
	return count
}

// Contains returns true if a currency code exists in the registry
// (any category).
func (r *CurrencyRegistry) Contains(code string) bool {
	_, ok := r.all[strings.ToUpper(code)]
	return ok
}

// Summary returns a summary with registry statistics.
func (r *CurrencyRegistry) Summary() RegistrySummary {
	dist := make(map[int]int)
	for _, c := range r.active {
		if c.MinorUnits != nil {
			dist[*c.MinorUnits]++
		}
	}

	return RegistrySummary{
		Version:                r.version,
		Updated:                r.updated,
		Amendment:              r.amendment,
		ActiveCurrencies:       len(r.active),
		WithdrawnCurrencies:    len(r.withdrawn),
		NonISOCurrencies:       len(r.nonISO),
		PeggedCurrencies:       r.PeggedCount(),
		IndependentCurrencies:  r.IndependentCount(),
		MinorUnitsDistribution: dist,
	}
}

// String returns a human-readable string representation.
func (r *CurrencyRegistry) String() string {
	return fmt.Sprintf(
		"CurrencyRegistry(version=%s, active=%d, withdrawn=%d, non_iso=%d)",
		r.version, len(r.active), len(r.withdrawn), len(r.nonISO),
	)
}
