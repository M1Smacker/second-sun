"""FIX 128 test (Claude, 14 Dec 2026, hunt mode): distance from the end of the last scattered-light-flagged span (TESS quality bits 2048, 4096, 32768)
to an event. Petrova's ramp clock starts at the first LOADED point, which can be inside a flagged scattered-light span. Question: on seen G2+G3 tier-1
events, how many real and upside-down would a 'within 0.5 d after flagged scattered light ends' rule hold? Run from pipeline/ with SS_SET=g2|g3."""
import os, sys; sys.path.insert(0, os.getcwd())
import pathlib, numpy as np, pandas as pd
from astropy.io import fits
import stage3_core as C, stage3_report as R
SL = 2048 | 4096 | 32768

def sl_end_before(fn, c):
    d = fits.open(fn)[1].data; t = d["TIME"]; q = d["QUALITY"]; ok = np.isfinite(t)
    t, q = t[ok], q[ok]; fl = (q & SL) != 0
    prev = t[fl & (t <= c)]
    if not len(prev): return None
    return float(c - prev.max())

def run(S, run, files, seen=None, rd=0.5):
    ev, _ = R.load(str(C.DS.RUNS / run / "groups"))
    E = ev[ev.primary & (ev.snr >= 7)]
    if seen is not None: E = E[E.tic.isin(seen)]
    E = E[E.tier.isin(["1A", "1L", "1B"])].copy(); out = []
    for r in E.itertuples():
        fn = files.get((int(r.tic), int(r.sector), r.product))
        x = sl_end_before(fn, r.center) if fn else np.nan
        out.append(x)
    E["sl_d"] = out
    hit = E[(E.sl_d.notna()) & (E.sl_d < rd)]
    return E, hit

def file_for(DATA, tic, sector, product):
    p = product.replace("-SAP", "")
    pats = {"QLP": f"hlsp_qlp*s{sector:04d}-*", "TESS-SPOC": f"hlsp_tess-spoc*-s{sector:04d}_*", "SPOC": f"tess*-s{sector:04d}-*"}
    g = sorted(pathlib.Path(DATA, str(tic)).glob(pats.get(p, "none")))
    return str(g[0]) if g else None

if __name__ == "__main__":
    S = C.DS.NAME; runn = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
    r1 = pd.read_csv(r"D:\second-sun\targets\r1_targets.csv", comment="#"); seen = set(r1[(r1["list"] == S) & (r1.design_seen == 1)].tic)
    ev, _ = R.load(str(C.DS.RUNS / runn / "groups"))
    E = ev[ev.primary & (ev.snr >= 7) & ev.tic.isin(seen) & ev.tier.isin(["1A", "1L", "1B"])].copy()
    E["sl_d"] = [ (lambda fn: sl_end_before(fn, c) if fn else np.nan)(file_for(C.DS.DATA, int(t), int(s), p)) for t, s, p, c in zip(E.tic, E.sector, E["product"], E.center)]
    print(S, "tier-1 events", len(E), "| no file found", int(E.sl_d.isna().sum() - (E.sl_d.isna() & False).sum()))
    for rd in (0.25, 0.5, 1.0):
        h = E[E.sl_d.notna() & (E.sl_d < rd)]
        print(f"  held if within {rd} d after scattered-light flags end: real {int((h.kind=='real').sum())} of {int((E.kind=='real').sum())}, upside-down {int((h.kind=='flip').sum())} of {int((E.kind=='flip').sum())}")
