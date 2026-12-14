"""Timing third-body flag for all design binaries with timing data (data/t200/etv_times), Claude 14 Dec 2026, 2:25 pm.
Rule fixed here BEFORE running on the full set (engineering flag for the Census list, not a planet test; it was shaped
after Claude saw the 19 O-C plots, so its agreement with those 19 is NOT an independent validation):
  common series c = (p + s)/2 per cycle, errors x 1.25; needs 8+ pairs over 2+ sectors.
  chi_com = reduced chi2 of c about its mean; chi_smooth = reduced chi2 after a cubic in time (per-star, global);
  chi_dif = reduced chi2 of the difference series about a straight line (apsidal drift allowed).
  FLAG 'timing third body' if chi_com >= 10 and chi_smooth <= 0.3 chi_com and chi_dif <= 4.
  FLAG 'timing apsidal' if chi_dif-about-mean >= 10 and the line removes >= 70% of it.
Output data/t200/triple_flag.csv (private ids)."""
import glob, pathlib, numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); rows = []
T200 = __import__("os").environ.get("T200_OUT", "t200")
for p in glob.glob(str(ROOT / "data" / T200 / "etv_times" / "*.csv")):
    if "_sector" in p:
        continue
    x = pd.read_csv(p); a = x[x.sec == 0].set_index("n"); b = x[x.sec == 1].set_index("n"); both = a.index.intersection(b.index)
    if len(both) < 8:
        continue
    t = a.loc[both, "t"].values; c = ((a.loc[both, "res_s"] + b.loc[both, "res_s"]) / 2).values; d = ((a.loc[both, "res_s"] - b.loc[both, "res_s"]) / 2).values
    e = (0.625 * np.hypot(a.loc[both, "err_s"], b.loc[both, "err_s"])).values; w = 1 / e**2
    if (np.diff(np.sort(t)) > 10).sum() < 1:
        continue
    def chi(y, deg):
        X = np.vander((t - t.mean()) / 365.25, deg + 1); beta = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
        return float(np.sum(((y - X @ beta) / e) ** 2) / max(len(y) - deg - 1, 1))
    cc, cs, d0, d1 = chi(c, 0), chi(c, 3), chi(d, 0), chi(d, 1)
    rows.append(dict(tic=int(pathlib.Path(p).stem), pairs=len(both), chi_com=round(cc, 1), chi_smooth=round(cs, 1), chi_dif=round(d0, 1), chi_dif_line=round(d1, 1),
                     third=bool(cc >= 10 and cs <= 0.3 * cc and d1 <= 4), apsidal=bool(d0 >= 10 and d1 <= 0.3 * d0)))
D = pd.DataFrame(rows); D.to_csv(ROOT / "data" / T200 / "triple_flag.csv", index=False)
print("binaries scored", len(D), "| timing third body", int(D.third.sum()), "| timing apsidal", int(D.apsidal.sum()), "| both", int((D.third & D.apsidal).sum()))
v = pd.read_csv(ROOT / "data/t200/odd19_final_private.csv", index_col=0)[["tic", "visual"]].merge(D, on="tic", how="left")
print(v[["visual", "third", "apsidal", "chi_com", "chi_smooth", "chi_dif_line"]].to_string(index=False))
