"""Collect Re-search 2 / G1 trace survivors with their event rows (Claude, 15 Dec 2026). Private output data/survivors_rs2_g1_PRIVATE.csv."""
import pandas as pd, glob, sys, subprocess
rows = []
MODES = {"census": (("census", "c_census"),)}; OUT = {"census": "data/survivors_census2_PRIVATE.csv"}
for B, pre in MODES.get(sys.argv[1] if len(sys.argv) > 1 else "", (("rs2", "c_rs2"), ("g1run", "c_g1run"))):
    out = subprocess.run([sys.executable, "research/stage3/census/trace_classify.py", *(glob.glob("data/census/trace_b1[0-9][0-9]_PRIVATE.txt") if B == "census" else glob.glob(f"data/{B}/trace_s*_PRIVATE.txt"))], capture_output=True, text=True).stdout
    surv = [l.split() for l in out.splitlines() if l.startswith("   ")]
    L = pd.concat([pd.read_csv(f).assign(set=f.split("leads_")[1].split("_PRIVATE")[0]) for f in glob.glob(f"data/census/leads_{pre}{'' if B == 'census' else '_'}*_PRIVATE.csv")])
    L = L[L.tier != "2"]
    for tic, c, ph, oth, P in surv:
        m = L[(L.tic == int(tic)) & ((L.center - float(c)).abs() < 0.01)]
        r = m.iloc[0] if len(m) else None
        g = lambda k: r[k] if r is not None else None
        rows.append(dict(run=B, tic=int(tic), center=float(c), phase=float(ph), other=float(oth), P=float(P), tier=g("tier"), product=g("product"), column=g("column"),
                         snr=g("snr"), depth=g("depth_ppm"), dur=g("dur_h"), sector=g("sector"), flags=g("flags"), second=g("second_product"), repeat_n=g("repeat_n"), set=g("set")))
S = pd.DataFrame(rows); S["n_star"] = S.groupby("tic").tic.transform("size"); S.to_csv(OUT.get(sys.argv[1] if len(sys.argv) > 1 else "", "data/survivors_rs2_g1_PRIVATE.csv"), index=False)
pd.set_option("display.width", 250); print(S.drop(columns=["run"]).round(1).to_string())
