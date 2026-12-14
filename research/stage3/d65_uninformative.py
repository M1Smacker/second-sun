"""D6-5 cheapest measure (Claude, 14 Dec 2026): tier-3 events (second product 'disagrees', c8_best < 3, no flag) in the stored Petrova 1.0 dev runs of SEEN stars,
split by whether ANY other product of the same star-sector could have seen the dip: expected SNR2 = depth_ppm / noise_dur, noise interpolated in log duration from that
product's audit noise_3h/6.5h/15h. Uninformative = max expected SNR2 < 3 -> under D6-5 the veto would abstain (event becomes 1B). Real vs upside-down. G1 untouched."""
import os, sys; sys.path.insert(0, os.getcwd())
import pathlib, numpy as np, pandas as pd
import stage3_core as C, stage3_report as R
ROOT = pathlib.Path(r"D:\second-sun"); S = C.DS.NAME
run = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = set(r1[(r1["list"] == S) & (r1.design_seen == 1)].tic.astype(int))
ev, _ = R.load(str(C.DS.RUNS / run / "groups"))
a = pd.read_csv(C.DS.AUDIT / "audit_all.csv" if hasattr(C.DS, "AUDIT") else ROOT / f"data/{S}/audit/audit_all.csv")
E = ev[ev.primary & ev.tic.isin(seen) & (ev.tier.astype(str) == "3")].copy()
E = E[~E.pdc_snr.notna()] if "pdc_snr" in E else E
L = np.log([3, 6.5, 15])
def exp_snr(row):
    o = a[(a.tic == row.tic) & (a.sector == row.sector) & (a["product"] != row["product"])]
    best = -1.0
    for q in o.itertuples():
        n = np.array([getattr(q, "noise_3h_ppm"), a.loc[q.Index, "noise_6.5h_ppm"], getattr(q, "noise_15h_ppm")], float)
        if not np.all(np.isfinite(n)) or np.any(n <= 0):
            continue
        best = max(best, row.depth_ppm / np.exp(np.interp(np.log(row.dur_h), L, np.log(n))))
    return best
E["snr2_exp"] = [exp_snr(r) for _, r in E.iterrows()]
for k in ("real", "flip"):
    X = E[E.kind == k]
    print(S, k, "tier-3 events", len(X), "| no other product in audit", int((X.snr2_exp < 0).sum()),
          "| uninformative (expected SNR2 < 3)", int(((X.snr2_exp >= 0) & (X.snr2_exp < 3)).sum()), "| informative", int((X.snr2_exp >= 3).sum()), flush=True)
