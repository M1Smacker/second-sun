"""Re-hunt of the SEEN G2+G3 binaries on Census Petrova 1.1 (Ahmed, 15 Dec 2026, 2:08 am: 'both'). FENCE B: only design_seen == 1 rows; the 803
fenced stars and G1 are never touched (asserted). Clocks: design clocks v1c (OK: all-years P when present); REFUSE: seed row, then FIX 131b light clock.
Writes data/rehunt/clocks_r{k}.csv and set files sets/r_rehunt{k}.json, 50 stars each. Claude."""
import sys, json, pathlib
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / p) for p in ("research/stage3/t201", "research/stage3/t197", "research/stage3/clocks", "research/stage3/census")]
import numpy as np, pandas as pd, seed2 as S, fallback_clock as FB
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#")
seen = r1[(r1.design_seen == 1) & r1["list"].isin(["g2", "g3"])].set_index("tic")
fenced = set(r1[(r1.design_seen == 0)].tic) | set(r1[r1["list"] == "g1"].tic)
c = pd.read_csv(ROOT / "data/clocks/clocks_all_v1c.csv"); c = c[c.tic.isin(seen.index)]
assert not set(c.tic) & fenced, "fenced star in re-hunt list"
rad = {}
for L in ("g2", "g3"):
    tg = pd.read_csv(ROOT / f"data/{L}/chain_targets.csv", comment="#") if (ROOT / f"data/{L}/chain_targets.csv").exists() else pd.DataFrame()
    if "tic_radius_rsun" in tg: rad.update(dict(zip(tg.tic.astype(int), tg.tic_radius_rsun)))
rows = []
for r in c.itertuples():
    tic = int(r.tic); L = seen.loc[tic, "list"]
    if r.status == "OK":
        P = r.P_global if np.isfinite(r.P_global) else r.P
        row = dict(P=P, T0=r.T0, eT0=r.eT0, eP=r.eP, wp=r.wp, ws=r.ws, phs=r.phs, how="v1c OK")
    else:
        row = dict(P=r.cat_P, T0=r.T0, eT0=np.nan, eP=np.nan, wp=r.cat_wp if np.isfinite(r.cat_wp) else 0.125, ws=np.nan, phs=np.nan, how="seed")
        try:
            t, f = S.train(ROOT / "data" / L / str(tic), heldout=-1); fb = FB.build(t, f, row["P"], row["T0"])
            if fb: row.update(P=fb["P"], T0=fb["T0"], wp=max(fb["w"], row["wp"]), phs=fb["phs"], how="FIX131b")
        except Exception as e:
            row["how"] = "seed (" + repr(e)[:40] + ")"
    rows.append(dict(tic=tic, list=L, tmag=float(seen.loc[tic, "tmag"]), rad=rad.get(tic, np.nan), **row))
X = pd.DataFrame(rows).sort_values("tmag").reset_index(drop=True); out = ROOT / "data/rehunt"; out.mkdir(parents=True, exist_ok=True)
X.to_csv(out / "clocks_all.csv", index=False); print(X.how.value_counts().to_dict(), "stars", len(X))
for k, i in enumerate(range(0, len(X), 50), 1):
    X.iloc[i:i + 50].to_csv(out / f"clocks_r{k}.csv", index=False)
    b = f"data/rehunt/r{k}"
    json.dump(dict(DATA=f"{b}/lc", TARGETS=f"{b}/chain_targets.csv", AUDIT=f"{b}/audit", RUNS=f"{b}/runs", PREP=f"{b}/prep", TIC_LIST=f"{b}/stars.csv"),
              open(ROOT / f"research/stage3/census_runner/sets/r_rehunt{k}.json", "w"))
print("sets", k)
