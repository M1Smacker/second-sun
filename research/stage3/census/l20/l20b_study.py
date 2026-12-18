"""L20b: the same, but the fold uses only light within WIN (30) days of the event (its own sector). L20 study (Claude, 18 Dec 2026, 11:25 am): repeat test at the spacing between a star's own events. For every Census 2 tier-1 event, take the
other events of the SAME star and SAME arm (any tier, more than 1 d away); candidate periods = spacing / n for n = 1, 2, 3 (P >= 1 d, spacing
<= 60 d); L17 repeat rule (f >= 0.5 and s >= 8) at those periods. Arms treated alike (flip events and flipped light for the flip arm).
Motivating case: TIC 144882339, events 1633.19 and 1649.09 (15.9 d apart, half = 7.95 d, the 8.0 d second binary L19 missed)."""
import sys, glob, os, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18', 'research/stage3/census_runner/pinned_p14']
from l18_study import light, rep
def periods(c, others):
    Ps = []
    for o in others:
        d = abs(o - c)
        if 1.0 < d <= 60: Ps += [d / n for n in (1, 2, 3) if d / n >= 1.0]
    return sorted(set(round(p, 4) for p in Ps))
WIN = float(os.environ.get("L20_WIN", "30"))
def main():
    E = pd.concat([pd.read_csv(f).assign(b=int(f[-7:-4])) for f in sorted(glob.glob("data/census/l11/ev_c_census*.csv"))], ignore_index=True)
    T = E[E.tier.isin(["1A", "1L", "1B"])]
    L, R = {}, []
    for r in T.itertuples():
        if r.tic not in L: L[r.tic] = light(int(r.tic))
        x = L[r.tic]
        if x is None: continue
        t, y = x; y = 2 - y if r.kind == "flip" else y
        oth = E[(E.tic == r.tic) & (E.kind == r.kind)].center.values
        Ps = periods(r.center, oth)
        m = np.abs(t - r.center) < WIN; f, s = rep(t[m], y[m], r.center, abs(r.depth_ppm), Ps) if Ps else (np.nan, np.nan)
        R.append((r.tic, r.b, r.kind, r.center, r.depth_ppm, len(Ps), f, s))
    R = pd.DataFrame(R, columns="tic b kind center depth nP f20 s20".split()); R["c20"] = (R.f20 >= 0.5) & (R.s20 >= 8)
    for fn, cols in (("data/census/l18r_study_PRIVATE.csv", ["c17", "c18"]), ("data/census/l19_study_PRIVATE.csv", ["c19"])):
        if os.path.exists(fn): R = R.merge(pd.read_csv(fn)[["tic", "kind", "center"] + cols], on=["tic", "kind", "center"], how="left")
    R.to_csv("data/census/l20b_study_PRIVATE.csv", index=False)
    old = [c for c in ("c17", "c18", "c19") if c in R]
    for k in ("real", "flip"):
        s = R[R.kind == k]; prev = s[old].fillna(False).astype(bool).any(axis=1) if old else False
        print(f"{k}: {len(s)} tier-1 | with a spacing period {(s.nP > 0).sum()} | L20 catches {s.c20.sum()} | L20 only (not {'/'.join(old)}) {(s.c20 & ~prev).sum()}")
    print(R[R.tic == 144882339].to_string())
if __name__ == "__main__":
    main()
