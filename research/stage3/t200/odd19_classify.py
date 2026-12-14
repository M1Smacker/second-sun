"""Claude's own classification of the 19 timing-oddity stars from data/t200/etv_times (design stars only).
Per star: common and difference series; linear trend of the difference (apsidal-like: primary and secondary drift apart),
common-series between/within-sector chi2, product per sector (sector shift vs product switch), secondary phase vs 0.5
(eccentricity hint e cos w ~ pi/2 (phase - 0.5) for small e)."""
import pathlib, numpy as np, pandas as pd, glob, sys
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/clocks"))
d = pd.read_csv(ROOT / "data/t200/inject_far.csv"); odd = d[d.real_excess]
clk = pd.read_csv(ROOT / "data/clocks/clocks_all_v1.csv").drop_duplicates("tic").set_index("tic")
rows = []
for r in odd.itertuples():
    x = pd.read_csv(ROOT / f"data/t200/etv_times/{r.tic}.csv"); a = x[x.sec == 0].set_index("n"); b = x[x.sec == 1].set_index("n")
    both = a.index.intersection(b.index); t = a.loc[both, "t"].values
    com = ((a.loc[both, "res_s"] + b.loc[both, "res_s"]) / 2).values; dif = ((a.loc[both, "res_s"] - b.loc[both, "res_s"]) / 2).values
    e = (0.625 * np.hypot(a.loc[both, "err_s"], b.loc[both, "err_s"])).values
    # weighted linear trend of difference (s per year) and its significance
    A = np.vstack([np.ones_like(t), (t - t.mean()) / 365.25]).T; w = 1 / e**2
    cov = np.linalg.inv(A.T @ (A * w[:, None])); beta = cov @ (A.T @ (w * dif)); z_dif = beta[1] / np.sqrt(cov[1, 1])
    beta_c = cov @ (A.T @ (w * com)); z_com = beta_c[1] / np.sqrt(cov[1, 1])
    resid_c = com - A @ beta_c; chi_c_lin = float(np.mean((resid_c / e) ** 2))
    chi_c = float(np.mean(((com - np.average(com, weights=w)) / e) ** 2)); chi_d = float(np.mean(((dif - np.average(dif, weights=w)) / e) ** 2))
    phs = clk.loc[r.tic, "phs"]
    rows.append(dict(tic=r.tic, P=round(r.P1, 3), pairs=len(both), span_yr=round(r.span_d / 365.25, 1), best_P_d=round(r.real_best_P),
                     phs=round(phs, 4), ecosw=round(np.pi / 2 * (phs - 0.5), 4), chi_com=round(chi_c, 1), chi_com_after_trend=round(chi_c_lin, 1), chi_dif=round(chi_d, 1),
                     dif_trend_s_per_yr=round(beta[1], 1), z_dif=round(z_dif, 1), com_trend_s_per_yr=round(beta_c[1], 1), z_com=round(z_com, 1)))
df = pd.DataFrame(rows)
def lab(s):
    if abs(s.z_dif) > 5 and abs(s.ecosw) > 0.005: return "APSIDAL-LIKE"
    if s.chi_com > 4 and s.chi_com_after_trend < 2: return "COMMON-DRIFT (slow, trend)"
    if s.chi_com > 4: return "COMMON-WOBBLE"
    if s.chi_dif > 4: return "DIFFERENCE-WOBBLE (spots?)"
    return "MILD"
df["label"] = df.apply(lab, axis=1)
df.to_csv(ROOT / "data/t200/odd19_claude_labels.csv", index=False)
print(df.label.value_counts().to_string()); print(df.drop(columns=["tic"]).to_string(index=False))
