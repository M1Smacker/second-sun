"""FIX 161 (Claude, 21 Dec 2026): refine a binary's period from its own deepest dips before the clock is built.
The catalogue period can be a few hundredths of a day off; over 100+ cycles the predicted eclipses drift by days and the clock refuses
(TIC 259151170: catalogue 17.301 d, true about 17.3226 d, 2.2 d drift). Dips: runs of >= 3 points below 1 - 5 MAD (one product per sector,
each file divided by a 1-day running median), group depth = median of its 3 lowest points; keep groups at >= 0.1 of the deepest.
Period: scan +-0.5% of the catalogue value (and the catalogue value itself), count dips on whole cycles of the deepest dip within 1.5 h;
also count half-cycles as a secondary. Return the refined P and T0 (deepest dip) only if it puts at least 4 dips on whole cycles AND at least
2 more than the catalogue period does; else None (the caller keeps the catalogue path unchanged)."""
import glob, pathlib, numpy as np
from astropy.io import fits
from scipy.ndimage import median_filter
rank = lambda n: 0 if (n.startswith("tess") and n.endswith("-s_lc.fits")) else 1 if "tess-spoc" in n else 2 if "_qlp_" in n else 9
def files(folder, min_pts=100, cover=0.8):
    """FIX 165 (22 Dec 2026): one GOOD file per sector, the same choice as pinned_p20/stage2_search.sector_files: at least min_pts finite QUALITY 0 points, a
    positive median, and at least 80% of the half-hours of the sector's best-covered file; then the higher rank wins."""
    by = {}
    for f in sorted(glob.glob(str(pathlib.Path(folder) / "*.fits"))):
        n = pathlib.Path(f).name
        if rank(n) == 9: continue
        try:
            with fits.open(f) as h:
                s = h[0].header.get("SECTOR"); d = h[1].data; cn = d.columns.names; t = np.array(d["TIME"], float)
                col = next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in cn); y = np.array(d[col], float); q = np.array(d["QUALITY"])
        except Exception: continue
        ok = np.isfinite(t) & np.isfinite(y) & (q == 0); t, y = t[ok], y[ok]
        if len(t) < min_pts or not np.median(y) > 0: continue
        by.setdefault(s, []).append((rank(n), n, len(np.unique(np.floor(t * 48))), t, y))
    for L in by.values():
        L.sort(key=lambda x: x[:2]); most = max(x[2] for x in L); r = next(x for x in L if x[2] >= cover * most); yield r[3], r[4]
def dips(folder):
    G = []
    for t, y in files(folder):
        y = y / np.median(y); cad = np.median(np.diff(t)); w = max(5, int(round(1.0 / cad)) | 1)
        y = y / median_filter(y, size=w, mode="nearest"); mad = 1.4826 * np.median(np.abs(y - np.median(y)))
        low = np.flatnonzero(y < 1 - 5 * mad)
        if len(low) == 0: continue
        for g in np.split(low, np.flatnonzero(np.diff(t[low]) > 0.3) + 1):
            if len(g) >= 3: G.append((float(t[g[np.argmin(y[g])]]), float(1 - np.median(np.sort(y[g])[:3]))))
    if not G: return np.array([]), np.array([])
    tm, dp = np.array(G).T; k = dp >= 0.1 * dp.max(); return tm[k], dp[k]   # 0.1 not 0.5: secondaries can be 5x shallower than primaries (TIC 259151170)
def count(tm, t0, P, tol=1.5 / 24):
    n = (tm - t0) / P; return len(np.unique(np.round(n[np.abs(n - np.round(n)) * P < tol])))   # FIX 168: whole cycles with a dip, not dips (one eclipse can split in two)
def refine(folder, cat_P, min_on=4, min_gain=2):
    tm, dp = dips(folder)
    if len(tm) < min_on or not np.isfinite(cat_P) or cat_P <= 0: return None
    t0 = tm[np.argmax(dp)]
    def score(P): return max(count(tm, t, P) for t in tm[np.argsort(-dp)[:5]])
    k_cat = score(cat_P); grid = cat_P * (1 + np.linspace(-0.005, 0.005, 4001)); ks = np.array([score(p) for p in grid])
    if ks.max() < min_on or ks.max() < k_cat + min_gain: return None
    P = float(np.median(grid[ks == ks.max()]))
    t0 = max(tm[np.argsort(-dp)[:5]], key=lambda t: count(tm, t, P))            # FIX 168: the anchor that earned the score, not simply the deepest dip
    on = [t for t in tm if count(np.array([t]), t0, P) == 1]                    # least-squares P from dips on whole cycles of t0
    if len(on) >= 3:
        n = np.round((np.array(on) - t0) / P); A = np.vstack([np.ones_like(n), n]).T; T0, P = np.linalg.lstsq(A, np.array(on), rcond=None)[0]
    else: T0 = t0
    off = [t for t in tm if count(np.array([t]), T0, P) == 0]                   # secondary phase: off-cycle dips that agree within 1.5 h
    phs = np.nan
    if len(off) >= 2:
        ph = ((np.array(off) - T0) / P) % 1; best = max(ph, key=lambda x: int((np.abs(((ph - x + 0.5) % 1) - 0.5) * P < 1.5 / 24).sum()))
        agree = ph[np.abs(((ph - best + 0.5) % 1) - 0.5) * P < 1.5 / 24]
        if len(agree) >= 2: phs = float(np.median(agree))
    if count(tm, T0, P) < max(min_on, k_cat + min_gain): return None             # FIX 168: the returned P and T0 must still hold the support
    return dict(P=float(P), T0=float(T0), phs=phs, n_on=int(ks.max()), n_on_cat=int(k_cat), n_dips=int(len(tm)))
