"""L19 study (Claude, 18 Dec 2026, 3:46 am): a second eclipsing binary in the same light (TIC 144882339: 8.0 d dips beside the 7.047 d binary).
For every Census 2 tier-1 event (b101-150, both arms): mask the clock's primary and secondary eclipses (1.5x their widths) in the REAL light,
BLS (periodcheck.measure + refine) on what is left = second period P2; repeat check (L17 rule, f >= 0.5 and s >= 8) at P2, P2/2, 2*P2.
Counts real vs upside-down caught, and caught by L19 but by neither L17 nor L18 (from data/census/l18r_study_PRIVATE.csv when present).
Writes data/census/l19_study_PRIVATE.csv."""
import sys, glob, os, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18', 'research/stage3/census_runner/pinned_p14']
from l18_study import light, rep
import periodcheck_l18 as PC
def main():
    E = pd.concat([pd.read_csv(f).assign(b=int(f[-7:-4])) for f in sorted(glob.glob("data/census/l11/ev_c_census*.csv"))], ignore_index=True)
    T = E[E.tier.isin(["1A", "1L", "1B"])].copy()
    K = {}
    for b in T.b.unique():
        for r in pd.read_csv(f"data/census/b{b}/chain_targets.csv", comment="#").itertuples(): K[int(r.tic)] = r
    P2, L = {}, {}
    for tic in T.tic.unique():
        x = light(int(tic)); k = K.get(int(tic))
        if x is None or k is None: continue
        t, y = x; P, T0, wp = float(k.P), float(k.T0), float(k.wp); ws = float(k.ws) if k.ws == k.ws else wp; phs = float(k.phs) if k.phs == k.phs else 0.5
        ph = ((t - T0) / P) % 1
        d1 = np.abs((ph + 0.5) % 1 - 0.5) * P; d2 = np.abs(((ph - phs) + 0.5) % 1 - 0.5) * P
        keep = (d1 > 0.75 * wp) & (d2 > 0.75 * ws)
        L[tic] = x
        if keep.sum() < 500: continue
        try:
            m = PC.measure(t[keep], y[keep]); p = float(m["P"]) if m.get("ok", True) and "P" in m else np.nan
            if p == p: p = PC.refine(t[keep], y[keep], p)
        except Exception: p = np.nan
        # a second period that is just the clock (or a whole ratio of it) is not a second binary
        if p == p and any(abs(p * n / P - 1) < 0.01 or abs(P * n / p - 1) < 0.01 for n in (1, 2, 3)): p = np.nan
        P2[tic] = p
    R = []
    for r in T.itertuples():
        x = L.get(r.tic)
        if x is None: continue
        t, y = x; y = 2 - y if r.kind == "flip" else y; p = P2.get(r.tic, np.nan)
        f, s = rep(t, y, r.center, abs(r.depth_ppm), [p, p / 2, 2 * p] if p == p else [])
        R.append((r.tic, r.b, r.kind, r.center, r.depth_ppm, p, f, s))
    R = pd.DataFrame(R, columns="tic b kind center depth P2 f19 s19".split()); R["c19"] = (R.f19 >= 0.5) & (R.s19 >= 8)
    if os.path.exists("data/census/l18r_study_PRIVATE.csv"):
        o = pd.read_csv("data/census/l18r_study_PRIVATE.csv")[["tic", "kind", "center", "c17", "c18"]]
        R = R.merge(o, on=["tic", "kind", "center"], how="left")
    R.to_csv("data/census/l19_study_PRIVATE.csv", index=False)
    for k in ("real", "flip"):
        s = R[R.kind == k]; extra = (s.c19 & ~(s.c17.fillna(False).astype(bool) | s.c18.fillna(False).astype(bool))).sum() if "c17" in s else "n/a"
        print(f"{k}: {len(s)} tier-1 | second period found {s.P2.notna().sum()} | L19 catches {s.c19.sum()} | L19 only (not L17/L18) {extra}")
if __name__ == "__main__":
    main()
