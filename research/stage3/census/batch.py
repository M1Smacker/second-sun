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


# Census 3 (Claude, 20 Dec 2026, 1:21 pm; lists = Donnie 066, audited, frozen copies in data/census3_lists_2026-12-20 with SHA256SUMS.txt).
# Batch 300 = Donnie's pilot roster (36 ranked + 20 paired controls). Batches 301+ = every other star, lanes in order strict (census3_ranked),
# conditional, larger_planet, each lane by its own rank, 50 per batch. Columns for clocks.py: catalogue period only; the clock builder finds T0 and widths from the light.
_stars2 = stars
C3 = r"D:\second-sun\data\census3_lists_2026-12-20"


def _c3_all():
    import os
    pil = pd.read_csv(os.path.join(C3, "CENSUS3-CATALOGUE-PILOT-PROPOSED-NOT-RELEASED.csv"))
    lanes = [pd.read_csv(os.path.join(C3, f)).sort_values("rank", kind="stable").assign(lane=n)
             for f, n in (("census3_ranked.csv", "strict"), ("census3_conditional.csv", "conditional"), ("census3_larger_planet.csv", "larger_planet"))]
    allc = pd.concat(lanes, ignore_index=True).drop_duplicates("tic")
    allc = allc[~allc.tic.isin(EXCLUDE | {260128333})]          # positive controls (TIC 172900988, TOI-1338) never searched as targets
    pt = list(pil.tic.astype(int))
    p = allc.set_index("tic").reindex(pt).reset_index()        # pilot rows with lane metadata (controls may come from any lane)
    rest = allc[~allc.tic.isin(pt)]
    return p, rest


def _c3_cols(d):
    d = d.copy(); d["p_bin_d"] = d.period; d["p_err_d"] = float("nan"); d["phase_sec"] = float("nan"); d["w_sec_d"] = float("nan")
    d["tic_rad"] = d.radius_solar; d["tic_tmag"] = d.Tmag
    return d


def stars(k):
    if k < 300:
        return _stars2(k)
    p, rest = _c3_all()
    if k == 300:
        return _c3_cols(p)
    return _c3_cols(rest.iloc[(k - 301) * 50:(k - 300) * 50])
