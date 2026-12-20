"""L24 harm on the T156 bench (Claude, 20 Dec 2026, 5:41 am). Same frame as l19_bench.py / l22_bench.py (059p12 found plants, star's ORIGINAL
light, no plant). Periods tried at the plant time (APPROXIMATION of Petrova's list): the bench binary period, the L18 light period (periodcheck
measure on all light), and the L19 second period with its half and double (l19_bench method). Repeat ratio and significance as pinned_p16
rep_fields. OLD = largest ratio wins (frozen); NEW = passing period (ratio >= 0.5, s >= 8) wins if any. A plant newly flagged by NEW is a planet LOST."""
import sys, json, numpy as np
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18', 'research/stage3/census_runner/pinned_p14']
from l18_bench import light
import periodcheck_l18 as PC
def fs(t, y, c, depth, P):
    hw = 0.4 * 4 / 24; o = np.abs(t - c) > 1.0; ph = ((t[o] - c) / P + 0.5) % 1 - 0.5; m = np.abs(ph) < hw / P
    b = (np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)
    if m.sum() < 10 or b.sum() < 10 or not depth: return None
    yb, ym = y[o][b], y[o][m]; d = np.median(yb) - np.median(ym)
    err = 1.4826 * np.median(np.abs(ym - np.median(ym))) * 1.25 / np.sqrt(m.sum()) + 1.4826 * np.median(np.abs(yb - np.median(yb))) * 1.25 / np.sqrt(b.sum())
    return (1e6 * d / depth, d / err if err > 0 else np.nan)
def periods(t, y, pcat):
    Ps = [pcat]
    try:
        m = PC.measure(t, y, pcat=pcat); P, T0, w = float(m["P"]), float(m["T0"]), float(m["dur"]); Ps.append(P)
        ph = ((t - T0) / P) % 1; d1 = np.abs((ph + 0.5) % 1 - 0.5) * P; d2 = np.abs(ph - 0.5) * P; keep = (d1 > 0.75 * w) & (d2 > 0.75 * w)
        if keep.sum() >= 500:
            q = PC.measure(t[keep], y[keep]); p2 = float(q["P"]) if q.get("ok", True) and "P" in q else np.nan
            if p2 == p2: p2 = PC.refine(t[keep], y[keep], p2)
            if p2 == p2 and not any(abs(p2 * n / Pb - 1) < 0.01 or abs(Pb * n / p2 - 1) < 0.01 for n in (1, 2, 3) for Pb in (P, pcat)): Ps += [p2, p2 / 2, 2 * p2]
    except Exception: pass
    return [p for p in Ps if p and p == p and p > 0]
out, L = [], {}
for c in ("g2", "g3"):
    rec = {r["trial"]: r for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/records/T156_new-{c}.json"))}
    for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"]:
        if not (r["real_found"] and r["trial"] in rec): continue
        R = rec[r["trial"]]; k = (c, R["star"])
        if k not in L:
            t, y = light(*k); t = np.asarray(t, float); y = np.asarray(y, float)
            L[k] = (t, y, periods(t, y, R["period"]) if len(t) >= 500 else [])
        t, y, Ps = L[k]
        if len(t) < 200: continue
        v = [x for x in (fs(t, y, R["time"], abs(R["depth_ppm"]), P) for P in Ps) if x]
        old = max(v, key=lambda x: x[0]) if v else None; ok = [x for x in v if x[0] >= .5 and x[1] >= 8]
        oldf = bool(old and old[0] >= .5 and old[1] >= 8); out.append((r["trial"], bool(r["real"][0]), oldf, bool(ok)))
n = len(out); top = [o for o in out if o[1]]; lost = [o for o in out if o[3] and not o[2]]; lt = [o for o in lost if o[1]]
print(f"L24 bench: {n} found plants ({len(top)} top tier); OLD rule flags {sum(o[2] for o in out)}, NEW flags {sum(o[3] for o in out)}; newly lost {len(lost)}, top-tier newly lost {len(lt)}; trials {[o[0] for o in lt][:25]}")
json.dump(out, open("data/census/l24_bench_PRIVATE.json", "w"))
