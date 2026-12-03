r"""T183 fixed fitter (Claude, 3 Dec 2026, written before any T183 light was opened). Used for BOTH the training fit and the
held-out measurement, so nothing is refit to the prediction (DAYS2-4-LOCK).
  prep(files)            frozen loader (pipeline/detect_v2.load, hard mask), per-sector 2 d running-median detrend
  train(t, f, P_cat)     BLS at P_cat +-0.5%, primary; secondary = deepest box at other phases (needs >= 5 sigma);
                         trapezoid shape per eclipse on the fold; linear ephemeris from per-eclipse centres -> prediction
  measure(t, f, pred, t_lo, t_hi)   per predicted eclipse inside the data: only the centre is fitted (shape fixed), sigma from
                         the fit; coverage < 60% of the eclipse window -> not measured
  python t183_timing.py selftest   synthetic binaries: a correct ephemeris must pass, a 1 h shift and a half-period alias must fail"""
import sys, pathlib
import numpy as np
from scipy.optimize import least_squares
from astropy.timeseries import BoxLeastSquares

R = pathlib.Path("D:/second-sun")
SNR_SEC = 5.0
COVER = 0.6


def trap(t, tc, depth, w14, fin):
    """Trapezoid dip: total width w14 (d), ingress fraction fin of w14 on each side."""
    x = np.abs(t - tc); h = w14 / 2; ti = max(fin, 1e-3) * w14
    y = np.zeros_like(t)
    flat = x <= h - ti; y[flat] = depth
    ramp = (x > h - ti) & (x < h); y[ramp] = depth * (h - x[ramp]) / ti
    return 1.0 - y


def detrend(t, f, mask=None, win=2.0):
    """Running median over win days of out-of-eclipse points, per continuous chunk."""
    use = np.ones_like(t, bool) if mask is None else ~mask
    tr = np.empty_like(f)
    for i in range(len(t)):
        sel = use & (np.abs(t - t[i]) < win / 2)
        tr[i] = np.median(f[sel]) if sel.sum() > 10 else np.nan
    ok = np.isfinite(tr)
    return f / np.where(ok, tr, 1.0), ok


def prep(files):
    sys.path.insert(0, str(R / "pipeline"))
    import detect_v2
    T, F, S = [], [], []
    for p in files:
        t, f, _, info = detect_v2.load(p, info=True)
        o = np.argsort(t); t, f = t[o], f[o]
        T.append(t); F.append(f); S.append(np.full(len(t), int(info["sector"] or -1)))
    return np.concatenate(T), np.concatenate(F), np.concatenate(S)


def _flat(t, f, s, mask=None):
    out, keep = np.empty_like(f), np.zeros_like(t, bool)
    for x in np.unique(s):
        m = s == x
        out[m], keep[m] = detrend(t[m], f[m], None if mask is None else mask[m])
    return out, keep


def _fold_fit(t, f, P, tc0, w0, d0):
    ph = (t - tc0 + P / 2) % P - P / 2
    sel = np.abs(ph) < 2 * w0
    if sel.sum() < 20:
        return None
    r = least_squares(lambda q: trap(ph[sel], q[0], q[1], q[2], q[3]) - f[sel], [0.0, d0, w0, 0.2],
                      bounds=([-w0, 0, w0 / 4, 0.01], [w0, 1, 3 * w0, 0.5]))
    return dict(dt=r.x[0], depth=r.x[1], w14=r.x[2], fin=r.x[3])


def _centre(t, f, tc, shape, noise):
    """Fit only the centre near tc with the fixed shape. Returns (t, sigma_d) or None if coverage is poor."""
    w = shape["w14"]; sel = np.abs(t - tc) < 1.5 * w
    inecl = np.abs(t - tc) < w / 2
    if sel.sum() < 10 or inecl.sum() == 0:
        return None
    cad = np.median(np.diff(t[sel])) if sel.sum() > 1 else 1
    if inecl.sum() < COVER * w / cad:
        return None
    tt, ff = t[sel], f[sel]
    r = least_squares(lambda q: trap(tt, q[0], shape["depth"], w, shape["fin"]) - ff, [tc],
                      bounds=([tc - w / 2], [tc + w / 2]))
    J = r.jac
    cov = noise ** 2 / max(float((J.T @ J).ravel()[0]), 1e-30)
    return float(r.x[0]), float(np.sqrt(cov))


def train(t, f, s, P_cat):
    fl, keep = _flat(t, f, s)
    t1, f1 = t[keep], fl[keep]
    bls = BoxLeastSquares(t1, f1)
    durs = np.array([0.04, 0.08, 0.12, 0.2, 0.3, 0.45, 0.6])
    durs = durs[durs < 0.2 * P_cat]
    res = bls.power(np.linspace(P_cat * 0.995, P_cat * 1.005, 400), durs, objective="snr")
    k = int(np.argmax(res.power)); P, tp, w, dp = res.period[k], res.transit_time[k], res.duration[k], res.depth[k]
    # secondary: deepest box at any other phase
    ph = ((t1 - tp) / P) % 1.0
    grid = np.linspace(0, 1, 400, endpoint=False); hw = w / P / 2
    noise = 1.4826 * np.median(np.abs(f1 - np.median(f1)))
    best = (0, None)
    for g in grid:
        if min(abs(g), abs(1 - g)) < 2 * hw:
            continue
        m = np.abs(((ph - g + 0.5) % 1.0) - 0.5) < hw
        if m.sum() < 5:
            continue
        snr = (1 - np.median(f1[m])) / (noise / np.sqrt(m.sum()))
        if snr > best[0]:
            best = (snr, g)
    if best[1] is None or best[0] < SNR_SEC:
        return None, f"no secondary at >= {SNR_SEC} sigma (best {best[0]:.1f})"
    ts = tp + best[1] * P
    # second pass: mask both eclipses, re-detrend, fit shapes
    msk = (np.abs(((t - tp) / P + 0.5) % 1.0 - 0.5) * P < w) | (np.abs(((t - ts) / P + 0.5) % 1.0 - 0.5) * P < w)
    fl, keep = _flat(t, f, s, msk)
    t2, f2 = t[keep], fl[keep]
    noise = 1.4826 * np.median(np.abs(f2[~msk[keep]] - 1))
    shp = {}
    for lab, tc in (("primary", tp), ("secondary", ts)):
        d0 = max(1 - np.median(f2[np.abs(((t2 - tc) / P + 0.5) % 1.0 - 0.5) * P < w / 4]), 1e-4)
        sh = _fold_fit(t2, f2, P, tc, w, d0)
        if sh is None:
            return None, f"{lab} shape fit failed"
        shp[lab] = sh
    # per-eclipse centres in training, then a linear ephemeris (common P)
    rows = []
    for lab, tc in (("primary", tp + shp["primary"]["dt"]), ("secondary", ts + shp["secondary"]["dt"])):
        for n in range(int(np.floor((t2.min() - tc) / P)) - 1, int(np.ceil((t2.max() - tc) / P)) + 2):
            c = _centre(t2, f2, tc + n * P, shp[lab], noise)
            if c:
                rows.append((lab == "secondary", n, c[0], c[1]))
    if sum(1 for r in rows if not r[0]) < 2 or sum(1 for r in rows if r[0]) < 1:
        return None, "too few training eclipses measured"
    A = np.array([[1 - r[0], r[0], r[1]] for r in rows], float); y = np.array([r[2] for r in rows]); wt = 1 / np.array([r[3] for r in rows])
    sol, *_ = np.linalg.lstsq(A * wt[:, None], y * wt, rcond=None)
    pred = dict(P=float(sol[2]), t_pri=float(sol[0]), t_sec=float(sol[1]), w14_h=float(shp["primary"]["w14"] * 24),
                shape_pri=shp["primary"], shape_sec=shp["secondary"], noise=float(noise), n_train_ecl=len(rows),
                t_train_end=float(t2.max()))
    return pred, ""


def measure(t, f, s, pred):
    P = pred["P"]
    tmp = (np.abs(((t - pred["t_pri"]) / P + 0.5) % 1.0 - 0.5) * P < pred["shape_pri"]["w14"]) | \
          (np.abs(((t - pred["t_sec"]) / P + 0.5) % 1.0 - 0.5) * P < pred["shape_sec"]["w14"])
    fl, keep = _flat(t, f, s, tmp)
    t, f = t[keep], fl[keep]
    meas = []
    for lab, t0, sh in (("primary", pred["t_pri"], pred["shape_pri"]), ("secondary", pred["t_sec"], pred["shape_sec"])):
        for n in range(int(np.floor((t.min() - t0) / P)), int(np.ceil((t.max() - t0) / P)) + 1):
            c = _centre(t, f, t0 + n * P, sh, pred["noise"])
            if c:
                meas.append(dict(label=lab, t=c[0], sigma_h=c[1] * 24, cycle=n))
    return meas


def _fake(P, tp, ecc_phase, w, dp, ds, t, rng, shift=0.0):
    f = trap(((t - tp - shift + P / 2) % P) - P / 2, 0, dp, w, 0.2) * trap(((t - tp - shift - ecc_phase * P + P / 2) % P) - P / 2, 0, ds, w, 0.2)
    return f * (1 + 0.002 * np.sin(t / 3)) + rng.normal(0, 4e-4, len(t))


def selftest():
    sys.path.insert(0, str(R / "research/stage3/t183")); import t183_score as S
    rng = np.random.default_rng(1)
    ok = True
    for P, ecc in ((9.3, 0.5), (17.0, 0.42)):
        tt = np.concatenate([np.arange(a, a + 25, 1 / 48) for a in (1000, 1030, 1700)])
        ss = np.where(tt < 1029, 1, np.where(tt < 1060, 2, 3))
        tr = ss < 3
        truth_tp = 1003.1
        f = _fake(P, truth_tp, ecc, 0.25, 0.02, 0.008, tt, rng)
        pred, why = train(tt[tr], f[tr], ss[tr], P * 1.002)
        assert pred, why
        for name, shift, want in (("correct", 0.0, "pass"), ("1 h shift", 1 / 24, "fail")):
            fh = _fake(P, truth_tp, ecc, 0.25, 0.02, 0.008, tt, rng, shift)
            out = S.timing_trial(pred, measure(tt[~tr], fh[~tr], ss[~tr], pred))
            good = out[0] == want; ok &= good
            print(f"P {P} {name}: {out} {'OK' if good else 'WRONG'}")
        half = dict(pred, P=pred["P"] / 2)
        out = S.timing_trial(pred, measure(tt[~tr], _fake(P, truth_tp, ecc, 0.25, 0.02, 0.008, tt, rng)[~tr], ss[~tr], half))
        print(f"P {P} measured with half-period ephemeris: {out} {'OK' if out[0] == 'fail' else 'WRONG'}"); ok &= out[0] == "fail"
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__" and sys.argv[1:2] == ["selftest"]:
    sys.exit(0 if selftest() else 1)
