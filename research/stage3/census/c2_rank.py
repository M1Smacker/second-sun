"""Census 2 draft ranking (Claude, 15 Dec 2026). Pool: data/census2_tic_2026-12-15/c2_pool.csv + tic_rows.csv. Filters as Census 1: TIC radius present, Tmag < 13, P >= 5 d, not GIANT.
Rank: P >= 7 d first, then apparent depth of a 6 R_earth planet (depth_6Re_ppm = 1e6 (6/109.08/R)^2/(1+contratio)) scaled by brightness (depth / 10^(0.2 (Tmag-10))), a proxy for single-transit S/N. Output data/census2_tic_2026-12-15/c2_draft.csv; counts only on screen."""
import pathlib, numpy as np, pandas as pd
D = pathlib.Path(r"D:\second-sun\data\census2_tic_2026-12-15")
p = pd.read_csv(D / "c2_pool.csv"); t = pd.read_csv(D / "tic_rows.csv").drop_duplicates("ID").rename(columns={"ID": "tic"})
m = p.merge(t, on="tic", how="left", suffixes=("", "_tic"))
print("pool", len(m), "| TIC radius", int(m.rad.notna().sum()), "| giant", int((m.lumclass == "GIANT").sum()))
e = m[m.rad.notna() & (m.Tmag_tic < 13) & (m.P >= 5) & (m.lumclass != "GIANT")].copy()
e["depth_6Re_ppm"] = 1e6 * (6 / 109.08 / e.rad) ** 2 / (1 + e.contratio.fillna(0))
e["rank_score"] = e.depth_6Re_ppm / 10 ** (0.2 * (e.Tmag_tic - 10)); e["p7"] = e.P >= 7
e = e.sort_values(["p7", "rank_score"], ascending=[False, False])
print("eligible", len(e), "| P >= 7 d", int(e.p7.sum()), "| depth_6Re >= 1000 ppm", int((e.depth_6Re_ppm >= 1000).sum()), "| >= 500 ppm", int((e.depth_6Re_ppm >= 500).sum()))
e.to_csv(D / "c2_draft.csv", index=False)
