"""T200 fakes first: primary and secondary eclipse-timing residuals on design binaries (design_seen == 1 only).
Claude, 13 Dec 2026. For each star with an OK v1 clock and a secondary: time every primary and secondary around the clock,
fit one linear clock with a secondary offset, then split same-cycle pairs into COMMON (p + s)/2 (where a third body shows)
and DIFFERENCE (p - s)/2 (where spots and apsidal motion show). Output data/t200/etv_fakes.csv and per-eclipse times
data/t200/etv_times/<tic>.csv. Read only; never counts toward P."""
import sys, os, pathlib
import numpy as np, pandas as pd
os.environ.setdefault("NUMBA_NUM_THREADS", "2")
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/clocks"))
import run_design as R
import clockbuild as C
OUT = ROOT / "data" / os.environ.get("T200_OUT", "t200"); (OUT / "etv_times").mkdir(parents=True, exist_ok=True)


def one(row):
    tic, lst = int(row["tic"]), row["list"]
    try:
        files = R.L.pick_files(ROOT / "data" / lst / str(tic))
        T, F = [], []
        for s in sorted(files):
            try:
                t, f = R.L.load(files[s][1], files[s][0])
            except Exception:
                continue
            if t is not None and len(t) >= 100:
                T.append(t); F.append(f)
        t = np.concatenate(T); f = np.concatenate(F); o = np.argsort(t); t, f = t[o], f[o]
        r = C._flatten(t, f) - 1; ok = np.isfinite(r); t, r = t[ok], r[ok]
        P, T0, wp, ws, phs = row["P"], row["T0"], row["wp"], row["ws"], row["phs"]
        win = max(wp / 2, 1 / 24)
        pr, _ = C.time_eclipses(t, r, P, T0, wp, win)
        se, _ = C.time_eclipses(t, r, P, T0 + phs * P, ws, min(win, ws))
        if len(pr) < 4 or len(se) < 4:
            return dict(tic=tic, list=lst, note=f"too few: {len(pr)} p, {len(se)} s")
        n = np.array([x[0] for x in pr] + [x[0] for x in se], float); s = np.r_[np.zeros(len(pr)), np.ones(len(se))]
        TT = np.array([x[1] for x in pr] + [x[1] for x in se]); e = np.array([x[2] for x in pr] + [x[2] for x in se])
        A = np.vstack([np.ones(len(n)), n - np.round(n.mean()), s]).T; w = 1 / e ** 2
        beta = np.linalg.solve(A.T @ (A * w[:, None]), A.T @ (w * TT)); res = TT - A @ beta
        d = pd.DataFrame(dict(n=n.astype(int), sec=s.astype(int), t=TT, err_s=e * 86400, res_s=res * 86400))
        d.to_csv(OUT / "etv_times" / f"{tic}.csv", index=False)
        p = d[d.sec == 0].set_index("n"); q = d[d.sec == 1].set_index("n")
        both = p.index.intersection(q.index)
        com = (p.loc[both, "res_s"] + q.loc[both, "res_s"]) / 2; dif = (p.loc[both, "res_s"] - q.loc[both, "res_s"]) / 2
        ecom = 0.5 * np.hypot(p.loc[both, "err_s"], q.loc[both, "err_s"])
        def rms(x): return float(np.sqrt(np.mean(np.square(x)))) if len(x) else np.nan
        return dict(tic=tic, list=lst, P=P, n_p=len(pr), n_s=len(se), n_pairs=len(both),
                    err_p_med_s=float(p.err_s.median()), err_s_med_s=float(q.err_s.median()),
                    rms_p_s=rms(p.res_s), rms_s_s=rms(q.res_s), rms_com_s=rms(com), rms_dif_s=rms(dif), err_pair_med_s=float(ecom.median()) if len(ecom) else np.nan,
                    chi2r_com=float(np.mean((com / ecom) ** 2)) if len(both) else np.nan, chi2r_dif=float(np.mean((dif / ecom) ** 2)) if len(both) else np.nan,
                    corr_ps=float(np.corrcoef(p.loc[both, "res_s"], q.loc[both, "res_s"])[0, 1]) if len(both) >= 4 else np.nan)
    except Exception as ex:
        return dict(tic=tic, list=lst, note="ERROR " + repr(ex)[:150])


if __name__ == "__main__":
    try:
        import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    c = pd.read_csv(ROOT / "data" / "clocks" / os.environ.get("T200_CLOCKS", "clocks_all_v1.csv"))
    c = c[(c.status == "OK") & c.phs.notna() & c.ws.notna()]
    print("stars with OK v1 clock and a secondary:", len(c), flush=True)
    from multiprocessing import Pool
    with Pool(3) as pool:
        rows = list(pool.imap(one, c.to_dict("records")))
    df = pd.DataFrame(rows); df.to_csv(OUT / "etv_fakes.csv", index=False)
    g = df.dropna(subset=["n_pairs"]); g = g[g.n_pairs >= 4]
    print("stars with 4+ same-cycle pairs:", len(g))
    print("median per-eclipse timing error (s): primary", round(g.err_p_med_s.median(), 1), "secondary", round(g.err_s_med_s.median(), 1))
    print("median rms (s): primary", round(g.rms_p_s.median(), 1), "common", round(g.rms_com_s.median(), 1), "difference", round(g.rms_dif_s.median(), 1))
    print("median reduced chi2: common", round(g.chi2r_com.median(), 2), "difference", round(g.chi2r_dif.median(), 2))
    print("stars with difference chi2 > 4:", int((g.chi2r_dif > 4).sum()), "; common chi2 > 4:", int((g.chi2r_com > 4).sum()), "; both:", int(((g.chi2r_dif > 4) & (g.chi2r_com > 4)).sum()))
    print("median primary-secondary residual correlation:", round(g.corr_ps.median(), 2), "; anticorrelated (r < -0.3):", int((g.corr_ps < -0.3).sum()), "; correlated (r > 0.3):", int((g.corr_ps > 0.3).sum()))
