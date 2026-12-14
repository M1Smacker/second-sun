"""D6-2 cheapest kill (Claude, 14 Dec 2026): in the stored Petrova 1.0 dev runs of SEEN stars (G2, G3; FENCE B respected, G1 untouched), count same star-sector pairs of
primary events with SNR >= 7 and separation 0.25 d <= dt <= min(12 d, 0.75 P_bin), at least one member held at tier 2 (any tier), in the real arm vs the upside-down arm.
The pair lane's burden scales with the upside-down count. Run: SS_SET=g2|g3 VESPER_OPTS=c6,p1, cwd pipeline."""
import os, sys; sys.path.insert(0, os.getcwd())
import pathlib, numpy as np, pandas as pd
import stage3_core as C, stage3_report as R
ROOT = pathlib.Path(r"D:\second-sun"); S = C.DS.NAME
run = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = r1[(r1["list"] == S) & (r1.design_seen == 1)].set_index("tic")
ev, meta = R.load(str(C.DS.RUNS / run / "groups"))
E = ev[ev.primary & ev.tic.isin(seen.index) & (ev.snr >= 7)].copy()
for k in ("real", "flip"):
    X = E[E.kind == k]; n = n2 = n12 = stars = 0; ss = set()
    for (tic, sec), g in X.groupby(["tic", "sector"]):
        c = np.sort(g.center.values); tier = g.set_index("center").tier
        pb = float(seen.loc[tic, "p_bin_d"]); hi = min(12.0, 0.75 * pb)
        for i in range(len(c)):
            for j in range(i + 1, len(c)):
                dt = c[j] - c[i]
                if 0.25 <= dt <= hi:
                    n += 1; ss.add(tic)
                    t = {str(tier.loc[c[i]]) if np.ndim(tier.loc[c[i]]) == 0 else str(tier.loc[c[i]].iloc[0]), str(tier.loc[c[j]]) if np.ndim(tier.loc[c[j]]) == 0 else str(tier.loc[c[j]].iloc[0])}
                    n2 += int("2" in t); n12 += int(bool(t & {"1A", "1L", "1B"}))
    print(S, k, "events SNR>=7", len(X), "| pairs", n, "with a tier-2 member", n2, "with a tier-1 member", n12, "| stars", len(ss), flush=True)
