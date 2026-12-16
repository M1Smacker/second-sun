"""Lesson L10 test (Claude, 17 Dec 2026, 12:10 am): 'SYS_RM keeps X%'. QLP sector >= 56 tier-1 events of both arms (l11 dump, b101-139 plus any
newer dumps). Depth in SYS_RM_FLUX vs SAP_FLUX (1 d running median; +-0.06 d window vs 0.3-1.5 d). Upside-down arm measured on flipped light (2 - f).
Flag if SYS_RM keeps < 50% of the SAP depth. Planted-transit harm from the 13 Dec study: 4 of 455 plants under half (0.9%)."""
import glob, numpy as np, pandas as pd
from astropy.io import fits
E = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census1*.csv")], ignore_index=True)
T = E[E.tier.isin(["1A", "1L", "1B"]) & (E["product"] == "QLP") & (E.sector >= 56)]
rows = []
for r in T.itertuples():
    fs = glob.glob(f"data/census/lc/{r.tic}/hlsp_qlp*s{r.sector:04d}*.fits")
    if not fs: continue
    with fits.open(fs[0]) as h:
        d = h[1].data; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"]); dep = {}
        for col in ("SAP_FLUX", "SYS_RM_FLUX"):
            f = np.asarray(d[col], float); ok = np.isfinite(t) & np.isfinite(f) & (q == 0); tt, ff = t[ok], f[ok] / np.nanmedian(f[ok])
            if r.kind == "flip": ff = 2 - ff
            cad = np.nanmedian(np.diff(tt)); tr = pd.Series(ff).rolling(max(5, int(1 / cad)), center=True, min_periods=3).median().values; ff = ff / tr
            i = np.abs(tt - r.center) < 0.06; o = (np.abs(tt - r.center) > 0.3) & (np.abs(tt - r.center) < 1.5)
            dep[col] = np.nanmedian(ff[o]) - np.nanmedian(ff[i]) if i.sum() > 3 else np.nan
    rows.append((r.kind, dep["SAP_FLUX"], dep["SYS_RM_FLUX"]))
K = pd.DataFrame(rows, columns=["kind", "sap", "sysrm"]); K["keep"] = np.where(K.sap > 0, K.sysrm / K.sap, np.nan)
for k in ("real", "flip"):
    s = K[K.kind == k]
    print(f"{k}: QLP S56+ tier-1 {len(s)} | SAP depth not positive {(s.sap<=0).sum()} | keeps <50%: {(s.keep<0.5).sum()} | <25%: {(s.keep<0.25).sum()} | median keep {s.keep.median():.2f}")
