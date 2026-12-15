"""Census batch list (lock: CENSUS-LOCK-2026-12-14.md). batch 1 = S/N >= 7 (31 stars); batch k >= 2 = next 50 in S/N order. Claude, 14 Dec 2026."""
import pandas as pd
EXCLUDE = {172900988}


def stars(k):
    d = pd.read_csv(r"D:\second-sun\data\census_depth\census_draft.csv").sort_values("snr1_6Re", ascending=False, kind="stable")
    d = d[~d.tic.isin(EXCLUDE)]
    if k == 1:
        return d[d.snr1_6Re >= 7]
    rest = d[~(d.snr1_6Re >= 7)]
    return rest.iloc[(k - 2) * 50:(k - 1) * 50]


# Census 2 (lock: CENSUS2-LOCK-2026-12-15.md, Claude): batch numbers 101 and up. 101 = snr1_6Re >= 7 (35 stars); 101+j = next 50 in snr1_6Re order.
_stars1 = stars


def stars(k):
    if k < 101:
        return _stars1(k)
    d = pd.read_csv(r"D:\second-sun\data\census2_tic_2026-12-15\c2_ranked.csv").sort_values("snr1_6Re", ascending=False, kind="stable")
    d = d[~d.tic.isin(EXCLUDE)].copy()
    # clocks.py columns from Gaia DR4 (durations are phase fractions): no period error published in our subset
    d["p_bin_d"] = d.P; d["p_err_d"] = float("nan"); d["tic_rad"] = d.rad; d["tic_tmag"] = d.Tmag_tic
    d["phase_sec"] = (d.derived_secondary_ecl_phase - d.derived_primary_ecl_phase) % 1
    d["w_sec_d"] = d.derived_secondary_ecl_duration * d.P
    if k == 101:
        return d[d.snr1_6Re >= 7]
    rest = d[~(d.snr1_6Re >= 7)]
    return rest.iloc[(k - 102) * 50:(k - 101) * 50]
