"""T206 v1c scoring (NOT blind). Rebuild training clocks with v1c for builder stars of fresh 1 and 2; compare at held-out eclipses. Claude, 14 Dec 2026."""
import os, sys, pathlib, importlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/clocks")]
import clockbuild1c as V
rows = []
for fr in ("fresh", "fresh2"):
    os.environ["FRESH"] = fr
    import fresh_run as FR; importlib.reload(FR)
    p = pd.read_csv(ROOT / "data/clocks" / fr / "predictions.csv"); sel = pd.read_csv(ROOT / "data/clocks" / fr / "selection.csv").set_index("tic")
    for tic, g in p[p.clock == "builder"].groupby("tic"):
        g0 = g.iloc[0]; ho = int(g0.heldout)
        tt, ff = FR.load(tic, exclude=ho)
        r = V.build(tt, ff, dict(P=sel.loc[tic, "P"], T0=sel.loc[tic, "T0"], wp=sel.loc[tic, "dur_h"] / 24, phs=np.nan, ws=np.nan))
        t, f = FR.load(tic, only=ho)
        if t is None or r["status"] != "OK":
            continue
        res = FR.C._flatten(t, f) - 1; ok = np.isfinite(res)
        ecl, _ = FR.C.time_eclipses(t[ok], res[ok], g0.P, g0.T0, g0.wp, max(g0.wp / 2, 2 / 24))
        for e in ecl:
            m = e[1]; n = round((m - r["T0"]) / r["P"])
            rows.append(dict(fresh=fr, tic=tic, local="P_global" in r, b=(m - (r["T0"] + n * r["P"])) * 1440, v=(m - V.predict(r, n)) * 1440))
d = pd.DataFrame(rows); s = d.groupby(["fresh", "tic", "local"])[["b", "v"]].median().abs().reset_index()
print("stars", len(s), "local with global period", int(s.local.sum()))
print("median |error|: v1", round(s.b.median(), 1), "v1c", round(s.v.median(), 1), "| over 60 min: v1", int((s.b > 60).sum()), "v1c", int((s.v > 60).sum()))
print(s[s.local].round(1).to_string(index=False))
