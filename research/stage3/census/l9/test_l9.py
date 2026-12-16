"""Lesson L9 test (Claude, 17 Dec 2026, 12:05 am). Close-binary quadrature hump guard. Note: clock column wp is in DAYS (petrova_mask.py
converts wp*P), so the filed 'wp > 0.15' rule would hit most binaries (median wp 0.24 d); the batch 8 note's 'of the orbit' was wrong.
Rule tested: binary P < 7 d AND event phase from primary in 0.15-0.35 or 0.65-0.85. Both arms from the l11 dump (b101-139) joined to each batch's
clock table (P, T0). Bench harm: caught T156 plants with P < 7 d in the same phase band (record phase_fraction)."""
import glob, json, re, numpy as np, pandas as pd
E = []
for f in glob.glob("data/census/l11/ev_c_census1*.csv"):
    k = re.search(r"census(\d+)", f).group(1); c = pd.read_csv(f"data/census/clocks_b{k}.csv")[["tic", "P", "T0"]]
    E.append(pd.read_csv(f).merge(c, on="tic", how="left"))
E = pd.concat(E); T = E[E.tier.isin(["1A", "1L", "1B"])]
ph = ((T.center - T.T0) / T.P) % 1; band = ((ph > 0.15) & (ph < 0.35)) | ((ph > 0.65) & (ph < 0.85))
for Pmax in (5, 7, 10):
    g = (T.P < Pmax) & band
    print(f"P<{Pmax} & quadrature: real {(g&(T.kind=='real')).sum()} of {(T.kind=='real').sum()} | upside-down {(g&(T.kind=='flip')).sum()} of {(T.kind=='flip').sum()} | no clock {T.P.isna().sum()}")
    tot = hit = 0
    for c in ("g2", "g3"):
        base = {r["trial"]: r for r in json.load(open(f"data/astra/033/baseline-T156-{c}-V0.json"))["rows"]}
        for d in json.load(open(f"data/astra/033/records/T156_old-{c}.json")):
            r = base.get(d["trial"])
            if r is None or not r["real"][0]: continue
            p = d["phase_fraction"] % 1; tot += 1; hit += (d["period"] < Pmax) and ((0.15 < p < 0.35) or (0.65 < p < 0.85))
    print(f"   bench harm: {hit} of {tot} caught plants = {100*hit/tot:.1f}%")
