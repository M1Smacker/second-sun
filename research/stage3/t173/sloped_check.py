r"""T173 sloped-bump check (Claude, 1 Dec 2026). A NEW check with its own name. The smoke check of 4:38 pm stays FAILED.
Why it exists: smoke.py used sharp-edged bumps and no cuts. The planted planets have sloped edges and the real run uses cuts (bump_why.py). This check copies the real run.
Its rules are committed before it runs. It runs once. Made-up light only, offline, through compare.py's real worker set-up.

LIGHT: four kinds (30-minute, 10-minute, 200-second, 2-minute), 26 days with a 1-day gap, random noise of 1,000 ppm per 30 minutes, 40 new seeds (not used before).
  Every event is 10 hours long, with compare.py's planet edges (sloped over a tenth of its length). Its middle is random, at least 2.5 days from each edge and gap.
  Each seed: the same noise with nothing added, a 10,000 ppm dip, a 10,000 ppm bump, a 3,000 ppm bump, and a SHARP 10,000 ppm bump (the old failure, reported only).
  The flux error comes from the light with nothing added, as in the real run.
COUNTED as in compare.found: an event within tol(length) of the middle, and none there in the same light with nothing added.
  'cuts' = the real run's cut_main and the strength limit LOW = 0, the strictest choice: the real equal-alarm limit can only remove more events.
  'no cuts' = every saved event.
PASS RULES, for EACH kind of light (all must hold, otherwise T173 stops until the cause is found):
  1 sloped bumps count with cuts in at most 4 of 40, at 10,000 ppm and at 3,000 ppm (10%, the real test's own limit);
  2 the 10,000 ppm dip counts with no cuts in at least 36 of 40, AND with cuts in at least 20 of 40 (so rule 1 cannot pass just because the cuts remove everything);
  3 noise alone: at most 4 events in 40 light curves with cuts and strength 5 or more;
  4 the error rule is within 5% of the true noise (middle of the 40 seeds);
  5 no errors, and no event without a time or strength.
REPORTED, NO RULE: bumps with no cuts, the sharp bump both ways, noise events near the middle (chance), and the strongest bump event that passes the cuts.
This checks the machinery only. The real test keeps its own 10% limit on planted bumps, on real light. The rules above are never loosened after the run.
Run: data\mono-cbp-venv\Scripts\python.exe -I -B -u research\stage3\t173\sloped_check.py"""
import os, pathlib, shutil, sys
os.environ["NUMBA_NUM_THREADS"] = "1"                   # before the libraries load, also in worker processes
os.environ["MPLBACKEND"] = "Agg"
import numpy as np
sys.path.insert(0, "D:/second-sun/research/stage3/t173")
import compare as C

N, LOW, LEN = 40, 0.0, 10 / 24
KINDS = [("30 min", 30), ("10 min", 10), ("200 s", 200 / 60), ("2 min", 2)]
WHAT = {"dip": (-0.01, True), "bump 10,000": (0.01, True), "bump 3,000": (0.003, True), "sharp bump 10,000": (0.01, False)}


def made_up(step, s):
    r = np.random.default_rng([20261201, 1738, int(step * 100), s])
    t = 2000 + np.arange(0, 26, step / 1440)
    t = t[(t < 2012.4) | (t > 2013.4)]
    c = 2000 + (r.uniform(2.5, 9.9) if s % 2 else r.uniform(15.9, 23.5))
    sd = 1e-3 * (30 / step) ** .5
    return t, 1 + r.normal(0, sd, len(t)), c, sd


def shape(t, c, sloped):
    x = np.abs(t - c)
    return np.clip((LEN / 2 - x) / (.1 * LEN), 0, 1) if sloped else (x < LEN / 2) * 1.0


def counts(ev, base, c, cut, limit):
    near = lambda es: any(abs(e[0] - c) <= C.tol(LEN) and e[2] >= limit and cut(e) for e in es)
    return near(ev) and not near(base)


def one(a):
    kind, step, s = a
    t, f0, c, sd = made_up(step, s)
    err = C.err_rule(f0)
    out, bad, problems = {}, 0, []
    try:
        base, b = C.mono_events(t, f0, err)
        bad += b
        for w, (amp, sloped) in WHAT.items():
            ev, b = C.mono_events(t, f0 + amp * shape(t, c, sloped), err)
            bad += b
            near = [e[2] for e in ev if abs(e[0] - c) <= C.tol(LEN) and C.cut_main(e)]
            out[w] = (counts(ev, base, c, C.cut_main, LOW), counts(ev, base, c, C.cut_none, -np.inf), max(near, default=None))
        noise = sum(C.cut_main(e) and e[2] >= 5 for e in base)
        chance = any(abs(e[0] - c) <= C.tol(LEN) for e in base)
    except Exception as e:
        problems.append(f"{type(e).__name__}: {str(e)[:80]}")
        noise, chance = 0, False
    return dict(kind=kind, out=out, noise=noise, chance=chance, err=err / sd, bad=bad, problems=problems)


def main():
    import multiprocessing as mp
    tmp = pathlib.Path(C.ROOT) / "data" / f"t173-sloped-{os.getpid()}"
    tmp.mkdir()
    todo = [(k, st, s) for k, st in KINDS for s in range(N)]
    R = []
    try:
        with mp.Pool(6, initializer=C.mono_init, initargs=(str(tmp),)) as pool:
            for x in pool.imap_unordered(one, todo, chunksize=1):
                R.append(x)
                if len(R) % 20 == 0:
                    print("done", len(R), "of", len(todo), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    problems = [p for x in R for p in x["problems"]]
    bad = sum(x["bad"] for x in R)
    ok = not problems and not bad and len(R) == len(todo)
    for k, _ in KINDS:
        rows = [x for x in R if x["kind"] == k]
        n = lambda w, i: sum(bool(x["out"][w][i]) for x in rows if w in x["out"])
        noise, e = sum(x["noise"] for x in rows), float(np.median([x["err"] for x in rows]))
        rules = [("1 sloped bumps, cuts", max(n("bump 10,000", 0), n("bump 3,000", 0)) <= 4, f"{n('bump 10,000', 0)} and {n('bump 3,000', 0)} of {N}"),
                 ("2 clear dip, no cuts then cuts", n("dip", 1) >= 36 and n("dip", 0) >= 20, f"{n('dip', 1)} and {n('dip', 0)} of {N}"),
                 ("3 noise events, cuts, strength 5+", noise <= 4, str(noise)), ("4 error rule / true noise", abs(e - 1) < 0.05, f"{e:.3f}")]
        for name, good, v in rules:
            ok &= good
            print("pass" if good else "FAIL", f"| {k} | {name} | {v}")
        top = [x["out"][w][2] for x in rows for w in ("bump 10,000", "bump 3,000") if w in x["out"] and x["out"][w][2] is not None]
        print(f"     | {k} | reported: sloped bumps with no cuts {n('bump 10,000', 1)} and {n('bump 3,000', 1)}; sharp bump, cuts then no cuts {n('sharp bump 10,000', 0)} and "
              f"{n('sharp bump 10,000', 1)}; chance {sum(x['chance'] for x in rows)}; strongest sloped-bump event that passes the cuts {max(top, default=None)}")
    print("pass" if not problems and not bad and len(R) == len(todo) else "FAIL", "| 5 problems:", problems[:3] or "none", "| events without a time or strength:", bad)
    print("VERDICT:", "PASS" if ok else "FAIL: T173 stops until the cause is found")


if __name__ == "__main__":
    main()
