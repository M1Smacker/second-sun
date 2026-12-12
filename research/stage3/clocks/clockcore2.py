"""Core for clock builder v2 (copy of v0 with two changes: 1-min timing floor; jackknife floor on eT0 and eP). Original doc:
Census clock builder v0 (Census Phase 1, T189 v2). Claude, 13 Dec 2026, 2:10 am.

Builds one eclipsing binary's eclipse clock from its OWN TESS light, starting from a catalogue prior.
Output: the same dict Petrova 1.0 windows() reads (P, T0, eT0, eP, wp, ws, phs) plus status and flags,
so a new clock plugs straight into the frozen window code without editing it.

Design rules come from RS-064 (research/notes/RS064-ECLIPSE-CLOCKS.md):
  1. refit on ALL sectors (catalogue clocks were fitted on sectors 1 to 26 and drift later);
  2. time each eclipse by a symmetric fit (centre set by both edges), never by the deepest point;
  3. straight-line fit to eclipse times; errors scaled by sqrt(reduced chi-square) when above 1;
  4. explicit 2P alias test (odd and even depths) and a per-year period consistency check;
  5. full-phase secondary search (T197 finder) with the new clock;
  6. a hard REFUSE outcome; a refusal is counted, never hidden.
All settings are fixed here before any design-star number was seen.
"""
import os
import sys
import pathlib
import numpy as np
from scipy.optimize import curve_fit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "t197"))
import secfind as SF     # flattening and secondary finder (T197), read-only use

MIN_SNR = 7.0          # an eclipse is timed only if its fitted depth is this many sigma
MIN_ECL = 4            # fewer timed primaries than this: REFUSE
MIN_SPAN = 3           # timed primaries must span at least this many cycles: REFUSE otherwise
CLIP = 4.0             # outlier clip on timing residuals (sigma), iterated
ALIAS_Z = 5.0          # odd and even depths differing by this many sigma: true period is 2P
YEAR_GAP = 150.0       # days; eclipse times split into groups at gaps longer than this
YEAR_Z = 3.0           # per-group period must agree with the global one within this many sigma
MAX_RMS_FRAC = 0.25    # timing residual RMS above this fraction of the width: REFUSE (clock not linear)
FILT_D = 1.0


def _gauss(x, c, d, s, b):
    return b - d * np.exp(-0.5 * ((x - c) / s) ** 2)


def _flatten(t, f):
    keep = np.ones(len(t), bool)
    fl = SF._flatten(t, f, keep, FILT_D)
    return fl


def _noise(r):
    r = r[np.isfinite(r)]
    return 1.4826 * np.median(np.abs(r - np.median(r))) if len(r) > 10 else np.nan


def time_eclipses(t, r, P, T0, w, search_half):
    """Fit each predicted eclipse inside +-search_half (days) of its prior time. r = flattened flux - 1.
    Returns rows (n, time, err, depth, depth_err)."""
    sig = _noise(r)
    out = []
    if not np.isfinite(sig) or sig <= 0:
        return out, sig
    n_all = np.unique(np.round((t - T0) / P))
    for n in n_all:
        tc = T0 + n * P
        k = np.abs(t - tc) <= search_half + w
        if k.sum() < 15:
            continue
        tt, rr = t[k], r[k]
        # coarse: box of width w slid over the search range (symmetric, both edges count)
        grid = np.arange(tc - search_half, tc + search_half + 1e-9, max(w / 20, 2 / 1440))
        best, bc = np.inf, None
        for g in grid:
            m = np.abs(tt - g) <= w / 2
            if m.sum() >= 4:
                v = rr[m].mean()
                if v < best:
                    best, bc = v, g
        if bc is None:
            continue
        # coverage: both halves of the eclipse must have data
        left = ((tt >= bc - w / 2) & (tt < bc)).sum(); right = ((tt > bc) & (tt <= bc + w / 2)).sum()
        if left < 3 or right < 3:
            continue
        m = np.abs(tt - bc) <= 1.5 * w
        try:
            p, cov = curve_fit(_gauss, tt[m], rr[m], p0=[bc, max(-best, sig), w / 4, 0.0],
                               sigma=np.full(m.sum(), sig), absolute_sigma=True, maxfev=4000)
        except Exception:
            continue
        e = np.sqrt(np.clip(np.diag(cov), 0, np.inf))
        if not (np.all(np.isfinite(e)) and p[1] > 0 and e[1] > 0 and 0 < p[2] < w and abs(p[0] - bc) < w / 2):
            continue
        if p[1] / e[1] < MIN_SNR:
            continue
        out.append((int(n), float(p[0]), float(max(e[0], 60 / 86400)), float(p[1]), float(e[1])))
    return out, sig


def linfit(n, T, e):
    """Weighted straight line T = T0 + n P with iterated clipping. Reference epoch at the weighted centre.
    Returns (P, T0ref, nref, eP, eT0, keep, chi2r)."""
    keep = np.ones(len(n), bool)
    for _ in range(5):
        w = 1 / e[keep] ** 2
        nref = np.round(np.sum(w * n[keep]) / np.sum(w))
        A = np.vstack([np.ones(keep.sum()), n[keep] - nref]).T
        cov = np.linalg.inv(A.T @ (A * w[:, None]))
        T0, P = cov @ (A.T @ (w * T[keep]))
        res = T - (T0 + (n - nref) * P)
        dof = max(keep.sum() - 2, 1)
        chi2r = float(np.sum((res[keep] / e[keep]) ** 2) / dof)
        scale = np.sqrt(max(chi2r, 1.0))
        new = np.abs(res / (e * scale)) <= CLIP
        if new.sum() < MIN_ECL or np.array_equal(new, keep):
            break
        keep = new
    eP, eT0 = float(np.sqrt(cov[1, 1]) * scale), float(np.sqrt(cov[0, 0]) * scale)
    idx = np.flatnonzero(keep)
    if len(idx) >= 4:                      # v2: leave-one-eclipse-out spread as a floor on both errors
        Ps, Ts = [], []
        for j in idx:
            k2 = keep.copy(); k2[j] = False
            w2 = 1 / e[k2] ** 2
            A2 = np.vstack([np.ones(k2.sum()), n[k2] - nref]).T
            c2 = np.linalg.inv(A2.T @ (A2 * w2[:, None]))
            a, b = c2 @ (A2.T @ (w2 * T[k2]))
            Ts.append(a); Ps.append(b)
        m = len(idx)
        eP = max(eP, float(np.sqrt((m - 1) / m * np.sum((np.array(Ps) - np.mean(Ps)) ** 2))))
        eT0 = max(eT0, float(np.sqrt((m - 1) / m * np.sum((np.array(Ts) - np.mean(Ts)) ** 2))))
    return float(P), float(T0), int(nref), eP, eT0, keep, chi2r, res


def width_from_fold(t, r, P, T0, w0, sig):
    """Total eclipse width (days) from the folded primary: span where the binned profile is below 10% of the depth,
    measured from the outermost bins still significantly low. Falls back to the prior width if unmeasurable."""
    ph = ((t - T0) / P + 0.5) % 1.0 - 0.5
    x = ph * P
    k = np.abs(x) <= 2 * w0
    if k.sum() < 30:
        return w0, False
    bw = max(w0 / 25, 2 / 1440)
    edges = np.arange(-2 * w0, 2 * w0 + bw, bw)
    idx = np.digitize(x[k], edges)
    xs, ms, es = [], [], []
    for i in np.unique(idx):
        v = r[k][idx == i]
        if len(v) >= 3:
            xs.append(np.mean(x[k][idx == i])); ms.append(np.median(v)); es.append(sig * 1.2533 / np.sqrt(len(v)))
    xs, ms, es = map(np.array, (xs, ms, es))
    if len(xs) < 10:
        return w0, False
    depth = -ms[np.argmin(np.abs(xs))] if np.any(np.abs(xs) < bw) else -ms.min()
    if depth <= 0:
        return w0, False
    low = (ms < -0.1 * depth) & (ms < -3 * es)
    if low.sum() < 2:
        return w0, False
    # contiguous run around zero
    order = np.argsort(xs); xs, low = xs[order], low[order]
    c = np.argmin(np.abs(xs))
    if not low[c]:
        return w0, False
    a = c
    while a > 0 and low[a - 1]:
        a -= 1
    b = c
    while b < len(xs) - 1 and low[b + 1]:
        b += 1
    wid = xs[b] - xs[a] + bw
    return float(wid), True


def build(t, f, prior):
    """t (BTJD days), f (normalised flux), prior: dict with P, T0, wp (days). Returns the clock dict."""
    P0, T00, w0 = float(prior["P"]), float(prior["T0"]), float(prior["wp"])
    out = dict(status="REFUSE", reason="", P=P0, T0=T00, eT0=np.nan, eP=np.nan, wp=w0, ws=np.nan, phs=np.nan,
               n_timed=0, span_cyc=0, chi2r=np.nan, flags=[], prior_offset_h=np.nan)
    if not (np.isfinite(P0) and P0 > 0 and np.isfinite(w0) and w0 > 0):
        out["reason"] = "prior has no period or width"; return out
    o = np.argsort(t); t, f = t[o], f[o]
    fl = _flatten(t, f)
    r = fl - 1
    ok = np.isfinite(r); t, r = t[ok], r[ok]
    if len(t) < 100:
        out["reason"] = "too little light"; return out
    # search range: wide enough for the prior's drift across the data, never more than a quarter period
    span_n = (t.max() - t.min()) / P0
    search = min(max(2 * w0, 0.004 * P0 * max(span_n, 1) ** 0.5, 2 / 24), P0 / 4)
    rows, sig = time_eclipses(t, r, P0, T00, w0, search)
    if len(rows) >= MIN_ECL:
        n, T, e, d, de = map(np.array, zip(*rows))
        P, T0, nref, eP, eT0, keep, chi2r, res = linfit(n, T, e)
        # second pass: re-time around the refined clock with a tight window (removes coarse-search mistakes)
        rows2, _ = time_eclipses(t, r, P, T0 - nref * P, w0, min(max(w0 / 2, 4 * np.median(e)), P0 / 4))
        if len(rows2) >= MIN_ECL:
            rows = rows2
            n, T, e, d, de = map(np.array, zip(*rows))
            P, T0, nref, eP, eT0, keep, chi2r, res = linfit(n, T, e)
    if len(rows) < MIN_ECL:
        out["reason"] = f"only {len(rows)} primaries timed (need {MIN_ECL})"; out["n_timed"] = len(rows); return out
    n, T, e, d, de = n[keep], T[keep], e[keep], d[keep], de[keep]
    span = int(n.max() - n.min())
    out.update(n_timed=int(len(n)), span_cyc=span, chi2r=round(chi2r, 3))
    if span < MIN_SPAN:
        out["reason"] = f"timed primaries span {span} cycles (need {MIN_SPAN})"; return out
    # alias test: odd and even depths
    odd = (n % 2) == 1
    if odd.sum() >= 2 and (~odd).sum() >= 2:
        do, dE = np.average(d[odd], weights=1 / de[odd] ** 2), np.average(d[~odd], weights=1 / de[~odd] ** 2)
        so, sE = 1 / np.sqrt(np.sum(1 / de[odd] ** 2)), 1 / np.sqrt(np.sum(1 / de[~odd] ** 2))
        z = abs(do - dE) / np.hypot(so, sE)
        if z >= ALIAS_Z and abs(do - dE) > 0.1 * max(do, dE):
            # true period is 2P: deeper set is the primary
            deeper_odd = do > dE
            P2 = 2 * P
            T0_2 = T0 + (P if ((nref % 2 == 1) != deeper_odd) else 0.0)
            out["flags"].append(f"alias: odd/even depths differ at {z:.1f} sigma, period doubled")
            prior2 = dict(P=P2, T0=T0_2, wp=w0, _doubled=True)
            res2 = build(t, r + 1, prior2) if not prior.get("_doubled") else None
            if res2 is not None and res2["status"] == "OK":
                res2["flags"] = out["flags"] + res2["flags"]
                return res2
            out["reason"] = "alias: period doubling indicated but the doubled clock failed"; return out
    # per-year consistency
    tg = np.split(np.arange(len(T)), np.where(np.diff(T) > YEAR_GAP)[0] + 1)
    for g in tg:
        if len(g) >= 3 and (n[g].max() - n[g].min()) >= 3:
            Pg, _, _, ePg, _, _, _, _ = linfit(n[g], T[g], e[g])
            zz = abs(Pg - P) / np.hypot(ePg, eP)
            if zz > YEAR_Z:
                out["flags"].append(f"year group at BTJD {T[g][0]:.0f}: period differs by {zz:.1f} sigma (timing not linear)")
    # widths
    T0_epoch = T0 - nref * P            # an epoch near the data, same clock
    wp, wok = width_from_fold(t, r, P, T0, w0, sig)
    if not wok:
        out["flags"].append("width not measurable; prior width kept")
    rms = float(np.sqrt(np.mean(res[keep] ** 2))) if keep.sum() else np.nan
    if np.isfinite(rms) and rms > MAX_RMS_FRAC * wp:
        out.update(reason=f"timing residual RMS {rms*1440:.1f} min is over {MAX_RMS_FRAC} of the width", P=P, T0=T0); return out
    out.update(status="OK", reason="", P=P, T0=T0, eT0=eT0, eP=eP, wp=wp, rms_min=round(rms * 1440, 2),
               prior_offset_h=round(float(((T0 - T00) / P0 - np.round((T0 - T00) / P0)) * P0 * 24), 3))
    # secondary with the new clock (T197 finder, full phase)
    cnew = dict(P=P, T0=T0, eT0=eT0, eP=eP, wp=wp, ws=np.nan, phs=np.nan)
    prim = np.abs(((t - T0) / P + 0.5) % 1.0 - 0.5) * P <= 0.75 * wp + 3 * np.hypot(eT0, eP * np.abs(np.round((t - T0) / P)))
    s = SF.find(t, r + 1, cnew, prim)
    if s.get("found"):
        out.update(phs=float(s["phs"]), ws=float(s["ws"]))
        out["sec_depth"] = s.get("depth")
    else:
        out["flags"].append("no secondary found: " + str(s.get("reason", "")))
    return out
