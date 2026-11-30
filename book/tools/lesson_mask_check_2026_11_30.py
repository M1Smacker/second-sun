r"""Does the wrong eclipse label in lesson 5.1's script change its numbers? (Claude, 30 Nov 2026, 3:39 am)
lesson_plots_u5a.py calls sector 46's deepest dip the primary and also cuts 0.6 d around 11.879 d later. In this sector BOTH visible dips
are secondaries, one period apart, so that second cut can remove clean light, and the primary is expected P - 11.879 = 7.779 d after a
secondary. The script prints the scatter with: the old cut, only the two dips cut, and the dips plus the place where the primary belongs.
Check that can fail: the two dips must be P apart within 0.1 d and both deeper than 0.9, or the labels are still wrong.
Run: .venv\Scripts\python.exe -I -B book\tools\lesson_mask_check_2026_11_30.py"""
import glob, sys
import numpy as np
from astropy.io import fits

P = 19.658173
p = glob.glob("D:/second-sun/data/known/172900988/tess2021*-s0046-*_lc.fits")[0]
d = fits.getdata(p, 1)
q = (d["QUALITY"] == 0) & np.isfinite(d["PDCSAP_FLUX"]) & np.isfinite(d["SAP_FLUX"])
t, f, sap = d["TIME"][q].astype(float), d["PDCSAP_FLUX"][q].astype(float), d["SAP_FLUX"][q].astype(float)
f = f / np.median(f)
e = np.arange(t.min(), t.max() + 30 / 1440, 30 / 1440)
i = np.digitize(t, e); u = np.unique(i)
tb = np.array([t[i == k].mean() for k in u]); fb = np.array([np.median(f[i == k]) for k in u])
t1 = tb[np.argmin(fb)]
other = [x for x in tb[fb < 0.9] if abs(x - t1) > 2]
t2 = np.median(other) if other else np.nan
print(f"deepest dip at {t1:.3f} (depth {1 - fb.min():.3f}); other dip below 0.9 at about {t2:.3f}, {abs(t2 - t1):.3f} d away (period {P}); deepest there {1 - fb[np.abs(tb - t2) < 0.5].min() if np.isfinite(t2) else np.nan:.3f}")
if not np.isfinite(t2) or abs(abs(t2 - t1) - P) > 0.1:
    sys.exit("check failed: the two dips are not one period apart")
ph = ((t - t1) / P) % 1.0 * P
dips = (np.abs(ph) > 0.6) & (np.abs(ph - P) > 0.6)
a, b = np.abs(ph - 11.879), np.abs(ph - (P - 11.879))
print(f"data within 0.6 d of 11.879 d after: {int((a < 0.6).sum())} measurements (clean light, lowest {f[a < 0.6].min():.4f}); "
      f"within 0.6 d of the primary's place (7.779 d): {int((b < 0.6).sum())}" + (f" (lowest {f[b < 0.6].min():.4f})" if (b < 0.6).any() else " (no data, so no primary is seen)"))
for name, keep in (("old cut", dips & (a > 0.6)), ("only the two dips cut", dips), ("dips and the primary's place cut", dips & (b > 0.6))):
    tt, ff, ss = t[keep], f[keep], sap[keep]
    raw = np.std(ff) * 1e6
    lo, hi = np.searchsorted(tt, tt - 0.25, "right"), np.searchsorted(tt, tt + 0.25, "left")
    g = ff / np.array([np.median(ff[x:y]) for x, y in zip(lo, hi)])
    out = []
    for m in (2, 60, 62, 122, 236):
        k = m // 2
        ed = np.arange(tt.min(), tt.max() + k * 2 / 1440, k * 2 / 1440)
        j = np.digitize(tt, ed)
        n = np.bincount(j); s = np.bincount(j, weights=g)
        v = s[n == k] / k
        out.append((m, np.std(v) * 1e6, 1e6 / np.sqrt(np.median(ss) * 120) / np.sqrt(m / 2)))
    print(f"{name:33s}: {len(tt)} measurements, lowest {ff.min():.4f}, before smoothing {raw:.0f} ppm, {np.median(ss):.0f} e/s; " +
          ", ".join(f"{m} min {s:.0f} ppm ({s / ph_:.2f}x)" for m, s, ph_ in out))
