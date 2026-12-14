"""Petrova 1.0 (frozen dev runs, bcd29c7aabb0) tier-1 events on the 19 timing-oddity design stars vs the whole seen list.
Run per list with SS_SET=<list> VESPER_OPTS=c6,p1 from pipeline/. Reads saved runs only; no search is rerun."""
import os, sys, pandas as pd
sys.path.insert(0, r"D:\second-sun\pipeline")
import stage3_report as R
lst = os.environ["SS_SET"]
d = pd.read_csv("../data/t200/inject_far.csv"); odd = set(int(x) for x in d[d.real_excess].tic)
ev, meta = R.load(f"../data/stage3_{lst}/r1dev_{lst}_seen_bcd29c7aabb0/groups"); E = ev[ev.primary]
nss = meta.drop_duplicates(["tic", "sector"]); n_all = len(nss); n_odd = int(nss.tic.isin(odd).sum())
T1 = E.tier.isin(["1A", "1B", "1L"])
for k in ("real", "flip"):
    a = int((T1 & (E.kind == k)).sum()); b = int((T1 & (E.kind == k) & E.tic.isin(odd)).sum())
    print(f"{lst} {k}: tier-1 whole seen list {a} in {n_all} star-sectors ({1000*a/n_all:.1f}/1000); the 19: {b} in {n_odd} ({1000*b/max(n_odd,1):.1f}/1000)")
t = E[T1 & E.tic.isin(odd)].assign(list=lst)
t.to_csv(f"../data/t200/odd19_petrova_tier1_{lst}.csv", index=False)
if len(t):
    print(t.groupby(["tic", "kind"]).size().unstack(fill_value=0).to_string())
    print(t[["tic", "kind", "sector", "tier", "snr", "dur_h", "depth_ppm", "ecl_overlap"]].sort_values("snr", ascending=False).head(15).to_string(index=False))
