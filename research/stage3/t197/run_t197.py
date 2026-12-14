"""Run the T197 finder on the design stars' own light (design_seen == 1 only; Fence B never read). Claude, 13 Dec 2026.
Output: data/t197/secondary.csv. Light is binned to 10 min (secondaries last hours). Read only.
Usage: python run_t197.py [--workers 3] [--limit N]"""
import sys, pathlib, argparse, csv, os, glob, re
import numpy as np
os.environ.setdefault("NUMBA_NUM_THREADS", "2")
ROOT = pathlib.Path(r"D:\second-sun")
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pandas as pd
import petrova_mask as PM      # frozen module, imported read-only for load_catalogue and windows
import secfind as S

OUT = ROOT / "data" / "t197"
FENCED = {1883519478}


def design():
    t = pd.read_csv(ROOT / "targets" / "r1_targets.csv", comment="#")
    if os.environ.get("T197_LIST") == "g1":      # G1 is closed and vetted (G1-AMENDMENT-2026-12-10): out-of-sample check only
        t = t[(t.list == "g1") & ~t.tic.isin(FENCED | {299096355, 158316612, 170348142, 164457525, 170344769, 122446960})]   # known CB hosts left out
        return t.drop_duplicates(["tic", "list"])
    t = t[(t.design_seen == 1) & t.list.isin(["g2", "g3"]) & ~t.tic.isin(FENCED)]
    return t.drop_duplicates(["tic", "list"])


def pick_files(folder):
    """One file per sector: SPOC 2-min > TESS-SPOC > QLP."""
    best = {}
    for p in glob.glob(str(folder / "*.fits")):
        n = os.path.basename(p)
        m = re.search(r"-s(\d{4})-", n) or re.search(r"_s(\d{4})-", n) or re.search(r"-s(\d{4})_", n)
        if not m:
            continue
        sec = int(m.group(1))
        rank = 0 if n.startswith("tess") and n.endswith("_lc.fits") else (1 if "tess-spoc" in n else (2 if "qlp" in n else 9))
        if rank < 9 and (sec not in best or rank < best[sec][0]):
            best[sec] = (rank, p)
    return best


QLP_BAD = re.compile(r"hlsp_qlp_tess_ffi_s0*(99|10[0-4])-\d+_tess_v01_llc", re.I)   # FIX 119: barycentric timing error, MAST says S99 to S104 v01


def refuse_qlp_v01(path):
    """FIX 119 guard (14 Dec 2026), OFF unless CLOCK_REFUSE_QLP119=1 (Census clock runs): QLP v01 files of S99 to S104 carry wrong times."""
    return os.environ.get("CLOCK_REFUSE_QLP119") == "1" and bool(QLP_BAD.search(os.path.basename(str(path))))


def load(path, rank):
    if refuse_qlp_v01(path):
        return None, None
    from astropy.io import fits
    with fits.open(path, memmap=False) as h:
        d = h[1].data
        t = np.asarray(d["TIME"], float)
        col = "PDCSAP_FLUX" if rank < 2 else ("SAP_FLUX" if "SAP_FLUX" in d.names else "KSPSAP_FLUX")
        f = np.asarray(d[col], float)
        q = np.asarray(d["QUALITY"]) if "QUALITY" in d.names else np.zeros(len(t), int)
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    t, f = t[ok], f[ok]
    if len(t) < 50:
        return None, None
    f = f / np.median(f)
    if np.median(np.diff(t)) * 1440 >= 5:     # FIX 126 (14 Dec 2026): 10- and 30-min FFI light is kept as is; binning it
        return t, f                            # with n >= 2 per 10-min bin dropped every pre-S56 FFI sector
    edges = np.arange(t.min(), t.max() + 10 / 1440, 10 / 1440)          # 10-min bins
    idx = np.digitize(t, edges)
    df = pd.DataFrame(dict(i=idx, t=t, f=f)).groupby("i").agg(t=("t", "mean"), f=("f", "mean"), n=("f", "size"))
    df = df[df.n >= 2]
    return df.t.values, df.f.values


def one(args):
    tic, lst, c = args
    folder = ROOT / "data" / lst / str(tic)
    files = pick_files(folder)
    T, F, used = [], [], []
    for sec, (rank, p) in sorted(files.items()):
        if refuse_qlp_v01(p):                        # FIX 119, counted
            used.append(f"s{sec}:QLP119"); continue
        try:
            t, f = load(p, rank)
        except Exception as e:                       # counted, never silent
            used.append(f"s{sec}:ERR")
            continue
        if t is not None:
            T.append(t); F.append(f); used.append(f"s{sec}:{rank}")
    row = dict(tic=tic, list=lst, P=c["P"], wp_d=c["wp"], cat_sec=bool(np.isfinite(c["phs"]) and np.isfinite(c["ws"])),
               cat_phs=c["phs"], sectors=len(T), used=" ".join(used))
    if not T:
        row.update(found=False, reason="no light"); return row
    t = np.concatenate(T); f = np.concatenate(F)
    old, _ = PM.windows(t, c)
    r = S.find(t, f, c, old)
    row.update({k: r.get(k) for k in ("found", "phs", "ws", "z", "ncyc", "depth", "reason")})
    new = S.extra_windows(t, c, r) & ~old
    row["frac_new_masked"] = float(new.mean())
    return row


def main():
    a = argparse.ArgumentParser(); a.add_argument("--workers", type=int, default=3); a.add_argument("--limit", type=int, default=0)
    o = a.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    d = design()
    cats = {c: PM.load_catalogue(c, ROOT / "targets" / "r1_targets.csv") for c in ("g1", "g2", "g3")}
    jobs = [(int(r.tic), r.list, cats[r.list][int(r.tic)]) for r in d.itertuples() if int(r.tic) in cats[r.list]]
    nocat = len(d) - len(jobs)
    if o.limit:
        jobs = jobs[:o.limit]
    print(f"design stars {len(d)}, with catalogue clock {len(jobs) if not o.limit else 'limited'}, no clock {nocat}", flush=True)
    from multiprocessing import Pool
    rows = []
    with Pool(o.workers) as pool:
        for i, row in enumerate(pool.imap_unordered(one, jobs), 1):
            rows.append(row)
            if i % 25 == 0:
                print(f"{i}/{len(jobs)} done, found so far {sum(bool(r.get('found')) for r in rows)}", flush=True)
                pd.DataFrame(rows).to_csv(OUT / (os.environ.get("T197_OUT", "secondary.csv") + ".partial"), index=False)
    pd.DataFrame(rows).to_csv(OUT / os.environ.get("T197_OUT", "secondary.csv"), index=False)
    print(f"DONE {len(rows)} stars, found {sum(bool(r.get('found')) for r in rows)}", flush=True)


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass
    main()
