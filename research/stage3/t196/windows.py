"""Neural network for Petrova (T196), phase 1 step 1: window cutter (Claude, 18 Dec 2026, 1:46 am).
One window per event: 4 days centred on the dip, 30-minute bins (192 bins), channels:
  0 flux: median of normalised flux in the bin minus 1 (upside-down arm uses 2 - f BEFORE binning, so both arms go through the same steps)
  1 coverage: fraction of the bin's expected cadences that are present with QUALITY 0
  2 eclipse phase distance: distance of the bin centre to the nearest primary or secondary eclipse of the clock (in days, clipped at 2)
Empty bins: flux 0, coverage 0. Light: the event's own sector and product file from data/census/lc/<tic>.
Usage (test): windows.py TIC CENTER SECTOR PRODUCT KIND"""
import glob, sys, functools, numpy as np
from astropy.io import fits

HALF, NB = 2.0, 192
EDGES = np.linspace(-HALF, HALF, NB + 1)


def pick(tic, sector, product):
    fs = glob.glob(f"data/census/lc/{tic}/*.fits"); s = f"{int(sector):04d}"
    q = [f for f in fs if "qlp" in f.lower() and f"s{s}" in f]
    p = [f for f in fs if "tess-spoc" in f.lower() and f"-s{s}" in f]
    o = [f for f in fs if f"s{s}" in f]
    L = q if product == "QLP" else p if str(product).startswith("TESS-SPOC") else o
    return (L or o or [None])[0]


@functools.lru_cache(maxsize=64)
def load(fn, product):
    with fits.open(fn) as h:
        d = h[1].data; cn = d.columns.names; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"])
        want = ("SAP_FLUX",) if str(product).endswith("SAP") else ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX")
        col = next(x for x in want if x in cn); y = np.asarray(d[col], float)
    ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
    cad = np.nanmedian(np.diff(t[np.isfinite(t)]))
    return t[ok], y[ok] / np.nanmedian(y[ok]), cad


def plant(t, y, tc, depth_ppm, dur_h, ingress_frac=0.15, shape="trap", u=0.0):
    """Something put into the RAW normalised flux (before any binning, mask or detrending).
    shape "trap": planet dip (trapezoid; u > 0 adds a limb-darkened round bottom, v1); "step": flux drops by depth at tc and stays;
    "ramp": linear fall of depth over dur_h ending at tc, then flat (negatives, v1, plan rule 4)."""
    T = dur_h / 24; a = np.abs(t - tc)
    if shape == "step":
        return y * (1 - 1e-6 * depth_ppm * (t >= tc))
    if shape == "ramp":
        return y * (1 - 1e-6 * depth_ppm * np.clip((t - (tc - T)) / T, 0, 1))
    ti = ingress_frac * T
    s = np.clip((T / 2 - a) / ti, 0, 1)
    if u > 0:
        r = np.clip(a / (T / 2), 0, 1); s = s * (1 - u * (1 - np.sqrt(1 - r ** 2))) / (1 - u / 3)
    return y * (1 - 1e-6 * depth_ppm * s)


def cut(tic, center, sector, product, kind, P=None, T0=None, phs=0.5, inj=None):
    """inj = (tc, depth_ppm, dur_h): plant a dip in the raw light first (positives); the window is then centred on `center`."""
    fn = pick(tic, sector, product)
    if fn is None:
        return None
    t, y, cad = load(fn, product); y = y.copy()
    if kind == "flip":
        y = 2 - y
    if inj is not None:  # planted after the flip: a planet dip in both arms (as the T156 bench plants both signs)
        y = plant(t, y, *inj)
    x = t - center; m = np.abs(x) < HALF
    i = np.digitize(x[m], EDGES) - 1
    flux = np.zeros(NB); cov = np.zeros(NB)
    for b in range(NB):
        v = y[m][i == b]
        if len(v):
            flux[b] = np.median(v) - 1; cov[b] = min(1.0, len(v) / (0.5 / 24 / cad) if cad > 0 else 0)
    ecl = np.full(NB, 2.0)
    if P and T0 is not None and P > 0:
        tc = center + 0.5 * (EDGES[:-1] + EDGES[1:])
        for off in (0.0, phs):
            ph = ((tc - T0) / P - off + 0.5) % 1 - 0.5
            ecl = np.minimum(ecl, np.minimum(np.abs(ph) * P, 2.0))
    return np.stack([flux, cov, ecl]).astype(np.float32)


if __name__ == "__main__":
    tic, c, s, prod, kind = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
    w = cut(tic, c, s, prod, kind)
    if w is None:
        print("no file"); sys.exit(1)
    mid = slice(NB // 2 - 4, NB // 2 + 4)
    print(f"TIC {tic} {kind}: shape {w.shape}, bins with light {int((w[1] > 0).sum())}/{NB}, centre 4 h flux {1e6 * w[0][mid].mean():.0f} ppm, "
          f"outside median {1e6 * np.median(w[0][w[1] > 0]):.0f} ppm")
