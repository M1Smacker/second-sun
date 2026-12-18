"""L20c (Claude, 18 Dec 2026, 11:27 am): fix of L20b's flaw. Candidate periods from the spacing to the star's other events (same arm), spacing/1,2,3,
P >= 1 d, spacing <= 60 d. Within +-30 d of the event, count OTHER epochs c + k*P (k != 0) that have >= 5 points within hw = 0.067 d and a median
depth >= 0.5 x the event depth AND >= 4 x the local point scatter / sqrt(n). Caught if >= 2 such epochs at some candidate period (a true repeat:
the event plus two more dips)."""
import sys, glob, os, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18', 'research/stage3/census_runner/pinned_p14']
from l18_study import light
from l20_study import periods
HW, WIN = 0.4 * 4 / 24, 30.0
def epochs(t, y, c, depth, P):
    m = np.abs(t - c) < WIN; t, y = t[m], y[m]
    if len(t) < 50: return 0
    sc = 1.4826 * np.median(np.abs(y - np.median(y))); n = 0
    for k in range(-int(WIN / P) - 1, int(WIN / P) + 2):
        if k == 0: continue
        w = np.abs(t - (c + k * P)) < HW
        if w.sum() >= 5:
            d = 1 - np.median(y[w])
            if d >= 0.5 * depth * 1e-6 and d >= 4 * sc / np.sqrt(w.sum()): n += 1
    return n
def main():
    E = pd.concat([pd.read_csv(f).assign(b=int(f[-7:-4])) for f in sorted(glob.glob("data/census/l11/ev_c_census*.csv"))], ignore_index=True)
    T = E[E.tier.isin(["1A", "1L", "1B"])]; L, R = {}, []
    for r in T.itertuples():
        if r.tic not in L: L[r.tic] = light(int(r.tic))
        if L[r.tic] is None: continue
        t, y = L[r.tic]; y = 2 - y if r.kind == "flip" else y
        Ps = periods(r.center, E[(E.tic == r.tic) & (E.kind == r.kind)].center.values)
        best = max([epochs(t, y, r.center, abs(r.depth_ppm), P) for P in Ps], default=0)
        R.append((r.tic, r.b, r.kind, r.center, len(Ps), best))
    R = pd.DataFrame(R, columns="tic b kind center nP ep".split()); R["c20c"] = R.ep >= 2
    for fn, cols in (("data/census/l18r_study_PRIVATE.csv", ["c17", "c18"]), ("data/census/l19_study_PRIVATE.csv", ["c19"])):
        if os.path.exists(fn): R = R.merge(pd.read_csv(fn)[["tic", "kind", "center"] + cols], on=["tic", "kind", "center"], how="left")
    R.to_csv("data/census/l20c_study_PRIVATE.csv", index=False); old = [c for c in ("c17", "c18", "c19") if c in R]
    for k in ("real", "flip"):
        s = R[R.kind == k]; prev = s[old].fillna(False).astype(bool).any(axis=1)
        print(f"{k}: {len(s)} tier-1 | L20c catches {s.c20c.sum()} | L20c only {(s.c20c & ~prev).sum()}")
    print(R[R.tic == 144882339].to_string())
if __name__ == "__main__":
    main()
