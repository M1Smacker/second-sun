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
            eT0 = r["eT0"] if np.isfinite(r["eT0"]) else 0.0; ePv = r.get("eP_global", r["eP"]); ePv = ePv if np.isfinite(ePv) else 0.0; ePb = r["eP"] if np.isfinite(r["eP"]) else 0.0
            hb = FR.PM.PADF * r["wp"] / 2 + 3 * np.hypot(eT0, n * ePb); hv = FR.PM.PADF * r["wp"] / 2 + 3 * np.hypot(eT0, n * ePv)
            eb = m - (r["T0"] + n * r["P"]); ev = m - V.predict(r, n)
            rows.append(dict(fresh=fr, tic=tic, local="P_global" in r, b=eb * 1440, v=ev * 1440, hb=hb * 1440, hv=hv * 1440, pb=abs(eb) + r["wp"] / 2 <= hb, pv=abs(ev) + r["wp"] / 2 <= hv))
d = pd.DataFrame(rows); s = d.groupby(["fresh", "tic", "local"]).agg(b=("b", lambda x: abs(x.median())), v=("v", lambda x: abs(x.median())), hb=("hb", "median"), hv=("hv", "median"), pb=("pb", "all"), pv=("pv", "all")).reset_index()
print("all eclipses inside window: v1", int(s.pb.sum()), "v1c", int(s.pv.sum()), "of", len(s), "| median half-window min: v1", round(s.hb.median(), 1), "v1c", round(s.hv.median(), 1), "; local only v1", round(s[s.local].hb.median(), 1), "v1c", round(s[s.local].hv.median(), 1))
print("stars", len(s), "local with global period", int(s.local.sum()))
print("median |error|: v1", round(s.b.median(), 1), "v1c", round(s.v.median(), 1), "| over 60 min: v1", int((s.b > 60).sum()), "v1c", int((s.v > 60).sum()))
print(s[s.local].round(1).to_string(index=False))
