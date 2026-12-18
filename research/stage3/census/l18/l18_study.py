"""L18 study (Claude, 18 Dec 2026, 1:38 am). Lead check of b151-155: 5 of 6 tier-1 stars have a census clock period that is wrong
(light 12.43 vs clock 14.40; 12.00 vs 46.93; 1.433 vs 7.047; 30.55 vs 20.36), and the dip sits on an eclipse of the LIGHT period.
Test: the L17 repeat rule (other orbits > 1 d away, f >= 0.5 and s >= 8) at the period measured from the star's own light
(periodcheck.measure on real light; a star property used for both arms, like the clock), and at half and double it.
Counts real vs upside-down tier-1 on b101-150 (seen dev): caught by L17 at clock P, caught by L18, caught by L18 only.
Writes data/census/l18_study_PRIVATE.csv."""
import sys, glob, pathlib, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
from astropy.io import fits
sys.path.insert(0, 'research/stage3/census_runner/pinned_p14'); import periodcheck_l18 as RF
def light(tic):
    ts, ys = [], []
    for f in sorted(glob.glob(f"data/census/lc/{tic}/*.fits")):
        try:
            with fits.open(f) as h:
                d = h[1].data; cn = d.columns.names; t = np.asarray(d["TIME"], float)
                col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in cn); y = np.asarray(d[col], float); q = np.asarray(d["QUALITY"])
            ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
            if ok.sum() > 50: ts.append(t[ok]); ys.append(y[ok] / np.nanmedian(y[ok]))
        except Exception: continue
    return (np.concatenate(ts), np.concatenate(ys)) if ts else None
def rep(t, y, c, depth, Ps):
    best = (np.nan, np.nan)
    for P in Ps:
        hw = 0.4 * 4 / 24; o = np.abs(t - c) > 1.0; ph = ((t[o] - c) / P + 0.5) % 1 - 0.5; m = np.abs(ph) < hw / P
        b = (np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)
        if m.sum() < 10 or b.sum() < 10 or not depth: continue
        yb, ym = y[o][b], y[o][m]; d = np.median(yb) - np.median(ym)
        err = 1.4826 * np.median(np.abs(ym - np.median(ym))) * 1.25 / np.sqrt(m.sum()) + 1.4826 * np.median(np.abs(yb - np.median(yb))) * 1.25 / np.sqrt(b.sum())
        f, s = 1e6 * d / depth, (d / err if err > 0 else np.nan)
        if not (best[0] == best[0]) or f > best[0]: best = (f, s)
    return best
def main():
    import periodcheck as PC
    E = pd.concat([pd.read_csv(f).assign(b=int(f[-7:-4])) for f in sorted(glob.glob("data/census/l11/ev_c_census*.csv"))], ignore_index=True)
    T = E[E.tier.isin(["1A", "1L", "1B"])].copy()
    clk = {}
    for b in T.b.unique():
        c = pd.read_csv(f"data/census/b{b}/chain_targets.csv", comment="#")
        for r in c.itertuples(): clk[int(r.tic)] = float(r.P)
    Pm, L = {}, {}
    for tic in T.tic.unique():
        L[tic] = light(int(tic))
        if L[tic] is None: continue
        m = PC.measure(*L[tic]); Pm[tic] = m["P"] if m.get("ok", True) and "P" in m else np.nan
        if Pm[tic] == Pm[tic]: Pm[tic] = RF.refine(*L[tic], Pm[tic])
    R = []
    for r in T.itertuples():
        x = L.get(r.tic)
        if x is None: continue
        t, y = x; y = 2 - y if r.kind == "flip" else y
        f17, s17 = rep(t, y, r.center, abs(r.depth_ppm), [clk.get(int(r.tic), np.nan)])
        p = Pm.get(r.tic, np.nan)
        f18, s18 = rep(t, y, r.center, abs(r.depth_ppm), [p, p / 2, 2 * p] if p == p else [])
        R.append((r.tic, r.b, r.kind, r.center, r.depth_ppm, clk.get(int(r.tic)), p, f17, s17, f18, s18))
    R = pd.DataFrame(R, columns="tic b kind center depth P_clock P_light f17 s17 f18 s18".split())
    R["c17"] = (R.f17 >= 0.5) & (R.s17 >= 8); R["c18"] = (R.f18 >= 0.5) & (R.s18 >= 8)
    R["mismatch"] = (np.abs(R.P_light / R.P_clock - 1) > 0.01)
    R.to_csv("data/census/l18r_study_PRIVATE.csv", index=False)
    for k in ("real", "flip"):
        s = R[R.kind == k]
        print(f"{k}: {len(s)} tier-1 | clock vs light period differ >1%: {s.mismatch.sum()} | L17 catches {s.c17.sum()} | L18 catches {s.c18.sum()} | L18 only {(s.c18 & ~s.c17).sum()} | either {(s.c17 | s.c18).sum()}")
if __name__ == "__main__":
    main()
