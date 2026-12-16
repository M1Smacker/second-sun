"""Lesson L11 test, step 2 (Claude, 16 Dec 2026). Hunt-wide shared-time flag: a dip is flagged if >= N OTHER stars (either kind, any Census 2 batch)
have a primary event within 0.1 d at the same sector and camera (same rule as stage3_core.common_moment_n, but pooled over all batches).
Reports tier-1 real vs upside-down removed, and random-time harm (share of a star's observing time that sits in a flagged moment)."""
import glob, numpy as np, pandas as pd
E = pd.concat([pd.read_csv(f) for f in glob.glob("D:/second-sun/data/census/l11/ev_c_census1*.csv")], ignore_index=True)
D = 0.1; rng = np.random.default_rng(16)
def others(g, c, t): return len(set(g.tic.values[np.abs(g.center.values - c) < D]) - {t})
E["gn"] = 0
for _, g in E.groupby(["sector", "camera"]):
    E.loc[g.index, "gn"] = [others(g, c, t) for c, t in zip(g.center, g.tic)]
T1 = E[E.tier.isin(["1A", "1L", "1B"])]
print("events", len(E), "| stars", E.tic.nunique(), "| tier-1 real", (T1.kind == "real").sum(), "upside-down", (T1.kind == "flip").sum())
for N in (3, 4, 5, 8):
    fl = T1.gn >= N; r = ((T1.kind == "real") & fl).sum(); f = ((T1.kind == "flip") & fl).sum()
    # random-time harm: random times inside each sector/camera span, weighted by star count
    tot = hit = 0
    for _, g in E.groupby(["sector", "camera"]):
        lo, hi = g.center.min(), g.center.max(); ns = g.tic.nunique()
        if hi - lo < 1: continue
        ts = rng.uniform(lo, hi, 400); k = np.array([len(set(g.tic.values[np.abs(g.center.values - x) < D])) for x in ts])
        tot += ns * len(ts); hit += ns * (k >= N).sum()
    print(f"N>={N}: tier-1 flagged real {r} | upside-down {f} | random-time harm {100*hit/tot:.2f}%")
