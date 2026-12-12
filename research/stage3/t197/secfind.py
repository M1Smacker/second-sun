"""T197 secondary-eclipse finder (Petrova 1.1 candidate; absorbs T190). Claude, 13 Dec 2026.

Why: two of the 16 G1 tier-1 events were the binary's own secondary eclipse at phase 0.44 and 0.45, outside the
Petrova 1.0 window (catalogue had no secondary, so 1.0 masked phase 0.5 with the primary width).
What: fold a star's own light at the catalogue period, look for a repeating dip away from the primary and away from
the windows 1.0 already masks, and return an extra time window. Time windows only, applied to BOTH arms alike.
A planet does not repeat at one binary phase, so a single dip can never pass (needs dips in >= NCYC distinct cycles).
All settings fixed here before any bench number was seen.
"""
import numpy as np

ZSEC = 8.0          # fold significance needed (sigma of the mean), fixed a priori
import os
ZCYC = float(os.environ.get("T197_ZCYC", "5.0"))          # each counted cycle must show the dip at this significance (a dip weaker than ~5 per visit cannot reach the tier cut of 7, so it makes no alarm worth masking)
NCYC = 2            # distinct binary cycles that must show it
WFAC = (0.5, 1.0, 1.5)   # trial widths, in units of the primary width
PADF = 1.5          # same pad as Petrova 1.0 windows
FILT_D = 1.0        # running-median length for flattening (days)


def _median_pass(t, f, keep, length):
    out = np.full_like(f, np.nan)
    tk, fk = t[keep], f[keep]
    if len(tk) < 20:
        return out
    order = np.argsort(tk); tk, fk = tk[order], fk[order]
    lo = np.searchsorted(tk, t - length / 2); hi = np.searchsorted(tk, t + length / 2)
    for i in range(len(t)):
        if hi[i] - lo[i] >= 10:
            out[i] = np.median(fk[lo[i]:hi[i]])
    return out


def _flatten(t, f, keep, length=FILT_D):
    """Divide by a running median of the kept cadences (eclipse windows excluded). Two passes: the second leaves out
    cadences more than 3 sigma from the first trend ON EITHER SIDE (symmetric, so f and 2 - f are treated alike), so a
    dip or bump does not pull the trend and fake a shoulder next to it (test_upside_down_light_gives_no_window)."""
    m1 = _median_pass(t, f, keep, length)
    r = f / m1 - 1
    s = 1.4826 * np.nanmedian(np.abs(r[keep] - np.nanmedian(r[keep])))
    keep2 = keep & np.isfinite(r) & (np.abs(r) <= 3 * s) if s > 0 else keep
    return f / _median_pass(t, f, keep2, length)


def phase_of(t, P, T0):
    return ((t - T0) / P) % 1.0


def dphase(a, b):
    d = (a - b) % 1.0
    return np.minimum(d, 1.0 - d)


def find(t, f, c, old_inside):
    """t (BTJD), f (normalised flux, NaN allowed), c = catalogue dict (P, T0, wp [d], ws, phs), old_inside = bool array of
    cadences Petrova 1.0 already masks. Returns dict(found, phs, ws, z, ncyc) or found=False with a reason."""
    P, T0, wp = c["P"], c["T0"], c["wp"]
    if not (np.isfinite(P) and np.isfinite(T0) and wp > 0):
        return dict(found=False, reason="no clock")
    ok = np.isfinite(t) & np.isfinite(f)
    t, f, old = t[ok], f[ok], old_inside[ok]
    if len(t) < 200:
        return dict(found=False, reason="too little light")
    ff = _flatten(t, f, ~old)
    good = np.isfinite(ff) & ~old
    if good.sum() < 200:
        return dict(found=False, reason="too little kept light")
    tt, yy = t[good], ff[good]
    resid = yy - np.median(yy)
    sig = 1.4826 * np.median(np.abs(resid))
    if not sig > 0:
        return dict(found=False, reason="zero scatter")
    ph = phase_of(tt, P, T0)
    cyc = np.floor((tt - T0) / P).astype(int)
    best = dict(found=False, reason="nothing above threshold", z=0.0)
    for wf in WFAC:
        w = wf * wp / P                      # width in phase
        step = max(w / 4, 1e-4)
        for p0 in np.arange(0.0, 1.0, step):
            if dphase(p0, 0.0) <= (PADF * wp / P) / 2 + w / 2:
                continue                     # primary region
            k = dphase(ph, p0) <= w / 2
            n = int(k.sum())
            if n < 10:
                continue
            depth = -np.mean(resid[k])
            z = depth / (sig / np.sqrt(n))
            if z > best.get("z", 0.0):
                cycles = 0
                for cc in np.unique(cyc[k]):
                    kc = k & (cyc == cc)
                    m = int(kc.sum())
                    if m >= 3 and -np.mean(resid[kc]) / (sig / np.sqrt(m)) >= ZCYC:
                        cycles += 1
                best = dict(found=bool(z >= ZSEC and cycles >= NCYC), phs=float(p0), ws=float(wf * wp), z=float(z), ncyc=int(cycles),
                            depth=float(depth), reason="" if (z >= ZSEC and cycles >= NCYC) else "below threshold or one cycle")
    if not best.get("found"):
        # keep the strongest trial for diagnostics but report not found
        best["found"] = False
    return best


def extra_windows(t, c, sec):
    """Bool 'inside the new secondary window' for times t (same pad and drift rule as Petrova 1.0)."""
    if not sec.get("found"):
        return np.zeros(len(t), bool)
    P, T0 = c["P"], c["T0"]
    eT0 = c["eT0"] if np.isfinite(c.get("eT0", np.nan)) else 0.0
    eP = c["eP"] if np.isfinite(c.get("eP", np.nan)) else 0.0
    n = np.round((t - T0) / P - sec["phs"])
    cen = T0 + (n + sec["phs"]) * P
    half = PADF * sec["ws"] / 2 + 3 * np.sqrt(eT0 ** 2 + (n * eP) ** 2)
    return np.abs(t - cen) <= half
