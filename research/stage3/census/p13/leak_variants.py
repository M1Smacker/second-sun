"""Repeat rule variants (Claude, 17 Dec 2026): repeat strength f (fraction of event depth) AND significance s (repeat dip / its error), on the
real and upside-down tier-1 events and on random times (harm), same stars and code path. Periods: P only; P, 2P, P/2; all."""
import glob, json, numpy as np, pandas as pd
src = open("research/stage3/census/p13/leak_study.py", encoding="utf-8").read().split("R = []")[0]; ns = {}; exec(src, ns)
def rep(t, y, c, P, hw, depth):
    o = np.abs(t - c) > 1.0; ph = ((t[o] - c) / P + 0.5) % 1 - 0.5; m = np.abs(ph) < hw / P
    b = (np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)
    if m.sum() < 10 or b.sum() < 10: return np.nan, np.nan
    yb, ym = y[o][b], y[o][m]; d = np.median(yb) - np.median(ym)
    e = 1.4826 * np.median(np.abs(ym - np.median(ym))) * 1.25 / np.sqrt(m.sum()) + 1.4826 * np.median(np.abs(yb - np.median(yb))) * 1.25 / np.sqrt(b.sum())
    return 1e6 * d / depth, d / e if e > 0 else np.nan
SETS = {"P": lambda P: [P], "P,2P,P/2": lambda P: [P, 2 * P, P / 2], "all": lambda P: [P, 2 * P] + [P / n for n in range(2, 7)]}
def best(t, y, c, P, depth, per):
    out = []
    for PP in SETS[per](P):
        f, s = rep(t, y, c, PP, 0.4 * 4 / 24, depth)
        if f == f: out.append((f, s))
    return out
D = []
for c in ("g2", "g3"):
    D += [r["depth_ppm"] for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"] if r["real_found"]]
D = np.array(D); rng = np.random.default_rng(17)
EV, RT = [], []
for r in ns["T"].itertuples():
    k = ns["C"].get(int(r.tic)); t, y = ns["load_all"](int(r.tic))
    if k is None or len(t) < 200: continue
    yy = 2 - y if r.kind == "flip" else y
    EV.append((r.kind, {p: best(t, yy, r.center, float(k.P), r.depth_ppm, p) for p in SETS}))
for tic in ns["T"].tic.unique():
    k = ns["C"].get(int(tic)); t, y = ns["load_all"](int(tic))
    if k is None or len(t) < 200: continue
    for c in rng.choice(t, 20):
        dep = rng.choice(D); RT.append({p: best(t, y, c, float(k.P), dep, p) for p in SETS})
nr = sum(1 for k, _ in EV if k == "real"); nf = sum(1 for k, _ in EV if k == "flip")
print(f"events: real {nr}, upside-down {nf}; random times {len(RT)}")
for per in SETS:
    for F in (0.3, 0.5, 0.7):
        for S in (3, 5, 8):
            hit = lambda L: any(f >= F and s >= S for f, s in L)
            a = sum(hit(d[per]) for k, d in EV if k == "real"); b = sum(hit(d[per]) for k, d in EV if k == "flip"); h = np.mean([hit(d[per]) for d in RT])
            print(f"{per:9s} f>={F} s>={S}: real {a} ({a/nr:.1%}) | upside-down {b} ({b/nf:.1%}) | harm {100*h:.2f}%")
