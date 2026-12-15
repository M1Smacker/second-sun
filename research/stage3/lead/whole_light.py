"""Whole light of one star, every file, native cadence, raw SAP (QUALITY==0), one row per file; centroid rows for SPOC 2-min (Claude, 15 Dec 2026).
Usage: whole_light.py <lc dir> <out png> [mark BTJD ...]"""
import sys, glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from astropy.io import fits
fs = sorted(glob.glob(sys.argv[1] + "/*.fits")); marks = [float(x) for x in sys.argv[3:]]; rows = []
for fn in fs:
    h = fits.open(fn); d = h[1].data; cols = d.columns.names
    fx = "SAP_FLUX" if "SAP_FLUX" in cols else ("KSPSAP_FLUX" if "KSPSAP_FLUX" in cols else cols[1])
    q = d["QUALITY"] if "QUALITY" in cols else np.zeros(len(d))
    m = (q == 0) & np.isfinite(d[fx]) & np.isfinite(d["TIME"]); t = d["TIME"][m]; f = d[fx][m] / np.nanmedian(d[fx][m])
    rows.append((fn.split("\\")[-1].split("/")[-1][:40], t, f, d["MOM_CENTR1"][m] if "MOM_CENTR1" in cols else None, d["MOM_CENTR2"][m] if "MOM_CENTR2" in cols else None))
n = len(rows) + sum(r[3] is not None for r in rows); fig, ax = plt.subplots(n, 1, figsize=(15, 2.2 * n)); i = 0
for name, t, f, c1, c2 in rows:
    ax[i].plot(t, f, ".", ms=1); ax[i].set_title(name, fontsize=8)
    for mk in marks:
        if t.min() - 1 < mk < t.max() + 1: ax[i].axvline(mk, color="r", alpha=0.4)
    i += 1
    if c1 is not None:
        ax[i].plot(t, c1 - np.nanmedian(c1), ".", ms=1, label="col"); ax[i].plot(t, c2 - np.nanmedian(c2), ".", ms=1, label="row"); ax[i].set_ylim(-0.1, 0.1); ax[i].legend(fontsize=7); ax[i].set_title("centroid (px)", fontsize=8); i += 1
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=60); print(len(rows), "files")
