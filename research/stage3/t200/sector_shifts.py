"""Block 5: are TESS sector-to-sector eclipse-timing shifts smooth (astrophysical) or random jumps (artifact)? Claude 14 Dec 2026.
Per binary with 3+ sectors holding 3+ same-cycle pairs: sector means of the common series (p+s)/2; chi2 of sector means about
(a) a constant, (b) a cubic in time; jumps = residual chi2 after the cubic. Also per-product: is the residual larger in sectors
whose product differs from the star's majority product? Run on all, then excluding the 9 triple-flagged stars."""
import glob, pathlib, sys, numpy as np, pandas as pd
from astropy.io import fits
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/t197")); import run_t197 as L
tl = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); tl = tl[tl.design_seen == 1].drop_duplicates("tic").set_index("tic")
flag = pd.read_csv(ROOT / "data/t200/triple_flag.csv").set_index("tic")
rows = []
for p in glob.glob(str(ROOT / "data/t200/etv_times/*.csv")):
    if "_sector" in p: continue
    tic = int(pathlib.Path(p).stem)
    if tic not in flag.index: continue
    x = pd.read_csv(p); a = x[x.sec == 0].set_index("n"); b = x[x.sec == 1].set_index("n"); both = a.index.intersection(b.index)
    t = a.loc[both, "t"].values; c = ((a.loc[both, "res_s"] + b.loc[both, "res_s"]) / 2).values; e = (0.625 * np.hypot(a.loc[both, "err_s"], b.loc[both, "err_s"])).values
    lst = tl.loc[tic, "list"]; files = None
    for l in (lst, "g2", "g3"):
        f = L.pick_files(ROOT / "data" / l / str(tic))
        if f: files = f; break
    M = []
    for s, (rank, fp) in (files or {}).items():
        h = fits.getheader(fp, 1); m = (t >= h["TSTART"] - .01) & (t <= h["TSTOP"] + .01)
        if m.sum() >= 3:
            w = 1 / e[m]**2; M.append((h["TSTART"], rank, np.sum(w * c[m]) / w.sum(), 1 / np.sqrt(w.sum()), np.sum(((c[m] - np.sum(w * c[m]) / w.sum()) / e[m])**2) / (m.sum() - 1)))
    if len(M) < 5: continue
    M = np.array(M); tt = (M[:, 0] - M[:, 0].mean()) / 365.25; y, s = M[:, 2], M[:, 3]
    def chi(deg):
        X = np.vander(tt, deg + 1); W = 1 / s; beta = np.linalg.lstsq(X * W[:, None], y * W, rcond=None)[0]; r = (y - X @ beta) / s
        return float(np.sum(r**2) / max(len(y) - deg - 1, 1)), r
    c0, _ = chi(0); c3, r3 = chi(3); maj = np.bincount(M[:, 1].astype(int)).argmax(); odd = M[:, 1] != maj
    rows.append(dict(tic=tic, n_sec=len(M), chi_const=c0, chi_cubic=c3, within=float(np.median(M[:, 4])), third=bool(flag.loc[tic, "third"]),
                     jump_odd_product=float(np.mean(r3[odd]**2)) if odd.any() else np.nan, jump_main_product=float(np.mean(r3[~odd]**2))))
D = pd.DataFrame(rows); D.to_csv(ROOT / "data/t200/sector_shifts.csv", index=False)
for name, g in (("all", D), ("not triple-flagged", D[~D.third])):
    print(f"{name}: {len(g)} binaries with 5+ sectors | median within-sector chi2 {g.within.median():.2f} | sector-mean chi2 about constant {g.chi_const.median():.2f}, after cubic {g.chi_cubic.median():.2f} | after-cubic > 4: {(g.chi_cubic>4).sum()}")
o = D.dropna(subset=["jump_odd_product"]); print(f"stars with mixed products: {len(o)}; median jump^2 in minority-product sectors {o.jump_odd_product.median():.2f} vs majority {o.jump_main_product.median():.2f}")
