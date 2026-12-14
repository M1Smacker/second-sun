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
