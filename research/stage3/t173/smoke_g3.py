r"""T173: smoke.py's Petrova check used G2 only. The same check for G3, on design stars OUTSIDE the sample. Prints yes or no counts, no scores. Writes only to a temp folder, then removes it."""
import csv, glob, json, os, pathlib, shutil, sys
import numpy as np
sys.path.insert(0, "D:/second-sun/research/stage3/t173")
import compare as C

if __name__ == "__main__":
    keep, _, _ = C.sample()
    used = {k[2] for k in keep} | {int(json.load(open(p))["star"]) for p in glob.glob(f"{C.ROOT}/data/t175/truth-*.json")}     # never printed
    with open(f"{C.ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        free = sorted({int(r["tic"]) for r in csv.DictReader(l for l in f if not l.startswith("#")) if r["list"] == "g3" and r["design_seen"] == "1"} - used)
    C.init("g3")
    import x4_faint as X
    same = n = added = 0
    for tic in free[:6]:
        for p in sorted(glob.glob(f"{C.ROOT}/data/g3/{tic}/*.fits"))[:6]:
            t0 = C.G["S2"].load(p)[0]
            res = {}
            for lab, pl in (("no", []), ("yes", [(float(np.median(t0)), 0.4, 0.004)])):
                a, b = C.masked(tic, p, pl), X.prep(tic, p, pl)
                n += 1
                same += (a is None and b is None) or (a is not None and b is not None and np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))
                res[lab] = a
            x, y = res["no"], res["yes"]
            added += x is not None and y is not None and (len(x[0]) != len(y[0]) or not np.array_equal(x[1], y[1]))
    C.OUT = pathlib.Path(C.ROOT) / "data" / f"t173-smoke-{os.getpid()}"
    (C.OUT / "g3").mkdir(parents=True)
    try:
        r, w = C.prep_star((free[0], {}))
        saved = len(r["rows"]) > 0 and len(json.dumps(dict(stars=[r], why=w))) > 100 and (C.OUT / "g3" / f"{free[0]}.npz").exists()
    finally:
        shutil.rmtree(C.OUT)
    ok = same == n and n >= 20 and added > 0 and saved
    print("pass" if ok else "FAIL", f"| G3 light identical to x4_faint.prep: {same} of {n} | made-up planet changed {added} of {n // 2} files | one star saved: {saved} | problems in that star: {sum(w.values())}")
    sys.exit(0 if ok else 1)
