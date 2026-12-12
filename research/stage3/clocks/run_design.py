"""Clock builder v0 design test (PREREG.md). Claude, 13 Dec 2026. Design stars only; Fence B never read.
Output: data/clocks/design.csv. Usage: python run_design.py [--workers 3] [--limit N]"""
import sys, os, pathlib, argparse, hashlib
import numpy as np
os.environ.setdefault("NUMBA_NUM_THREADS", "2")
ROOT = pathlib.Path(r"D:\second-sun")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "research/stage3/t197"))
import pandas as pd
import petrova_mask as PM            # frozen, read-only use (catalogue and windows)
import clockbuild as C
import clockbuild1 as C1
V1 = os.environ.get('CLOCK_V') == '1'
import run_t197 as L                 # loaders (pick_files, load)

OUT = ROOT / "data" / "clocks"
FENCED = {1883519478}


def stars():
    t = pd.read_csv(ROOT / "targets" / "r1_targets.csv", comment="#")
    t = t[(t.design_seen == 1) & t.list.isin(["g2", "g3"]) & ~t.tic.isin(FENCED)].drop_duplicates(["tic", "list"])
    return t


def measure_heldout(t, f, clock, w):
    """Time held-out primaries around the given clock (window max(w/2, 2 h))."""
    r = C._flatten(np.asarray(t), np.asarray(f)) - 1
    ok = np.isfinite(r)
    rows, _ = C.time_eclipses(t[ok], r[ok], clock["P"], clock["T0"], w, max(w / 2, 2 / 24))
    return rows


def check(clock, rows):
    """Median prediction error (d), its pass flag and inside-window fraction for one clock against measured held-out primaries."""
    if clock is None or not rows:
        return dict(err_min=np.nan, passed=False, inside=np.nan)
    P, T0 = clock["P"], clock["T0"]
    eT0 = clock["eT0"] if np.isfinite(clock.get("eT0", np.nan)) else 0.0
    eP = clock["eP"] if np.isfinite(clock.get("eP", np.nan)) else 0.0
    errs, pas, ins = [], [], []
    for (_, tm, em, _, _) in rows:
        k = np.round((tm - T0) / P); pred = T0 + k * P
        sp = np.hypot(eT0, k * eP)
        e = pred - tm
        errs.append(e)
        pas.append(abs(e) <= max(3 * np.hypot(sp, em), 15 / 1440))
        half = PM.PADF * clock["wp"] / 2 + 3 * sp
        ins.append(abs(e) <= half)
    i = int(np.argsort(np.abs(errs))[len(errs) // 2])
    return dict(err_min=float(errs[i] * 1440), passed=bool(pas[i]), inside=float(np.mean(ins)))


def one(args):
    try:
        return _one(args)
    except Exception as e:                 # counted in the result, never silent
        return dict(tic=args[0], list=args[1], P=args[2]["P"], eligible=None, status="ERROR", reason=repr(e)[:200])


def _one(args):
    tic, lst, c = args
    files = L.pick_files(ROOT / "data" / lst / str(tic))
    secs = sorted(files)
    row = dict(tic=tic, list=lst, P=c["P"], wp_h=c["wp"] * 24, n_sec=len(secs))
    data = {}
    for s in secs:
        try:
            t, f = L.load(files[s][1], files[s][0])
        except Exception:
            continue
        if t is not None and len(t) >= 100:
            data[s] = (t, f)
    secs = sorted(data)
    row["n_sec_loaded"] = len(secs)
    if len(secs) < 3 or data[secs[-1]][0].min() - data[secs[0]][0].max() < 300:
        row.update(eligible=False); return row
    row["eligible"] = True
    ho = secs[-1]
    t = np.concatenate([data[s][0] for s in secs[:-1]]); f = np.concatenate([data[s][1] for s in secs[:-1]])
    b = (C1.build(t, f, dict(P=c["P"], T0=c["T0"], wp=c["wp"], phs=c["phs"], ws=c["ws"])) if V1
         else C.build(t, f, dict(P=c["P"], T0=c["T0"], wp=c["wp"])))
    row.update(status=b["status"], reason=b["reason"], n_timed=b["n_timed"], span_cyc=b["span_cyc"], chi2r=b["chi2r"],
               flags=" | ".join(b["flags"]), P_new=b["P"], eP_new=b["eP"], eT0_new_min=b["eT0"] * 1440 if np.isfinite(b["eT0"]) else np.nan,
               wp_new_h=b["wp"] * 24, phs_new=b["phs"], prior_offset_h=b.get("prior_offset_h"), heldout_sector=ho)
    th, fh = data[ho]
    ref = b if b["status"] == "OK" else c
    rows = measure_heldout(th, fh, ref, c["wp"])
    row["heldout_timed"] = len(rows)
    for name, clk in (("new", b if b["status"] == "OK" else None), ("cat", c)):
        r = check(clk, rows)
        row.update({f"{name}_{k}": v for k, v in r.items()})
    return row


def main():
    a = argparse.ArgumentParser(); a.add_argument("--workers", type=int, default=3); a.add_argument("--limit", type=int, default=0)
    o = a.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    d = stars()
    cats = {c: PM.load_catalogue(c, ROOT / "targets" / "r1_targets.csv") for c in ("g2", "g3")}
    jobs = []
    for r in d.itertuples():
        c = cats[r.list].get(int(r.tic))
        if c and np.isfinite(c["P"]) and np.isfinite(c["T0"]) and np.isfinite(c["wp"]) and 0.5 <= c["P"] <= 40:
            jobs.append((int(r.tic), r.list, c))
    jobs.sort(key=lambda j: hashlib.sha256(str(j[0]).encode()).hexdigest())
    if os.environ.get("CLOCK_SET"):
        keep = set(int(x) for x in open(os.environ["CLOCK_SET"]).read().split())
        jobs = [j for j in jobs if j[0] in keep]
    if o.limit:
        jobs = jobs[:o.limit]
    print(f"design stars {len(d)}, with usable catalogue clock {len(jobs)}", flush=True)
    from multiprocessing import Pool
    rows = []
    with Pool(o.workers) as pool:
        for i, row in enumerate(pool.imap(one, jobs), 1):        # imap keeps the preregistered order
            rows.append(row)
            if i % 25 == 0:
                pd.DataFrame(rows).to_csv(OUT / "design.csv.partial", index=False)
                print(f"{i}/{len(jobs)}", flush=True)
    pd.DataFrame(rows).to_csv(OUT / os.environ.get("CLOCK_OUT", "design.csv"), index=False)
    print(f"DONE {len(rows)}", flush=True)


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass
    main()
