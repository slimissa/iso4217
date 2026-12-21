#!/usr/bin/env node
/**
 * The `adr0018_fields` group of tests/cross_language_consistency.json (v2.0.0; ADR 0018, ADR 0015 Amendment 2): every
 * record is found where the fixture says, every field reads the value given (null as null), and converting an amount
 * whose minor unit is unknown throws. The same file is read by the Python, Go and Rust suites. Zero dependencies; exits
 * 0 on success, 1 on any failure.
 */

'use strict';

const path = require('path');
const fs = require('fs');
const { CurrencyRegistry } = require('./index.js');

const fixture = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', '..', 'tests', 'cross_language_consistency.json'), 'utf-8')
);
const g = fixture.adr0018_fields;
if (!g) {
  console.error('FAIL: tests/cross_language_consistency.json has no adr0018_fields group');
  process.exit(1);
}

const registry = new CurrencyRegistry(path.join(__dirname, 'iso4217.json'));
const LOOKUPS = { active: 'active', withdrawn: 'withdrawn', non_iso: 'nonIso', historical_non_iso: 'historicalNonIso' };
const failures = [];
let vectors = 0;

function fields(c) {
  const iso = c.isoWithdrawn || {};
  const life = c.codeLifetime || {};
  const origin = c.origin || {};
  const v = (x) => (x === undefined ? null : x);
  return {
    minor_units: v(c.minorUnits),
    replaced_by: c.replacedBy,
    conversion_rate: c.conversionRate,
    legal_tender_end: c.legalTenderEnd,
    legal_tender_end_source: c.legalTenderEndSource,
    recheck_date: c.recheckDate,
    iso_withdrawn_text: v(iso.text),
    iso_withdrawn_to: v(iso.to),
    code_lifetime_to: v(life.to),
    synthetic: c.synthetic,
    iso_equivalent: c.isoEquivalent,
    origin_text: v(origin.text),
    origin_source: v(origin.source),
    iso_name: c.isoName,
    numeric: c.numeric, // 2.0.0 C1: null for XFU (SIX amendment 157), owner decision of 2026-12-08
    conversion_rate_source: c.conversionRateSource, // 2.0.0 C3
    legal_tender_applicable: c.legalTenderApplicable, // 2.0.0 C4
    succession: c.succession, // 2.0.0 C6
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

const u = g.unknown_minor_units;
const CALLS = { to_minor: 'toMinor', from_minor: 'fromMinor', format: 'format' };
for (const call of u.calls) {
  vectors += 1;
  let error = null;
  try {
    registry.currency(u.code)[CALLS[call]](u.amount);
  } catch (e) {
    error = e;
  }
  if (!error || error.message !== u.message) failures.push(`${u.code}.${call}(${u.amount}) threw ${error && error.message}`);
}

if (vectors !== g.vector_count) failures.push(`the fixture declares vector_count=${g.vector_count} but this suite ran ${vectors}`);
if (failures.length) {
  failures.forEach((f) => console.error(`FAIL: ${f}`));
  process.exit(1);
}
console.log(`ADR0018_FIELDS javascript vectors=${vectors}`);
