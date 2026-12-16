"""Lesson L13 test (Claude, 16 Dec 2026, 11:30 pm): eclipse-adjacency demote label. Per tier-1 event, in the product's own REAL-light file
(quality 0, flux / sector median; same file and flag for both arms): a deep eclipse = 3+ consecutive cadences below 1 - D. Distance from the event
to the nearest such cadence, ignoring cadences within 0.15 d of the event itself. Random-time harm: 30 random quality-0 times per file."""
import glob, numpy as np, pandas as pd
from astropy.io import fits
E = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census1*.csv")], ignore_index=True)
T = E[E.tier.isin(["1A", "1L", "1B"])].copy(); rng = np.random.default_rng(13); cache = {}
def pick(tic, sec, prod):
    fs = glob.glob(f"data/census/lc/{tic}/*.fits"); s = f"{sec:04d}"
    q = [f for f in fs if "qlp" in f and f"s{s}" in f]; p = [f for f in fs if "tess-spoc" in f and f"-s{s}" in f]; o = [f for f in fs if f"s{s}" in f]
    L = q if prod == "QLP" else p if prod.startswith("TESS-SPOC") else o
    return (L or o or [None])[0]
def load(f):
    if f not in cache:
        with fits.open(f) as h:
            d = h[1].data; c = d.columns.names; t = np.asarray(d["TIME"], float)
            col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in c); y = np.asarray(d[col], float); q = np.asarray(d["QUALITY"])
        ok = np.isfinite(t) & np.isfinite(y) & (q == 0); t, y = t[ok], y[ok] / np.nanmedian(y[ok]); cache[f] = (t, y)
    return cache[f]
def deep_times(t, y, D):
    lo = y < 1 - D; run = np.convolve(lo, np.ones(3, int), "same") >= 3   # centre of 3 low cadences in a row
    return t[run]
def dist(t, y, c, D):
    e = deep_times(t, y, D); e = e[np.abs(e - c) > 0.15]
    return np.min(np.abs(e - c)) if len(e) else np.inf
R = []; H = []
files = {}
for r in T.itertuples():
    f = pick(r.tic, r.sector, r.product)
    if f: files[f] = 1; t, y = load(f); R.append((r.kind,) + tuple(dist(t, y, r.center, D) for D in (0.01, 0.03)))
for f in files:
    t, y = load(f)
    for c in rng.choice(t, 30): H.append(tuple(dist(t, y, c, D) for D in (0.01, 0.03)))
R = pd.DataFrame(R, columns=["kind", "d1", "d3"]); H = pd.DataFrame(H, columns=["d1", "d3"])
nr, nf = (R.kind == "real").sum(), (R.kind == "flip").sum(); print(f"tier-1 with file: real {nr}, upside-down {nf}; random times {len(H)}")
for col, lab in (("d1", "eclipse >1%"), ("d3", "eclipse >3%")):
    for w in (0.5, 1.0, 1.5):
        m = R[col] < w; a = (m & (R.kind == "real")).sum(); b = (m & (R.kind == "flip")).sum()
        print(f"L13 {lab} within {w} d: real {a} ({a/nr:.1%}) | upside-down {b} ({b/nf:.1%}) | harm {100*(H[col]<w).mean():.2f}%")
R.to_csv("data/census/l13_flags_PRIVATE.csv", index=False)
