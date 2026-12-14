"""FIX 131b (Claude, 15 Dec 2026): fallback clock for a REFUSED star whose seed ephemeris misses its eclipses.
Primary: periodcheck BLS on a COPY of the light (the clock builder must not touch it). Secondary: the deepest box in the folded light away from the
primary (phase grid 0.05 to 0.95, excluding +-3 widths of the primary), kept if deeper than 5 x the folded noise. Returns P, T0, w (days), phs or NaN."""
import numpy as np
import periodcheck as PC

def fold_depth(t, f, P, T0, w, ph=0.0):
    d = np.abs(((t - T0) / P - ph + 0.5) % 1 - 0.5) * P; i, o = d < w, d > 3 * w
    return (1 - np.median(f[i]) / np.median(f[o])) * 1e6 if i.sum() > 5 and o.sum() > 5 else np.nan

def secondary(t, f, P, T0, w):
    ph = ((t - T0) / P) % 1; best = (np.nan, -np.inf); hw = w / P
    base = np.median(f[np.abs(((ph + 0.5) % 1) - 0.5) > 3 * hw])
    for q in np.arange(0.05, 0.95, hw / 2):
        if min(q, 1 - q) < 3 * hw: continue
        i = np.abs(((ph - q + 0.5) % 1) - 0.5) < hw
        if i.sum() > 10:
            dep = 1 - np.median(f[i]) / base
            if dep > best[1]: best = (q, dep)
    out = np.abs(((ph + 0.5) % 1) - 0.5) > 3 * hw; noise = 1.4826 * np.median(np.abs(f[out] / base - 1 - np.median(f[out] / base - 1)))
    nin = max(int((np.abs(((ph - best[0] + 0.5) % 1) - 0.5) < hw).sum()), 1) if np.isfinite(best[0]) else 1
    return (float(best[0]), float(best[1] * 1e6)) if np.isfinite(best[0]) and best[1] > 5 * noise / np.sqrt(nin) and best[1] > 300e-6 else (np.nan, float(best[1] * 1e6))

def coverage(t, f, deep, P, T0, w, phs):
    ph = ((t - T0) / P) % 1; d1 = np.minimum(ph, 1 - ph) * P
    inn = d1 < w
    if phs == phs: inn |= np.abs(((ph - phs + 0.5) % 1) - 0.5) * P < w
    return deep[inn].sum() / max(deep.sum(), 1), inn.mean()

def best_of_peaks(t, f, m, w, n=6):
    """Keep the candidate period whose primary + secondary windows hold the largest share of the clearly eclipsed points (light below half the eclipse
    depth); masked-time share breaks ties. Fold depth alone favours wrong long periods (one or two eclipses lined up fold deep)."""
    from astropy.timeseries import BoxLeastSquares
    o = np.argsort(t); tb, fb = t[o], f[o]; k = max(1, int(len(tb) / 20000)); tb, fb = tb[::k], fb[::k]
    base = np.median(f); dep = fold_depth(t, f, m["P"], m["T0"], w) * 1e-6
    deep = f < base * (1 - 0.5 * max(dep, 0.002))
    P = np.exp(np.linspace(np.log(1.0), np.log(40.0), 12000)); r = BoxLeastSquares(tb, fb).power(P, [2 * w], objective="snr")
    pk = []; pw = np.array(r.power)
    for i in np.argsort(pw)[::-1]:
        if all(abs(P[i] / q - 1) > 0.01 for q in pk): pk.append(P[i])
        if len(pk) >= n: break
    cands = {m["P"]} | {q * x for q in pk for x in (0.5, 1.0, 2.0) if 1.0 <= q * x <= 60}
    best = None
    for q in cands:
        g = np.linspace(q * 0.998, q * 1.002, 401); rr = BoxLeastSquares(tb, fb).power(g, [2 * w], objective="snr"); j = int(np.argmax(rr.power))
        Pq, Tq = float(g[j]), float(rr.transit_time[j]); phs, _ = secondary(t, f, Pq, Tq, w)
        cov, frac = coverage(t, f, deep, Pq, Tq, w, phs)
        key = (round(cov, 2), -frac)
        if best is None or key > best[0]: best = (key, Pq, Tq)
    return dict(m, P=best[1], T0=best[2])

def build(t, f, seedP, seedT0):
    t = np.array(t, float); f = np.array(f, float)
    m = PC.measure(t.copy(), f.copy()); w = max(m["dur"] / 2, 0.04)
    m = best_of_peaks(t, f, m, w)                                       # BLS's top peak can be a wrong long period; keep the deepest-folding candidate
    dl, ds = fold_depth(t, f, m["P"], m["T0"], w), fold_depth(t, f, seedP, seedT0, w)
    if not dl > 2000:
        return None
    base = np.median(f); deep = f < base * (1 - 0.5 * dl * 1e-6)                 # coverage test (1:51 am): a seed near a multiple of the true period folds deep
    cs, _ = coverage(t, f, deep, seedP, seedT0, w, secondary(t, f, seedP, seedT0, w)[0])   # but catches few eclipses; compare the share of eclipsed points caught
    if not (cs < 0.5 or ds < 0.3 * dl):
        return None
    phs, dsec = secondary(t, f, m["P"], m["T0"], w)
    cl, _ = coverage(t, f, deep, m["P"], m["T0"], w, phs)
    if not cl >= max(2 * cs, 0.5):
        return None
    return dict(seed_cov=cs, light_cov=cl, P=m["P"], T0=m["T0"], w=2 * w, phs=phs, light_fold=dl, seed_fold=ds, sec_depth=dsec)
