"""Tuning check (Claude, 15 Dec 2026, 2:15 pm): how many unexplained survivor events sit within 1.5 d of a deep dip (>= 5x the event depth and >= 5,000 ppm)
in the same light? Mechanism under test: detrending or eclipse-mask edge spillover next to a big eclipse; only the real arm has big dips, so it is a
real-only false-alarm source. Prints counts; private table data/survivors_neareclipse_PRIVATE.csv."""
import sys, pathlib, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import seed2 as S
sv = pd.read_csv("data/survivors_rs2_g1_PRIVATE.csv"); fo = pd.read_csv("data/survivors_fold_PRIVATE.csv")
d = sv.merge(fo[["tic", "center", "verdict"]], on=["tic", "center"]); d = d[d.verdict.str.startswith("no repeat")]; out = []
for r in d.itertuples():
    base = "rs2" if r.set.startswith("c_rs2") else "g1run"; k = r.set.split("_")[-1]
    t, f = map(np.asarray, S.train(pathlib.Path(f"D:/second-sun/data/{base}/s{k}/lc/{r.tic}"), heldout=-1))
    w = np.abs(t - r.center) < 1.5; ev = np.abs(t - r.center) < r.dur / 48 + 0.1
    thr = max(5 * r.depth, 5000) / 1e6; med = np.nanmedian(f[w & ~ev]) if (w & ~ev).any() else np.nan
    deep = w & ~ev & (f < med - thr)
    out.append(dict(tic=r.tic, center=r.center, depth=r.depth, n_deep=int(deep.sum()), near=bool(deep.sum() >= 3)))
O = pd.DataFrame(out); O.to_csv("data/survivors_neareclipse_PRIVATE.csv", index=False)
print("unexplained events", len(O), "| within 1.5 d of a deep dip:", int(O.near.sum()), "| stars", O[O.near].tic.nunique())
