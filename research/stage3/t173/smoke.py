r"""T173 trial of the machinery (Claude, 1 Dec 2026). It prints no score from real light.
  petrova: on 6 design stars OUTSIDE the test sample, is compare.py's light exactly the same as x4_faint.prep's, with and without a made-up planet? Is a
           planet really added, and can one star's result be saved as JSON? Nothing is written to the test folder. It prints yes or no only.
  mono:    (mono-cbp's environment) made-up light through the real worker set-up with 3 workers: 30-minute, 10-minute, 200-second and 2-minute light, with the error rule.
           Clear 1%, 10-hour dips must be found in at least 9 of 10 runs of each kind; pure noise must give no events after the cuts (at most 1 in 10);
           a bump must not be found in more than 2 of 10; all errors must be 0."""
import glob, json, os, pathlib, shutil, sys
if sys.argv[1] == "mono":
    os.environ["NUMBA_NUM_THREADS"] = "1"
    os.environ["MPLBACKEND"] = "Agg"
import numpy as np
sys.path.insert(0, "D:/second-sun/research/stage3/t173")
import compare as C


def petrova():
    import csv
    keep, _, _ = C.sample()
    used = {k[2] for k in keep}
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{C.ROOT}/data/t175/truth-*.json")}      # never printed
    with open(f"{C.ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        free = sorted({int(r["tic"]) for r in csv.DictReader(l for l in f if not l.startswith("#")) if r["list"] == "g2" and r["design_seen"] == "1"} - used - hidden)
    C.init("g2")
    import x4_faint as X
    same = n = added = saved = 0
    for tic in free[:6]:
        for p in sorted(glob.glob(f"{C.ROOT}/data/g2/{tic}/*.fits"))[:6]:
            t0 = C.G["S2"].load(p)[0]
            plant = [(float(np.median(t0)), 0.4, 0.004)]
            for pl in ([], plant):
                a, b = C.masked(tic, p, pl), X.prep(tic, p, pl)
                n += 1
                same += (a is None and b is None) or (a is not None and b is not None and np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))
            x, y = C.masked(tic, p, []), C.masked(tic, p, plant)
            added += x is not None and y is not None and (len(x[0]) != len(y[0]) or not np.array_equal(x[1], y[1]))
    camp, out = C.G["camp"], C.OUT
    C.OUT = pathlib.Path(C.ROOT) / "data" / f"t173-smoke-{os.getpid()}"
    (C.OUT / camp).mkdir(parents=True)
    try:
        r, w = C.prep_star((free[0], {}))
        txt = json.dumps(dict(stars=[r], why=w))
        saved = len(txt) > 100 and all((x["petrova"]["1"] is not None) for x in r["rows"]) and (C.OUT / camp / f"{free[0]}.npz").exists()
    finally:
        shutil.rmtree(C.OUT)
        C.OUT = out
    print(f"light identical to x4_faint.prep: {same} of {n} | light changed by the made-up planet: {added} files of {n // 2} | one star's result saves properly: {bool(saved)}")
    sys.exit(0 if same == n and n >= 30 and added >= 0.5 * n / 2 and saved else 1)


def one(a):
    kind, step, s, sd, what = a
    r = np.random.default_rng([1731, int(step * 100), s])
    t = 2000 + np.arange(0, 26, step / 1440)
    t = t[(t < 2012.4) | (t > 2013.4)]
    c = 2000 + (6 if s % 2 else 19)
    f = 1 + r.normal(0, sd, len(t)) + (0 if what == "noise" else (1 if what == "bump" else -1) * 0.01 * (np.abs(t - c) < 5 / 24))
    err = C.err_rule(f)
    try:
        ev, bad = C.mono_events(t, f, err)
    except Exception as e:
        return kind, what, None, 0, err / sd, f"{type(e).__name__}: {str(e)[:80]}"
    return kind, what, any(abs(e[0] - c) <= C.tol(10 / 24) for e in ev), sum(C.cut_main(e) and e[2] >= 5 for e in ev), err / sd, bad and "event without a time"


def mono():
    import multiprocessing as mp
    tmp = pathlib.Path(C.ROOT) / "data" / f"t173-smoke-mono-{os.getpid()}"
    tmp.mkdir()
    kinds = [("30 min", 30), ("10 min", 10), ("200 s", 200 / 60), ("2 min", 2)]
    todo = [(k, st, s, 1e-3 * (30 / st) ** .5, w) for k, st in kinds for w in ("dip", "bump", "noise") for s in range(10)]
    ok = True
    try:
        with mp.Pool(3, initializer=C.mono_init, initargs=(str(tmp),)) as pool:
            R = pool.map(one, todo, chunksize=1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    errs = [x[5] for x in R if x[5]]
    for k, _ in kinds:
        g = lambda w: [x for x in R if x[0] == k and x[1] == w]
        dip, bump, noise = sum(x[2] is True for x in g("dip")), sum(x[2] is True for x in g("bump")), sum(x[3] for x in g("noise"))
        e = np.median([x[4] for x in R if x[0] == k])
        good = dip >= 9 and bump <= 2 and noise <= 1 and abs(e - 1) < 0.05
        ok &= good
        print("pass" if good else "FAIL", f"| {k}: dips {dip} of 10, bumps {bump} of 10, kept noise events {noise} in 10, error rule / true noise {e:.3f}")
    print("errors:", errs[:3] or "none", "| temp folder removed:", not tmp.exists())
    sys.exit(0 if ok and not errs else 1)


if __name__ == "__main__":
    {"petrova": petrova, "mono": mono}[sys.argv[1]]()
