"""L30 / FIX 161 prevalence (Claude, 20 Dec 2026): for refused clocks, find the deepest dips in the star's own light (one product per sector), then ask whether
the catalogue period puts them on whole cycles (|offset| < 0.05 P... strict: < 2 h) and whether a period refined within +-0.5% does. Usage: l30_count.py <clocks.csv> <lc_root>"""
import sys, glob, pathlib, numpy as np, pandas as pd
from astropy.io import fits
rank = lambda n: 0 if (n.startswith("tess") and n.endswith("-s_lc.fits")) else 1 if "tess-spoc" in n else 2 if "_qlp_" in n else 9
def dips(tic):
    best = {}
    for f in glob.glob(f"{sys.argv[2]}/{tic}/*.fits"):
        try:
            with fits.open(f) as h: s = h[0].header.get("SECTOR")
        except Exception: continue
        n = pathlib.Path(f).name
        if rank(n) < 9 and (s not in best or rank(n) < rank(pathlib.Path(best[s]).name)): best[s] = f
    T, Y = [], []
    for f in best.values():
        with fits.open(f) as h:
            d = h[1].data; cn = d.columns.names; t = np.array(d["TIME"], float); col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in cn); y = np.array(d[col], float); q = np.array(d["QUALITY"])
        ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
        if ok.sum() > 50: T.append(t[ok]); Y.append(y[ok] / np.nanmedian(y[ok]))
    if not T: return np.array([]), 0
    t = np.concatenate(T); y = np.concatenate(Y); dmax = 1 - np.percentile(y, 0.05)
    low = t[y < 1 - 0.6 * dmax]
    if len(low) == 0: return np.array([]), dmax
    g = np.split(low, np.where(np.diff(low) > 0.3)[0] + 1)
    return np.array([np.median(x) for x in g if len(x) >= 2]), dmax
def fit(tm, P, tol=2 / 24):
    best = 0
    for t0 in tm:
        n = (tm - t0) / P; best = max(best, int((np.abs(n - np.round(n)) * P < tol).sum()))
    return best
c = pd.read_csv(sys.argv[1]); r = c[c.status == "REFUSE"]; out = []
for x in r.itertuples():
    tm, dmax = dips(int(x.tic)); P = float(x.cat_P)
    if len(tm) < 2 or not P == P: out.append((x.tic, len(tm), None, None, None)); continue
    k0 = fit(tm, P); grid = P * (1 + np.linspace(-0.005, 0.005, 2001)); ks = [fit(tm, p) for p in grid]; i = int(np.argmax(ks))
    out.append((int(x.tic), len(tm), k0, ks[i], round(grid[i], 5)))
d = pd.DataFrame(out, columns=["tic", "deep_dips", "on_cycle_catP", "on_cycle_refined", "P_refined"]); print(d.to_string())
res = d[(d.on_cycle_refined >= 4) & (d.on_cycle_catP < 4)]
print(f"refused {len(d)}; refined period puts >= 4 deep dips on whole cycles where the catalogue period does not: {len(res)} {list(res.tic)}")
