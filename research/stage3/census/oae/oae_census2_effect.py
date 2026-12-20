"""FIX 157 / Petrova 1.8 draft (Claude, 20 Dec 2026): effect of the OAE dominated rule on Census 2 (batches 153 to 170, run on Petrova 1.6).
Per batch: load the saved run with pinned_p17 stage3_report.load (the hunt's tiers), then apply OAE exactly as pinned_p18.oae_dominated
(same code, using p17's tier_of, which is identical apart from the switch) and count primary tier-1 (1A, 1B, 1L) events by kind, before and after.
Usage: python oae_census2_effect.py <batch>   (one batch per process: the set name must be set before import). Prints one CSV line."""
import os, sys, glob, pathlib
k = int(sys.argv[1]); S = f"c_census{k}"
os.environ["SS_SET"] = S
import json as _j
_r = sorted(glob.glob(rf"D:\second-sun\data\census\b{k}\runs\{S}_pinned_*"))
_r = [r for r in _r if "p16" in r] or _r
os.environ["VESPER_OPTS"] = _j.load(open(pathlib.Path(_r[-1]) / "settings.json"))["opts"]   # the hunt's own switches (c6, p1, ...)
sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p17")
import numpy as np, pandas as pd
import stage3_report as R, stage3_core as C
src = open(r"D:\second-sun\research\stage3\census_runner\pinned_p18\stage3_report.py", encoding="utf-8").read()
ns = {"np": np, "pd": pd, "C": C}
exec(src[src.index("OAE_LABELS ="):src.index("def load(")], ns)
runs = sorted(glob.glob(rf"D:\second-sun\data\census\b{k}\runs\{S}_pinned_*"))
run = [r for r in runs if "p16" in r] or runs
g = pathlib.Path(run[-1]) / "groups"
ev, _ = R.load(str(g))
T1 = ("1A", "1B", "1L")
P = ev[ev.primary]
new = ns["oae_dominated"](ev); N = new[new.primary]
def cnt(df, kind): return int(((df.kind == kind) & df.tier.isin(T1)).sum())
lost = P[(P.tier.isin(T1)) & ~N.tier.isin(T1)]; gained = P[~P.tier.isin(T1) & N.tier.isin(T1)]
print(f"{k},{pathlib.Path(run[-1]).name[:40]},{len(P)},{cnt(P,'real')},{cnt(N,'real')},{cnt(P,'flip')},{cnt(N,'flip')},{int((lost.kind=='real').sum())},{int((lost.kind=='flip').sum())},{int((gained.kind=='real').sum())},{int((gained.kind=='flip').sum())}", flush=True)
