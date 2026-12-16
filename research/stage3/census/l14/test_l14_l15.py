"""Lessons L14 (scattered-light background surge) and L15 (data-gap edge) test (Claude, 16 Dec 2026, from the 5 open Census 2 leads).
Tier-1 primary events of both kinds, Census 2 batches 101-139 (l11 dump). Per event, in the product's own file (quality 0):
  bkg_rise = median SAP_BKG within 0.1 d of the event / median SAP_BKG at 0.3-1.5 d either side - 1
  gap_d    = distance to the nearest gap > 0.1 d in the quality-0 cadences, or the file edge
Random-time harm: 30 random quality-0 times per tier-1 file, same flags. Flags are computed from the SAME real-light file for both arms."""
import glob, re, numpy as np, pandas as pd
from astropy.io import fits
E = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census1*.csv")], ignore_index=True)
T = E[E.tier.isin(["1A", "1L", "1B"])].copy(); rng = np.random.default_rng(14); cache = {}
def pick(tic, sec, prod):
    fs = glob.glob(f"data/census/lc/{tic}/*.fits"); s = f"{sec:04d}"
    q = [f for f in fs if "qlp" in f and f"s{s}" in f]; p = [f for f in fs if "tess-spoc" in f and f"-s{s}" in f]; o = [f for f in fs if f"s{s}" in f]
    L = q if prod == "QLP" else p if prod.startswith("TESS-SPOC") else o
    return (L or o or [None])[0]
def load(f):
    if f not in cache:
        with fits.open(f) as h:
            d = h[1].data; t = np.asarray(d["TIME"], float); b = np.asarray(d["SAP_BKG"], float) if "SAP_BKG" in d.columns.names else np.full(len(t), np.nan)
            q = np.asarray(d["QUALITY"]); ok = np.isfinite(t) & (q == 0); cache[f] = (t[ok], b[ok])
    return cache[f]
def flags(t, b, c):
    i = np.abs(t - c) < 0.1; o = (np.abs(t - c) > 0.3) & (np.abs(t - c) < 1.5)
    rise = np.nanmedian(b[i]) / np.nanmedian(b[o]) - 1 if i.sum() and o.sum() and np.nanmedian(b[o]) > 0 else np.nan
    dt = np.diff(t); g = np.r_[t[:-1][dt > 0.1], t[1:][dt > 0.1], t.min(), t.max()]
    return rise, np.min(np.abs(g - c))
R = []; H = []
for r in T.itertuples():
    f = pick(r.tic, r.sector, r.product)
    if not f: R.append((r.kind, np.nan, np.nan)); continue
    t, b = load(f); R.append((r.kind,) + flags(t, b, r.center))
for f in {pick(r.tic, r.sector, r.product) for r in T.itertuples()} - {None}:
    t, b = load(f)
    for c in rng.choice(t, 30): H.append(flags(t, b, c))
R = pd.DataFrame(R, columns=["kind", "rise", "gap"]); H = pd.DataFrame(H, columns=["rise", "gap"])
nr, nf = (R.kind == "real").sum(), (R.kind == "flip").sum()
print(f"tier-1 events: real {nr}, upside-down {nf}; missing file {R.rise.isna().sum()}; random times {len(H)}")
for k in (0.1, 0.2, 0.3, 0.5):
    m = R.rise > k; print(f"L14 bkg rise > {k:.0%}: real {(m & (R.kind=='real')).sum()} | upside-down {(m & (R.kind=='flip')).sum()} | harm {100*(H.rise>k).mean():.2f}%")
for g in (0.1, 0.25, 0.5):
    m = R.gap < g; print(f"L15 gap edge < {g} d: real {(m & (R.kind=='real')).sum()} | upside-down {(m & (R.kind=='flip')).sum()} | harm {100*(H.gap<g).mean():.2f}%")
R.to_csv("data/census/l14_flags_PRIVATE.csv", index=False)
