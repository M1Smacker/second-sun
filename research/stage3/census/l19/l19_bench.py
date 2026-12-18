"""L19 harm on the T156 bench (Claude, 18 Dec 2026, 4:07 am). For every planted planet Petrova 1.2 found: the star's ORIGINAL light (no plant),
eclipses masked (APPROXIMATION: the bench has no clock widths, so periodcheck.measure with the bench period gives T0 and width; primary and
phase 0.5 masked at 1.5x width), BLS on the rest = P2 (dropped if a whole ratio of the binary period), repeat check at P2, P2/2, 2*P2."""
import sys, numpy as np
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18', 'research/stage3/census_runner/pinned_p14']
from l18_study import rep
from l18_bench import light
import json, periodcheck_l18 as PC
def main():
    rows = []
    for c in ("g2", "g3"):
        rec = {r["trial"]: r for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/records/T156_new-{c}.json"))}
        for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"]:
            if r["real_found"] and r["trial"] in rec: rows.append((c, rec[r["trial"]], r["real"][0]))
    L, P2, out = {}, {}, []
    for c, r, top in rows:
        k = (c, r["star"])
        if k not in L:
            L[k] = light(*k); t, y = L[k]; p2 = np.nan
            if len(t) >= 500:
                try:
                    m = PC.measure(t, y, pcat=r["period"]); P, T0, w = float(m["P"]), float(m["T0"]), float(m["dur"])
                    ph = ((t - T0) / P) % 1; d1 = np.abs((ph + 0.5) % 1 - 0.5) * P; d2 = np.abs(ph - 0.5) * P
                    keep = (d1 > 0.75 * w) & (d2 > 0.75 * w)
                    if keep.sum() >= 500:
                        q = PC.measure(t[keep], y[keep]); p2 = float(q["P"]) if q.get("ok", True) and "P" in q else np.nan
                        if p2 == p2: p2 = PC.refine(t[keep], y[keep], p2)
                        if p2 == p2 and any(abs(p2 * n / Pb - 1) < 0.01 or abs(Pb * n / p2 - 1) < 0.01 for n in (1, 2, 3) for Pb in (P, r["period"])): p2 = np.nan
                except Exception: p2 = np.nan
            P2[k] = p2
        t, y = L[k]
        if len(t) < 200: continue
        p = P2[k]; f, s = rep(t, y, r["time"], r["depth_ppm"], [p, p / 2, 2 * p] if p == p else [])
        out.append((r["trial"], bool(top), bool(f >= 0.5 and s >= 8)))
    n = len(out); top = [o for o in out if o[1]]; lost = [o for o in out if o[2]]; lt = [o for o in top if o[2]]
    print(f"L19: lost {len(lost)} of {n} found plants ({len(lost)/n:.1%}); of top-tier {len(lt)} of {len(top)}; trials {[o[0] for o in lt][:25]}")
    json.dump(out, open("data/census/l19_bench_PRIVATE.json", "w"))
if __name__ == "__main__":
    main()
