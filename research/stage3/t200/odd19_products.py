"""Do the common-series sector shifts of the 19 follow product switches (SPOC 2-min / TESS-SPOC / QLP)?
Per sector: weighted mean of common residual, product rank (from file name), TSTART/TSTOP from the header.
Chi2 of sector means about one global mean vs about per-product means (if product explains it, the second drops a lot)."""
import pathlib, sys, numpy as np, pandas as pd
from astropy.io import fits
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/t197"))
import run_t197 as L
d = pd.read_csv(ROOT / "data/t200/inject_far.csv"); odd = d[d.real_excess]
tl = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); tl = tl[tl.design_seen == 1].drop_duplicates("tic").set_index("tic")
NAME = {0: "SPOC", 1: "TESS-SPOC", 2: "QLP"}; out = []
for r in odd.itertuples():
    files = L.pick_files(ROOT / "data" / tl.loc[r.tic, "list"] / str(r.tic)); sec = []
    for s, (rank, p) in files.items():
        h = fits.getheader(p, 1); sec.append((s, rank, h.get("TSTART"), h.get("TSTOP")))
    x = pd.read_csv(ROOT / f"data/t200/etv_times/{r.tic}.csv"); a = x[x.sec == 0].set_index("n"); b = x[x.sec == 1].set_index("n")
    both = a.index.intersection(b.index); t = a.loc[both, "t"].values
    com = ((a.loc[both, "res_s"] + b.loc[both, "res_s"]) / 2).values; e = (0.625 * np.hypot(a.loc[both, "err_s"], b.loc[both, "err_s"])).values
    M = []
    for s, rank, t0, t1 in sec:
        m = (t >= t0 - 0.01) & (t <= t1 + 0.01)
        if m.sum() >= 1:
            w = 1 / e[m] ** 2; M.append((s, rank, np.sum(w * com[m]) / w.sum(), 1 / np.sqrt(w.sum()), int(m.sum())))
    M = pd.DataFrame(M, columns=["sector", "rank", "mean_s", "err_s", "n"])
    if len(M) < 3: out.append(dict(tic=r.tic, sectors=len(M))); continue
    w = 1 / M.err_s ** 2; g = np.sum(w * M.mean_s) / w.sum(); chi_g = float(np.sum(((M.mean_s - g) / M.err_s) ** 2) / (len(M) - 1))
    pm = M.groupby("rank").apply(lambda q: np.sum(q.mean_s / q.err_s**2) / np.sum(1 / q.err_s**2)); k = M["rank"].nunique()
    chi_p = float(np.sum(((M.mean_s - M["rank"].map(pm)) / M.err_s) ** 2) / max(len(M) - k, 1))
    span = M.groupby("rank").mean_s.agg(["mean", "count"]).round(0)
    out.append(dict(tic=r.tic, sectors=len(M), products=",".join(f"{NAME[i]}:{int(c)}" for i, c in span["count"].items()),
                    product_means_s=",".join(f"{NAME[i]}:{int(v)}" for i, v in span["mean"].items()), chi_global=round(chi_g, 1), chi_after_product=round(chi_p, 1),
                    max_shift_s=int(M.mean_s.max() - M.mean_s.min())))
    M.assign(tic=r.tic).to_csv(ROOT / f"data/t200/etv_times/{r.tic}_sector_means.csv", index=False)
o = pd.DataFrame(out).merge(pd.read_csv(ROOT / "data/t200/odd19_claude_labels.csv")[["tic", "P", "label"]], on="tic")
o.to_csv(ROOT / "data/t200/odd19_products.csv", index=False); print(o.drop(columns=["tic"]).to_string(index=False))
