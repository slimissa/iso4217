# ISO 4217 Currency Registry — JavaScript/Node.js Wrapper

A zero-dependency JavaScript interface to the canonical [ISO 4217 currency registry](https://github.com/slimissa/iso4217). Provides `Currency` and `CurrencyRegistry` classes with minor/major unit conversion, peg information, and country relationship lookup.

```javascript
const { CurrencyRegistry } = require('iso4217-registry');

const registry = new CurrencyRegistry();
const usd = registry.currency('USD');

console.log(usd.toMinor(100.50));   // 10050 (cents)
console.log(usd.fromMinor(10050));  // 100.5 (dollars)
console.log(usd.format(100.50));    // "$100.50"

// Find all currencies pegged to USD
const usdPegged = registry.peggedTo('USD');
for (const c of usdPegged) {
  console.log(`${c.code} pegged at ${c.pegRate} since ${c.peggedSince}`);
}
```

---

## Installation

```bash
npm install iso4217-registry
```

Zero dependencies. Works on Node.js 12+ anywhere.

---

## Quick Start

### Look up a currency

```javascript
const { CurrencyRegistry } = require('iso4217-registry');
const registry = new CurrencyRegistry();

// Active ISO 4217 currency
const usd = registry.active('USD');
const eur = registry.active('EUR');

// Any currency (active, withdrawn, or non-ISO like BTC)
const btc = registry.currency('BTC');

// Check existence
registry.has('JPY');  // true
registry.has('QQQ');  // false
```

### Basic properties

```javascript
const jpy = registry.active('JPY');

jpy.code;          // "JPY"
jpy.numeric;       // "392"
jpy.name;          // "Japanese Yen"
jpy.minorUnits;    // 0  (no subdivision)
jpy.symbol;        // "¥"
jpy.entity;        // "Japan"
jpy.centralBank;   // "Bank of Japan"
```

### Minor/major unit conversion

```javascript
const usd = registry.active('USD');
const kwd = registry.active('KWD');
const btc = registry.currency('BTC');

// Major to minor (float → int)
usd.toMinor(100.50);       // 10050  (dollars → cents)
kwd.toMinor(1.500);        // 1500   (dinars → fils)
btc.toMinor(0.00000001);   // 1      (BTC → satoshis)

// Minor to major (int → float)
usd.fromMinor(10050);      // 100.5
const jpy = registry.active('JPY');
jpy.fromMinor(500);        // 500    (no subdivision)
```

### Formatting

```javascript
usd.format(100.50);        // "$100.50"
jpy.format(500);           // "¥500"
eur.format(1234.56);       // "€1,234.56"
```

Uses `toLocaleString('en-US')` for proper thousands separators in financial contexts.

### Peg information

```javascript
const aed = registry.active('AED');

aed.isPegged;          // true
aed.isIndependent;     // false
aed.peggedTo;          // "USD"
aed.pegRate;           // 3.6725
aed.peggedSince;       // "1997-11-01"
aed.pegBandPct;        // 0.0  (fixed peg)

// Special cases
const kwd = registry.active('KWD');
kwd.peggedTo;          // "Currency basket"
kwd.pegRate;           // null  (undisclosed basket)

const dkk = registry.active('DKK');
dkk.peggedTo;          // "EUR"
dkk.pegBandPct;        // 2.25  (ERM II band)
```

### Country relationships

```javascript
const usd = registry.active('USD');

for (const country of usd.countries) {
  console.log(`${country.name} (${country.code}): ${country.relationship}`);
}

// United States (US): issuing
// Ecuador (EC): adopting
// Panama (PA): adopting
// Puerto Rico (PR): territory
// ...

// Filter by relationship type
usd.issuingCountries();   // Only the sovereign issuer
usd.adoptingCountries();  // Dollarized/euroized countries
```

### Filtering and queries

```javascript
// All currencies pegged to EUR
const eurPegged = registry.peggedTo('EUR');

// All independently floating currencies
const independent = registry.independent();

// All currencies with 3 minor units (dinar currencies)
const threeDecimal = registry.withMinorUnits(3);

// Currencies issued by Switzerland
const swiss = registry.issuedBy('CH');

// Currencies used in Liechtenstein
const liechtenstein = registry.usedIn('LI');
```

### Summary statistics

```javascript
registry.summary();
// {
//   version: "1.0.0",
//   updated: "2026-07-29",
//   amendment: 179,
//   activeCurrencies: 61,
//   withdrawnCurrencies: 24,
//   nonIsoCurrencies: 12,
//   peggedCurrencies: 11,
//   independentCurrencies: 50,
//   minorUnitsDistribution: { 0: 5, 2: 49, 3: 7 }
// }
```

### Iteration

```javascript
// Iterate over all active currencies
for (const c of registry) {
  if (c.isPegged) {
    console.log(`${c.code}: pegged to ${c.peggedTo}`);
  }
}

// Or get an array
const all = registry.allActive();
console.log(`${all.length} active currencies`);
```

### Historical currencies

```javascript
const dem = registry.withdrawn('DEM');

dem.code;              // "DEM"
dem.name;              // "German Mark"
dem.legalTenderEnd;    // null: no issuer document states the day yet (ADR 0018)
dem.isoWithdrawn.to;   // "2002-03": what ISO's List Three says
dem.replacedBy;        // "EUR"
dem.conversionRate;    // 1.95583

// Normalize historical prices
const historicalPriceDEM = 100;
const historicalPriceEUR = historicalPriceDEM / dem.conversionRate;
```

### Non-ISO currencies (crypto, stablecoins)

```javascript
const btc = registry.currency('BTC');
btc.minorUnits;     // 8
btc.toMinor(0.5);   // 50000000

const eth = registry.currency('ETH');
eth.minorUnits;     // 18

// Since v2.0.0, XAU and the other ISO X-codes are active ISO codes, not non-ISO
registry.nonIso('XAU');                    // null
registry.active('XAU').classification;     // "precious_metal"
```

---

## Registry file location

The wrapper finds `iso4217.json` automatically:

1. Explicit path: `new CurrencyRegistry('/path/to/iso4217.json')`
2. Same directory as the module
3. Project root (two levels up from `wrappers/javascript/`)
4. Current working directory

If you install via npm, the JSON is bundled with the package and found automatically.

---

## API Reference

### `CurrencyRegistry`

| Constructor / Method | Returns | Description |
|----------------------|---------|-------------|
| `new CurrencyRegistry(path?)` | `CurrencyRegistry` | Load registry from JSON file |
| `.currency(code)` | `Currency \| null` | Look up any currency (active, withdrawn, non-ISO, historical_non_iso) |
| `.active(code)` | `Currency \| null` | Look up an active ISO 4217 currency |
| `.withdrawn(code)` | `Currency \| null` | Look up a withdrawn ISO 4217 currency |
| `.nonIso(code)` | `Currency \| null` | Look up a non-ISO currency |
| `.historicalNonIso(code)` | `Currency \| null` | Look up a code ISO never listed (MXN_OLD, MCF, ...; v2.0.0) |
| `.allActive()` | `Currency[]` | All active ISO currencies |
| `.allWithdrawn()` | `Currency[]` | All withdrawn ISO currencies |
| `.allNonIso()` | `Currency[]` | All non-ISO currencies |
| `.allHistoricalNonIso()` | `Currency[]` | The codes ISO never listed, in file order (v2.0.0) |
| `.allCurrencies()` | `Currency[]` | All currencies across all categories |
| `.peggedTo(anchor)` | `Currency[]` | Currencies pegged to a specific anchor |
| `.independent()` | `Currency[]` | Independently floating currencies |
| `.withMinorUnits(n)` | `Currency[]` | Currencies with N minor units |
| `.issuedBy(cc)` | `Currency[]` | Currencies issued by a country |
| `.usedIn(cc)` | `Currency[]` | Currencies used in a country |
| `.has(code)` | `boolean` | Check if a currency code exists |
| `.summary()` | `Object` | Registry statistics |

**Properties:** `version`, `updated`, `amendment`, `amendmentDate`, `activeCount`, `withdrawnCount`, `nonIsoCount`, `peggedCount`, `independentCount`, `size`

**Supports:** `for (const c of registry)`, `registry.has('USD')`

### `Currency`

| Property | Type | Description |
|----------|------|-------------|
| `.code` | `string` | ISO 4217 alphabetic code |
| `.numeric` | `string \| null` | ISO 4217 numeric code (3 digits); `null` on XFU (SIX amendment 157 shows none; since 2.0.0), `""` on a non-ISO entry |
| `.name` | `string` | The registry's common English name (`Japanese Yen`) |
| `.isoName` | `string \| null` | ISO's name: List One's / List Three's CcyNm (`Yen`); `null` for non-ISO entries (v2.0.0) |
| `.minorUnits` | `number \| null` | Decimal places (0, 2, 3, 8, 18); `null` where no source gives it (AYM): converting then throws |
| `.symbol` | `string \| null` | Display symbol; null when no source states one (`format()` prints the code) |
| `.entity` | `string` | Issuing entity |
| `.centralBank` | `string \| null` | Central bank name; `null` on List One's X-codes (v2.0.0) |
| `.peggedTo` | `string \| null` | Anchor currency or basket |
| `.peggedSince` | `string \| null` | Peg establishment date |
| `.pegRate` | `number \| null` | Official peg rate |
| `.pegBandPct` | `number \| null` | Peg band percentage |
| `.isIndependent` | `boolean \| null` | Floats independently; `null` on List One's X-codes (v2.0.0) |
| `.isPegged` | `boolean` | Convenience: `peggedTo !== null` |
| `.note` | `string \| null` | Special case note |
| `.countries` | `Array` | Country references |
| `.legalTenderEnd` | `string \| null` | Last legal-tender day an issuer source states, or `null` |
| `.legalTenderEndSource` | `string \| null` | URL of that issuer document |
| `.recheckDate` | `string \| null` | When a `null` `legalTenderEnd` is looked at again |
| `.isoWithdrawn` | `IsoWithdrawn \| null` | What ISO's List Three says: `text`, `from`, `to` (months), `list_published` |
| `.isoEntries` | `IsoEntry[] \| null` | Every List Three entry for the code |
| `.synthetic`, `.isoEquivalent`, `.origin` | `boolean`/`string`/`Origin \| null` | historical_non_iso only (ADR 0018) |
| `.replacedBy` | `string \| null` | Replacement code (withdrawn only) |
| `.conversionRate` | `number \| null` | Conversion rate (withdrawn only) |
| `.conversionRateSource` | `string \| null` | URL of the text that fixes that rate, or `null` (2.0.0 C3) |
| `.succession` | `string \| null` | `'renaming'` (same currency, new code, no exchange: no `legalTenderEnd`, rate 1), `'replacement'` (a new unit at a quoted ratio, the old notes exchanged or carried on) or `null` (not established); withdrawn and historical_non_iso only (2.0.0 C6) |
| `.legalTenderApplicable` | `boolean \| null` | `false` for a code that was never notes or coins (its `legalTenderEnd` is `null` because there is no such day); withdrawn and historical_non_iso only (2.0.0 C4) |
| `.type` | `string \| null` | Type for non-ISO currencies |
| `.marketCapRank` | `number \| null` | Market cap rank (crypto/stablecoins) |
| `.pegMechanism` | `string \| null` | Peg mechanism (stablecoins) |

| Method | Returns | Description |
|--------|---------|-------------|
| `.toMinor(amount)` | `number` | Major → minor units |
| `.fromMinor(amount)` | `number` | Minor → major units |
| `.format(amount)` | `string` | Formatted with symbol |
| `.issuingCountries()` | `Array` | Sovereign issuing countries |
| `.adoptingCountries()` | `Array` | Countries that adopted this currency |
| `.toJSON()` | `Object` | Raw data object |

---

## TypeScript

Type definitions are included. Import with full type support:

```typescript
import { CurrencyRegistry, Currency } from 'iso4217-registry';

const registry = new CurrencyRegistry();
const usd: Currency | null = registry.active('USD');

if (usd) {
  const cents: number = usd.toMinor(100.50);
  console.log(cents); // 10050
}
```

The `index.d.ts` file ships with the package and is declared in `package.json` via the `"types"` field.

---

## Differences from the Python wrapper

This JavaScript wrapper follows JavaScript conventions while maintaining the same behavior as the [Python wrapper](https://github.com/slimissa/iso4217/tree/main/wrappers/python):

| Feature | Python | JavaScript |
|---------|--------|------------|
| Property naming | `minor_units` | `minorUnits` |
| Null checks | `None` | `null` |
| Lookup method | `registry.non_iso("BTC")` | `registry.nonIso("BTC")` |
| Existence check | `"USD" in registry` | `registry.has("USD")` |
| Singleton | `currency("USD")` | No singleton (explicit `new`) |
| Iteration | `for c in registry:` | `for (const c of registry)` |
| File discovery | Same 4-step lookup | Same 4-step lookup |

---

## Numeric contract

`toMinor` and `format` follow [ADR 0013](https://github.com/slimissa/iso4217/blob/main/docs/decisions/wrapper-numeric-contract.md) and return the same numbers in all four wrappers; every wrapper's tests read one shared fixture (`tests/cross_language_consistency.json`).

- **Rounding:** half away from zero. `toMinor(1.005)` for USD is 100, because 1.005 × 100 is `100.49999999999999` in a double.
- **Overflow:** an amount whose rounded result does not fit in an int64 is an error, never a wrong number. `toMinor` throws `RangeError` ("amount too large"); NaN and infinity throw `Error`. It never returns `-0`. For an 18-decimal asset such as ETH the limit is about 9.22 units.
- **`format`** rounds exactly as `toMinor` does and prints that value, so the two cannot disagree. NaN is `$nan`; infinities are `$inf` and `$-inf`.
- **Zero decimals and zero sign:** 0-decimal currencies print without thousands separators (`¥1234567`), and a negative amount that rounds to zero prints `$-0.00` for a 2-decimal currency and `¥0` for JPY. Both are unchanged and under review.

## Development

```bash
git clone https://github.com/slimissa/iso4217.git
cd iso4217/wrappers/javascript
npm install

# Run tests
npm test

# Lint
npm run lint
```

---

## License

Apache 2.0 — same as the [ISO 4217 registry](https://github.com/slimissa/iso4217). Use it anywhere.

## Lookup contract

A code in more than one section resolves to the first of: active, withdrawn, non-ISO, historical_non_iso. Within one section a repeated code keeps its last entry, so a collection has one entry per code. `currency()`, `active()`, `withdrawn()`, `nonIso()` and `has()` throw a `TypeError` for an argument that is not a string, `null` and `undefined` included (`code must be a string, got null`); a string that is not a code returns `null` (`false` for `has`). Since v1.9.6 the lookups that take a country or anchor code, `issuedBy()`, `usedIn()` and `peggedTo()`, throw the same `TypeError`; a string that matches nothing returns `[]`. Decided in [ADR 0015](../../docs/decisions/wrapper-lookup-contract.md); the shared vectors are the `lookup_contract` group of `tests/cross_language_consistency.json`, read by all four wrappers.
