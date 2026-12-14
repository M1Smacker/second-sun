"""Build clock-builder clocks on ALL loaded sectors of every design star with a usable catalogue clock (for scoring
builder windows on the saved bench). Claude, 13 Dec 2026. Design stars only. Output: data/clocks/clocks_all.csv"""
import sys, os, pathlib, hashlib
import numpy as np
os.environ.setdefault("NUMBA_NUM_THREADS", "2")
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import pandas as pd
import run_design as R
import clockbuild as C
import clockbuild1 as C1
V1 = os.environ.get('CLOCK_V') == '1'


def one(args):
    tic, lst, c = args
    try:
        files = R.L.pick_files(R.ROOT / "data" / lst / str(tic))
        T, F = [], []
        for s in sorted(files):
            try:
                t, f = R.L.load(files[s][1], files[s][0])
            except Exception:
                continue
            if t is not None and len(t) >= 100:
                T.append(t); F.append(f)
        if not T:
            return dict(tic=tic, list=lst, status="REFUSE", reason="no light", n_sec=0)
        pr = dict(P=c["P"], T0=c["T0"], wp=c["wp"], phs=c["phs"], ws=c["ws"])
        CV = os.environ.get('CLOCK_V')                   # 1, 1b, 1c (T206: v1 + all-years period for local clocks)
        mod = {'1b': 'clockbuild1b', '1c': 'clockbuild1c', '1d': 'clockbuild1d'}.get(CV)
        b = (__import__(mod).build if mod else C1.build)(np.concatenate(T), np.concatenate(F), pr) if (V1 or mod) else C.build(np.concatenate(T), np.concatenate(F), dict(P=c["P"], T0=c["T0"], wp=c["wp"]))
        return dict(tic=tic, list=lst, n_sec=len(T), status=b["status"], reason=b["reason"], P=b["P"], T0=b["T0"], eT0=b["eT0"],
                    eP=b["eP"], wp=b["wp"], ws=b["ws"], phs=b["phs"], n_timed=b["n_timed"], chi2r=b["chi2r"], flags=" | ".join(b["flags"]),
                    prior_offset_h=b.get("prior_offset_h"), cat_P=c["P"], cat_wp=c["wp"], P_global=b.get("P_global"), eP_global=b.get("eP_global"))
    except Exception as e:
        return dict(tic=tic, list=lst, status="ERROR", reason=repr(e)[:200])


if __name__ == "__main__":
    try:
        import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    d = R.stars()
    cats = {c: R.PM.load_catalogue(c, R.ROOT / "targets" / "r1_targets.csv") for c in ("g2", "g3")}
    jobs = [(int(r.tic), r.list, cats[r.list][int(r.tic)]) for r in d.itertuples()
            if int(r.tic) in cats[r.list] and all(np.isfinite(cats[r.list][int(r.tic)][k]) for k in ("P", "T0", "wp"))]
    print("stars", len(jobs), flush=True)
    from multiprocessing import Pool
    with Pool(3) as p:
        rows = list(p.imap(one, jobs))
    df = pd.DataFrame(rows); df.to_csv(R.OUT / os.environ.get("CLOCK_OUT", "clocks_all.csv"), index=False)
    print(df.status.value_counts().to_dict(), flush=True)
