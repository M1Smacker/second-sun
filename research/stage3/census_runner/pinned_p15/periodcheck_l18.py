"""Census period check (lock revision 1, 14 Dec 2026 9:46 pm, after batch 1 showed eclipses leaking through wrong catalogue periods; before any batch 2 search).
Measure the eclipse period from the star's own light: box search (astropy BLS) on the longest stretch of nearly continuous light for 1 to 40 d, then a fine search
on all light near the best period, its double and half. Returns the measured period and how it relates to the catalogue period. Claude."""
import numpy as np
from astropy.timeseries import BoxLeastSquares

DURS = np.array([0.04, 0.08, 0.12, 0.2, 0.3])


def _chunk(t, gap=12.0):
    cut = np.where(np.diff(t) > gap)[0]; seg = np.split(np.arange(len(t)), cut + 1)
    return max(seg, key=lambda s: t[s[-1]] - t[s[0]])


def _bin(t, f, w=1 / 48):
    k = np.floor((t - t[0]) / w).astype(int); n = np.bincount(k); m = n > 0
    return (np.bincount(k, t)[m] / n[m]), (np.bincount(k, f)[m] / n[m])


def measure(t, f, pmax=40.0, pcat=None):
    t = np.asarray(t, float); f = np.asarray(f, float); o = np.argsort(t); t, f = _bin(t[o], f[o])
    s = _chunk(t); tc, fc = t[s], f[s]; span = tc[-1] - tc[0]
    hi = min(pmax, span / 2)
    if hi < 1.5:
        return dict(ok=False, why="no stretch of light long enough")
    P = np.exp(np.linspace(np.log(1.0), np.log(hi), 20000))
    r = BoxLeastSquares(tc, fc).power(P, DURS, objective="snr"); p0 = P[np.argmax(r.power)]
    best = None
    cands = [p0 / 2, p0, 2 * p0] + ([pcat / 2, pcat, 2 * pcat] if pcat else [])
    for c in cands:
        if c < 1.0:
            continue
        g = np.linspace(c * 0.985, c * 1.015, 6001)
        q = BoxLeastSquares(t, f).power(g, DURS, objective="snr"); i = np.argmax(q.power)
        if best is None or q.power[i] > best[1]:
            best = (g[i], q.power[i], q.depth[i], q.transit_time[i], q.duration[i])
    return dict(ok=True, P=float(best[0]), snr=float(best[1]), depth=float(best[2]), T0=float(best[3]), dur=float(best[4]), p_chunk=float(p0))


def relation(Pm, Pc, tol=0.005):
    for k, name in ((1, "same"), (2, "catalogue is half"), (0.5, "catalogue is double")):
        if abs(Pm / (Pc * k) - 1) < tol:
            return name
    return "different"


def refine(t, f, P, frac=0.003, n=3000):
    """L18 (18 Dec 2026): sharpen a measured period on ALL of the star's light (years of baseline): fine BLS grid within +-0.3% of P.
    Needed because a 1e-4 relative error smears a fold over hundreds of cycles (TIC 144882339: 1.4343 vs 1.4329 d)."""
    t = np.asarray(t, float); f = np.asarray(f, float); o = np.argsort(t); t, f = _bin(t[o], f[o])
    G = np.linspace(P * (1 - frac), P * (1 + frac), n)
    r = BoxLeastSquares(t, f).power(G, DURS[DURS < 0.3 * P] if (DURS < 0.3 * P).any() else DURS[:1], objective="snr")
    return float(G[np.argmax(r.power)])
