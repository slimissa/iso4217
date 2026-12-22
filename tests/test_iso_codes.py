"""
Tests for ISO 4217 data integrity.

Verifies specific known facts about currencies that must be true
if the data is correct. These are ground-truth assertions —
if any of these fail, the registry data is wrong.
"""

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tools.validate import load_registry


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _registry():
    """Load the registry. Called per-test for isolation."""
    return load_registry(PROJECT_ROOT / "iso4217.json")


def _active(registry, code):
    """Get an active currency by code, or None."""
    for c in registry["currencies"]["active"]:
        if c["code"] == code:
            return c
    return None


def _withdrawn(registry, code):
    """Get a withdrawn currency by code, or None."""
    for c in registry["currencies"]["withdrawn"]:
        if c["code"] == code:
            return c
    return None


def _non_iso(registry, category, code):
    """Get a non-ISO currency by category and code, or None."""
    items = registry.get("non_iso", {}).get(category, [])
    for c in items:
        if c["code"] == code:
            return c
    return None


def _active_codes(registry):
    """Set of all active currency codes."""
    return {c["code"] for c in registry["currencies"]["active"]}


# ---------------------------------------------------------------------------
# Minor unit facts — ground truth from ISO 4217
# ---------------------------------------------------------------------------

class TestMinorUnits:
    """Currencies with specific minor unit values per ISO 4217."""

    def test_jpy_has_zero_minor_units(self):
        r = _registry()
        jpy = _active(r, "JPY")
        assert jpy is not None, "JPY not found in active currencies"
        assert jpy["minor_units"] == 0, f"JPY minor_units={jpy['minor_units']}, expected 0"

    def test_krw_has_zero_minor_units(self):
        r = _registry()
        krw = _active(r, "KRW")
        assert krw is not None, "KRW not found in active currencies"
        assert krw["minor_units"] == 0

    def test_vnd_has_zero_minor_units(self):
        r = _registry()
        vnd = _active(r, "VND")
        assert vnd is not None, "VND not found in active currencies"
        assert vnd["minor_units"] == 0

    def test_isk_has_zero_minor_units(self):
        r = _registry()
        isk = _active(r, "ISK")
        assert isk is not None, "ISK not found in active currencies"
        assert isk["minor_units"] == 0

    def test_clp_has_zero_minor_units(self):
        r = _registry()
        clp = _active(r, "CLP")
        assert clp is not None, "CLP not found in active currencies"
        assert clp["minor_units"] == 0

    # --- 3-decimal currencies (dinar subdivisions) ---

    THREE_DECIMAL = ["KWD", "BHD", "OMR", "JOD", "TND", "LYD", "IQD"]

    def test_three_decimal_currencies_exist_and_are_correct(self):
        """Every known 3-decimal currency must exist with minor_units=3."""
        r = _registry()
        for code in self.THREE_DECIMAL:
            c = _active(r, code)
            assert c is not None, f"{code} not found in active currencies"
            assert c["minor_units"] == 3, (
                f"{code} minor_units={c['minor_units']}, expected 3"
            )

    def test_no_unexpected_three_decimal_currencies(self):
        """No currency outside the known list has 3 minor units."""
        r = _registry()
        known = set(self.THREE_DECIMAL)
        for c in r["currencies"]["active"]:
            if c["minor_units"] == 3:
                assert c["code"] in known, (
                    f"Unexpected 3-decimal currency: {c['code']}. "
                    f"If this is correct, add it to THREE_DECIMAL."
                )


# ---------------------------------------------------------------------------
# Peg facts
# ---------------------------------------------------------------------------

class TestPegs:
    """Currencies with known peg relationships."""

    def test_aed_pegged_to_usd(self):
        r = _registry()
        aed = _active(r, "AED")
        assert aed is not None
        assert aed["pegged_to"] == "USD"
        assert aed["peg_type"] == "single"
        assert aed["is_independent"] is False
        assert aed["peg_rate"] == 3.6725
        assert aed["peg_band_pct"] == 0.0

    def test_sar_pegged_to_usd(self):
        r = _registry()
        sar = _active(r, "SAR")
        assert sar is not None
        assert sar["pegged_to"] == "USD"
        assert sar["peg_type"] == "single"
        assert sar["peg_rate"] == 3.75

    def test_qar_pegged_to_usd(self):
        r = _registry()
        qar = _active(r, "QAR")
        assert qar is not None
        assert qar["pegged_to"] == "USD"
        assert qar["peg_type"] == "single"
        assert qar["peg_rate"] == 3.64

    def test_hkd_pegged_to_usd(self):
        r = _registry()
        hkd = _active(r, "HKD")
        assert hkd is not None
        assert hkd["pegged_to"] == "USD"
        assert hkd["peg_type"] == "single"
        assert hkd["peg_rate"] == 7.80

    def test_jod_pegged_to_usd(self):
        r = _registry()
        jod = _active(r, "JOD")
        assert jod is not None
        assert jod["pegged_to"] == "USD"
        assert jod["peg_type"] == "single"

    def test_bhd_pegged_to_usd(self):
        r = _registry()
        bhd = _active(r, "BHD")
        assert bhd is not None
        assert bhd["pegged_to"] == "USD"
        assert bhd["peg_type"] == "single"

    def test_omr_pegged_to_usd(self):
        r = _registry()
        omr = _active(r, "OMR")
        assert omr is not None
        assert omr["pegged_to"] == "USD"
        assert omr["peg_type"] == "single"

    def test_dkk_pegged_to_eur(self):
        r = _registry()
        dkk = _active(r, "DKK")
        assert dkk is not None
        assert dkk["pegged_to"] == "EUR"
        assert dkk["peg_type"] == "single"
        assert dkk["peg_band_pct"] == 2.25

    def test_mad_pegged_to_basket(self):
        r = _registry()
        mad = _active(r, "MAD")
        assert mad is not None
        # MAD is pegged to EUR+USD basket
        assert mad["pegged_to"] is not None
        assert mad["peg_type"] == "basket"
        assert "basket" in mad["pegged_to"].lower() or "EUR" in str(mad["pegged_to"])

    def test_kwd_pegged_to_basket(self):
        r = _registry()
        kwd = _active(r, "KWD")
        assert kwd is not None
        assert kwd["pegged_to"] is not None
        assert kwd["peg_type"] == "undisclosed"
        assert "basket" in kwd["pegged_to"].lower()

    def test_peg_type_not_a_parseable_code_for_basket_and_undisclosed_pegs(self):
        """
        Regression test for the bug this field exists to prevent: code that
        assumes pegged_to is always a 3-letter ISO code will break on MAD
        and KWD. This test asserts the discriminator (peg_type) actually
        lets you tell them apart programmatically.
        """
        r = _registry()
        active = r["currencies"]["active"]
        for c in active:
            pegged_to = c.get("pegged_to")
            peg_type = c.get("peg_type")
            if pegged_to is None:
                assert peg_type is None, (
                    f"{c['code']}: peg_type should be absent/null when pegged_to is null"
                )
                continue
            assert peg_type in ("single", "basket", "undisclosed"), (
                f"{c['code']}: peg_type must be set to a known value when pegged_to is set"
            )
            if peg_type == "single":
                assert len(pegged_to) == 3 and pegged_to.isupper(), (
                    f"{c['code']}: peg_type='single' but pegged_to='{pegged_to}' "
                    "is not a bare 3-letter code"
                )
            else:
                assert not (len(pegged_to) == 3 and pegged_to.isupper()), (
                    f"{c['code']}: peg_type='{peg_type}' but pegged_to='{pegged_to}' "
                    "looks like a bare currency code — should probably be 'single'"
                )




# ---------------------------------------------------------------------------
# Independence facts
# ---------------------------------------------------------------------------

class TestIndependence:
    """Currencies that must be independent (freely floating)."""

    MAJORS = ["USD", "EUR", "JPY", "GBP", "CHF", "AUD", "CAD", "NZD", "SEK", "NOK"]

    def test_major_currencies_are_independent(self):
        r = _registry()
        for code in self.MAJORS:
            c = _active(r, code)
            assert c is not None, f"{code} not found in active currencies"
            assert c["is_independent"] is True, (
                f"{code} is_independent={c['is_independent']}, expected True"
            )

    def test_major_currencies_are_not_pegged(self):
        r = _registry()
        for code in self.MAJORS:
            c = _active(r, code)
            assert c is not None
            assert c["pegged_to"] is None, (
                f"{code} pegged_to={c['pegged_to']}, expected None (freely floating)"
            )

    def test_pegged_currencies_are_not_independent(self):
        """Every pegged currency must have is_independent=False."""
        r = _registry()
        for c in r["currencies"]["active"]:
            if c.get("pegged_to") is not None:
                assert c["is_independent"] is False, (
                    f"{c['code']} is pegged to {c['pegged_to']} "
                    f"but is_independent={c['is_independent']}"
                )

    def test_independent_currencies_have_no_peg(self):
        """Every independent currency must have pegged_to=None."""
        r = _registry()
        for c in r["currencies"]["active"]:
            if c.get("is_independent") is True:
                assert c.get("pegged_to") is None, (
                    f"{c['code']} is independent but pegged_to={c['pegged_to']}"
                )


# ---------------------------------------------------------------------------
# Withdrawn currency facts
# ---------------------------------------------------------------------------

class TestWithdrawn:
    """Historical currencies with known replacement data."""

    # Eurozone irrevocable conversion rates (31 Dec 1998)
    EURO_RATES = {
        "DEM": 1.95583,
        "FRF": 6.55957,
        "ITL": 1936.27,
        "ESP": 166.386,
        "NLG": 2.20371,
        "ATS": 13.7603,
        "BEF": 40.3399,
        "FIM": 5.94573,
        "IEP": 0.787564,
        "PTE": 200.482,
        "LUF": 40.3399,
        "GRD": 340.750,
    }

    def test_dem_replaced_by_eur(self):
        r = _registry()
        dem = _withdrawn(r, "DEM")
        assert dem is not None, "DEM not found in withdrawn"
        assert dem["replaced_by"] == "EUR"
        assert dem["conversion_rate"] == 1.95583

    def test_bgn_replaced_by_eur_on_2026_01_01(self):
        """Amendment 180: BGN is a historic code from 2026-01-01."""
        r = _registry()
        assert _active(r, "BGN") is None, "BGN must not be active"
        bgn = _withdrawn(r, "BGN")
        assert bgn is not None, "BGN not found in withdrawn"
        assert bgn["replaced_by"] == "EUR"
        assert bgn["conversion_rate"] == 1.95583
        # v2.0.0 (ADR 0018): 2026-01-01 is the changeover day, not the lev's last legal-tender day. 2.0.0 C2 sources it:
        # 31 January 2026, the end of the one-month dual circulation (ECB; Law on the Introduction of the Euro,
        # Article 24). code_lifetime.to is ISO's month (ADR 0006 amended, v2.0.0).
        assert bgn["legal_tender_end"] == "2026-01-31"
        assert bgn["legal_tender_end_source"] == "https://www.ecb.europa.eu/euro/changeover/bulgaria/html/index.en.html"
        assert bgn["recheck_date"] == (None if bgn["minor_units_source"] else "2027-06-30")  # ADR 0018, 2026-12-13
        assert "withdrawn_date" not in bgn  # removed in 2.0.0
        assert bgn["iso_withdrawn"]["text"] == "2026-01"
        assert bgn["code_lifetime"] == {"from": None, "to": "2026-01"}
        # Same shape as HRK, the previous euro changeover.
        assert list(bgn) == list(_withdrawn(r, "HRK"))

    def test_itl_replaced_by_eur(self):
        r = _registry()
        itl = _withdrawn(r, "ITL")
        assert itl is not None, "ITL not found in withdrawn"
        assert itl["replaced_by"] == "EUR"
        assert itl["minor_units"] == 0  # Lira had no subdivision

    def test_eur_conversion_rates_are_correct(self):
        """Every Eurozone withdrawn currency must have the correct irrevocable rate."""
        r = _registry()
        for code, expected_rate in self.EURO_RATES.items():
            c = _withdrawn(r, code)
            assert c is not None, (
                f"{code} not found in withdrawn currencies. "
                f"It should exist with conversion_rate={expected_rate}."
            )
            actual = c["conversion_rate"]
            assert actual == expected_rate, (
                f"{code} conversion_rate={actual}, expected {expected_rate}"
            )

    def test_all_withdrawn_have_replacement(self):
        """Every withdrawn currency has a replaced_by field: a 3-letter code, or null where no source names one."""
        r = _registry()
        for c in r["currencies"]["withdrawn"]:
            assert "replaced_by" in c, f"{c['code']} has no replaced_by key"
            if c["replaced_by"] is None:
                # v2.0.0 (schema 1.7.0, owner decision O1): AYM, which List Three lists without a replacement; since
                # 2.0.0 C5 (owner decision P1) the six funds codes withdrawn before the euro, whose successor no text names;
                # since 2.0.0 C7 ARY (its former successor ARP had ended first) and PEH (the inti replaced PES's sol).
                assert c["code"] in {"AYM", "BEC", "BEL", "LUC", "LUL", "ESA", "ESB", "ARY", "PEH"}, f"{c['code']} has replaced_by null"
                continue
            assert c.get("replaced_by"), (
                f"{c['code']} has no replaced_by field"
            )
            assert len(c["replaced_by"]) == 3, (
                f"{c['code']} replaced_by='{c['replaced_by']}' is not a 3-letter code"
            )

    def test_all_withdrawn_have_conversion_rate(self):
        """Every withdrawn currency has the key; a set rate is positive, and a null one says why (ADR 0018)."""
        r = _registry()
        for c in r["currencies"]["withdrawn"]:
            assert "conversion_rate" in c, f"{c['code']} has no conversion_rate key"
            rate = c["conversion_rate"]
            if rate is None:
                assert "conversion_rate is null" in c["note"], f"{c['code']}: a null rate with no note saying why"
            else:
                assert rate > 0, f"{c['code']} conversion_rate={rate}, must be positive"

    def test_all_withdrawn_have_a_withdrawal_date_or_a_recheck_date(self):
        """Every withdrawn currency gives the legal-tender day where an issuer document states it, otherwise a
        recheck date (ADR 0018, v2.0.0). ISO's month is the List Three parity test's subject. 2.0.0: read from
        legal_tender_end itself, its alias withdrawn_date being removed."""
        r = _registry()
        for c in r["currencies"]["withdrawn"]:
            # 2.0.0 C4 (owner decision A): or the code was never notes or coins and the text that shows it is cited.
            never = c.get("legal_tender_applicable") is False and bool(c.get("legal_tender_end_source"))
            assert c.get("legal_tender_end") or c.get("recheck_date") or never, (
                f"{c['code']} has neither a legal_tender_end nor a recheck_date, and is not a sourced never-cash code"
            )


# ---------------------------------------------------------------------------
# Numeric code facts
# ---------------------------------------------------------------------------

class TestNumericCodes:
    """ISO 4217 numeric codes must be correct 3-digit strings."""

    def test_usd_numeric_is_840(self):
        r = _registry()
        usd = _active(r, "USD")
        assert usd["numeric"] == "840"

    def test_eur_numeric_is_978(self):
        r = _registry()
        eur = _active(r, "EUR")
        assert eur["numeric"] == "978"

    def test_jpy_numeric_is_392(self):
        r = _registry()
        jpy = _active(r, "JPY")
        assert jpy["numeric"] == "392"

    def test_gbp_numeric_is_826(self):
        r = _registry()
        gbp = _active(r, "GBP")
        assert gbp["numeric"] == "826"

    def test_chf_numeric_is_756(self):
        r = _registry()
        chf = _active(r, "CHF")
        assert chf["numeric"] == "756"

    def test_aud_numeric_preserves_leading_zero(self):
        """AUD numeric code is '036' — string type preserves the leading zero."""
        r = _registry()
        aud = _active(r, "AUD")
        assert aud["numeric"] == "036", (
            f"AUD numeric='{aud['numeric']}' (type={type(aud['numeric']).__name__}), "
            f"expected string '036'"
        )
        assert isinstance(aud["numeric"], str), (
            f"AUD numeric is {type(aud['numeric']).__name__}, expected str"
        )

    def test_all_active_numeric_codes_are_three_digit_strings(self):
        """Every active currency must have a 3-digit string numeric code."""
        r = _registry()
        for c in r["currencies"]["active"]:
            numeric = c.get("numeric", "")
            assert isinstance(numeric, str), (
                f"{c['code']} numeric is {type(numeric).__name__}, expected str"
            )
            assert len(numeric) == 3, (
                f"{c['code']} numeric='{numeric}' has length {len(numeric)}, expected 3"
            )
            assert numeric.isdigit(), (
                f"{c['code']} numeric='{numeric}' is not all digits"
            )


# ---------------------------------------------------------------------------
# Non-ISO facts
# ---------------------------------------------------------------------------

class TestNonISO:
    """Non-ISO currencies (crypto, commodities) with known properties."""

    def test_btc_has_8_minor_units(self):
        r = _registry()
        btc = _non_iso(r, "cryptocurrencies", "BTC")
        assert btc is not None, "BTC not found in cryptocurrencies"
        assert btc["minor_units"] == 8

    def test_eth_has_18_minor_units(self):
        r = _registry()
        eth = _non_iso(r, "cryptocurrencies", "ETH")
        assert eth is not None, "ETH not found in cryptocurrencies"
        assert eth["minor_units"] == 18

    def test_usdt_is_stablecoin(self):
        r = _registry()
        usdt = _non_iso(r, "stablecoins", "USDT")
        assert usdt is not None, "USDT not found in stablecoins"
        assert usdt.get("type") == "stablecoin"
        assert usdt.get("pegged_to") == "USD"

    def test_usdc_is_stablecoin(self):
        r = _registry()
        usdc = _non_iso(r, "stablecoins", "USDC")
        assert usdc is not None, "USDC not found in stablecoins"
        assert usdc.get("pegged_to") == "USD"

    # v2.0.0 B (ADR 0018 decision 1): XAU, XAG, XPT and XPD were non_iso.commodities; List One lists them, so they are
    # active ISO codes, `precious_metal` (ADR 0003 Amendment 1), with List One's "N.A." minor unit as null, and
    # non_iso.commodities is gone.
    @pytest.mark.parametrize("code,numeric", [("XAU", "959"), ("XAG", "961"), ("XPT", "962"), ("XPD", "964")])
    def test_precious_metals_are_active_iso_codes_not_non_iso(self, code, numeric):
        r = _registry()
        rec = next((c for c in r["currencies"]["active"] if c["code"] == code), None)
        assert rec is not None, f"{code} not in active"
        assert (rec["numeric"], rec["classification"], rec["minor_units"], rec["countries"]) == (
            numeric, "precious_metal", None, [])
        assert "commodities" not in r["non_iso"]
        assert all(c["code"] != code for cat in r["non_iso"].values() for c in cat)

    def test_all_non_iso_have_type(self):
        """Every non-ISO currency must have a type field."""
        r = _registry()
        for category in ["cryptocurrencies", "stablecoins", "commodities", "special_purpose"]:
            for c in r.get("non_iso", {}).get(category, []):
                assert "type" in c, (
                    f"{c['code']} in {category} has no 'type' field"
                )

    def test_all_non_iso_have_note(self):
        """Every non-ISO currency should have a note explaining its status."""
        r = _registry()
        for category in ["cryptocurrencies", "stablecoins", "commodities", "special_purpose"]:
            for c in r.get("non_iso", {}).get(category, []):
                assert "note" in c, (
                    f"{c['code']} in {category} has no 'note' field"
                )
                assert len(c["note"]) > 10, (
                    f"{c['code']} note is too short: '{c.get('note', '')}'"
                )
    # --- v1.4.0 crypto additions ---

    def test_xrp_has_6_minor_units(self):
        r = _registry()
        xrp = _non_iso(r, "cryptocurrencies", "XRP")
        assert xrp is not None, "XRP not found in cryptocurrencies"
        assert xrp["minor_units"] == 6, f"XRP minor_units={xrp['minor_units']}, expected 6"

    def test_sol_has_9_minor_units(self):
        r = _registry()
        sol = _non_iso(r, "cryptocurrencies", "SOL")
        assert sol is not None, "SOL not found in cryptocurrencies"
        assert sol["minor_units"] == 9, f"SOL minor_units={sol['minor_units']}, expected 9"

    def test_bnb_has_18_minor_units(self):
        r = _registry()
        bnb = _non_iso(r, "cryptocurrencies", "BNB")
        assert bnb is not None, "BNB not found in cryptocurrencies"
        assert bnb["minor_units"] == 18, (
            f"BNB minor_units={bnb['minor_units']}, expected 18 (BEP20 convention)"
        )

    def test_ada_has_6_minor_units(self):
        r = _registry()
        ada = _non_iso(r, "cryptocurrencies", "ADA")
        assert ada is not None, "ADA not found in cryptocurrencies"
        assert ada["minor_units"] == 6, f"ADA minor_units={ada['minor_units']}, expected 6"

    def test_doge_has_8_minor_units(self):
        r = _registry()
        doge = _non_iso(r, "cryptocurrencies", "DOGE")
        assert doge is not None, "DOGE not found in cryptocurrencies"
        assert doge["minor_units"] == 8, f"DOGE minor_units={doge['minor_units']}, expected 8"

    # --- v1.4.0 stablecoin additions ---

    def test_usdp_is_stablecoin(self):
        r = _registry()
        usdp = _non_iso(r, "stablecoins", "USDP")
        assert usdp is not None, "USDP not found in stablecoins"
        assert usdp.get("type") == "stablecoin"
        assert usdp.get("pegged_to") == "USD"
        assert usdp.get("peg_mechanism") == "Fiat-collateralized"

    def test_frax_is_hybrid_stablecoin(self):
        r = _registry()
        frax = _non_iso(r, "stablecoins", "FRAX")
        assert frax is not None, "FRAX not found in stablecoins"
        assert frax.get("type") == "stablecoin"
        assert frax.get("pegged_to") == "USD"
        assert frax.get("peg_mechanism") == "Hybrid", (
            f"FRAX peg_mechanism={frax.get('peg_mechanism')}, expected Hybrid"
        )

    def test_tusd_is_stablecoin(self):
        r = _registry()
        tusd = _non_iso(r, "stablecoins", "TUSD")
        assert tusd is not None, "TUSD not found in stablecoins"
        assert tusd.get("type") == "stablecoin"
        assert tusd.get("pegged_to") == "USD"
        assert tusd.get("peg_mechanism") == "Fiat-collateralized"




# ---------------------------------------------------------------------------
# Country facts
# ---------------------------------------------------------------------------

class TestCountries:
    """Country-currency relationship ground truths."""

    def test_usd_issued_by_united_states(self):
        r = _registry()
        usd = _active(r, "USD")
        issuers = [c for c in usd.get("countries", []) if c["relationship"] == "issuing"]
        assert len(issuers) == 1, f"USD has {len(issuers)} issuing countries, expected 1"
        assert issuers[0]["code"] == "US"

    def test_bulgaria_uses_eur_only(self):
        """Amendment 180: BG belongs to EUR and to no other active currency."""
        r = _registry()
        holders = [c["code"] for c in r["currencies"]["active"]
                   for x in c.get("countries", []) if x["code"] == "BG"]
        assert holders == ["EUR"]
        eur = _active(r, "EUR")
        assert {"code": "BG", "name": "Bulgaria", "relationship": "issuing"} in eur["countries"]

    def test_chf_used_in_liechtenstein(self):
        r = _registry()
        chf = _active(r, "CHF")
        li = [c for c in chf.get("countries", []) if c["code"] == "LI"]
        assert len(li) == 1, "Liechtenstein (LI) should use CHF"

    def test_eur_has_at_least_20_countries(self):
        """Eurozone has 20 member states as of 2023 (including Croatia)."""
        r = _registry()
        eur = _active(r, "EUR")
        issuers = [c for c in eur.get("countries", []) if c["relationship"] == "issuing"]
        assert len(issuers) >= 20, (
            f"EUR has {len(issuers)} issuing countries, expected >=20"
        )

    def test_inr_used_in_bhutan(self):
        r = _registry()
        inr = _active(r, "INR")
        bt = [c for c in inr.get("countries", []) if c["code"] == "BT"]
        assert len(bt) == 1, "Bhutan (BT) should use INR"

    def test_zar_used_in_namibia(self):
        r = _registry()
        zar = _active(r, "ZAR")
        na = [c for c in zar.get("countries", []) if c["code"] == "NA"]
        assert len(na) == 1, "Namibia (NA) should use ZAR (CMA)"

    def test_all_country_codes_are_valid_format(self):
        """Every country code must be exactly 2 uppercase letters."""
        r = _registry()
        for c in r["currencies"]["active"]:
            for country in c.get("countries", []):
                code = country.get("code", "")
                assert len(code) == 2, (
                    f"{c['code']}: country code '{code}' has length {len(code)}"
                )
                assert code.isupper(), (
                    f"{c['code']}: country code '{code}' is not uppercase"
                )
                assert code.isalpha(), (
                    f"{c['code']}: country code '{code}' is not alphabetic"
                )

    def test_all_relationships_are_valid(self):
        """Every country relationship must be one of the five valid types."""
        valid = {"issuing", "adopting", "territory", "parallel", "local_issue"}
        r = _registry()
        for c in r["currencies"]["active"]:
            for country in c.get("countries", []):
                rel = country.get("relationship", "")
                assert rel in valid, (
                    f"{c['code']}: invalid relationship '{rel}' for {country.get('code')}"
                )


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))

# ---------------------------------------------------------------------------
# v1.5.1 — count consistency, code-length invariants
# ---------------------------------------------------------------------------

class TestV151Counts:
    """Count guards tied to README claims. If a count changes, update both
    the registry and the README description that references the count."""

    def test_crypto_count_matches_readme(self):
        r = _registry()
        assert len(r["non_iso"]["cryptocurrencies"]) == 7, (
            "README says 'BTC, ETH, and five others'. "
            "Update both if the count changes."
        )

    def test_stablecoin_count_matches_readme(self):
        r = _registry()
        assert len(r["non_iso"]["stablecoins"]) == 6, (
            "README says 'USDT, USDC, DAI, and three others'. "
            "Update both if the count changes."
        )


class TestV151CodeLengths:
    """Code-length invariants. The active layer is ISO-pure: exactly 3
    characters. The withdrawn layer permits synthetic identifiers of the
    form <STEM>_<OLD>, per docs/decisions/withdrawn-codes.md."""

    def test_all_active_codes_are_3_chars(self):
        r = _registry()
        for c in r["currencies"]["active"]:
            assert len(c["code"]) == 3, (
                f"{c['code']} is {len(c['code'])} chars, expected 3. "
                "Active ISO 4217 codes are always 3 letters."
            )

    def test_withdrawn_codes_match_convention(self):
        """Every withdrawn code is either a 3-char ISO code or a
        <STEM>_<SUFFIX> synthetic identifier with a 3-char uppercase stem."""
        r = _registry()
        for c in r["currencies"]["withdrawn"]:
            code = c["code"]
            if len(code) == 3:
                assert code.isalpha() and code.isupper(), (
                    f"{code} is 3 chars but not 3 uppercase letters"
                )
                continue
            # Synthetic identifier
            assert "_" in code, (
                f"{code} is {len(code)} chars with no '_' separator. "
                "See docs/decisions/withdrawn-codes.md."
            )
            stem, _, suffix = code.partition("_")
            assert len(stem) == 3 and stem.isupper() and stem.isalpha(), (
                f"{code} has malformed stem '{stem}'; expected 3 uppercase letters"
            )
            assert suffix, f"{code} has an empty suffix"
