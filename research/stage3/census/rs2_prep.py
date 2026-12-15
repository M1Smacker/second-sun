"""Re-search 2 clocks for the 803 Fence B stars (prereg research/stage3/RESEARCH2-PREREGISTRATION-2026-12-15.md, commit 9fb2a766). Census clocks.py logic:
seed at catalogue P, builder v1c, refusal -> seed, then FIX 131b light clock. Writes data/rs2/clocks_s{k}.csv and sets c_rs2_{k}.json (50 stars each). G1 asserted absent. Claude."""
import sys, json, pathlib, os
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / p) for p in ("research/stage3/t201", "research/stage3/t197", "research/stage3/clocks", "research/stage3/census")]
os.environ["CLOCK_REFUSE_QLP119"] = "1"
import numpy as np, pandas as pd, seed2 as S, clockbuild1c as C, fallback_clock as FB
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#")
U = r1[(r1.design_seen == 0) & r1["list"].isin(["g2", "g3"])].drop_duplicates("tic").sort_values("tmag").reset_index(drop=True)
assert not set(U.tic) & set(r1[r1["list"] == "g1"].tic), "G1 star in Re-search 2"
print("stars", len(U), U["list"].value_counts().to_dict(), flush=True)
rows = []
for r in U.itertuples():
    tic = int(r.tic); L = r.list; d = ROOT / "data" / L / str(tic)
    try: t, f = S.train(d, heldout=-1)
    except Exception as e: rows.append(dict(tic=tic, list=L, tmag=r.tmag, rad=np.nan, how="NOLIGHT")); continue
    t_raw, f_raw = np.array(t, float), np.array(f, float)
    try:
        Pb, T0, dur = S.seed(t, f, float(r.p_bin_d), 0.0)
        b = C.build(t, f, dict(P=Pb, T0=T0, wp=dur, phs=np.nan, ws=np.nan))
    except Exception as e:
        rows.append(dict(tic=tic, list=L, tmag=r.tmag, rad=np.nan, how="SEEDFAIL " + repr(e)[:40])); continue
    if b["status"] == "OK":
        P = b.get("P_global", b["P"]); P = P if (P is not None and np.isfinite(P)) else b["P"]
        row = dict(P=P, T0=b["T0"], eT0=b.get("eT0", np.nan), eP=b.get("eP_global", b.get("eP", np.nan)), wp=b["wp"], ws=b.get("ws", np.nan), phs=b.get("phs", np.nan), how="v1c OK")
    else:
        row = dict(P=Pb, T0=T0, eT0=np.nan, eP=np.nan, wp=dur, ws=np.nan, phs=np.nan, how="seed")
        fb = FB.build(t_raw, f_raw, Pb, T0)
        if fb: row.update(P=fb["P"], T0=fb["T0"], wp=max(fb["w"], dur), phs=fb["phs"], how="FIX131b")
    rows.append(dict(tic=tic, list=L, tmag=r.tmag, rad=np.nan, **row)); print(tic, row["how"], round(row["P"], 5), flush=True)
X = pd.DataFrame(rows); out = ROOT / "data/rs2"; out.mkdir(parents=True, exist_ok=True); X.to_csv(out / "clocks_all.csv", index=False)
X = X[X.how.isin(["v1c OK", "seed", "FIX131b"])].reset_index(drop=True); print("clocks", X.how.value_counts().to_dict(), "usable", len(X))
for k, i in enumerate(range(0, len(X), 50), 1):
    X.iloc[i:i + 50].to_csv(out / f"clocks_s{k}.csv", index=False); b = f"data/rs2/s{k}"
    json.dump(dict(DATA=f"{b}/lc", TARGETS=f"{b}/chain_targets.csv", AUDIT=f"{b}/audit", RUNS=f"{b}/runs", PREP=f"{b}/prep", TIC_LIST=f"{b}/stars.csv"),
              open(ROOT / f"research/stage3/census_runner/sets/c_rs2_{k}.json", "w"))
print("sets", k)
