"""Period from a few eclipses plus coverage (Claude, 15 Dec 2026, 3:08 pm). Refine deep-eclipse centres on native raw light, then for P in 2 to 400 d keep periods
where every observed deep eclipse lies on the ephemeris (+-1.5 h) and every OTHER predicted eclipse inside covered data shows a dip >= 50% of the median depth
(else rejected as a covered miss). Then the shallow dip's phase. Usage: period_by_coverage.py <lc dir> <shallow BTJD> <deep BTJD ...>"""
import sys, glob, numpy as np
from astropy.io import fits
T, F = [], []
for fn in sorted(glob.glob(sys.argv[1] + "/*.fits")):
    d = fits.open(fn)[1].data; c = d.columns.names; fx = "SAP_FLUX" if "SAP_FLUX" in c else "KSPSAP_FLUX"
    q = d["QUALITY"] if "QUALITY" in c else np.zeros(len(d)); m = (q == 0) & np.isfinite(d[fx])
    t = d["TIME"][m]; f = d[fx][m] / np.nanmedian(d[fx][m])
    for seg in np.split(np.arange(len(t)), np.where(np.diff(t) > 0.5)[0] + 1):   # per-orbit local normalisation (slow trends)
        if len(seg) > 20: p = np.polyfit(t[seg], f[seg], 2); T.append(t[seg]); F.append(f[seg] / np.polyval(p, t[seg]))
t = np.concatenate(T); f = np.concatenate(F); o = np.argsort(t); t, f = t[o], f[o]
sh = float(sys.argv[2]); deep = []
for c in map(float, sys.argv[3:]):
    m = np.abs(t - c) < 0.4; tt, ff = t[m], f[m]; w = ff < np.percentile(ff, 15)
    deep.append(float(np.sum(tt[w] * (1 - ff[w])) / np.sum(1 - ff[w]))); 
dep = np.median([1 - np.min(f[np.abs(t - c) < 0.1]) for c in deep]); print("deep centres", np.round(deep, 4), "depth ~", round(dep * 1e6))
def dip(c, hw=0.08):
    m = np.abs(t - c) < hw; o = (np.abs(t - c) > 0.3) & (np.abs(t - c) < 1.0)
    return None if m.sum() < 5 or o.sum() < 10 else np.median(f[o]) - np.median(f[m])
ok = []
for P in np.arange(2.0, 400, 0.0005):
    n = np.round((np.array(deep) - deep[1]) / P)
    if np.max(np.abs(np.array(deep) - (deep[1] + n * P))) > 1.5 / 24: continue
    bad = 0
    for k in range(int((t.min() - deep[1]) / P) - 1, int((t.max() - deep[1]) / P) + 2):
        c = deep[1] + k * P
        if min(abs(c - x) for x in deep) < 0.5: continue
        d = dip(c)
        if d is not None and d < 0.5 * dep: bad += 1; break
    if not bad: ok.append(P)
ok = np.array(ok)
if len(ok):
    groups = np.split(ok, np.where(np.diff(ok) > 0.002)[0] + 1)
    print("periods passing coverage:", len(groups), "groups; first 25:", [round(g.mean(), 4) for g in groups[:25]])
    for g in groups[-5:]: print("  long:", round(g.mean(), 4))
    for g in groups[:25]:
        P = g.mean(); print(f"  P={P:.4f}: shallow phase {((sh - deep[1]) / P) % 1:.4f}")
else: print("no period passes")
