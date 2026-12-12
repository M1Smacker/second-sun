"""Probe: for each real G1 tier-1 event from QLP, depth in QLP raw SAP flux vs QLP detrended KSPSAP flux. Claude, 13 Dec 2026. Read only."""
import glob, os, numpy as np, pandas as pd
from astropy.io import fits
L = pd.read_csv(r"D:\second-sun\data\g1_leads\g1_petrova_leads_PRIVATE.csv")
L = L[(L["product"] == "QLP")].reset_index()
for r in L.itertuples():
    fs = [p for p in glob.glob(rf"D:\second-sun\data\g1\{r.tic}\*.fits") if "qlp" in os.path.basename(p).lower() and f"s{int(r.sector):04d}" in os.path.basename(p)]
    if not fs:
        print(r.index, r.tic, r.sector, "no QLP file"); continue
    with fits.open(fs[0]) as h:
        d = h[1].data; t = d["TIME"]; q = d["QUALITY"]
        out = []
        for col in ("SAP_FLUX", "KSPSAP_FLUX"):
            f = np.asarray(d[col], float); ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
            tt, ff = t[ok], f[ok] / np.nanmedian(f[ok])
            w = r.dur_h / 24
            inn = np.abs(tt - r.center) <= w / 2; ring = (np.abs(tt - r.center) > w) & (np.abs(tt - r.center) <= 3 * w)
            if inn.sum() < 3 or ring.sum() < 10:
                out.append((col, np.nan, np.nan)); continue
            dep = np.median(ff[ring]) - np.mean(ff[inn])
            sig = 1.4826 * np.median(np.abs(ff[ring] - np.median(ff[ring]))) / np.sqrt(inn.sum())
            out.append((col, dep * 1e6, dep / sig))
    print(r.index, r.tic, "S", r.sector, "snr", r.snr, " ".join(f"{c}: {d:.0f} ppm z={z:.1f}" for c, d, z in out))
