"""L29 / FIX 160 test (Claude, 20 Dec 2026): L17 repeat rule (clock P, f >= 0.5 and s >= 8) on the same Census 2 b101-150 tier-1 events as the 17 Dec study,
light = every file (frozen 1.8 star_light) vs one product per sector (SPOC 2-min > TESS-SPOC > QLP, the FIX 153 rank). Counts real and upside-down catches."""
import glob, pathlib, numpy as np
from astropy.io import fits
src = open("research/stage3/census/p13/leak_study.py", encoding="utf-8").read().split("R = []")[0]; ns = {}; exec(src, ns)
v = open("research/stage3/census/p13/leak_variants.py", encoding="utf-8").read(); exec(v.split("SETS =")[0].split("exec(src, ns)")[1], ns)
rank = lambda n: 0 if (n.startswith("tess") and n.endswith("-s_lc.fits")) else 1 if "tess-spoc" in n else 2 if "_qlp_" in n else 9
def load_one(tic):
    best = {}
    for f in glob.glob(f"data/census/lc/{tic}/*.fits"):
        n = pathlib.Path(f).name
        try:
            with fits.open(f) as h: s = h[0].header.get("SECTOR")
        except Exception: continue
        if rank(n) < 9 and (s not in best or rank(n) < rank(pathlib.Path(best[s]).name)): best[s] = f
    ts, ys = [], []
    for f in best.values():
        try:
            with fits.open(f) as h:
                d = h[1].data; c = d.columns.names; t = np.asarray(d["TIME"], float)
                col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in c); y = np.asarray(d[col], float); q = np.asarray(d["QUALITY"])
            ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
            if ok.sum() > 50: ts.append(t[ok]); ys.append(y[ok] / np.nanmedian(y[ok]))
        except Exception: pass
    return (np.concatenate(ts), np.concatenate(ys)) if ts else (np.array([]), np.array([]))
res = {"all": {"real": [0, 0], "flip": [0, 0]}, "one": {"real": [0, 0], "flip": [0, 0]}}; moved = []
for r in ns["T"].itertuples():
    k = ns["C"].get(int(r.tic))
    if k is None: continue
    out = {}
    for name, L in (("all", ns["load_all"]), ("one", load_one)):
        t, y = L(int(r.tic))
        if len(t) < 200: out[name] = None; continue
        yy = 2 - y if r.kind == "flip" else y
        f, s = ns["rep"](t, yy, r.center, float(k.P), 0.4 * 4 / 24, r.depth_ppm)
        hit = bool(f == f and f >= 0.5 and s >= 8); out[name] = (hit, s)
        res[name][r.kind][0] += 1; res[name][r.kind][1] += hit
    if out.get("all") and out.get("one") and out["all"][0] != out["one"][0]: moved.append((r.kind, int(r.tic), round(out["all"][1], 1), round(out["one"][1], 1)))
for name in res: print(name, {k: f"caught {v[1]} of {v[0]}" for k, v in res[name].items()})
print("events whose catch changed (kind, tic, s all, s one):", len(moved), moved[:20])
