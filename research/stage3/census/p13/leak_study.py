"""Petrova 1.3 study (Claude, 17 Dec 2026, 5:45 pm; Ahmed: "investigate why 50 leads got through"). For every Census 2 tier-1 event (b101 to 150),
both arms: does the event REPEAT on the star's own light (other orbits, > 1 d away) when folded at the census clock P, at P/n (n = 2..6) or at 2P?
A repeat at P = the mask is in the wrong place or too narrow; at P/n or 2P = the clock has the wrong period. No repeat = a one-off (instrument,
variability or a real transit). Also: distance from the event to the clock's primary and secondary eclipse centres, in mask half-widths.
Upside-down arm uses 2 - f. Prints counts; writes data/census/p13_leak_PRIVATE.csv."""
import glob, numpy as np, pandas as pd
from astropy.io import fits
E = pd.concat([pd.read_csv(f).assign(b=int(f[-7:-4])) for f in sorted(glob.glob("data/census/l11/ev_c_census*.csv"))], ignore_index=True)
T = E[E.tier.isin(["1A", "1L", "1B"])].copy()
C = {}
for b in T.b.unique():
    c = pd.read_csv(f"data/census/b{b}/chain_targets.csv", comment="#"); C.update({int(r.tic): r for r in c.itertuples()})
cache = {}
def pick(tic, sec, prod):
    fs = glob.glob(f"data/census/lc/{tic}/*.fits"); s = f"{sec:04d}"
    q = [f for f in fs if "qlp" in f and f"s{s}" in f]; p = [f for f in fs if "tess-spoc" in f and f"-s{s}" in f]; o = [f for f in fs if f"s{s}" in f]
    L = q if prod == "QLP" else p if str(prod).startswith("TESS-SPOC") else o
    return (L or o or [None])[0]
def load_all(tic):
    if tic not in cache:
        ts, ys = [], []
        for f in glob.glob(f"data/census/lc/{tic}/*.fits"):
            try:
                with fits.open(f) as h:
                    d = h[1].data; c = d.columns.names; t = np.asarray(d["TIME"], float)
                    col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in c); y = np.asarray(d[col], float); q = np.asarray(d["QUALITY"])
                ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
                if ok.sum() > 50: ts.append(t[ok]); ys.append(y[ok] / np.nanmedian(y[ok]))
            except Exception: pass
        cache[tic] = (np.concatenate(ts), np.concatenate(ys)) if ts else (np.array([]), np.array([]))
    return cache[tic]
def repeat(t, y, c, P, hw, depth):
    o = np.abs(t - c) > 1.0
    ph = ((t[o] - c) / P + 0.5) % 1 - 0.5
    m = np.abs(ph) < hw / P
    if m.sum() < 10: return np.nan
    base = np.median(y[o][(np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)]) if ((np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)).sum() > 10 else np.median(y[o])
    return 1e6 * (base - np.median(y[o][m])) / depth
R = []
for r in T.itertuples():
    k = C.get(int(r.tic)); t, y = load_all(int(r.tic))
    if k is None or not len(t): R.append((r.tic, r.b, r.kind, r.center, r.depth_ppm, "no data") + (np.nan,) * 3); continue
    if r.kind == "flip": y = 2 - y
    hw = 0.4 * 4 / 24  # event duration unknown in dump: 4 h nominal half-window 0.067 d
    P = float(k.P); res = "one-off"
    for lab, PP in (("P", P), ("2P", 2 * P)) + tuple((f"P/{n}", P / n) for n in range(2, 7)):
        f = repeat(t, y, r.center, PP, hw, r.depth_ppm)
        if f == f and f >= 0.3: res = lab; break
    ph = ((r.center - float(k.T0)) / P) % 1
    d1 = min(ph, 1 - ph) * P / max(float(k.wp) / 2, 1e-3); s2 = float(k.phs) if k.phs == k.phs else 0.5
    d2 = abs(((ph - s2 + 0.5) % 1) - 0.5) * P / max((float(k.ws) if k.ws == k.ws else float(k.wp)) / 2, 1e-3)
    R.append((r.tic, r.b, r.kind, r.center, r.depth_ppm, res, round(ph, 4), round(d1, 2), round(d2, 2)))
R = pd.DataFrame(R, columns=["tic", "b", "kind", "center", "depth", "repeat", "phase", "d_pri_hw", "d_sec_hw"])
R.to_csv("data/census/p13_leak_PRIVATE.csv", index=False)
for kind in ("real", "flip"):
    s = R[R.kind == kind]; print(f"\n{kind}: {len(s)} tier-1 events")
    print(s.repeat.value_counts().to_string())
    print("near an eclipse centre (< 3 half-widths, primary or secondary):", ((s.d_pri_hw < 3) | (s.d_sec_hw < 3)).sum())
    print("deep (>= 30,000 ppm):", (s.depth >= 30000).sum(), "| deep and repeating at P:", ((s.depth >= 30000) & (s.repeat == "P")).sum(), "| deep and repeating at another period:", ((s.depth >= 30000) & s.repeat.isin(["2P", "P/2", "P/3", "P/4", "P/5", "P/6"])).sum(), "| deep one-off:", ((s.depth >= 30000) & (s.repeat == "one-off")).sum())
