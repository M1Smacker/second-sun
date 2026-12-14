"""Tests for periodcheck: the two batch-1 stars with wrong catalogue periods must be caught; stars whose clock built OK must agree with the catalogue."""
import sys, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/t201"), str(ROOT / "research/stage3/t197"), str(ROOT / "research/stage3/clocks"), str(pathlib.Path(__file__).parent)]
import seed2 as S, periodcheck as PC
c = pd.read_csv(ROOT / "data/census/clocks_b1.csv").set_index("tic")
bad = {380783252: 9.4495, 165725822: 10.47}
fails = 0
for tic in list(bad) + list(c[c.status == "OK"].index):
    t, f = S.train(ROOT / "data/census/lc" / str(tic), heldout=-1)
    Pc0 = float(c.loc[tic, "cat_P"]); m = PC.measure(t, f, pcat=Pc0); Pc = float(c.loc[tic, "cat_P"])
    rel = PC.relation(m["P"], Pc) if m["ok"] else "no measure"
    if tic in bad:
        good = m["ok"] and any(abs(m["P"] / (bad[tic] * k) - 1) < 0.01 for k in (0.5, 1, 2)) and rel == "different"
    else:
        good = rel != "different"
    fails += not good
    print("PASS" if good else "FAIL", tic, "cat %.4f" % Pc, "measured %.4f" % m.get("P", np.nan), rel, "snr %.0f" % m.get("snr", np.nan), flush=True)
print("fails", fails)
