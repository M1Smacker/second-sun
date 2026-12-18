"""T156 gate, step 1 (Claude, 18 Dec 2026, 11:30 am): windows for every plant Petrova 1.4 found on the T156 bench (059p14 scored), cut with the
same windows.cut from the bench's own light (D:/second-sun-astra/data/<campaign>/<star>/), plant (time, depth, duration, limb darkening u=0.5)
put into the RAW flux, real arm. Clock T0 and widths: periodcheck_l18.measure seeded with the bench period (the bench has no ephemeris).
Writes data/t196/gate_p14.npz (X, top) and gate_p14_meta_PRIVATE.csv."""
import sys, glob, json, numpy as np, pandas as pd
sys.path[:0] = ["research/stage3/t196", "research/stage3/census_runner/pinned_p15"]
import windows as W, periodcheck_l18 as PC
def pick(c, star, sector, product):
    fs = glob.glob(f"D:/second-sun-astra/data/{c}/{star}/*.fits"); s = f"s{int(sector):04d}"
    q = [f for f in fs if "qlp" in f.lower() and s in f]; p = [f for f in fs if "tess-spoc" in f.lower() and s in f]; o = [f for f in fs if s in f and "qlp" not in f.lower() and "tess-spoc" not in f.lower()]
    L = q if product == "QLP" else p if str(product).startswith("TESS-SPOC") else o
    return (L or [None])[0]
X, meta, T0s = [], [], {}
for c in ("g2", "g3"):
    rec = {r["trial"]: r for r in json.load(open(f"D:/second-sun-astra/data/astra/059p14/records/T156_new-{c}.json"))}
    for r in json.load(open(f"D:/second-sun-astra/data/astra/059p14/scored/T156_new-{c}-B.json"))["rows"]:
        if not r["real_found"] or r["trial"] not in rec: continue
        R = rec[r["trial"]]; fn = pick(c, R["star"], R["sector"], R["product"])
        if fn is None: meta.append((c, R["trial"], R["star"], bool(r["real"][0]), "no file")); continue
        k = (c, R["star"])
        if k not in T0s:
            try:
                fs = sorted(glob.glob(f"D:/second-sun-astra/data/{c}/{R['star']}/*.fits")); ts, ys = [], []
                for f in fs:
                    t, y, _ = W.load(f, "x"); ts.append(t); ys.append(y)
                m = PC.measure(np.concatenate(ts), np.concatenate(ys), pcat=R["period"]); T0s[k] = (float(m["P"]), float(m["T0"]))
            except Exception:
                T0s[k] = (None, None)
        P, T0 = T0s[k]
        W.pick = lambda tic, sector, product, fn=fn: fn
        w = W.cut(R["star"], R["time"], R["sector"], R["product"], "real", P, T0, 0.5, inj=(R["time"], R["depth_ppm"], R["duration_h"], 0.15, "trap", 0.5))
        if w is None: meta.append((c, R["trial"], R["star"], bool(r["real"][0]), "no window")); continue
        X.append(w); meta.append((c, R["trial"], R["star"], bool(r["real"][0]), "ok"))
M = pd.DataFrame(meta, columns="campaign trial star top status".split()); ok = M.status == "ok"
np.savez_compressed("data/t196/gate_p14.npz", X=np.array(X), top=M[ok].top.values)
M.to_csv("data/t196/gate_p14_meta_PRIVATE.csv", index=False); print(M.status.value_counts().to_dict(), "top tier ok:", int(M[ok].top.sum()), "no clock T0:", sum(v[0] is None for v in T0s.values()), "of", len(T0s))
