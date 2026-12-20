r"""SYMMETRIC VERSION (20 Dec 2026, 2:53 am): the upside-down arm folds the upside-down light (2 - y), as Petrova 1.6 does. L22 study (Claude, 19 Dec 2026): deep-dip period repeat test, real vs upside-down tier-1 of the Census 2 rerun on 1.5.
For each star: times of its deepest dips in all local light (real light, used for BOTH arms) -> every period 1-120 d that puts
all deep dips on one family (within 0.06 d) AND whose predicted primaries inside the data all show at least 0.3 of the deep
depth -> keep the longest such period. Then fold at P (and 2P): light at the event's phase, more than 1 d from the event.
Caught if that light shows >= 0.5 x event depth with z >= 3 (z from 1-hour-binned scatter, which counts red noise).
Out: data/census/l22_study_sym_PRIVATE.csv and a summary line.
"""
import sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "D:/second-sun/research/stage3/lead")
import star_deep as S


def deep_times(t, y, s):
    sm = np.ones(len(t))
    for sec in set(s):
        ii = np.where(s == sec)[0]; dt = np.median(np.diff(t[ii])); k = max(int(0.1 / dt), 1)
        sm[ii] = np.convolve(y[ii], np.ones(k) / k, "same"); sm[ii[:k]] = 1; sm[ii[-k:]] = 1
    dmax = 1 - sm.min()
    if dmax < 0.01:
        return [], dmax
    T = []
    for i in np.argsort(sm):
        if 1 - sm[i] < 0.6 * dmax or len(T) >= 12:
            break
        if all(abs(t[i] - x) > 0.5 for x in T):
            T.append(t[i])
    return sorted(T), dmax


def solve_P(t, y, T, dmax):
    if len(T) < 2:
        return None
    T = np.array(T); best = None
    for P in np.arange(1.0, 120, 0.0005):
        r = (T - T[0]) / P
        if np.max(np.abs(r - np.round(r))) * P > 0.06:
            continue
        # predicted primaries inside data must exist
        nchk = nfail = 0
        for k in range(int((t.min() - T[0]) / P) - 1, int((t.max() - T[0]) / P) + 2):
            e = T[0] + k * P; m = np.abs(t - e) < 0.1
            if m.sum() >= 5:
                nchk += 1
                nfail += 1 - np.min(np.convolve(y[m], np.ones(3) / 3, "valid")) < 0.3 * dmax
        if nfail <= int(0.15 * nchk):
            best = P
    return best


def light_at_phase(t, y, P, E0, T, dur_h):
    ph = ((T - E0) / P) % 1; hw = dur_h / 2 / 24
    far = np.abs(t - T) > 1.0
    vals = []
    for k in range(int((t.min() - E0) / P) - 1, int((t.max() - E0) / P) + 2):
        c = E0 + (k + ph) * P
        if abs(c - T) <= 1.0:
            continue
        m = far & (np.abs(t - c) < 0.8 * hw)
        if m.sum() >= 3:
            vals.append((np.median(y[m]), m.sum(), c))
    if not vals:
        return np.nan, np.nan, 0
    d = 1 - np.mean([v for v, _, _ in vals])
    # red-noise error: scatter of 1-hour bins of out-of-event light, divided by sqrt(number of visits x hours per visit)
    o = far & ~np.isnan(y); bins = np.floor(t[o] * 24); bv = pd.Series(y[o]).groupby(bins).median()
    nh = max(dur_h * 0.8, 1)
    err = bv.std() / np.sqrt(len(vals) * nh)
    return d, d / err if err > 0 else np.nan, len(vals)


rows = []
DUR = 4.0   # same duration for both arms (the upside-down files carry none)
for k in range(101, 153):
    L = pd.read_csv(f"D:/second-sun/data/census/leads_c_census{k}_PRIVATE.csv")
    ev = L[L.tier.astype(str).str.startswith("1")][["tic", "center", "depth_ppm"]].assign(kind="real")
    try:
        F = pd.read_csv(f"D:/second-sun/data/census/periodic_vet_b{k}_flip_PRIVATE.csv")
        ev = pd.concat([ev, F[F.tier.astype(str).str.startswith("1")][["tic", "center", "depth_ppm"]].assign(kind="flip")])
    except Exception:
        pass
    for tic, g in ev.groupby("tic"):
        try:
            t, y, s = S.load(k, tic)
        except Exception:
            continue
        T, dmax = deep_times(t, y, s); P = solve_P(t, y, T, dmax)
        for _, r in g.iterrows():
            out = dict(b=k, tic=tic, kind=r.kind, center=r.center, depth=r.depth_ppm, P=P, caught=False)
            if P:
                for PP in (P, 2 * P):
                    d, z, n = light_at_phase(t, (2 - y if r.kind == "flip" else y), PP, T[0], r.center, DUR)
                    if np.isfinite(d) and d >= 0.5 * r.depth_ppm / 1e6 and z >= 3:
                        out.update(caught=True, PP=PP, d=round(d * 1e6), z=round(z, 1), n=n); break
            rows.append(out); print(out, flush=True)
D = pd.DataFrame(rows); D.to_csv("D:/second-sun/data/census/l22_study_sym_PRIVATE.csv", index=False)
for kind in ("real", "flip"):
    x = D[D.kind == kind]
    print(f"L22 {kind}: caught {int(x.caught.sum())} of {len(x)} tier-1 events; period solved for {int(x.P.notna().sum())}")
