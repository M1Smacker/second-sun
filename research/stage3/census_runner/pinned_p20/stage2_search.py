"""Stage 2: trial search of about 50 G1 stars (Ahmed approved 2026-10-23: "Approve Stage 2 ... Stop and report before Stage 3").
FIRST REAL-DATA SEARCH. Real events are written ONLY to D:\\second-sun\\data\\stage2\\ (git-ignored). Never commit them; publish aggregates only.
Per (star, sector) group, every available product (SPOC 2-min, TESS-SPOC, QLP) is searched on the real curve and on the upside-down curve:
all catalogue periods masked, QLP limited to borrowed good-time windows, events flagged (gap edge, momentum dump, upside-down match, burst of
the same moment on other stars), distance to the masked eclipses recorded (leakage check), and the same dip looked up in the OTHER products
(rule C8). One dip is also injected into every product at the same time, to measure how many real dips each check would lose.
Usage: python stage2_search.py select | run [n_procs] | check"""
import sys, json, csv, pathlib, warnings, multiprocessing as mp
import numpy as np, pandas as pd
import lightkurve as lk
import audit_all as A
import dataset as DS
import vopts as V
from detect_v2 import (load, eclipse_mask_auto, find_events, detrend, bin10, bin_width, box_scores, DURS_H, veto,
                       good_windows, in_windows)
from audit_paths import noise

warnings.filterwarnings("ignore")
OUT = pathlib.Path(r"D:\second-sun\data\stage2")
GROUPS = OUT / "groups"
STARS = pathlib.Path(r"D:\second-sun\targets\stage2_stars.csv")
CONTROLS = {"Kepler-16": 299096355, "Kepler-38": 158316612, "Kepler-64": 170348142, "Kepler-453": 164457525, "Kepler-1647": 170344769}
BURST_D, FLIP_BURST_MIN = 0.1, 3


def select():
    per = pd.read_csv(r"D:\second-sun\research\audit-2026-10-23\per_star.csv")
    tg = pd.read_csv(r"D:\second-sun\targets\g1_targets.csv", comment="#").drop_duplicates("tic").set_index("tic")
    man = pd.read_csv(r"D:\second-sun\data\g1\manifest.csv").drop_duplicates("file")
    has_spoc = set(man[man.author == "SPOC"].tic)
    rows = [dict(tic=t, name=n, stratum="control") for n, t in CONTROLS.items()]
    pool = per[(per.best_rmin <= 15) & ~per.tic.isin(CONTROLS.values())].copy()
    pool["stratum"] = pd.cut(pool.tmag, [0, 11, 12, 14], right=False, labels=["bright<11", "mid11-12", "faint12+"])
    rng = np.random.default_rng(20261023)
    for s, g in pool.groupby("stratum", observed=True):
        for t in rng.choice(g.tic.values, size=min(15, len(g)), replace=False):
            rows.append(dict(tic=int(t), name="", stratum=s))
    df = pd.DataFrame(rows)
    df["kic"] = df.tic.map(tg.kic); df["tmag"] = df.tic.map(tg.tmag); df["has_spoc"] = df.tic.isin(has_spoc)
    df["best_rmin"] = df.tic.map(per.set_index("tic").best_rmin)
    df.to_csv(STARS, index=False)
    print(df.groupby("stratum", observed=True).agg(n=("tic", "size"), spoc=("has_spoc", "sum"), tmag=("tmag", "median"),
                                                  rmin=("best_rmin", "median")).to_string())


class Prod:
    """One product of one star-sector, prepared once: eclipses masked, detrended, binned; scores cached per box length."""
    def __init__(self, t, f, sign=1):
        self.t, self.f = t, (f if sign == 1 else 2 - f)
        tt, ff = detrend(self.t, self.f)
        self.bd = bin_width(tt); self.bt, self.bf = bin10(tt, ff, self.bd); self.cache = {}
        self.med = np.nanmedian(self.bf); self.meds = {}

    def scores(self, d):
        if d not in self.cache:
            w = max(3 * d / 24, 0.5) if "c1a" in V.ON else (5 * d / 24 if "c1c" in V.ON and 5 * d / 24 > 2.0 else None)
            if w:                                               # study switches c1a (window 3 x box, at least 0.5 d) and c1c (window 5 x box, long boxes only): own curve per box length
                tt, ff = detrend(self.t, self.f, window_d=w)
                bd = bin_width(tt); bt, bf = bin10(tt, ff, bd)
                self.meds[d] = np.nanmedian(bf); self.cache[d] = box_scores(bt, bf, d, bin_d=bd)
            else:
                self.cache[d] = box_scores(self.bt, self.bf, d, bin_d=self.bd)
        return self.cache[d]

    def events(self, thr=7.0):                                   # same logic as detect_v2.find_events, on cached scores
        cands = []
        for d in DURS_H:
            c, snr, m = self.scores(d)
            for i in np.where(np.nan_to_num(snr) >= thr)[0]:
                cands.append((snr[i], c[i], d, (self.meds.get(d, self.med) - m[i]) * 1e6))
        cands.sort(reverse=True); ev = []
        for snr, c, d, depth in cands:
            if all(abs(c - e["center"]) > 0.5 * max(d, e["dur_h"]) / 24 + 0.1 for e in ev):
                ev.append(dict(center=float(c), dur_h=d, snr=float(snr), depth_ppm=float(depth)))
        return ev

    def snr_near(self, center, dur_h):
        c, snr, _ = self.scores(dur_h)
        sel = (np.abs(c - center) < 0.5 * dur_h / 24 + 0.1) & np.isfinite(snr)
        return float(np.max(snr[sel])) if sel.any() else np.nan

    def exp_snr(self, depth_ppm, dur_h):
        """D6-5 (Census Petrova 1.1, 14 Dec 2026): the SNR this product would give a dip of `depth_ppm` at this box length = depth / its own box noise
        (box noise from the cached scores: (median - box mean) / SNR, median over the curve)."""
        c, snr, m = self.scores(dur_h)
        ok = np.isfinite(snr) & (np.abs(snr) > 0.5)
        if not ok.any():
            return np.nan
        sig = np.nanmedian(np.abs((self.meds.get(dur_h, self.med) - m[ok]) / snr[ok]))
        return float(depth_ppm * 1e-6 / sig) if sig > 0 else np.nan

    def snr_near_any(self, center):
        v = [self.snr_near(center, d) for d in DURS_H]
        return float(np.nanmax(v)) if np.isfinite(v).any() else np.nan


def mask_runs(t, f, periods):
    out = []
    for P in periods:
        keep, runs = eclipse_mask_auto(t, f, P)
        out.append((P, runs)); t, f = t[keep], f[keep]
    return t, f, out


def ecl_dist(center, runs_all):
    """Days (and eclipse widths) from a time to the nearest masked eclipse of any period of the star (0 inside a run)."""
    best = (np.nan, np.nan)
    for P, runs in runs_all:
        ph = (center % P) / P
        for a, b in runs:
            d = 0.0 if a <= ph <= b else min(abs(ph - a), abs(ph - b), abs(ph - a + 1), abs(ph - b - 1), abs(ph - a - 1), abs(ph - b + 1))
            if not np.isfinite(best[0]) or d * P < best[0]:
                best = (d * P, (b - a) * P)
    return best[0], (best[0] / best[1] if best[1] else np.nan)


S = {}


def _init():
    A._init()
    man = pd.read_csv(DS.MANIFEST).drop_duplicates("file")       # dataset.py: G1 by default, G2 when SS_SET=g2
    sp = man[man.author == "SPOC"]
    S["spoc_by_sector"] = {}
    for r in sp.itertuples():
        S["spoc_by_sector"].setdefault(int(r.file.split("-s")[1][:4]), r.path)
    a = pd.read_csv(DS.AUDIT / "audit_all.csv")
    S["burst"] = {}                                              # (sector, camera) -> (centres, tics) of upside-down events of ALL stars
    for r in a[a.flipped_events > 0].itertuples():
        for item in str(r.flipped_centers).split():
            S["burst"].setdefault((r.sector, r.camera), ([], []))
            S["burst"][(r.sector, r.camera)][0].append(float(item.split(":")[0])); S["burst"][(r.sector, r.camera)][1].append(r.tic)
    S["burst"] = {k: (np.array(v[0]), np.array(v[1])) for k, v in S["burst"].items()}
    S["dumps"] = {}


def dumps_for(sector):
    if sector not in S["dumps"]:
        p = S["spoc_by_sector"].get(sector)
        if p is None:
            S["dumps"][sector] = np.array([])
        else:
            lc = lk.read(p, quality_bitmask="none"); t = lc.time.value; q = np.asarray(lc.quality.value, int)
            d = t[(q & 32) > 0]; S["dumps"][sector] = d[np.isfinite(d)]
    return S["dumps"][sector]


def own_dumps(paths, sector):
    """FIX 113: momentum-dump times from this star's own SPOC files (barycentric for this star), so the dump window is not shifted by up to 599 s.
    Falls back to the sector's first SPOC file (the Petrova 1.2 behaviour) when the star has no SPOC file (QLP-only)."""
    out = []
    for p in paths:
        n = pathlib.Path(p).name.lower()
        if "qlp" in n:
            continue
        try:
            lc = lk.read(p, quality_bitmask="none"); t = lc.time.value; q = np.asarray(lc.quality.value, int)
            d = t[(q & 32) > 0]; out.append(d[np.isfinite(d)])
        except Exception:
            continue
    if out:
        return np.unique(np.concatenate(out))
    return dumps_for(sector)


def star_radius(paths):
    """RADIUS keyword (solar radii) from the first readable FITS primary header of the star; None if absent."""
    from astropy.io import fits
    for p in paths:
        try:
            r = fits.getheader(p, 0).get("RADIUS")
            if r is not None and float(r) > 0:
                return float(r)
        except Exception:
            continue
    return None


_CLOCK = None
def clock_periods(tic):
    """Binary periods of the star from the set's targets table (the same table Stage 3's Ephem reads)."""
    global _CLOCK
    if _CLOCK is None:
        tg = pd.read_csv(DS.TARGETS, comment="#"); _CLOCK = {}
        for q in tg.itertuples():
            if float(q.p_bin_d) > 0: _CLOCK.setdefault(int(q.tic), []).append(float(q.p_bin_d))
    return _CLOCK.get(int(tic), [])


def _product_rank(n):
    return 0 if (n.startswith("tess") and n.endswith("-s_lc.fits")) else 1 if "tess-spoc" in n else 2 if "_qlp_" in n else 9


COVER_MIN = 0.8   # FIX 165: a preferred file must cover at least this share of the half-hours that the sector's best-covered file has


def sector_files(paths, cols, min_pts):
    """FIX 165 (Petrova 2.0 draft, Claude 22 Dec 2026; Donnie 069): ONE good light file per sector. Every product file is read first; a file counts only
    with at least min_pts finite QUALITY 0 points and a positive median. Of those, the highest rank (SPOC 2-min, TESS-SPOC, QLP) wins unless it
    covers under COVER_MIN of the half-hours of the best-covered file; then the next rank is tried. Before, the rank was chosen by file name alone, so
    an empty or gappy preferred file hid a healthy one. Returns [(sector, t, flux)] with raw flux, by sector."""
    from astropy.io import fits
    by = {}
    for fn in sorted(pathlib.Path(paths[0]).parent.glob("*.fits")):
        r = _product_rank(fn.name)
        if r == 9: continue
        try:
            with fits.open(fn) as h:
                sec = h[0].header.get("SECTOR"); d = h[1].data; cn = d.columns.names; col = next(c for c in cols if c in cn)
                t = np.array(d["TIME"], float); f = np.array(d[col], float); q = np.array(d["QUALITY"]) if "QUALITY" in cn else np.zeros(len(t))
        except Exception:
            continue
        ok = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f = t[ok], f[ok]
        if len(t) < min_pts or not np.median(f) > 0: continue
        by.setdefault(sec, []).append((r, fn.name, len(np.unique(np.floor(t * 48))), t, f))
    out = []
    for sec in sorted(by, key=lambda x: (x is None, x)):
        L = sorted(by[sec], key=lambda x: x[:2]); most = max(x[2] for x in L)
        r = next(x for x in L if x[2] >= COVER_MIN * most); out.append((sec, r[3], r[4]))
    return out


def star_light(paths):
    """L17: the star's light over all sectors, QUALITY 0, each file normalised by its median, ONE good product per sector (FIX 160, FIX 165)."""
    L = sector_files(paths, ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX"), 51)
    return (np.concatenate([t for _, t, _ in L]), np.concatenate([f / np.median(f) for _, _, f in L])) if L else None


_DPL = {}


def deep_light(paths):
    """L22 (Petrova 1.6, 20 Dec 2026): every FITS file of the star, KSPSAP or PDCSAP or SAP, QUALITY 0, each file normalised and divided by a 1-day running median,
    with its sector. Same as research/stage3/lead/star_deep.load, which the L22 study (real 13 of 72 vs upside-down 0 of 52) and bench (0 of 551 top tier lost) used."""
    from astropy.io import fits
    from scipy.ndimage import median_filter
    T, Y, S = [], [], []
    # FIX 153 (Claude, 20 Dec 2026; Donnie 067 C): one product per sector (SPOC 2-min, then TESS-SPOC, then QLP), so the same moments are not counted
    # two or three times; each file is split at gaps over 0.5 d and the segment id replaces the sector, so no moving average runs across a gap or product seam.
    seg = 0
    for sec, t, f in sector_files(paths, ("KSPSAP_FLUX", "PDCSAP_FLUX", "SAP_FLUX"), 100):   # FIX 165: one GOOD product per sector
        try:
            o = np.argsort(t, kind="stable"); t, f = t[o], f[o]
            f = f / np.median(f); w = int(1.0 / np.median(np.diff(t))) | 1
            T.append(t); Y.append(f / median_filter(f, w, mode="nearest")); S.append(seg + np.concatenate([[0], np.cumsum(np.diff(t) > 0.5)])); seg = int(S[-1][-1]) + 1
        except Exception:
            continue
    return (np.concatenate(T), np.concatenate(Y), np.concatenate(S)) if T else None


def _deep_times(t, y, s):
    sm = np.ones(len(t))
    for sec in set(s):                              # FIX 153: s is a gap-free segment id (one product), not the sector
        ii = np.where(s == sec)[0]
        if len(ii) < 3: continue
        dt = np.median(np.diff(t[ii])); k = max(int(0.1 / dt), 1)
        if len(ii) < 2 * k + 1: continue            # FIX 153: a segment shorter than two windows has no interior (stays 1), and convolve would overrun it
        sm[ii] = np.convolve(y[ii], np.ones(k) / k, "same"); sm[ii[:k]] = 1; sm[ii[-k:]] = 1
    dmax = 1 - sm.min()
    if dmax < 0.01: return [], dmax
    T = []
    for i in np.argsort(sm):
        if 1 - sm[i] < 0.6 * dmax or len(T) >= 12: break
        if all(abs(t[i] - x) > 0.5 for x in T): T.append(t[i])
    return sorted(T), dmax


def _solve_P(t, y, T, dmax):
    # FIX 145 (20 Dec 2026, 5:35 am, before the 1.6 freeze): same answer as the first 1.6 build, found by binary search on sorted times instead of
    # scanning all the light for every orbit (a 95-file star took about an hour per call). Identity test: research/stage3/census/l22/solve_fast.py (7 of 7 stars).
    if len(T) < 2: return None
    T = np.array(T); best = None
    order = np.argsort(t, kind="stable"); ts = t[order]; tmin, tmax = t.min(), t.max()
    for P in np.arange(1.0, 120, 0.0005):
        r = (T - T[0]) / P
        if np.max(np.abs(r - np.round(r))) * P > 0.06: continue
        nchk = nfail = 0
        for k in range(int((tmin - T[0]) / P) - 1, int((tmax - T[0]) / P) + 2):
            e = T[0] + k * P
            lo = np.searchsorted(ts, np.nextafter(e - 0.1, -np.inf), "left"); hi = np.searchsorted(ts, np.nextafter(e + 0.1, np.inf), "right")   # widened by one float (Codex 063 B1), exact test below
            if hi - lo < 5: continue
            idx = np.sort(order[lo:hi]); idx = idx[np.abs(t[idx] - e) < 0.1]
            if len(idx) >= 5:
                nchk += 1; nfail += 1 - np.min(np.convolve(y[idx], np.ones(3) / 3, "valid")) < 0.3 * dmax
        if nfail <= int(0.15 * nchk): best = P
    return best


def _light_at_phase(t, y, P, E0, T, dur_h):
    import pandas as _pd
    ph = ((T - E0) / P) % 1; hw = dur_h / 2 / 24; far = np.abs(t - T) > 1.0; vals = []; hrs = []
    for k in range(int((t.min() - E0) / P) - 1, int((t.max() - E0) / P) + 2):
        c = E0 + (k + ph) * P
        if abs(c - T) <= 1.0: continue
        m = far & (np.abs(t - c) < 0.8 * hw)
        if m.sum() >= 3: vals.append(np.median(y[m])); hrs.append((max(len(np.unique(np.floor(t[m] * 24))), 1), int(m.sum())))
    if not vals: return float("nan"), float("nan")
    d = 1 - np.mean(vals); o = far & ~np.isnan(y)
    bv = _pd.Series(y[o]).groupby(np.floor(t[o] * 24)).median()
    sp = 1.4826 * np.median(np.abs(y[o] - np.median(y[o]))) * 1.25           # FIX 149 (Claude, 20 Dec 2026; same flaw as Codex 065 A1 found in L25):
    err = np.sqrt(sum(max(bv.std() ** 2 / h, sp ** 2 / n) for h, n in hrs)) / len(vals)   # each window's own error: red noise over its covered hours, or white noise over its points, whichever is larger
    return float(d), (float(d / err) if err > 0 else float("nan"))


DP_DUR = 4.0   # L22: one fold width for every event, as in the study and bench


def deep_rep_fields(dl, tic, e, kind):
    """L22 (Petrova 1.6): the binary period solved from the times of the star's deepest dips over ALL sectors (a star property, measured on real light, used for
    both arms, like the clock); the light at the event's phase on other orbits (more than 1 d away), at P and 2P. dp_f = that depth / event depth, dp_z = depth / red-noise error.
    The upside-down arm folds the upside-down light (2 - y), exactly as rep_fields does. Keys exist only with 'dp'."""
    if dl is None: return dict(dp_f=None, dp_z=None, dp_P=None)
    t, y, s = dl
    if tic not in _DPL:
        try:
            T, dmax = _deep_times(t, y, s)
        except Exception:
            T, dmax = [], None
        try:   # FIX 148 (Codex 065 A2): a period-search failure keeps the deep-dip times, which L25 needs without a period
            P0 = _solve_P(t, y, T, dmax) if len(T) else None
        except Exception:
            P0 = None
        _DPL[tic] = (T, P0)
    T, P = _DPL[tic]
    if not P: return dict(dp_f=None, dp_z=None, dp_P=None)
    yy = 2 - y if kind == "flip" else y; depth = abs(e["depth_ppm"]) / 1e6; best = (None, None); ok = None
    for PP in (P, 2 * P):
        d, z = _light_at_phase(t, yy, PP, T[0], e["center"], DP_DUR)
        if d == d and depth and (best[0] is None or d / depth > best[0]): best = (float(d / depth), z)
        if d == d and depth and z == z and d / depth >= 0.5 and z >= 3 and (ok is None or z > ok[1]): ok = (float(d / depth), z)
    if ok: best = ok   # FIX 146 (20 Dec 2026, 5:43 am, Codex 062 C1): a period that passes both tests wins, as in the L22 study and bench (either P or 2P)
    return dict(dp_f=best[0], dp_z=best[1], dp_P=float(P))


def offset_fields(dl, tic, e, kind):
    """L25 (Petrova 1.7, 20 Dec 2026; Ahmed's yes 11:57 am): period-free own-eclipse test. From the star's deep-dip times T (L22, all sectors, real light),
    take the deep dip T_j nearest the event (0.3 to 60 d away) and look at T_i + (event - T_j) for every other deep dip T_i: median light within
    +-0.8 x half of 4 h, more than 1 d from the event. of_f = depth there / event depth, of_z = depth / error; needs >= 2 predictions with data.
    Study: Census 2 tier-1 real 14 of 72, upside-down 0 of 52; bench 3 of 551 top-tier lost. Upside-down arm folds 2 - y. Keys exist only with 'of'."""
    if dl is None or tic not in _DPL: return dict(of_f=None, of_z=None)
    T = np.array(_DPL[tic][0]); t, y, s = dl
    if len(T) < 2: return dict(of_f=None, of_z=None)
    yy = 2 - y if kind == "flip" else y; c = e["center"]; j = int(np.argmin(np.abs(T - c)))
    if not (0.3 < abs(T[j] - c) <= 60): return dict(of_f=None, of_z=None)
    off = c - T[j]; hw = 4.0 / 2 / 24; far = np.abs(t - c) > 1.0; vals = []
    for i, Ti in enumerate(T):
        if i == j: continue
        m = far & (np.abs(t - (Ti + off)) < 0.8 * hw)
        if m.sum() >= 3: vals.append((np.median(yy[m]), int(m.sum())))
    if len(vals) < 2: return dict(of_f=None, of_z=None)
    sd = 1.4826 * np.median(np.abs(yy - np.median(yy))); d = 1 - np.mean([v for v, _ in vals]); err = sd * 1.25 * np.sqrt(sum(1.0 / k for _, k in vals)) / len(vals)   # FIX 147 (Codex 065 A1): each window's own error, equal-weight mean
    depth = abs(e["depth_ppm"]) / 1e6
    return dict(of_f=(float(d / depth) if depth else None), of_z=(float(d / err) if err > 0 else None))


_LP = {}


def light_periods(tic, t, y):
    """L18 (Petrova 1.4, Ahmed's yes 18 Dec 2026, 3:40 am): the binary period measured from the star's own light (periodcheck BLS, the same code as
    the lead check), with half and double it. A star property, measured on real light and used for both arms, like the clock."""
    if tic not in _LP:
        import periodcheck_l18 as PC
        try:
            m = PC.measure(t, y); P = float(m["P"]) if m.get("ok", True) and "P" in m else float("nan")
            P = PC.refine(t, y, P) if P == P and P > 0 else P
        except Exception:
            P = float("nan")
        _LP[tic] = [P, P / 2, 2 * P] if P == P and P > 0 else []
    return _LP[tic]


_EPH = None
def _clock_eph(tic):
    """L19: the clock's P, T0, primary and secondary widths and secondary phase from the set's targets table, or None when the table lacks them."""
    global _EPH
    if _EPH is None:
        tg = pd.read_csv(DS.TARGETS, comment="#"); _EPH = {}
        if all(c in tg.columns for c in ("P", "T0", "wp")):
            for q in tg.itertuples():
                try:
                    P, T0, wp = float(q.P), float(q.T0), float(q.wp)
                    ws = float(getattr(q, "ws", np.nan)); phs = float(getattr(q, "phs", np.nan))
                    if P > 0 and T0 == T0 and wp == wp: _EPH.setdefault(int(q.tic), (P, T0, wp, ws if ws == ws else wp, phs if phs == phs else 0.5))
                except (TypeError, ValueError):
                    pass
    return _EPH.get(int(tic))


_SP = {}


def second_periods(tic, t, y):
    """L19 (Petrova 1.5, 18 Dec 2026; bench cost 0 of 886 found plants, 0 of 551 top tier): a SECOND eclipsing binary in the same light.
    Measure the binary (periodcheck BLS, seeded with the clock period), mask its primary and phase 0.5 at 1.5x width, BLS on the rest = P2
    (dropped if a whole ratio of the binary period), then P2, P2/2, 2*P2. Measured on real light, used for both arms. Same code as l19_bench.py."""
    if tic not in _SP:
        import periodcheck_l18 as PC
        out = []
        try:
            cp = clock_periods(tic); k = _clock_eph(tic)
            if k is not None:   # census: the clock's own ephemeris and widths (same as l19_study.py, which gave 174 real vs 0 upside-down)
                P, T0, wp, ws, phs = k
            else:               # no clock widths (bench tables): measure them (same as l19_bench.py)
                m = PC.measure(t, y, pcat=cp[0]) if cp else PC.measure(t, y)
                P, T0, wp = float(m["P"]), float(m["T0"]), float(m["dur"]); ws, phs = wp, 0.5
            ph = ((t - T0) / P) % 1; d1 = np.abs((ph + 0.5) % 1 - 0.5) * P; d2 = np.abs(((ph - phs) + 0.5) % 1 - 0.5) * P
            keep = (d1 > 0.75 * wp) & (d2 > 0.75 * ws)
            if len(t) >= 500 and keep.sum() >= 500:
                q = PC.measure(t[keep], y[keep]); p2 = float(q["P"]) if q.get("ok", True) and "P" in q else float("nan")
                if p2 == p2: p2 = PC.refine(t[keep], y[keep], p2)
                if p2 == p2 and any(abs(p2 * n / Pb - 1) < 0.01 or abs(Pb * n / p2 - 1) < 0.01 for n in (1, 2, 3) for Pb in [P] + list(cp)): p2 = float("nan")
                if p2 == p2 and p2 > 0: out = [p2, p2 / 2, 2 * p2]
        except Exception:
            out = []
        _SP[tic] = out
    return _SP[tic]


def rep_fields(light, tic, e, kind):
    """L17 repeat test at the clock period P: fold the star's light (more than 1 d from the event), median in +-0.067 d of the event phase
    against a side band 3 to 6 half-widths away. rep_f = repeat depth / event depth, rep_s = repeat depth / its error. Keys exist only with 'rp'."""
    if light is None:
        return {}
    t, y = light
    known = list(clock_periods(tic)); fitted = (light_periods(tic, t, y) if "lp" in V.ON else []) + (second_periods(tic, t, y) if "sb" in V.ON else [])   # L18, L19: periods measured from the REAL light
    Ps = [(P, 1) for P in known] + [(P, 2) for P in fitted]   # FIX 166 (Petrova 2.0 draft, Claude 22 Dec 2026; Donnie 069): a period fitted to this same light
    # can always link the event to ONE other dip, so it needs light on at least 2 other orbits; the binary's own clock needs 1. Case: 96 samples, all from one earlier eclipse.
    if kind == "flip": y = 2 - y
    best = (None, None); ok = None
    for P, need in Ps:
        c, hw, depth = e["center"], 0.4 * 4 / 24, abs(e["depth_ppm"])
        o = np.abs(t - c) > 1.0; ph = ((t[o] - c) / P + 0.5) % 1 - 0.5; m = np.abs(ph) < hw / P
        b = (np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)
        if m.sum() < 10 or b.sum() < 10 or not depth: continue
        if need > 1 and (np.unique(np.round((t[o][m] - c) / P), return_counts=True)[1] >= 3).sum() < need: continue   # FIX 166
        yb, ym = y[o][b], y[o][m]; d = np.median(yb) - np.median(ym)
        err = 1.4826 * np.median(np.abs(ym - np.median(ym))) * 1.25 / np.sqrt(m.sum()) + 1.4826 * np.median(np.abs(yb - np.median(yb))) * 1.25 / np.sqrt(b.sum())
        f, sg = 1e6 * d / depth, (d / err if err > 0 else float("nan"))
        if best[0] is None or f > best[0]: best = (float(f), float(sg))
        if "rw" in V.ON and f >= 0.5 and sg == sg and sg >= 8 and (ok is None or sg > ok[1]): ok = (float(f), float(sg))   # L24 (Petrova 1.7)
    if ok: best = ok   # L24 (Petrova 1.7, 20 Dec 2026; Donnie 066 C2): a period that passes both repeat tests wins over a larger noisy ratio
    return dict(rep_f=best[0], rep_s=best[1])


def burst_n(sector, camera, center, own_tic):
    c, tics = S["burst"].get((sector, camera), (np.array([]), np.array([])))
    near = np.abs(c - center) < BURST_D
    return len(set(tics[near]) - {own_tic})


def prepare(path):
    path = pathlib.Path(path); tic = A.tic_of(path.name)
    t, f, nfill, info = load(str(path), info=True)
    sec, cam, ccd = A.head(path)
    meta = dict(tic=tic, file=path.name, product=info["product"], sector=sec, camera=cam, ccd=ccd, column=info["column"],
               cadence_min=info["cadence_min"], win_src="")
    if info["needs_windows"]:
        nbw, nn = A.neighbour_windows(sec, cam, ccd, tic)
        own = next((p for p in path.parent.glob(f"tess*-s{sec:04d}-{tic:016d}-*_lc.fits")), None)
        if own is not None:
            k = in_windows(t, good_windows(str(own))); meta["win_src"] = "own SPOC"
        elif nn >= 2:
            k = in_windows(t, nbw); meta["win_src"] = "neighbours"
        else:
            return None, {**meta, "status": "no safe windows"}
        t, f = t[k], f[k]
    if len(t) < 200:
        return None, {**meta, "status": "too little data"}
    dt = np.diff(t); edges = np.concatenate([t[:-1][dt > 0.25], t[1:][dt > 0.25], [t.min(), t.max()]])
    if "p1" in V.ON:                                             # Petrova 1.0 (vopts.py): catalogue windows + repeat lane; info (offset, epoch, recovered light) goes to the group meta
        import petrova_mask as PM
        t, f, runs, meta["p1"] = PM.mask_runs(t, f, A.PER.get(tic, []), tic)
    else:
        t, f, runs = mask_runs(t, f, A.PER.get(tic, []))
    if len(t) < 200:
        return None, {**meta, "status": "too little data after masking"}
    return dict(t=t, f=f, runs=runs, edges=edges, meta=meta), {**meta, "status": "ok", "n_searched": len(t)}


def do_group(args):
    tic, sector, paths = args
    out = GROUPS / f"{tic}_{sector}.json"
    if out.exists():
        return str(out)
    res = dict(tic=tic, sector=sector, meta=[], events=[], inj=[])
    prods = {}
    for p in paths:
        try:
            d, m = prepare(p)
        except Exception as e:
            res["meta"].append(dict(file=pathlib.Path(p).name, status=f"ERROR {type(e).__name__}: {str(e)[:80]}")); continue
        res["meta"].append(m)
        if d is not None:
            d["real"], d["flip"] = Prod(d["t"], d["f"]), Prod(d["t"], d["f"], -1)
            prods[d["meta"]["product"]] = d
    dumps = own_dumps(paths, sector)
    rstar = star_radius(paths)
    dp_light = deep_light(paths) if "dp" in V.ON else None   # L22 (Petrova 1.6)
    rep_light = star_light(paths) if "rp" in V.ON else None   # L17 (Petrova 1.3): all of the star's light, every sector, for the repeat test                # L16 (Petrova 1.3): the star's radius from the FITS header, for the size check in Stage 3          # FIX 113 (Petrova 1.3, 17 Dec 2026): the star's own QUALITY bit 32 times when it has a SPOC file
    for name, d in prods.items():
        m = d["meta"]
        real, flip = d["real"].events(), d["flip"].events()
        none = np.array([])
        kept_r, _ = veto(real, d["edges"], dumps, flip, flip_action="flag")
        kept_f, _ = veto(flip, d["edges"], dumps, [], flip_action="flag")
        for kind, evs, key in (("real", kept_r, "real"), ("flip", kept_f, "flip")):
            for e in evs:
                others = [o for n2, o in prods.items() if n2 != name]
                c8 = [o[key].snr_near(e["center"], e["dur_h"]) for o in others]
                c8 = [x for x in c8 if np.isfinite(x)]
                c8x = [o[key].exp_snr(abs(e["depth_ppm"]), e["dur_h"]) for o in others]; c8x = [x for x in c8x if np.isfinite(x)]
                ed, ew = ecl_dist(e["center"], d["runs"])
                p1x = {}
                if "p1" in V.ON and m.get("p1"):                 # keys exist only with the switch on, so a default run writes exactly what it always wrote
                    import petrova_mask as PM
                    q = m["p1"]
                    p1x = dict(p1_P=q["P"], p1_T0=q["T0"], p1_off=q["off"], recovered=PM.in_recovered(e["center"], q["recovered"]))
                res["events"].append(dict(kind=kind, tic=tic, sector=sector, rstar=rstar, **rep_fields(rep_light, tic, e, kind), **(deep_rep_fields(dp_light, tic, e, kind) if "dp" in V.ON else {}), **(offset_fields(dp_light, tic, e, kind) if "of" in V.ON else {}), camera=m["camera"], ccd=m["ccd"], product=name,
                                          column=m["column"], center=round(e["center"], 4), dur_h=e["dur_h"], snr=round(e["snr"], 2),
                                          depth_ppm=round(e["depth_ppm"]), flags="; ".join(e["flags"]),
                                          ecl_d=ed, ecl_w=ew, c8_best=max(c8) if c8 else None, c8_n=len(c8), c8_exp=(max(c8x) if c8x else None),
                                          burst_n=burst_n(sector, m["camera"], e["center"], tic), **p1x))
    # injection: the SAME dip in every product at the same time (what a real astrophysical dip would do)
    if prods:
        a = max(prods.values(), key=lambda d: d["t"].max() - d["t"].min())
        seg = np.split(np.arange(len(a["t"])), np.where(np.diff(a["t"]) > 0.25)[0] + 1)
        s = max(seg, key=lambda i: a["t"][i[-1]] - a["t"][i[0]]); tc = 0.5 * (a["t"][s[0]] + a["t"][s[-1]])
        n8 = noise(a["t"], a["f"], 8.0)
        if np.isfinite(n8):
            depth = float(np.clip(12 * n8, 1500, 40000)); snr_inj = {}
            for name, d in prods.items():
                fi = d["f"].copy(); fi[np.abs(d["t"] - tc) < 4 / 24] -= depth * 1e-6
                snr_inj[name] = Prod(d["t"], fi).snr_near_any(tc)
            for na, sa in snr_inj.items():
                for nb, sb in snr_inj.items():
                    if na != nb:
                        res["inj"].append(dict(tic=tic, sector=sector, A=na, B=nb, depth_ppm=round(depth), snr_A=sa, snr_B=sb))
    json.dump(res, open(out, "w"), default=lambda o: None if o != o else float(o))
    return str(out)


def groups():
    st = pd.read_csv(STARS)
    g = {}
    for tic in st.tic:
        for p in sorted((DS.DATA / str(tic)).glob("*.fits")):
            sec = A.head(p)[0]
            g.setdefault((int(tic), int(sec)), []).append(str(p))
    return [(t, s, ps) for (t, s), ps in sorted(g.items())]


def safe(a):
    try:
        return do_group(a)
    except Exception as e:
        return f"ERROR {a[0]} {a[1]}: {type(e).__name__}: {str(e)[:100]}"


if __name__ == "__main__":
    mode = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True); GROUPS.mkdir(exist_ok=True)
    if mode == "select":
        select()
    elif mode == "check":                                        # Prod.events() must equal detect_v2.find_events on the same data
        _init(); tic, sec, paths = groups()[0]
        d, m = prepare(paths[0]); ev = find_events(d["t"], d["f"]); pe = Prod(d["t"], d["f"]).events()
        assert len(ev) == len(pe) and all(abs(a["center"] - b["center"]) < 1e-6 and abs(a["snr"] - b["snr"]) < 1e-6 for a, b in zip(ev, pe)), (ev[:2], pe[:2])
        print("check ok:", len(ev), "events identical in Prod.events() and find_events() on", m["file"][:40])
    else:
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        gl = groups(); print(f"{len(gl)} star-sector groups", flush=True)
        with mp.Pool(n, initializer=_init) as pool:
            for i, r in enumerate(pool.imap_unordered(safe, gl), 1):
                if r.startswith("ERROR"):
                    print(r, flush=True)
                if i % 25 == 0:
                    print(f"{i}/{len(gl)}", flush=True)
        print("STAGE2 SEARCH DONE", flush=True)
