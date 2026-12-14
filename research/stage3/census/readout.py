"""Census tier readout for one batch (lock: CENSUS-LOCK-2026-12-14.md; same rules as t201/readout.py). Run with cwd = census_runner/pinned,
SS_SET=c_census<k>, VESPER_OPTS=c6,p1. Counts on screen; tier-1 and tier-2 real event rows go to data/census/leads_<set>_PRIVATE.csv (never committed). Claude, 14 Dec 2026."""
import os, sys, glob; sys.path.insert(0, os.getcwd())
import pandas as pd
import dataset as DS, stage3_report as R
run = sorted(glob.glob(str(DS.RUNS / f"{DS.NAME}_pinned_*")))[-1]
ev, meta = R.load(run + "/groups")
E = ev[ev.primary]
n1r = int(((E.kind == "real") & E.tier.isin(["1A", "1L", "1B"])).sum()); n1f = int(((E.kind == "flip") & E.tier.isin(["1A", "1L", "1B"])).sum())
print("VERDICT:", "found nothing at tier 1" if n1r == 0 else f"{n1r} real tier-1 event(s): leads under check (not checked yet)", f"| upside-down tier-1 {n1f}")
print("run", os.path.basename(run), "| stars", E.tic.nunique(), "| groups", len(glob.glob(run + "/groups/*.json")), "| primary events", len(E))
print(E.groupby(["kind", "tier"]).size().unstack(fill_value=0).to_string())
L = E[(E.kind == "real") & E.tier.isin(["1A", "1L", "1B", "2"])]
L.to_csv(rf"D:\second-sun\data\census\leads_{DS.NAME}_PRIVATE.csv", index=False)
print("real tier-1/2 rows written privately:", len(L), "| stars with a real tier-1 event:", int(L[L.tier != "2"].tic.nunique()))
