"""Survivor fold test (Claude, 15 Dec 2026, 2:10 pm). For each unmatched survivor event: fold the star's OTHER light (more than 1 d from the event)
at every published period (TOI, KOI, Kepler EB, TESS EB; x1 and x2) and at the trace's light period, and measure the median dip (ppm) within
+-0.4 x duration of the event's own phase. A dip >= 30% of the event depth over >= 10 points = the event repeats on that clock (eclipse or known transit).
Also: depth class (>= 30,000 ppm = eclipse-sized). Private output data/survivors_fold_PRIVATE.csv."""
import sys, re, pathlib, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import seed2 as S, os
PRE = os.environ.get("SURV", "survivors_rs2_g1"); POST = os.environ.get("SURVOUT", "survivors")
def lcdir(r):
    if str(r.set).startswith("c_census"): return pathlib.Path(f"D:/second-sun/data/census/lc/{r.tic}")
    base = "rs2" if r.set.startswith("c_rs2") else "g1run"; return pathlib.Path(f"D:/second-sun/data/{base}/s{r.set.split('_')[-1]}/lc/{r.tic}")
sv = pd.read_csv(f"data/{PRE}_PRIVATE.csv"); em = pd.read_csv(f"data/{POST}_ephem_PRIVATE.csv")
sv = sv.merge(em[["tic", "center", "match", "ephems"]], on=["tic", "center"]); out = []; cache = {}
for r in sv.itertuples():
    inc = str(r.match).startswith("INCOMPLETE")   # FIX 139: fold anyway, tag the verdict
    if r.match != "NO MATCH" and not inc:
        out.append(dict(tic=r.tic, center=r.center, depth=r.depth, verdict="published ephemeris: " + r.match)); continue
    base = "rs2" if r.set.startswith("c_rs2") else "g1run"; k = r.set.split("_")[-1]
    if r.tic not in cache:
        cache[r.tic] = S.train(lcdir(r), heldout=-1)
    t, f = map(np.asarray, cache[r.tic]); far = np.abs(t - r.center) > 1.0; base_f = np.nanmedian(f[far])
    Ps = sorted({float(x) for x in re.findall(r"P=([\d.]+)", str(r.ephems))} | {r.P})
    Ps = sorted({round(p * m, 5) for p in Ps for m in (1, 2) if p > 0.2})
    best = (0, None, 0)
    for P in Ps:
        ph = ((t - r.center) / P + 0.5) % 1 - 0.5; w = 0.4 * r.dur / 24 / P
        sel = far & (np.abs(ph) <= w)
        if sel.sum() >= 10:
            d = (base_f - np.nanmedian(f[sel])) * 1e6
            if d > best[0]: best = (d, P, int(sel.sum()))
    rep = best[0] >= 0.3 * r.depth
    v = (f"repeats on P={best[1]} ({best[0]:.0f} ppm over {best[2]} pts)" if rep else "no repeat on any published clock") + (" | eclipse-sized" if r.depth >= 30000 else "") + (" | ephemeris lookup INCOMPLETE" if inc else "")
    out.append(dict(tic=r.tic, center=r.center, depth=r.depth, verdict=v))
O = pd.DataFrame(out); O.to_csv(f"data/{POST}_fold_PRIVATE.csv", index=False)
O["cls"] = O.verdict.str.split(":| \\(| on", regex=True).str[0]
print(O.cls.value_counts().to_string()); pd.set_option("display.width", 220); print(O[O.verdict.str.startswith("no repeat")].to_string())
