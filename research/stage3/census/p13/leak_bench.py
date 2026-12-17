"""Repeat rule harm on the T156 bench (Claude, 17 Dec 2026): for every planted planet Petrova 1.2 FOUND, fold the star's ORIGINAL light (no plant)
at the star's binary period and ask whether other orbits already dip at the plant's time. Same rule code as leak_variants.py. Also says which
plants are lost: depth, and whether the plant sits within 0.05 phase of an eclipse-like dip in the folded light."""
import glob, json, numpy as np, pandas as pd
from astropy.io import fits
src = open("research/stage3/census/p13/leak_variants.py", encoding="utf-8").read().split("D = []")[0]; ns = {}; exec(src, ns)
rows = []
for c in ("g2", "g3"):
    rec = {r["trial"]: r for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/records/T156_new-{c}.json"))}
    for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"]:
        if r["real_found"] and r["trial"] in rec: rows.append((c, rec[r["trial"]]))
cache = {}
def light(c, s):
    if (c, s) not in cache:
        ts, ys = [], []
        for f in glob.glob(f"D:/second-sun-astra/data/{c}/{s}/*.fits"):
            try:
                with fits.open(f) as h:
                    d = h[1].data; cn = d.columns.names; t = np.asarray(d["TIME"], float)
                    col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in cn); y = np.asarray(d[col], float); q = np.asarray(d["QUALITY"])
                ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
                if ok.sum() > 50: ts.append(t[ok]); ys.append(y[ok] / np.nanmedian(y[ok]))
            except Exception: pass
        cache[(c, s)] = (np.concatenate(ts), np.concatenate(ys)) if ts else (np.array([]), np.array([]))
    return cache[(c, s)]
R = []
for c, r in rows:
    t, y = light(c, r["star"])
    if len(t) < 200: continue
    R.append((r["trial"], r["depth_ppm"], {p: ns["best"](t, y, r["time"], r["period"], r["depth_ppm"], p) for p in ns["SETS"]}))
print("found plants with light:", len(R), "of", len(rows))
for per in ns["SETS"]:
    for F in (0.3, 0.5, 0.7):
        for S in (3, 5, 8):
            lost = [(tr, dp) for tr, dp, d in R if any(f >= F and s >= S for f, s in d[per])]
            print(f"{per:9s} f>={F} s>={S}: plants lost {len(lost)} of {len(R)} ({len(lost)/len(R):.1%}), median depth {np.median([x[1] for x in lost]) if lost else 0:.0f}")
