"""2.0.0 R1 (owner decision D1, ADR 0018 amendment of 2026-12-24): what blocks each record that keeps a recheck_date.

The tests of earlier sessions compared a record's recheck_date to one date, 2027-06-30. Since R1 the date follows the
categories that block the record's null source fields: retry-source and mirror-only 2027-06-30, two-readings and
no-text-found 2028-06-30, the earliest of those named. This table pins the categories of each of the 126 records; the
note's "Recheck (2.0.0 R1):" passage must name exactly these (tests/test_r1_sources.py). Since 2.0.3 D1 (owner decision
D2) the records re-checked with a dated attempt carry a "Recheck (2.0.3 D1):" passage instead and answer to the
after-retry table: retry-source and mirror-only 2027-12-31.
"""
CATEGORY_DATE = {"retry-source": "2027-06-30", "mirror-only": "2027-06-30",
                 "two-readings": "2028-06-30", "no-text-found": "2028-06-30"}
# 2.0.3 D1 (owner decision D2, ADR 0018 amendment "recheck after retry"): a record re-checked in 2.0.3 with a dated
# attempt (docs/sourcing-log.md) carries a "Recheck (2.0.3 D1):" passage, whose categories answer to this table.
CATEGORY_DATE_AFTER_RETRY = {"retry-source": "2027-12-31", "mirror-only": "2027-12-31",
                             "two-readings": "2028-06-30", "no-text-found": "2028-06-30"}
RECHECKED_IN_D1 = frozenset({"GWP", "MLF", "DDM", "ECS", "CSK", "ILP", "BOP", "MGF", "BYB", "SUR", "ZRN"})

NT = ("no-text-found",)
RECHECK_REASONS = {
    "ATS": NT, "BEF": NT, "DEM": NT, "ESP": NT, "FIM": NT, "FRF": NT, "GRD": NT, "ITL": NT, "LUF": NT,
    "PTE": NT, "EEK": NT, "LVL": NT, "MTL": NT, "ROL": NT, "TRL": NT, "RUR": NT, "BRB": NT, "BRC": NT,
    "BRN": NT, "BRE": NT, "BRR": NT, "YUD": NT, "YUN": NT, "YUM": NT, "AOK": NT, "AON": NT, "AOR": NT,
    "BGJ": NT, "BGK": NT, "BGL": NT, "CSJ": NT, "ARP": NT, "ARA": NT, "ARY": NT, "GNE": NT, "GWE": NT,
    "GNS": NT, "BYR": NT, "BEC": NT, "BEL": NT, "ECV": NT, "PEH": NT, "PEI": NT, "PES": NT, "NIC": NT,
    "MXP": NT, "ZWD": NT, "ZWN": NT, "ZWR": NT, "ZWL": NT, "ZWC": NT, "ZRZ": NT, "ZMK": NT, "BUK": NT,
    "LAJ": NT, "TMM": NT, "VNC": NT, "YDD": NT, "CHC": NT, "CSD": NT, "GHC": NT, "GHP": NT, "GQE": NT,
    "LTT": NT, "LUC": NT, "LUL": NT, "LVR": NT, "MTP": NT, "MVQ": NT, "MZE": NT, "MZM": NT, "MRO": NT,
    "PLZ": NT, "RHD": NT, "SDD": NT, "SDP": NT, "SLL": NT, "SRG": NT, "UAK": NT, "UGS": NT, "UGW": NT,
    "UYN": NT, "UYP": NT, "VEB": NT, "VEF": NT, "ZAL": NT, "ADP": NT, "AFA": NT, "AZM": NT, "ESA": NT,
    "ESB": NT, "ISJ": NT, "LSM": NT, "ROK": NT, "CUC": NT, "USS": NT, "ANG": NT, "XEU": NT, "XFO": NT,
    "XRE": NT, "AYM": NT, "MCF": NT, "ARL": NT, "ARM": NT, "YUR": NT, "MXN_OLD": NT,
    "CSK": ("retry-source", "no-text-found"),
    "GWP": ("no-text-found",),  # 2.0.3 D1: both BCEAO texts read in full, neither names a day
    "BYB": ("mirror-only", "no-text-found"),
    "ECS": ("no-text-found",),  # 2.0.3 D1: the Congress's certified copy read in full; it names no day
    "ZRN": ("mirror-only", "no-text-found"),
    "DDM": ("retry-source", "two-readings", "no-text-found"),
    "TJR": ("two-readings", "no-text-found"),
    "TPE": NT,  # 2.0.0 R2: the regulation's copy answers 404
    "BAD": NT,  # 2.0.0 R2: the CBBH page read in full
    "BOP": ("retry-source", "mirror-only", "two-readings", "no-text-found"),
    "GEK": ("two-readings", "no-text-found"),
    "HRD": ("two-readings", "no-text-found"),  # 2.0.0 R2: items 665 and 682 read in full
    "MGF": ("retry-source", "no-text-found"),
    "MLF": ("no-text-found",),  # 2.0.3 D1: the day is sourced; the minor unit still is not
    "STD": ("two-readings", "no-text-found"),
    "SUR": ("mirror-only", "no-text-found"),
    "ALK": NT,  # 2.0.0 R2: page 3 read in full
    "ILP": ("no-text-found",),  # 2.0.3 D1: "The Israeli currency system" read in full; it gives no day
    "ILR": NT,  # 2.0.0 R2: First Series of the New Sheqel read in full
    "MKN": ("two-readings", "no-text-found"),  # 2.0.0 R2: the Annual Report 1993 read in full
}


def table(code):
    """The date table the record's passage answers to: after-retry for the records re-checked in 2.0.3 D1."""
    return CATEGORY_DATE_AFTER_RETRY if code in RECHECKED_IN_D1 else CATEGORY_DATE


def recheck(code):
    """The recheck_date the record's categories give: the earliest of their dates."""
    return min(table(code)[c] for c in RECHECK_REASONS[code])
