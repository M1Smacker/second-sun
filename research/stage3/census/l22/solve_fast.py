"""FIX 145 candidate (Claude, 20 Dec 2026, 5:28 am): same answer as pinned_p16 stage2_search._solve_P, much faster.
The frozen version scans the whole light array (np.abs(t - e) < 0.1) for every orbit of every candidate period; on a star with 95 files
this took over 40 minutes per call and stalled the 1.6 bench. Here the window is found by binary search on the sorted times, and the
selected points are put back in the original array order so the 3-point running mean sees exactly the same sequence."""
import numpy as np


def solve_P_fast(t, y, T, dmax):
    if len(T) < 2: return None
    T = np.array(T); best = None
    order = np.argsort(t, kind="stable"); ts = t[order]; tmin, tmax = t.min(), t.max()
    for P in np.arange(1.0, 120, 0.0005):
        r = (T - T[0]) / P
        if np.max(np.abs(r - np.round(r))) * P > 0.06: continue
        nchk = nfail = 0
        for k in range(int((tmin - T[0]) / P) - 1, int((tmax - T[0]) / P) + 2):
            e = T[0] + k * P
            lo = np.searchsorted(ts, np.nextafter(e - 0.1, -np.inf), "left"); hi = np.searchsorted(ts, np.nextafter(e + 0.1, np.inf), "right")   # widened by one float (Codex 063 B1), exact test below
            if hi - lo < 5: continue
            idx = np.sort(order[lo:hi]); idx = idx[np.abs(t[idx] - e) < 0.1]   # exact same test as the frozen code
            if len(idx) >= 5:
                nchk += 1; nfail += 1 - np.min(np.convolve(y[idx], np.ones(3) / 3, "valid")) < 0.3 * dmax
        if nfail <= int(0.15 * nchk): best = P
    return best


if __name__ == "__main__":   # identity test against the frozen solver on real census stars
    import sys, os, glob, time
    sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p16"); os.environ.setdefault("VESPER_OPTS", "c6,p1"); os.environ.setdefault("SS_SET", "c_census101")
    import stage2_search as S2
    import ast, textwrap   # compare against the ORIGINAL solver (the study's solve_P), not the already-patched pinned one (Codex 063 B1)
    src = open(r"D:\second-sun\research\stage3\census\l22\l22_study_sym.py", encoding="utf-8").read()
    node = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "solve_P"); ns = {"np": np}
    exec(compile(ast.Module([node], []), "old_solve_P", "exec"), ns); OLD = ns["solve_P"]
    stars = [(356787834, None), (396977795, None), (260861158, None), (148294643, 107), (304105581, 107), (453062738, 163), (98415611, 120)]
    bad = 0
    for tic, b in stars:
        p = sorted(glob.glob(rf"D:\second-sun\data\census\b*\lc\{tic}\*.fits"))
        dl = S2.deep_light(p); T, dmax = S2._deep_times(*dl)
        t0 = time.time(); a = OLD(dl[0], dl[1], T, dmax); t1 = time.time(); f = solve_P_fast(dl[0], dl[1], T, dmax); t2 = time.time()
        same = (a == f) or (a is not None and f is not None and abs(a - f) < 1e-12); bad += not same
        print(f"TIC {tic}: frozen {a} ({t1-t0:.1f} s)  fast {f} ({t2-t1:.1f} s)  {'SAME' if same else 'DIFFERENT'}", flush=True)
    print("IDENTITY", "PASS" if not bad else f"FAIL ({bad})")
    if bad: raise SystemExit(1)
