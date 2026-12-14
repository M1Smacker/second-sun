"""Fresh 30-star clock test (PREREG-fresh.md). Modes: fetch-train | predict | fetch-heldout | measure. Claude, 14 Dec 2026."""
import sys, os, pathlib, shutil, hashlib, glob, socket
socket.setdefaulttimeout(120)      # 7:07 pm: a MAST socket hung another fetch for 15 min
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/clocks"), str(ROOT / "research/stage3/t197"), str(ROOT / "pipeline")]
import petrova_mask as PM, clockbuild as C, clockbuild1 as C1, run_t197 as L
V1C = os.environ.get("CLOCK_V") == "1c"      # T206 fresh test 3: predict with clockbuild1c (local phase + all-years period); v1 columns kept beside it
if V1C:
    import clockbuild1c as C1C
FRESH = os.environ.get("FRESH", "fresh"); F = ROOT / "data/clocks" / FRESH; LC = F / "lc"; sel = pd.read_csv(F / "selection.csv")
AUTH = ("SPOC", "TESS-SPOC", "QLP")


def fetch(heldout):
    import lightkurve as lk
    log = []
    for r in sel.itertuples():
        secs = [int(s) for s in str(r.sectors).split()]
        want = [r.heldout] if heldout else [s for s in secs if s != r.heldout]
        d = LC / str(r.tic); d.mkdir(parents=True, exist_ok=True)
        for s in want:
            if any(f"{s:04d}" in p for p in os.listdir(d)):
                continue
            try:
                res = lk.search_lightcurve(f"TIC {r.tic}", sector=s)
                got = False
                for a in AUTH:
                    m = [i for i in range(len(res)) if res.table["author"][i] == a and (a != "SPOC" or res.table["exptime"][i] == 120)]
                    if m:
                        lc = res[m[0]].download(download_dir=str(F / "_cache"))
                        src = lc.meta.get("FILENAME") or glob.glob(str(F / "_cache" / "**" / f"*{r.tic}*s{s:04d}*.fits"), recursive=True)[0]
                        shutil.copy(src, d / os.path.basename(src)); log.append((r.tic, s, a, os.path.getsize(d / os.path.basename(src)))); got = True; break
                if not got:
                    log.append((r.tic, s, "none", 0))
            except Exception as e:
                log.append((r.tic, s, "ERROR " + repr(e)[:80], 0))
        print(r.tic, "done", flush=True)
    pd.DataFrame(log, columns=["tic", "sector", "product", "bytes"]).to_csv(F / ("fetch_heldout.csv" if heldout else "fetch_train.csv"), index=False)


def load(tic, only=None, exclude=None):
    files = L.pick_files(LC / str(tic)); T, Fl = [], []
    for s in sorted(files):
        if (only is not None and s != only) or (exclude is not None and s == exclude):
            continue
        try:
            t, f = L.load(files[s][1], files[s][0])
        except Exception:
            continue
        if t is not None and len(t) >= 100:
            T.append(t); Fl.append(f)
    if not T:
        return None, None
    t = np.concatenate(T); f = np.concatenate(Fl); o = np.argsort(t); return t[o], f[o]


def predict():
    import lightkurve as lk
    rows = []
    for r in sel.itertuples():
        cat = dict(P=r.P, T0=r.T0, wp=r.dur_h / 24, eT0=0.0, eP=0.0, phs=np.nan, ws=np.nan)
        t, f = load(r.tic, exclude=r.heldout)
        b = (C1C if V1C else C1).build(t, f, dict(P=r.P, T0=r.T0, wp=r.dur_h / 24, phs=np.nan, ws=np.nan)) if t is not None else dict(status="REFUSE", reason="no training light")
        use = b if b.get("status") == "OK" else cat
        res = lk.search_lightcurve(f"TIC {r.tic}", sector=int(r.heldout)); tab = res.table
        t0, t1 = float(np.min(tab["t_min"])) - 56999.5, float(np.max(tab["t_max"])) - 56999.5  # lightkurve t_min/t_max are MJD; BTJD = MJD + 2400000.5 - 2457000 (checked 14 Dec: Sector 14 t_min 58682.85 -> BTJD 1683.35)
        eT0 = use["eT0"] if np.isfinite(use.get("eT0", np.nan)) else 0.0; eP = use["eP"] if np.isfinite(use.get("eP", np.nan)) else 0.0
        for n in range(int(np.ceil((t0 - use["T0"]) / use["P"])), int(np.floor((t1 - use["T0"]) / use["P"])) + 1):
            half = PM.PADF * use["wp"] / 2 + 3 * np.hypot(eT0, n * eP); pv1, hv1 = use["T0"] + n * use["P"], half
            if V1C and use is b and "P_global" in b:
                ePg = b["eP_global"] if np.isfinite(b["eP_global"]) else 0.0
                half = PM.PADF * use["wp"] / 2 + 3 * np.hypot(eT0, n * ePg)
            rows.append(dict(tic=r.tic, heldout=r.heldout, clock="builder" if use is b else "catalogue", status=b.get("status"), reason=b.get("reason"),
                             n=n, pred=(C1C.predict(use, n) if (V1C and use is b) else use["T0"] + n * use["P"]), half=half, pred_v1=pv1, half_v1=hv1, local="P_global" in use, wp=use["wp"], P=use["P"], T0=use["T0"],
                             cat_pred=r.T0 + round((use["T0"] + n * use["P"] - r.T0) / r.P) * r.P, cat_half=PM.PADF * cat["wp"] / 2, cat_wp=cat["wp"]))
        print(r.tic, b.get("status"), flush=True)
    p = pd.DataFrame(rows); p.to_csv(F / "predictions.csv", index=False)
    h = hashlib.sha256(open(F / "predictions.csv", "rb").read()).hexdigest()
    open(ROOT / f"research/stage3/clocks/PREDICTIONS-HASH{'' if FRESH == 'fresh' else '-' + FRESH}.txt", "w").write(f"sha256 of data/clocks/{FRESH}/predictions.csv: {h}\n"); print("hash", h)


def measure():
    p = pd.read_csv(F / "predictions.csv"); out = []
    assert hashlib.sha256(open(F / "predictions.csv", "rb").read()).hexdigest() in open(ROOT / f"research/stage3/clocks/PREDICTIONS-HASH{'' if FRESH == 'fresh' else '-' + FRESH}.txt").read()
    for tic, g in p.groupby("tic"):
        t, f = load(tic, only=int(g.heldout.iloc[0])); row = dict(tic=tic, clock=g.clock.iloc[0], status=g.status.iloc[0])
        if t is None:
            out.append({**row, "result": "UNTESTABLE", "why": "no held-out light"}); continue
        r = C._flatten(t, f) - 1; ok = np.isfinite(r); g0 = g.iloc[0]
        ecl, _ = C.time_eclipses(t[ok], r[ok], g0.P, g0.T0, g0.wp, max(g0.wp / 2, 2 / 24))
        if not ecl:
            out.append({**row, "result": "UNTESTABLE", "why": "no primary timed"}); continue
        meas = {int(e[0]): e[1] for e in ecl}; d = []
        for q in g.itertuples():
            if q.n in meas:
                d.append((meas[q.n] - q.pred, q.half, q.wp, meas[q.n] - q.cat_pred, q.cat_half, q.cat_wp,
                          meas[q.n] - getattr(q, "pred_v1", q.pred), getattr(q, "half_v1", q.half)))
        if not d:
            out.append({**row, "result": "UNTESTABLE", "why": "timed eclipses not at predicted cycles"}); continue
        d = np.array(d); i = int(np.argsort(np.abs(d[:, 0]))[len(d) // 2]); j = int(np.argsort(np.abs(d[:, 3]))[len(d) // 2])
        out.append({**row, "result": "PASS" if abs(d[i, 0]) + d[i, 2] / 2 <= d[i, 1] else "FAIL", "err_min": d[i, 0] * 1440, "half_min": d[i, 1] * 1440,
                    "centre_inside": abs(d[i, 0]) <= d[i, 1], "cat_err_min": d[j, 3] * 1440, "cat_pass": abs(d[j, 3]) + d[j, 5] / 2 <= d[j, 4], "n_eclipses": len(d),
                    "v1_err_min": d[int(np.argsort(np.abs(d[:, 6]))[len(d) // 2]), 6] * 1440, "v1_half_min": d[i, 7] * 1440, "local": bool(g.local.iloc[0]) if "local" in g else False})
    o = pd.DataFrame(out); o.to_csv(F / "fresh_result.csv", index=False)
    te = o[o.result != "UNTESTABLE"]; k = int((te.result == "PASS").sum()); n = len(te)
    print(f"testable {n}, PASS {k}, gate {'PASSED' if k >= np.ceil(0.9 * n) else 'FAILED'} (needs {int(np.ceil(0.9*n))}); catalogue clock would pass {int(te.cat_pass.astype(str).eq("True").sum())}; untestable {len(o)-n}")
    print(f"median |error| builder-or-fallback {te.err_min.abs().median():.1f} min, catalogue {te.cat_err_min.abs().median():.1f} min; centre inside {int(te.centre_inside.astype(bool).sum())}/{n}")
    print(o.drop(columns=["tic"]).round(1).to_string(index=False))


if __name__ == "__main__":
    {"fetch-train": lambda: fetch(False), "fetch-heldout": lambda: fetch(True), "predict": predict, "measure": measure}[sys.argv[1]]()
