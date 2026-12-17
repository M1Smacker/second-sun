"""Survivor fold test (Claude, 15 Dec 2026, 2:10 pm). For each unmatched survivor event: fold the star's OTHER light (more than 1 d from the event)
at every published period (TOI, KOI, Kepler EB, TESS EB; x1 and x2) and at the trace's light period, and measure the median dip (ppm) within
+-0.4 x duration of the event's own phase. A dip >= 30% of the event depth over >= 10 points = the event repeats on that clock (eclipse or known transit).
Also: depth class (>= 30,000 ppm = eclipse-sized). Private output data/survivors_fold_PRIVATE.csv."""
import sys, re, pathlib, numpy as np, pandas as pd
from astropy.io import fits
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import seed2 as S, os
PRE = os.environ.get("SURV", "survivors_rs2_g1"); POST = os.environ.get("SURVOUT", "survivors")
def lcdir(r):
    if str(r.set).startswith("c_census"): return pathlib.Path(f"D:/second-sun/data/census/lc/{r.tic}")
    base = "rs2" if r.set.startswith("c_rs2") else "g1run"; return pathlib.Path(f"D:/second-sun/data/{base}/s{r.set.split('_')[-1]}/lc/{r.tic}")
sv = pd.read_csv(f"data/{PRE}_PRIVATE.csv"); em = pd.read_csv(f"data/{POST}_ephem_PRIVATE.csv")
sv = sv.merge(em[["tic", "center", "match", "ephems"]], on=["tic", "center"]); out = []; cache = {}
# Demote labels adopted 16-17 Dec 2026 (lessons register L11, L9). L11: >= 3 OTHER stars of the whole hunt (either kind) with a primary event within
# 0.1 d, same sector and camera. L9: binary P < 7 d and event phase 0.15-0.35 or 0.65-0.85 (close-binary quadrature hump). Labels only; no event is dropped.
import glob as _g, subprocess as _sp
_EV = pathlib.Path("D:/second-sun/data/census/l11"); _PIN = "D:/second-sun/research/stage3/census_runner/pinned_p11"
for _s in sorted({x for x in sv.set.astype(str) if x.startswith("c_census")}):
    if not (_EV / f"ev_{_s}.csv").exists():
        _sp.run([sys.executable, "-W", "ignore", "D:/second-sun/research/stage3/census/l11/dump_events.py"], cwd=_PIN, env={**os.environ, "SS_SET": _s}, capture_output=True)
_E = pd.concat([pd.read_csv(f) for f in _g.glob(str(_EV / "ev_c_census*.csv"))], ignore_index=True) if _g.glob(str(_EV / "ev_c_census*.csv")) else None
_RAD = {}
def _radius(r):
    if r.tic not in _RAD:
        v = None
        for f in sorted(lcdir(r).glob("*.fits"))[:3]:
            try:
                x = fits.getheader(f, 0).get("RADIUS")
                if x not in (None, "") and float(x) > 0: v = float(x); break
            except Exception: pass
        _RAD[r.tic] = v
    return _RAD[r.tic]
def labels(r):
    lab = ""
    if _E is not None and str(r.set).startswith("c_census"):
        me = _E[(_E.tic == r.tic) & (np.abs(_E.center - r.center) < 0.05)]
        if len(me):
            g = _E[(_E.sector == me.sector.iloc[0]) & (_E.camera == me.camera.iloc[0]) & (np.abs(_E.center - r.center) < 0.1)]
            n = len(set(g.tic) - {r.tic})
            if n >= 3: lab += f" | shared-time moment, {n} other stars (L11 demote)"
        else: lab += " | shared-time check NOT RUN (event not in dump)"
    if r.P < 7 and (0.15 < r.phase % 1 < 0.35 or 0.65 < r.phase % 1 < 0.85): lab += " | close-binary quadrature (L9 demote)"
    R = _radius(r)   # L16 (17 Dec 2026): deeper than 3x what a 2-Jupiter-radius body could make on this star (TIC radius from the FITS header)
    if R is None: lab += " | size check NOT RUN (no radius)"
    elif r.depth > 3 * 1e6 * (0.2 / R) ** 2: lab += f" | deeper than any planet, R*={R:.2f} (L16 demote)"
    if _E is not None:   # L6 (17 Dec 2026): show what the tier-1 view hides - real-arm dips of any tier on the same star at a similar depth
        o = _E[(_E.tic == r.tic) & (_E.kind == "real") & (np.abs(_E.center - r.center) > 0.5) & (_E.depth_ppm > 0.5 * r.depth) & (_E.depth_ppm < 2 * r.depth)]
        if len(o): lab += f" | {len(o)} similar dips elsewhere on star, any tier (L6)"
    if str(r.set).startswith("c_census") and str(r.product) == "QLP" and int(r.sector) >= 94:   # FIX 137 (17 Dec 2026): review label, no mask
        from astropy.io import fits as _fits
        for _f in _g.glob(f"D:/second-sun/data/census/lc/{r.tic}/hlsp_qlp*s{int(r.sector):04d}*.fits")[:1]:
            with _fits.open(_f) as _h: _t = np.asarray(_h[1].data["TIME"], float); _q = np.asarray(_h[1].data["QUALITY"]).astype(np.int64)
            if (((_q & (1 << 29)) != 0) & (np.abs(_t - r.center) < 0.1)).any(): lab += " | QLP high-background bit in event (FIX 137)"
    return lab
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
    v = (f"repeats on P={best[1]} ({best[0]:.0f} ppm over {best[2]} pts)" if rep else "no repeat on any published clock") + (" | eclipse-sized" if r.depth >= 30000 else "") + (" | ephemeris lookup INCOMPLETE" if inc else "") + labels(r)
    out.append(dict(tic=r.tic, center=r.center, depth=r.depth, verdict=v))
O = pd.DataFrame(out); O.to_csv(f"data/{POST}_fold_PRIVATE.csv", index=False)
O["cls"] = O.verdict.str.split(":| \\(| on", regex=True).str[0]
print(O.cls.value_counts().to_string()); pd.set_option("display.width", 220); print(O[O.verdict.str.startswith("no repeat")].to_string())
