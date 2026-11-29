r"""RS-040 A15 (Claude, 30 Nov 2026, about 3 am; written before any result): the best a LINEAR dip search could do (Test A, node 1.5).

Question it decides: is another linear detector (notch variant, window variant, whitening, Gaussian process) worth building?
Method: an ORACLE matched filter (generalised least squares). For each star-sector the noise covariance is measured on that star's OWN
UNPLANTED light, which no real search can know. The filter uses it on the planted light. For stationary noise this is the best linear
filter for a box dip, so a real version is expected to do worse. It is NOT a limit for non-linear searches, for noise that changes inside
a sector, or for a filter that also uses binary phase, other stars or pixels. Those are outside this test.
Sample: exactly A12's (same 160 design stars, seed 20261118: 90 G2 and 70 G3). Frozen and notch are rescored here on a finer threshold
grid. Their crossing scores and shared-threshold alarms must reproduce A12's, or the summary stops.
Steps, after Petrova's own mask, windows and binning (X.prep, S2.bin10), both arms (flux and 2 - flux):
  1. 5-day biweight, as for the notch. No short window, so the dip is not eaten.
  2. Autocovariance of the binned unplanted light, gap aware, winsorised at 5 MAD, lags up to 8 d, Bartlett taper. Its circulant
     spectrum is floored at 0.2 x the white level (from first differences), so it is a valid covariance. A free constant is added.
  3. K on the valid bins and its inverse. For every start bin and the ten frozen box lengths (at least 80% of the bins present):
     depth SNR = -(s'K^-1 y) / sqrt(s'K^-1 s). This is the exact GLS answer, computed with cumulative sums.
  4. Per box length, centred by the median and scaled by 1.4826 MAD, as for the notch (the alarms are counted on this scale).
Measured as in A12: for each planted crossing, the best score within half a crossing, and the upside-down copy within 0.25 D. Untouched
alarms on both arms.
COMPARISON (fixed now): for each statistic, take the lowest threshold on the grid 4.5 to 12 (steps of 0.1) whose untouched alarms are no
more than frozen's at 7 on BOTH arms. On every planted crossing (best product per crossing, unscored = missed), count the share that is
detected and clean. The whole-star bootstrap has seed 2026113001 and 4,000 draws.
RULE (fixed now, from the overnight plan): if the oracle's share minus the notch's is under +5.0 points (point estimate), no more linear
detectors are tried (STOP). At +5.0 or more, a realistic version that learns its noise from the planted light is worth building. It
would not be a P gain, because P needs the tier checks.
Prediction before running: +2 to +6 points, because most noise is already white at these box lengths after a 5-day detrend (LIKELY).
Run: .venv\Scripts\python.exe -I -B research\stage3\rs040\a15_gls.py --test
     .venv\Scripts\python.exe -I -B -u research\stage3\rs040\a15_gls.py g2 <workers> 90     (then g3 <workers> 70), results in data\rs040
"""
import os
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import collections, glob, json, random, sys
import numpy as np
from scipy.linalg import cho_factor, cho_solve, toeplitz

ROOT = r"D:/second-sun"
F2, R39, OUT = ROOT + "/data/fable/f2", ROOT + "/data/rs039", ROOT + "/data/rs040"
THR = [round(4.5 + 0.1 * i, 1) for i in range(76)]


def covariance(r, v, per_day):
    """Positive-definite autocovariance (lags 0 to n-1) of a regular-grid series r (zero where v is False)."""
    n = len(r)
    m = 2 * n
    num = np.fft.irfft(np.abs(np.fft.rfft(np.where(v, r, 0.0), m)) ** 2, m)[:n]
    den = np.fft.irfft(np.abs(np.fft.rfft(v.astype(float), m)) ** 2, m)[:n]
    acf = np.where(den > 10, num / np.maximum(den, 1), 0.0)
    lag = min(n - 1, int(round(8 * per_day)))
    acf = acf * np.clip(1 - np.arange(n) / lag, 0, None)
    d = np.diff(r)[v[1:] & v[:-1]]
    white = (1.4826 * np.median(np.abs(d - np.median(d)))) ** 2 / 2
    spec = np.fft.rfft(np.concatenate([acf, [0.0], acf[:0:-1]])).real
    spec = np.maximum(spec, 0.2 * white)
    return np.fft.irfft(spec, 2 * n)[:n]


def inverse(acf, idx):
    K = toeplitz(acf)[np.ix_(idx, idx)]
    K += 100 * acf[0]
    return cho_solve(cho_factor(K, lower=True, overwrite_a=True), np.eye(len(idx)), overwrite_b=True)


def gls_scores(y, idx, n, Kinv, C, widths):
    """y on the valid bins idx of an n-bin grid. Returns {w: raw GLS SNR per start bin}, NaN where under 80% of the bins are there."""
    z = np.concatenate([[0.0], np.cumsum(Kinv @ y)])
    pos = np.concatenate([[0], np.cumsum(np.bincount(idx, minlength=n))])   # valid bins before each grid index
    start = np.arange(n)
    out = {}
    for w in widths:
        a, b = pos[start], pos[np.clip(start + w, 0, n)]
        S = C[b, b] - 2 * C[a, b] + C[a, a]
        with np.errstate(all="ignore"):
            s = -(z[b] - z[a]) / np.sqrt(S)
        out[w] = np.where((b - a >= 0.8 * w) & (S > 0), s, np.nan)
    return out


def cum2(Kinv):
    C = np.zeros((len(Kinv) + 1,) * 2)
    np.cumsum(np.cumsum(Kinv, 0), 1, out=C[1:, 1:])
    return C


def scale(s):
    g = np.isfinite(s)
    if g.sum() < 20:
        return np.full(len(s), np.nan)
    m = np.median(s[g])
    return (s - m) / (1.4826 * np.median(np.abs(s[g] - m)))


# ---------------------------------------------------------------- tests on made-up data (no project data)
def selftest():
    rng = np.random.default_rng(1)
    n, per_day = 900, 48
    v = np.ones(n, bool); v[300:360] = False; v[[50, 51, 700]] = False
    idx = np.flatnonzero(v)
    lag = np.arange(n)
    true = 1.0 * (lag == 0) + 2.0 * np.exp(-lag / 30.0)
    Kt = toeplitz(true)
    L = np.linalg.cholesky(Kt)
    # 1. the fast sums equal a direct solve
    Kinv = inverse(true, idx); C = cum2(Kinv)
    y = (L @ rng.standard_normal(n))[idx]
    fast = gls_scores(y, idx, n, Kinv, C, (12,))[12]
    K = Kt[np.ix_(idx, idx)] + 100 * true[0]
    for j in (5, 45, 295, 500, 880):
        s = ((idx >= j) & (idx < j + 12)).astype(float)
        if s.sum() < 0.8 * 12:
            assert not np.isfinite(fast[j]); continue
        x = np.linalg.solve(K, s)
        assert abs(fast[j] + (x @ y) / np.sqrt(s @ x)) < 1e-6, j
    # 2. under the true covariance, pure noise gives unit-variance scores, and a planted dip adds depth x sqrt(s'K^-1 s)
    ys = (L @ rng.standard_normal((n, 400)))[idx]
    j, w = 500, 24
    s = ((idx >= j) & (idx < j + w)).astype(float)
    sc = np.array([gls_scores(ys[:, k], idx, n, Kinv, C, (w,))[w][j] for k in range(400)])
    sp = np.array([gls_scores(ys[:, k] - 1.5 * s, idx, n, Kinv, C, (w,))[w][j] for k in range(400)])
    gain = 1.5 * np.sqrt(s @ Kinv @ s)
    assert abs(sc.std() - 1) < 0.12 and abs(sc.mean()) < 0.2, (sc.mean(), sc.std())
    assert abs((sp - sc).mean() - gain) < 1e-6
    # 3. the GLS filter beats the plain box mean on red noise (a filter with the covariance ignored must lose)
    box = np.array([-(ys[:, k] * s).sum() for k in range(400)])
    box_gain = 1.5 * s.sum() / box.std()
    assert gain > 1.1 * box_gain, (gain, box_gain)
    # 4. the covariance estimated from one long series is positive definite and close to the truth; mutation: no floor fails
    est = covariance(np.where(v, L @ rng.standard_normal(n), 0), v, per_day)
    assert np.linalg.eigvalsh(toeplitz(est)[np.ix_(idx, idx)]).min() > 0
    Ke = inverse(est, idx); Ce = cum2(Ke)
    se = np.array([gls_scores(ys[:, k], idx, n, Ke, Ce, (w,))[w][j] for k in range(200)])
    print(f"GLS gain {gain:.2f} against plain box {box_gain:.2f} on red noise; scores under an estimated covariance have std {se.std():.2f}")
    assert 0.5 < se.std() < 2
    # 5. mirror symmetry: flipping the light flips the score
    f2 = gls_scores(-y, idx, n, Kinv, C, (12,))[12]
    g = np.isfinite(fast)
    assert np.allclose(fast[g], -f2[g])
    print("TEST PASSED (fast sums = direct solve, unit noise, exact dip gain, beats the plain box, positive definite, mirror symmetric)")


# ---------------------------------------------------------------- the real run
X = N = None


def load_modules():
    global X, N
    for p in (F2, R39):
        if p not in sys.path:
            sys.path.insert(0, p)
    import x4_faint as X_
    import a12_window as A12_
    X, N = X_, A12_


def init(camp):
    load_modules()
    X.init(camp)


def binned(t, f):
    S2 = X.G["S2"]
    from wotan import flatten
    ff = flatten(t, f, method="biweight", window_length=5.0)
    ok = np.isfinite(ff)
    tt, ff = t[ok], ff[ok]
    bd = S2.bin_width(tt)
    bt, bf = S2.bin10(tt, ff, bd)
    return tt, ff, bt, bf, bd


def noise_model(t0, f0):
    _, _, bt, bf, bd = binned(t0, f0)
    v = np.isfinite(bf)
    r = np.where(v, bf - np.nanmedian(bf), 0.0)
    mad = 1.4826 * np.median(np.abs(r[v]))
    return covariance(np.clip(r, -5 * mad, 5 * mad) / mad, v, 1 / bd), mad, bd


def scores_all(t, f, model, cache):
    """{stat: {box length: (centres, scores)}} for one arm."""
    S2 = X.G["S2"]
    out = {}
    tt, ff = S2.detrend(t, f); bd = S2.bin_width(tt); bt, bf = S2.bin10(tt, ff, bd)
    out["frozen"] = {h: S2.box_scores(bt, bf, h, bin_d=bd)[:2] for h in S2.DURS_H}
    tt, ff, bt, bf, bd = binned(t, f)
    out["notch"] = {h: N.notch_on(tt, ff, h) for h in S2.DURS_H}
    acf, mad, bd0 = model
    v = np.isfinite(bf); idx = np.flatnonzero(v); n = len(bf)
    if abs(bd - bd0) > 1e-9 or len(idx) < 200:
        out["gls"] = None
        return out
    if n > len(acf):
        acf = np.concatenate([acf, np.zeros(n - len(acf))])
    key = (n, idx.tobytes())
    if key not in cache:
        cache.clear()
        Kinv = inverse(acf[:n], idx)
        cache[key] = (Kinv, cum2(Kinv))
    Kinv, C = cache[key]
    y = (bf[idx] - np.median(bf[idx])) / mad
    w = {h: max(int(round(h * 60 / (bd * 1440))), 1) for h in S2.DURS_H}
    raw = gls_scores(y, idx, n, Kinv, C, set(w.values()))
    out["gls"] = {h: (bt + (w[h] - 1) * bd / 2, scale(raw[w[h]])) for h in S2.DURS_H}
    return out


def best_near(sc, c, half):
    best = None
    for cen, s in (sc or {}).values():
        k = np.isfinite(s) & (np.abs(cen - c) <= half)
        if k.any():
            x = float(np.max(s[k])); best = x if best is None or x > best else best
    return best


def n_events(sc):
    cands = []
    for h, (cen, s) in (sc or {}).items():
        for i in np.flatnonzero(np.nan_to_num(s) >= THR[0]):
            cands.append((s[i], cen[i], h))
    cands.sort(reverse=True)
    ev = []
    for s, c, h in cands:
        if all(abs(c - e[1]) > 0.5 * max(h, e[2]) / 24 + 0.1 for e in ev):
            ev.append((s, c, h))
    return [round(float(e[0]), 4) for e in ev]


def star_job(args):
    star, want = args
    from astropy.io import fits
    out = dict(star=star, rows=[], bg=[], errors=[], no_model=0, gls_skipped=0)
    for p in sorted(glob.glob(f"{ROOT}/data/{X.G['camp']}/{star}/*.fits")):
        try:
            sec = fits.getheader(p, 0).get("SECTOR"); name = os.path.basename(p).lower()
            prod = "QLP" if "qlp" in name else "TESS-SPOC" if "tess-spoc" in name else "SPOC"
            if (prod, sec) not in want:
                continue
            clean = X.prep(star, p, [])
            if clean is None:
                out["no_model"] += 1
                continue
            t0, f0 = clean
            model, cache = noise_model(t0, f0), {}
            r, u = scores_all(t0, f0, model, cache), scores_all(t0, 2 - f0, model, cache)
            dt = np.diff(t0)
            out["gls_skipped"] += r["gls"] is None
            out["bg"].append(dict(prod=prod, sec=sec, days=round(float(dt[dt < 0.1].sum()), 2),
                                  **{f"{s}_{a}": n_events(q[s]) for s in ("frozen", "notch", "gls") for a, q in (("r", r), ("u", u))}))
            for trial, plant in want[(prod, sec)].items():
                tf = X.prep(star, p, plant)
                if tf is None:
                    continue
                r, u = scores_all(*tf, model, cache), scores_all(tf[0], 2 - tf[1], model, cache)
                for c, d, depth in plant:
                    row = dict(trial=trial, c=c, d=d, depth=depth, prod=prod, sec=sec)
                    for s in ("frozen", "notch", "gls"):
                        row[s] = best_near(r[s], c, d / 2)
                        row[s + "_mirror_box"] = best_near(u[s], c, 0.25 * d)
                    out["rows"].append(row)
        except Exception as e:
            out["errors"].append(f"{os.path.basename(p)}: {type(e).__name__}: {str(e)[:120]}")
    return out


def main():
    if "--test" in sys.argv:
        return selftest()
    load_modules()
    camp, workers, nst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(OUT, exist_ok=True)
    depth = {(t["campaign"], t["trial"]): t["depth_ppm"] * 1e-6 for t in json.load(open(X.A006 + "/planet-design.json"))["trials"]}
    jobs = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for l in open(f"{F2}/census-{camp}.jsonl", encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        for x in r["crossings"]:
            if x["kind"] == "P":
                for fr in x["files"]:
                    if fr["st"] == "ok":
                        jobs[r["star"]][fr["prod"], fr["sec"]][x["trial"]].append((x["c"], x["d"], depth[camp, x["trial"]]))
    stars = sorted(jobs); random.Random(20261118).shuffle(stars); stars = stars[:nst]
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
    path = f"{OUT}/a15-{camp}{'-smoke' if limit else ''}.jsonl"
    done = set()
    if os.path.exists(path) and not limit:
        done = {json.loads(l)["star"] for l in open(path, encoding="utf-8") if l.strip()}
    todo = [(s, {k: dict(v) for k, v in jobs[s].items()}) for s in stars[:limit] if s not in done]
    print(camp, "stars", len(todo), "already done", len(done), flush=True)
    import multiprocessing as mp
    with mp.Pool(workers, initializer=init, initargs=(camp,)) as pool, open(path, "w" if limit else "a", encoding="utf-8") as fh:
        for i, res in enumerate(pool.imap_unordered(star_job, todo)):
            fh.write(json.dumps(res) + "\n"); fh.flush()
            print(i, "rows", len(res["rows"]), "sectors", len(res["bg"]), "errors", len(res["errors"]), res["errors"][:1], flush=True)
    print("complete", camp, flush=True)


if __name__ == "__main__":
    main()
