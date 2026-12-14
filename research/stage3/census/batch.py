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
