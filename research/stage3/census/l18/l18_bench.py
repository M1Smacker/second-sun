"""L18 harm on the T156 bench (Claude, 18 Dec 2026, 1:57 am). Same method as p13/leak_bench.py: for every planted planet Petrova 1.2 found,
fold the star's ORIGINAL light (no plant) and ask whether other orbits already dip at the plant's time (f >= 0.5, s >= 8).
L17 = at the bench's binary period; L18 = at the period measured from the star's own light (periodcheck.measure), half and double it."""
import sys, glob, json, numpy as np
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18']
from astropy.io import fits
sys.path.insert(0, 'research/stage3/census_runner/pinned_p14'); import periodcheck_l18 as RF
from l18_study import rep
def light(c, s):
    ts, ys = [], []
    for f in glob.glob(f"D:/second-sun-astra/data/{c}/{s}/*.fits"):
        try:
            with fits.open(f) as h:
                d = h[1].data; cn = d.columns.names; t = np.asarray(d["TIME"], float)
                col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in cn); y = np.asarray(d[col], float); q = np.asarray(d["QUALITY"])
            ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
            if ok.sum() > 50: ts.append(t[ok]); ys.append(y[ok] / np.nanmedian(y[ok]))
        except Exception: pass
    return (np.concatenate(ts), np.concatenate(ys)) if ts else (np.array([]), np.array([]))
def main():
    import periodcheck as PC
    rows = []
    for c in ("g2", "g3"):
        rec = {r["trial"]: r for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/records/T156_new-{c}.json"))}
        for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"]:
            if r["real_found"] and r["trial"] in rec: rows.append((c, rec[r["trial"]], r["real"][0]))
    L, Pm, out = {}, {}, []
    for c, r, top in rows:
        k = (c, r["star"])
        if k not in L:
            L[k] = light(*k)
            m = PC.measure(*L[k]) if len(L[k][0]) >= 200 else {}
            Pm[k] = m.get("P", np.nan) if m.get("ok", True) else np.nan
            if Pm[k] == Pm[k]: Pm[k] = RF.refine(*L[k], Pm[k])
        t, y = L[k]
        if len(t) < 200: continue
        p = Pm[k]
        f17, s17 = rep(t, y, r["time"], r["depth_ppm"], [r["period"]])
        f18, s18 = rep(t, y, r["time"], r["depth_ppm"], [p, p / 2, 2 * p] if p == p else [])
        out.append((r["trial"], r["depth_ppm"], bool(top), f17 >= 0.5 and s17 >= 8, f18 >= 0.5 and s18 >= 8))
    n = len(out); top = [o for o in out if o[2]]
    for lab, i in (("L17", 3), ("L18", 4)):
        lost = [o for o in out if o[i]]; lt = [o for o in top if o[i]]
        print(f"{lab}: lost {len(lost)} of {n} found plants ({len(lost)/n:.1%}); of top-tier {len(lt)} of {len(top)}; trials {[o[0] for o in lt][:20]}")
    both = [o for o in top if o[3] or o[4]]
    print(f"L17 or L18 on top tier: {len(both)} of {len(top)}")
    json.dump([[int(a), float(b), bool(c), bool(d), bool(e)] for a, b, c, d, e in out], open("data/census/l18_bench_PRIVATE.json", "w"))
if __name__ == "__main__":
    main()
