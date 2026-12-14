"""FIX 129 test (Claude, 15 Dec 2026): hours from each seen G2+G3 tier-1 event to the next momentum dump (TESS quality bit 32 in its own light file).
Petrova flags events up to PRE_DUMP_D = 0.5 d before a dump. Would 0.5 to 0.6 / 0.75 d hold more real than upside-down? Run from pipeline/ with SS_SET."""
import os, sys; sys.path.insert(0, os.getcwd()); sys.path.insert(0, r"D:\second-sun\research\stage3\census")
import numpy as np, pandas as pd
from astropy.io import fits
import stage3_core as C, stage3_report as R, straylight_ramp as SR
def next_dump(fn, c):
    h = fits.open(fn)[1].data; t = h["TIME"]; d = t[((h["QUALITY"] & 32) > 0) & np.isfinite(t)]; d = d[d > c]
    return float(d.min() - c) if len(d) else np.nan
S = C.DS.NAME; runn = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(r"D:\second-sun\targets\r1_targets.csv", comment="#"); seen = set(r1[(r1["list"] == S) & (r1.design_seen == 1)].tic)
ev, _ = R.load(str(C.DS.RUNS / runn / "groups"))
E = ev[ev.primary & (ev.snr >= 7) & ev.tic.isin(seen) & ev.tier.isin(["1A", "1L", "1B"])].copy()
E["dd"] = [next_dump(f, c) if f else np.nan for f, c in ((SR.file_for(C.DS.DATA, int(t), int(s), p), c) for t, s, p, c in zip(E.tic, E.sector, E["product"], E.center))]
for hi in (0.6, 0.75):
    h = E[(E.dd >= 0.5) & (E.dd < hi)]
    print(S, f"tier-1 events 0.5 to {hi} d before a dump: real {int((h.kind=='real').sum())} of {int((E.kind=='real').sum())}, upside-down {int((h.kind=='flip').sum())} of {int((E.kind=='flip').sum())}")
