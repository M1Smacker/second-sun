"""Kepler check for a TESS survivor on a Kepler EB (Claude, 15 Dec 2026, 2:12 pm). Usage: kepler_check.py <KIC dir> <P> <T0 BJD-2400000> <event BTJD> <depth ppm> <dur h>
(1) fold Kepler PDCSAP at P: flux at the TESS event's phase (+-0.4 dur) vs out-of-eclipse; (2) eclipse phases seen (dips > 300 ppm in the fold);
(3) single-dip scan: 3 h boxes, depth > 0.5 x event depth, outside +-0.04 phase of the fold's eclipses."""
import sys, glob, numpy as np
from astropy.io import fits
d, P, T0, ev, dep, dur = sys.argv[1], *map(float, sys.argv[2:])
T, F = [], []
for fn in sorted(glob.glob(d + "/**/*.fits", recursive=True)):
    h = fits.open(fn)[1].data; m = (h["SAP_QUALITY"] == 0) & np.isfinite(h["PDCSAP_FLUX"]); f = h["PDCSAP_FLUX"][m]
    T.append(h["TIME"][m]); F.append(f / np.nanmedian(f))
t = np.concatenate(T); f = np.concatenate(F); tb = t - 2167.0   # BKJD -> BTJD
T0b = T0 - 57000.0; ph = ((tb - T0b) / P) % 1; phe = ((ev - T0b) / P) % 1
print(f"Kepler points {len(t)}, BTJD {tb.min():.0f} to {tb.max():.0f}; TESS event phase on P={P}: {phe:.4f}")
bins = np.linspace(0, 1, 201); idx = np.digitize(ph, bins) - 1
prof = np.array([np.nanmedian(f[idx == i]) if (idx == i).any() else np.nan for i in range(200)])
base = np.nanmedian(prof); dips = np.where((base - prof) * 1e6 > 300)[0]
print("fold dips > 300 ppm at phases:", [(round((i + .5) / 200, 3), int((base - prof[i]) * 1e6)) for i in dips][:20])
w = 0.4 * dur / 24 / P; dph = ((ph - phe + 0.5) % 1) - 0.5; sel = np.abs(dph) <= w
print(f"at the event phase: {sel.sum()} pts, median dip {(base - np.nanmedian(f[sel])) * 1e6:.0f} ppm (event {dep:.0f} ppm)")
ecl = np.zeros_like(t, bool)
for i in dips: ecl |= np.abs(((ph - (i + .5) / 200 + .5) % 1) - .5) < 0.04
tt, ff = t[~ecl], f[~ecl]; hits = []
for c in np.arange(tt.min(), tt.max(), 0.25):
    m = np.abs(tt - c) < 1.5 / 24; o = (np.abs(tt - c) > 3 / 24) & (np.abs(tt - c) < 12 / 24)
    if m.sum() >= 4 and o.sum() >= 10:
        dd = (np.nanmedian(ff[o]) - np.nanmedian(ff[m])) * 1e6
        if dd > 0.5 * dep: hits.append((round(c - 2167, 2), int(dd)))
print("single dips outside eclipses (BTJD, ppm):", len(hits), hits[:15])
print("noise: point-to-point rms ppm", int(np.nanstd(np.diff(ff)) / np.sqrt(2) * 1e6))
