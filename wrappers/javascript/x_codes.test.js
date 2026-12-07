#!/usr/bin/env node
/**
 * The `x_codes` group of tests/cross_language_consistency.json (v1.10.0 B; ADR 0018 decision 1, ADR 0003 Amendment 1):
 * List One's X-codes are active ISO codes. Every record is found by currency() and active() only, every field reads the
 * value given (null as null), a currency without a symbol formats with its code, and converting an amount whose minor
 * unit is unknown throws. The same file is read by the Python, Go and Rust suites. Zero dependencies; exits 0 on
 * success, 1 on any failure.
 */

'use strict';

const path = require('path');
const fs = require('fs');
const { CurrencyRegistry } = require('./index.js');

const fixture = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', '..', 'tests', 'cross_language_consistency.json'), 'utf-8')
);
const g = fixture.x_codes;
if (!g) {
  console.error('FAIL: tests/cross_language_consistency.json has no x_codes group');
  process.exit(1);
}

const registry = new CurrencyRegistry(path.join(__dirname, 'iso4217.json'));
const LOOKUPS = { active: 'active', withdrawn: 'withdrawn', non_iso: 'nonIso', historical_non_iso: 'historicalNonIso' };
const failures = [];
let vectors = 0;

function fields(c) {
  return {
    numeric: c.numeric,
    name: c.name,
    classification: c.classification,
    minor_units: c.minorUnits,
    symbol: c.symbol,
    central_bank: c.centralBank,
    is_independent: c.isIndependent,
    country_count: c.countries.length,
    iso_name: c.isoName,
  };
}

for (const rec of g.records) {
  vectors += 1;
  const c = registry.currency(rec.code);
  if (!c) {
    failures.push(`${rec.code}: currency() did not find it`);
    continue;
  }
  for (const [section, method] of Object.entries(LOOKUPS)) {
    vectors += 1;
    const found = registry[method](rec.code) !== null;
    if (found !== (section === rec.section)) failures.push(`${rec.code}: ${method}() found=${found}, section ${rec.section}`);
  }
  const got = fields(c);
  for (const name of g.fields) {
    vectors += 1;
    if (got[name] !== rec.fields[name]) {
      failures.push(`${rec.code}.${name} = ${JSON.stringify(got[name])}, expected ${JSON.stringify(rec.fields[name])}`);
    }
  }
}

for (const v of g.format) {
  vectors += 1;
  const got = registry.currency(v.code).format(v.amount);
  if (got !== v.formatted) failures.push(`${v.code}.format(${v.amount}) = ${JSON.stringify(got)}, expected ${v.formatted}`);
}

const u = g.unknown_minor_units;
const CALLS = { to_minor: 'toMinor', from_minor: 'fromMinor', format: 'format' };
for (const code of u.codes) {
  vectors += 1;
  let error = null;
  try {
    registry.currency(code)[CALLS[u.call]](u.amount);
  } catch (e) {
    error = e;
  }
  const want = u.message.replace('{code}', code);
  if (!error || error.message !== want) failures.push(`${code}.${u.call}(${u.amount}) threw ${error && error.message}`);
}

if (vectors !== g.vector_count) failures.push(`the fixture declares vector_count=${g.vector_count} but this suite ran ${vectors}`);
if (failures.length) {
  failures.forEach((f) => console.error(`FAIL: ${f}`));
  process.exit(1);
}
console.log(`X_CODES javascript vectors=${vectors}`);
