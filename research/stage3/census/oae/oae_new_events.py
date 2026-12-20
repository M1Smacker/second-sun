"""List the Census 2 primary events whose tier changes under OAE (Claude, 20 Dec 2026). Usage: python oae_new_events.py <batch>. Private output (stdout)."""
import os, sys, glob, pathlib, json
k = int(sys.argv[1]); S = f"c_census{k}"; os.environ["SS_SET"] = S
r = [x for x in sorted(glob.glob(rf"D:\second-sun\data\census\b{k}\runs\{S}_pinned_*")) if "p16" in x][-1]
os.environ["VESPER_OPTS"] = json.load(open(pathlib.Path(r) / "settings.json"))["opts"]
sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p17")
import numpy as np, pandas as pd, stage3_report as R, stage3_core as C
src = open(r"D:\second-sun\research\stage3\census_runner\pinned_p18\stage3_report.py", encoding="utf-8").read()
ns = {"np": np, "pd": pd, "C": C}; exec(src[src.index("OAE_LABELS ="):src.index("def load(")], ns)
ev, _ = R.load(str(pathlib.Path(r) / "groups")); new = ns["oae_dominated"](ev)
P, N = ev[ev.primary], new[new.primary]; T1 = ("1A", "1B", "1L")
ch = P[P.tier.isin(T1) != N.tier.isin(T1)]
for i, e in ch.iterrows():
    print(k, e.kind, int(e.tic), int(e.sector), round(float(e.center), 3), e["product"], round(float(e.dur_h), 1), int(e.depth_ppm), round(float(e.snr), 1), P.at[i, "tier"], "->", N.at[i, "tier"], "old dominated", bool(P.at[i, "dominated"]))
