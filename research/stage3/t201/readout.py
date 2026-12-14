"""T201 tier readout for a census set (Claude, 14 Dec 2026). Run with cwd = census_runner/pinned, SS_SET=<set>, VESPER_OPTS=c6,p1.
Counts only on screen; tier-1 event rows go to data/t201/tier1_events_<set>_PRIVATE.csv (never committed)."""
import os, sys, glob; sys.path.insert(0, os.getcwd())
import pandas as pd
import dataset as DS, stage3_report as R
run = sorted(glob.glob(str(DS.RUNS / f"{DS.NAME}_pinned_*")))[-1]
ev, meta = R.load(run + "/groups")
E = ev[ev.primary]
print("run", os.path.basename(run), "| groups", len(glob.glob(run + "/groups/*.json")), "| primary events", len(E))
print(E.groupby(["kind", "tier"]).size().unstack(fill_value=0).to_string())
T1 = E[E.tier.isin(["1A", "1L", "1B"])]
print("tier-1: real", int((T1.kind == "real").sum()), "upside-down", int((T1.kind == "flip").sum()))
T1.to_csv(rf"D:\second-sun\data\t201\tier1_events_{DS.NAME}_PRIVATE.csv", index=False)
