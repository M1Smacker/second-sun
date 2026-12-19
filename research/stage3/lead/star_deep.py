r"""Second stage of a lead check (Claude, 19 Dec 2026): for a star whose dip sits on the target pixels,
is the dip one of the star's own eclipses at a period Petrova did not use (catalogue or Gaia), and do
similar dips appear elsewhere in all the star's local light?

Run: .venv\Scripts\python.exe -I -B research\stage3\lead\star_deep.py BATCH TIC [period ...]
Reads data/census/b{BATCH}/lc/{TIC}/*.fits, data/census/leads_c_census{BATCH}_PRIVATE.csv, clocks_b{BATCH}.csv.
"""
import sys, glob, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from astropy.io import fits
from scipy.ndimage import median_filter


def load(b, tic):
    T, Y, S = [], [], []
    for fn in sorted(glob.glob(f"D:/second-sun/data/census/b{b}/lc/{tic}/*.fits")):
        try:
            h = fits.open(fn); d = h[1].data; sec = h[0].header.get("SECTOR")
            names = d.columns.names
            col = next(c for c in ("KSPSAP_FLUX", "PDCSAP_FLUX", "SAP_FLUX") if c in names)
            t = np.array(d["TIME"], float); f = np.array(d[col], float)
            q = np.array(d["QUALITY"]) if "QUALITY" in names else np.zeros(len(t))
            ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
            t, f = t[ok], f[ok]
            if len(t) < 100:
                continue
            f = f / np.median(f)
            dt = np.median(np.diff(t)); w = int(1.0 / dt) | 1
            y = f / median_filter(f, w, mode="nearest")
            T.append(t); Y.append(y); S.append(np.full(len(t), sec or 0))
        except Exception as e:
            print("skip", fn, e)
    return np.concatenate(T), np.concatenate(Y), np.concatenate(S)


def fold_t0(t, y, P, nb=400):
    ph = (t % P) / P; idx = (ph * nb).astype(int)
    m = np.array([np.median(y[idx == i]) if np.any(idx == i) else 1 for i in range(nb)])
    m2 = np.convolve(np.r_[m[-2:], m, m[:2]], np.ones(5) / 5, "valid")
    i = int(np.argmin(m2)); T0 = (i + 0.5) / nb * P
    # secondary: deepest bin at least 0.1 in phase away from the primary
    dph = np.abs(((np.arange(nb) - i + nb / 2) % nb) - nb / 2) / nb
    j = int(np.argmin(np.where(dph > 0.1, m2, 9)))
    return T0, 1 - m2[i], ((j - i) % nb) / nb, 1 - m2[j]


def main():
    b, tic = int(sys.argv[1]), int(sys.argv[2]); extra = [float(x) for x in sys.argv[3:]]
    t, y, s = load(b, tic)
    print(f"TIC {tic}: {len(t)} points, sectors {sorted(set(s.astype(int)))}, span {t.min():.1f}-{t.max():.1f}")
    L = pd.read_csv(f"D:/second-sun/data/census/leads_c_census{b}_PRIVATE.csv"); L = L[(L.tic == tic) & (L.kind == "real")]
    ev = L[L.tier.astype(str).str.startswith("1")]
    c = pd.read_csv(f"D:/second-sun/data/census/clocks_b{b}.csv"); c = c[c.tic == tic].iloc[0]
    periods = {"clock": float(c.P)}
    if np.isfinite(c.cat_P) and abs(c.cat_P - c.P) / c.P > 0.01:
        periods["catalogue"] = float(c.cat_P)
    for i, p in enumerate(extra):
        periods[f"given{i}"] = p; periods[f"given{i}x2"] = 2 * p
    print("all Petrova events on this star (tier, sector, centre, depth, dur):")
    for _, r in L.sort_values("center").iterrows():
        print(f"   {r.tier:>3} S{int(r.sector):<3} {r.center:10.3f} {int(r.depth_ppm):>7} ppm {r.dur_h:>4} h")
    for name, P in periods.items():
        T0, dp, phs, ds = fold_t0(t, y, P)
        print(f"-- period {name} {P:.5f} d: folded primary depth {dp*1e6:.0f} ppm, secondary at phase {phs:.3f} depth {ds*1e6:.0f} ppm")
        for _, r in ev.iterrows():
            ph = ((r.center - T0) / P) % 1
            dpri = min(ph, 1 - ph) * P * 24; dsec = abs(ph - phs) * P * 24
            # folded depth at the event phase, without the event's own points
            far = np.abs(t - r.center) > 1.0
            pp = ((t[far] - T0) / P) % 1
            hw = (r.dur_h / 2 / 24) / P
            near = np.abs(((pp - ph + 0.5) % 1) - 0.5) < hw
            fd = (1 - np.median(y[far][near])) * 1e6 if near.sum() > 5 else np.nan
            print(f"     event {r.center:.3f}: phase {ph:.3f}, {dpri:.1f} h from primary, {dsec:.1f} h from secondary; other light at this phase {fd:.0f} ppm (n={near.sum()})")
    # similar dips elsewhere: running means over the event duration, outside +-0.5 d of each event
    for _, r in ev.iterrows():
        sm = np.ones(len(t)); cand = []
        for sec in sorted(set(s)):
            ii = np.where(s == sec)[0]; tt = t[ii]
            dts = np.median(np.diff(tt)); k = max(int(r.dur_h / 24 / dts * 0.8), 1)
            v = np.convolve(y[ii], np.ones(k) / k, "same")
            gap = np.r_[np.inf, np.diff(tt)]; seg = np.cumsum(gap > 0.5)       # stretches between data gaps
            for g in set(seg):
                jj = np.where(seg == g)[0]
                v[jj[:k]] = 1; v[jj[-k:]] = 1                                   # ignore stretch ends
            sm[ii] = v
        cand = np.where(sm < 1 - 0.5 * r.depth_ppm / 1e6)[0]
        hits = []
        for i in cand[np.argsort(sm[cand])]:
            if abs(t[i] - r.center) < 0.5 or any(abs(t[i] - h) < 0.5 for h, _ in hits):
                continue
            hits.append((t[i], (1 - sm[i]) * 1e6))
            if len(hits) >= 12:
                break
        print(f"   dips at least half as deep as {r.center:.3f} ({int(r.depth_ppm)} ppm), elsewhere: " + ", ".join(f"{h:.2f} ({d:.0f})" for h, d in sorted(hits)))


if __name__ == "__main__":
    main()
