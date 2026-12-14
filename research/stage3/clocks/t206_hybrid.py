"""T206 study (NOT blind: fresh tests 1 and 2 held-out sectors already timed). Claude, 14 Dec 2026.
For each builder clock, compare at the held-out eclipses: builder (T0_b + n P_b), catalogue (fresh_run cat_pred), hybrid (T0_b + n P_cat: local phase, long-baseline period)."""
import os, sys, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/clocks")]
rows = []
for fr in ("fresh", "fresh2"):
    os.environ["FRESH"] = fr
    import importlib, fresh_run as FR; importlib.reload(FR)
    p = pd.read_csv(ROOT / "data/clocks" / fr / "predictions.csv"); sel = pd.read_csv(ROOT / "data/clocks" / fr / "selection.csv").set_index("tic")
    for tic, g in p[p.clock == "builder"].groupby("tic"):
        t, f = FR.load(tic, only=int(g.heldout.iloc[0]))
        if t is None:
            continue
        r = FR.C._flatten(t, f) - 1; ok = np.isfinite(r); g0 = g.iloc[0]
        ecl, _ = FR.C.time_eclipses(t[ok], r[ok], g0.P, g0.T0, g0.wp, max(g0.wp / 2, 2 / 24))
        meas = {int(e[0]): e[1] for e in ecl}; Pc = float(sel.loc[tic, "P"])
        for q in g.itertuples():
            if q.n in meas:
                m = meas[q.n]; rows.append(dict(fresh=fr, tic=tic, n=q.n, b=(m - q.pred) * 1440, c=(m - q.cat_pred) * 1440, h=(m - (q.T0 + q.n * Pc)) * 1440))
d = pd.DataFrame(rows); s = d.groupby(["fresh", "tic"])[["b", "c", "h"]].median().abs()
print("stars", len(s), "| median |error| min: builder", round(s.b.median(), 1), "catalogue", round(s.c.median(), 1), "hybrid", round(s.h.median(), 1))
print("stars with |error| > 60 min: builder", int((s.b > 60).sum()), "catalogue", int((s.c > 60).sum()), "hybrid", int((s.h > 60).sum()))
print("hybrid beats builder on", int((s.h < s.b).sum()), "of", len(s), "; beats catalogue on", int((s.h < s.c).sum()))
print(s[(s.b > 60) | (s.h > 60) | (s.c > 60)].round(1).to_string())
