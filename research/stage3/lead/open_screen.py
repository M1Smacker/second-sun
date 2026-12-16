"""Quick raw-light screen of open survivor events (Claude, 16 Dec 2026): per event, depth in each product's PDC/KSP flux (1 d running median, quality 0),
points in the event, and distance to the nearest data gap > 0.5 d. Private output. Usage: open_screen.py <status csv>"""
import sys, glob, numpy as np, pandas as pd
from astropy.io import fits
st = pd.read_csv(sys.argv[1]); st = st[st.status == "open"]; rows = []
for r in st.itertuples():
    for fn in glob.glob(f"D:/second-sun/data/census/lc/{r.tic}/*.fits"):
        with fits.open(fn) as h:
            d = h[1].data; cols = d.columns.names; t = np.asarray(d["TIME"], float)
            if not (np.nanmin(t) - 0.5 < r.center < np.nanmax(t) + 0.5): continue
            col = next(c for c in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if c in cols); f = np.asarray(d[col], float)
            q = np.asarray(d["QUALITY"]) if "QUALITY" in cols else np.zeros(len(t)); ok = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f = t[ok], f[ok] / np.nanmedian(f[ok])
            cad = np.nanmedian(np.diff(t)); tr = pd.Series(f).rolling(max(5, int(1 / cad)), center=True, min_periods=3).median().values; f = f / tr
            dur = st[(st.tic == r.tic) & (st.center == r.center)].shape and 0.15
            ev = np.abs(t - r.center) < 0.06; near = (np.abs(t - r.center) > 0.3) & (np.abs(t - r.center) < 1.5)
            gaps = t[1:][np.diff(t) > 0.5]; gap_end = t[:-1][np.diff(t) > 0.5]; edges = np.r_[t.min(), t.max(), gaps, gap_end]
            rows.append(dict(tic=r.tic, center=r.center, file=fn.split("\\")[-1][:28], col=col, cad_min=round(cad * 1440, 1), n_ev=int(ev.sum()),
                             depth_ppm=round((np.nanmedian(f[near]) - np.nanmedian(f[ev])) * 1e6) if ev.sum() else None, scatter_ppm=round(np.nanstd(f[near]) * 1e6),
                             edge_d=round(np.min(np.abs(edges - r.center)), 2)))
O = pd.DataFrame(rows); O.to_csv("data/census2_open_screen_PRIVATE.csv", index=False); pd.set_option("display.width", 250); print(O.to_string(index=False))
