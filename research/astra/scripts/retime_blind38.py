"""Independent timing pass for the authorized 38-star T200 design sample.

This file intentionally does not import project pipeline, clock-builder, or T200 code.
It prints aggregate counts only. Per-star identifiers and timing measurements are
written only to data/astra/057, as required by brief 057.
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

os.environ["NUMBA_NUM_THREADS"] = "2"

import numpy as np
from astropy.io import fits


ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
SOURCE = DATA / "t200" / "blind38_stars.csv"
OUT = DATA / "astra" / "057"
TIMES_OUT = OUT / "times"
SUMMARY = OUT / "blind38_codex.csv"
PROGRESS = OUT / "progress.json"

SECTOR_GAP_D = 0.5
MIN_EVENT_SNR = 2.5
CHI2_ALERT = 3.0
SLOPE_ALERT_Z = 3.0
OPPOSED_SLOPE_Z = 2.0
MAX_SEARCH_D = 0.5


def progress(state: str, done: int, total: int, note: str = "") -> None:
    payload = {
        "state": state,
        "done": int(done),
        "total": int(total),
        "updated_local": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "expected_finish_local": "2026-12-14 16:00:00 +03:00",
        "note": note,
    }
    PROGRESS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def rows_without_comments(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        lines = [line for line in f if line.strip() and not line.lstrip().startswith("#")]
    return list(csv.DictReader(lines))


def weighted_fit(x: np.ndarray, y: np.ndarray, err: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    w = 1.0 / np.maximum(err, 1e-10) ** 2
    xtw = x.T * w
    cov = np.linalg.pinv(xtw @ x)
    beta = cov @ (xtw @ y)
    return beta, cov


def median_scatter(x: np.ndarray) -> float:
    if x.size < 3:
        return float("nan")
    med = np.nanmedian(x)
    return float(1.4826 * np.nanmedian(np.abs(x - med)))


def expected_centres(t0: float, period: float, phase: float, lo: float, hi: float,
                     width: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n0 = math.floor((lo - t0) / period) - 1
    n1 = math.ceil((hi - t0) / period) + 1
    cycles = np.arange(n0, n1 + 1, dtype=int)
    prim = t0 + cycles * period
    sec = t0 + (cycles + phase) * period
    centres = np.concatenate((prim, sec))
    kinds = np.concatenate((np.zeros(len(cycles), dtype=int), np.ones(len(cycles), dtype=int)))
    cyc = np.concatenate((cycles, cycles))
    order = np.argsort(centres)
    return centres[order], kinds[order], cyc[order]


def detrend_sector(t: np.ndarray, flux: np.ndarray, ferr: np.ndarray,
                   t0: float, period: float, phase: float,
                   wp: float, ws: float) -> tuple[np.ndarray, np.ndarray, float]:
    """Interpolate half-day medians using only cadences outside predicted eclipses."""
    wmax = max(wp, ws, 0.04)
    centres, kinds, _ = expected_centres(t0, period, phase, float(t.min()), float(t.max()), wmax)
    widths = np.where(kinds == 0, wp, ws)
    outside = np.ones(t.size, dtype=bool)
    for centre, width in zip(centres, widths):
        outside &= np.abs(t - centre) > max(0.8 * width, 0.035)
    if outside.sum() < max(8, int(0.15 * t.size)):
        outside[:] = True
    bin_id = np.floor((t - t.min()) / SECTOR_GAP_D).astype(int)
    nb = int(bin_id.max()) + 1
    bx = np.arange(nb, dtype=float) * SECTOR_GAP_D + t.min() + SECTOR_GAP_D / 2
    by = np.full(nb, np.nan)
    for b in range(nb):
        sel = (bin_id == b) & outside
        if sel.sum() >= 2:
            by[b] = np.nanmedian(flux[sel])
    good = np.isfinite(by) & (by > 0)
    if good.sum() < 2:
        baseline = np.full(t.size, np.nanmedian(flux))
    else:
        baseline = np.interp(t, bx[good], by[good], left=by[good][0], right=by[good][-1])
    norm = flux / baseline
    norm_err = ferr / baseline
    noise = median_scatter(norm[outside] - np.nanmedian(norm[outside]))
    if not np.isfinite(noise) or noise <= 0:
        noise = median_scatter(np.diff(norm)) / math.sqrt(2)
    if not np.isfinite(noise) or noise <= 0:
        noise = 0.003
    # A formal pipeline error is a lower bound only. The measured out-of-eclipse
    # scatter includes residual stellar and camera noise and prevents tiny errors.
    err = np.maximum(np.abs(norm_err), noise)
    return norm, err, float(noise)


def template_shape(dt: np.ndarray, width: float) -> np.ndarray:
    half = max(width / 2.0, 0.015)
    r = np.abs(dt) / half
    flat = 0.55
    shape = np.zeros(dt.size)
    shape[r <= flat] = 1.0
    ramp = (r > flat) & (r < 1.0)
    shape[ramp] = (1.0 - r[ramp]) / (1.0 - flat)
    return shape


def fit_event(t: np.ndarray, f: np.ndarray, e: np.ndarray, sector: np.ndarray,
              predicted: float, width: float, period: float,
              sigma_noise: float) -> dict[str, float | int] | None:
    cadence = float(np.nanmedian(np.diff(t))) if t.size > 1 else 0.02
    search = min(MAX_SEARCH_D, max(0.18, 2.0 * width), 0.4 * period)
    radius = max(2.0 * width, 0.12)
    local = np.abs(t - predicted) <= search + radius
    if local.sum() < 6:
        return None
    tt, ff, ee, ss = t[local], f[local], e[local], sector[local]
    # Establish a robust local line from the sidebands; the event template fit
    # below re-estimates it at every trial centre.
    step = max(min(cadence / 2.0, 0.005), 0.001)
    shifts = np.arange(-search, search + step / 2.0, step)
    if shifts.size > 301:
        shifts = np.linspace(-search, search, 301)
    chi = np.full(shifts.size, np.inf)
    coeffs: list[np.ndarray | None] = [None] * shifts.size
    covs: list[np.ndarray | None] = [None] * shifts.size
    dts = tt - predicted
    weights = 1.0 / np.maximum(ee, sigma_noise) ** 2
    for i, shift in enumerate(shifts):
        center = predicted + shift
        use = np.abs(tt - center) <= radius
        if use.sum() < 5:
            continue
        shape = template_shape(tt[use] - center, width)
        if np.count_nonzero(shape > 0) < 2 or np.count_nonzero(shape == 0) < 2:
            continue
        x = np.column_stack((np.ones(use.sum()), tt[use] - center, -shape))
        beta, cov = weighted_fit(x, ff[use], np.sqrt(1.0 / weights[use]))
        if beta[2] <= 0:
            continue
        resid = ff[use] - x @ beta
        chi[i] = float(np.sum(weights[use] * resid**2))
        coeffs[i] = beta
        covs[i] = cov
    if not np.isfinite(chi).any():
        return None
    k = int(np.nanargmin(chi))
    if coeffs[k] is None or covs[k] is None:
        return None
    center = predicted + shifts[k]
    # Three-point parabolic interpolation around the best grid point.
    if 0 < k < len(shifts) - 1 and np.all(np.isfinite(chi[k - 1:k + 2])):
        den = chi[k - 1] - 2 * chi[k] + chi[k + 1]
        if den > 0:
            offset = 0.5 * (chi[k - 1] - chi[k + 1]) / den
            if abs(offset) <= 1:
                center += offset * (shifts[k + 1] - shifts[k])
    beta = coeffs[k]
    cov = covs[k]
    snr = float(beta[2] / max(math.sqrt(max(cov[2, 2], 0.0)), 1e-12))
    if snr < MIN_EVENT_SNR:
        return None
    # Profile-likelihood 1-sigma width. Scale up for any excess local residual
    # scatter, and impose the cadence sampling floor.
    threshold = chi[k] + 1.0
    left = k
    while left > 0 and chi[left] <= threshold:
        left -= 1
    right = k
    while right < len(chi) - 1 and chi[right] <= threshold:
        right += 1
    if left < k and right > k:
        sigma_t = 0.5 * (shifts[right] - shifts[left]) / 1.0
    else:
        sigma_t = max(cadence / math.sqrt(12.0), width / max(2.0 * snr, 1.0))
    use = np.abs(tt - center) <= radius
    dof = max(int(use.sum()) - 3, 1)
    red = chi[k] / dof
    sigma_t *= math.sqrt(max(float(red), 1.0))
    sigma_t = max(float(sigma_t), cadence / math.sqrt(12.0))
    # Sector id nearest to the fitted centre.
    sidx = int(np.argmin(np.abs(tt - center)))
    return {
        "predicted_btjd": float(predicted), "time_btjd": float(center),
        "sigma_d": sigma_t, "depth_frac": float(beta[2]), "snr": snr,
        "sector": int(ss[sidx]), "local_redchi2": float(red),
    }


def slope_stats(t: np.ndarray, y: np.ndarray, err: np.ndarray) -> tuple[float, float, float]:
    if t.size < 4:
        return float("nan"), float("nan"), float("nan")
    xday = t - np.average(t, weights=1 / np.maximum(err, 1e-8) ** 2)
    x = np.column_stack((np.ones(t.size), xday))
    beta, cov = weighted_fit(x, y, err)
    slope = float(beta[1] * 365.25)
    se = float(math.sqrt(max(cov[1, 1], 0.0)) * 365.25)
    return slope, se, slope / se if se > 0 else float("nan")


def reduced_chi(resid: np.ndarray, err: np.ndarray, params: int) -> float:
    if resid.size <= params:
        return float("nan")
    return float(np.sum((resid / np.maximum(err, 1e-10)) ** 2) / (resid.size - params))


def summarize_saved(row: dict[str, str], time_rows: list[dict[str, str]]) -> dict[str, str]:
    """Rebuild the per-star fit and diagnostics from already saved eclipse times."""
    events = [dict(e) for e in time_rows]
    prim = [e for e in events if e["kind"] == "primary"]
    sec = [e for e in events if e["kind"] == "secondary"]
    sectors = len({int(e["sector"]) for e in events})
    if len(prim) < 3 or len(sec) < 3:
        return {"tic": row["tic"], "list": row["list"], "label": "CANNOT-TIME",
                "fits_sectors": str(sectors), "timings_total": str(len(events)),
                "primary_n": str(len(prim)), "secondary_n": str(len(sec))}
    y = np.array([float(e["time_btjd"]) for e in events])
    er = np.array([float(e["sigma_d"]) for e in events])
    cyc = np.array([int(e["cycle"]) for e in events], dtype=float)
    issec = np.array([1.0 if e["kind"] == "secondary" else 0.0 for e in events])
    design = np.column_stack((np.ones(len(events)), cyc, issec))
    beta, cov = weighted_fit(design, y, er)
    resid = y - design @ beta
    for e, rr in zip(events, resid): e["clock_resid_d"] = float(rr)
    pidx = np.array([e["kind"] == "primary" for e in events]); sidx = ~pidx
    pr, sr = resid[pidx], resid[sidx]; pe, se = er[pidx], er[sidx]
    pt, st = y[pidx], y[sidx]
    pairp = {int(e["cycle"]): e for e in events if e["kind"] == "primary"}
    pairs = []
    for e in events:
        if e["kind"] != "secondary" or int(e["cycle"]) not in pairp: continue
        p = pairp[int(e["cycle"])]
        rp, rs = float(p["clock_resid_d"]), float(e["clock_resid_d"])
        ep, es = float(p["sigma_d"]), float(e["sigma_d"])
        pairs.append({"cycle": int(e["cycle"]), "time": (float(p["time_btjd"])+float(e["time_btjd"]))/2,
                      "common": (rp+rs)/2, "difference": (rp-rs)/2,
                      "err": .5*math.sqrt(ep*ep+es*es),
                      "sector": int(p["sector"]) if int(p["sector"])==int(e["sector"]) else -1,
                      "p_resid": rp, "s_resid": rs})
    common=np.array([p["common"] for p in pairs]); diff=np.array([p["difference"] for p in pairs])
    pairerr=np.array([p["err"] for p in pairs]); pairtime=np.array([p["time"] for p in pairs])
    pslope,pse,pz=slope_stats(pt,pr,pe); sslope,sse,sz=slope_stats(st,sr,se)
    dslope,dse,dz=slope_stats(pairtime,np.array([p["p_resid"] for p in pairs])*2,pairerr*2) if len(pairs)>=4 else (float("nan"),)*3
    apslope,apse,apsz=slope_stats(pairtime,-2*diff,pairerr*2) if len(pairs)>=4 else (float("nan"),)*3
    pchi=reduced_chi(pr,pe,2); schi=reduced_chi(sr,se,2)
    cchi=reduced_chi(common,pairerr,2); dchi=reduced_chi(diff,pairerr,1)
    groups=defaultdict(list)
    for i,p in enumerate(pairs):
        if p["sector"]>=0: groups[int(p["sector"])].append(i)
    good=[ix for ix in groups.values() if len(ix)>=2]; between=within=ratio=float("nan")
    if len(good)>=3:
        bchi=bdf=wchi=wdf=0
        for ix0 in good:
            ix=np.array(ix0,dtype=int); w=1/np.maximum(pairerr[ix],1e-8)**2
            mean=float(np.average(common[ix],weights=w)); me=math.sqrt(1/float(np.sum(w)))
            bchi+=(mean/me)**2; bdf+=1
            wchi+=float(np.sum(((common[ix]-mean)/pairerr[ix])**2)); wdf+=len(ix)-1
        between=bchi/max(bdf,1); within=wchi/max(wdf,1); ratio=between/max(within,1e-9)
    phase=float(beta[2]/beta[1])%1 if beta[1]>0 else float("nan")
    mederr=float(np.median(er)); medwidth=float(np.median([float(row["wp"])]*len(prim)+[float(row["ws"])]*len(sec)))
    if np.isfinite(apsz) and abs(apsz)>=SLOPE_ALERT_Z and np.isfinite(pz) and np.isfinite(sz) and pz*sz<0 and abs(pz)>=OPPOSED_SLOPE_Z and abs(sz)>=OPPOSED_SLOPE_Z: label="APSIDAL-LIKE"
    elif np.isfinite(between) and between>=CHI2_ALERT and ratio>=2: label="SECTOR-SHIFTS"
    elif np.isfinite(pz) and np.isfinite(sz) and pz*sz>0 and abs(pz)>=SLOPE_ALERT_Z and abs(sz)>=SLOPE_ALERT_Z: label="COMMON-DRIFT"
    elif mederr>.25*medwidth or max([v for v in (pchi,schi,cchi,dchi) if np.isfinite(v)] or [0])>=CHI2_ALERT: label="NOISY"
    else: label="CLEAN"
    return {"tic":row["tic"],"list":row["list"],"label":label,"fits_sectors":str(sectors),
      "timings_total":str(len(events)),"primary_n":str(len(prim)),"secondary_n":str(len(sec)),"paired_n":str(len(pairs)),
      "period_fit_d":f"{beta[1]:.10g}","period_fit_se_d":f"{math.sqrt(max(cov[1,1],0)):.6g}","epoch_fit_btjd":f"{beta[0]:.10g}","secondary_phase_fit":f"{phase:.8g}",
      "primary_redchi2":f"{pchi:.6g}","secondary_redchi2":f"{schi:.6g}","common_redchi2":f"{cchi:.6g}","difference_redchi2":f"{dchi:.6g}",
      "between_sector_redchi2":f"{between:.6g}","within_sector_redchi2":f"{within:.6g}","between_over_within":f"{ratio:.6g}",
      "primary_slope_d_per_year":f"{pslope:.7g}","primary_slope_se":f"{pse:.7g}","primary_slope_z":f"{pz:.5g}",
      "secondary_slope_d_per_year":f"{sslope:.7g}","secondary_slope_se":f"{sse:.7g}","secondary_slope_z":f"{sz:.5g}",
      "primary_minus_secondary_slope_d_per_year":f"{-apslope:.7g}","primary_minus_secondary_slope_se":f"{apse:.7g}","primary_minus_secondary_slope_z":f"{-apsz:.5g}",
      "common_slope_d_per_year":f"{dslope:.7g}","common_slope_se":f"{dse:.7g}","common_slope_z":f"{dz:.5g}",
      "median_timing_error_d":f"{mederr:.7g}","median_event_width_d":f"{medwidth:.7g}"}


def load_star_files(row: dict[str, str]) -> list[tuple[int, np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]]:
    folder = DATA / row["list"] / row["tic"]
    candidates: dict[int, list[tuple[float, int, Path]]] = defaultdict(list)
    for path in folder.rglob("*.fits"):
        try:
            with fits.open(path, mode="readonly", memmap=True) as h:
                hdr = h[1].header
                sec = int(h[0].header.get("SECTOR", hdr.get("SECTOR", -1)))
                dt = float(hdr.get("TIMEDEL", 0.02))
                nrows = len(h[1].data) if h[1].data is not None else 0
            if sec >= 0 and nrows:
                candidates[sec].append((dt, -nrows, path))
        except Exception:
            continue
    result = []
    for sec, options in sorted(candidates.items()):
        # Prefer the highest cadence product per sector to avoid duplicate timing
        # measurements when a target has both FFI and short-cadence files.
        _, _, path = sorted(options, key=lambda x: (x[0], x[1]))[0]
        try:
            with fits.open(path, mode="readonly", memmap=True) as h:
                tab = h[1].data
                names = set(tab.names)
                flux_col = next((x for x in ("SAP_FLUX", "PDCSAP_FLUX", "KSPSAP_FLUX") if x in names), None)
                if flux_col is None or "TIME" not in names:
                    continue
                t = np.asarray(tab["TIME"], dtype=float)
                flux = np.asarray(tab[flux_col], dtype=float)
                if "SAP_FLUX_ERR" in names:
                    ferr = np.asarray(tab["SAP_FLUX_ERR"], dtype=float)
                else:
                    ferr = np.full(t.size, np.nan)
                quality = np.asarray(tab["QUALITY"], dtype=np.int64) if "QUALITY" in names else np.zeros(t.size, dtype=np.int64)
            good = np.isfinite(t) & np.isfinite(flux) & (flux > 0) & (quality == 0)
            if good.sum() < 20:
                continue
            t, flux, ferr = t[good], flux[good], ferr[good]
            order = np.argsort(t)
            t, flux, ferr = t[order], flux[order], ferr[order]
            med = float(np.nanmedian(flux))
            if not np.isfinite(med) or med <= 0:
                continue
            ferr[~np.isfinite(ferr) | (ferr <= 0)] = np.nan
            fallback = median_scatter(flux / med - np.nanmedian(flux / med))
            if not np.isfinite(fallback) or fallback <= 0:
                fallback = 0.003
            ferr = np.where(np.isfinite(ferr), ferr, fallback * med)
            w = float(row["wp"])
            ws = float(row["ws"])
            f_norm, err, noise = detrend_sector(t, flux, ferr, float(row["T0"]), float(row["P"]), float(row["phs"]), w, ws)
            result.append((sec, t, f_norm, err, np.full(t.size, sec, dtype=int), noise))
        except Exception:
            continue
    return result


def time_one_star(row: dict[str, str]) -> tuple[dict[str, str], list[dict[str, str]]]:
    period, t0, phase = float(row["P"]), float(row["T0"]), float(row["phs"])
    wp, ws = float(row["wp"]), float(row["ws"])
    series = load_star_files(row)
    if not series:
        return {"tic": row["tic"], "list": row["list"], "label": "CANNOT-TIME",
                "fits_sectors": "0", "timings_total": "0"}, []
    all_t = np.concatenate([x[1] for x in series])
    lo, hi = float(np.min(all_t)), float(np.max(all_t))
    centres, kinds, cycles = expected_centres(t0, period, phase, lo, hi, max(wp, ws))
    events: list[dict[str, float | int | str]] = []
    for sec, t, f, e, sid, noise in series:
        for center, kind, cycle in zip(centres, kinds, cycles):
            width = wp if kind == 0 else ws
            if t[-1] < center - (MAX_SEARCH_D + 2 * width) or t[0] > center + (MAX_SEARCH_D + 2 * width):
                continue
            result = fit_event(t, f, e, sid, float(center), float(width), period, noise)
            if result is not None:
                result.update({"kind": "secondary" if kind else "primary", "cycle": int(cycle)})
                events.append(result)
    # De-duplicate same type/cycle observations, preferring the smaller timing error.
    unique: dict[tuple[str, int], dict[str, float | int | str]] = {}
    for e in events:
        key = (str(e["kind"]), int(e["cycle"]))
        if key not in unique or float(e["sigma_d"]) < float(unique[key]["sigma_d"]):
            unique[key] = e
    events = sorted(unique.values(), key=lambda x: float(x["time_btjd"]))
    prim = [e for e in events if e["kind"] == "primary"]
    sec = [e for e in events if e["kind"] == "secondary"]
    if len(prim) < 3 or len(sec) < 3:
        label = "CANNOT-TIME"
        out = {"tic": row["tic"], "list": row["list"], "label": label,
               "fits_sectors": str(len(series)), "timings_total": str(len(events)),
               "primary_n": str(len(prim)), "secondary_n": str(len(sec))}
    else:
        y = np.array([float(e["time_btjd"]) for e in events])
        er = np.array([float(e["sigma_d"]) for e in events])
        cyc = np.array([int(e["cycle"]) for e in events], dtype=float)
        issec = np.array([1.0 if e["kind"] == "secondary" else 0.0 for e in events])
        design = np.column_stack((np.ones(len(events)), cyc, issec))
        beta, cov = weighted_fit(design, y, er)
        pred = design @ beta
        resid = y - pred
        for e, rr in zip(events, resid):
            e["clock_resid_d"] = float(rr)
        pidx = np.array([e["kind"] == "primary" for e in events])
        sidx = ~pidx
        pr, sr = resid[pidx], resid[sidx]
        pe, se = er[pidx], er[sidx]
        pt = y[pidx]
        st = y[sidx]
        pairp: dict[int, dict] = {int(e["cycle"]): e for e in events if e["kind"] == "primary"}
        pairs = []
        for e in events:
            if e["kind"] != "secondary":
                continue
            p = pairp.get(int(e["cycle"]))
            if p is not None:
                rp, rs = float(p["clock_resid_d"]), float(e["clock_resid_d"])
                ep, es = float(p["sigma_d"]), float(e["sigma_d"])
                pairs.append({"cycle": int(e["cycle"]), "time": (float(p["time_btjd"]) + float(e["time_btjd"])) / 2,
                              "common": (rp + rs) / 2, "difference": (rp - rs) / 2,
                              "err": 0.5 * math.sqrt(ep * ep + es * es),
                              "sector": int(p["sector"]) if int(p["sector"]) == int(e["sector"]) else -1,
                              "p_resid": rp, "s_resid": rs})
        common = np.array([p["common"] for p in pairs])
        diff = np.array([p["difference"] for p in pairs])
        pairerr = np.array([p["err"] for p in pairs])
        pairtime = np.array([p["time"] for p in pairs])
        pc = np.array([p["p_resid"] for p in pairs])
        sc = np.array([p["s_resid"] for p in pairs])
        psc = np.array([max(float(e["sigma_d"]), 1e-8) for e in prim])
        ssc = np.array([max(float(e["sigma_d"]), 1e-8) for e in sec])
        pslope, pse, pz = slope_stats(pt, pr, pe)
        sslope, sse, sz = slope_stats(st, sr, se)
        dslope, dse, dz = slope_stats(pairtime, pc * 2, pairerr * 2) if len(pairs) >= 4 else (float("nan"),)*3
        apsidal_slope, apsidal_se, apsidal_z = slope_stats(pairtime, -2 * diff, pairerr * 2) if len(pairs) >= 4 else (float("nan"),)*3
        prim_chi = reduced_chi(pr, pe, 2)
        sec_chi = reduced_chi(sr, se, 2)
        common_chi = reduced_chi(common, pairerr, 2)
        diff_chi = reduced_chi(diff, pairerr, 1)
        sector_values: dict[int, list[int]] = defaultdict(list)
        for i, pair in enumerate(pairs):
            if pair["sector"] >= 0:
                sector_values[int(pair["sector"])].append(i)
        between = within = ratio = float("nan")
        sector_means_t = []
        sector_means_r = []
        sector_means_e = []
        goodgroups = [(k, ix) for k, ix in sector_values.items() if len(ix) >= 2]
        if len(goodgroups) >= 3:
            bchi = 0.0; bdf = 0; wchi = 0.0; wdf = 0
            for _, ix in goodgroups:
                ix = np.array(ix, dtype=int)
                w = 1 / np.maximum(pairerr[ix], 1e-8) ** 2
                mean = float(np.average(common[ix], weights=w))
                meanerr = math.sqrt(1 / float(np.sum(w)))
                bchi += (mean / meanerr) ** 2
                bdf += 1
                wchi += float(np.sum(((common[ix] - mean) / pairerr[ix]) ** 2))
                wdf += len(ix) - 1
                sector_means_t.append(float(np.average(pairtime[ix], weights=w)))
                sector_means_r.append(mean)
                sector_means_e.append(meanerr)
            between = bchi / max(bdf, 1)
            within = wchi / max(wdf, 1)
            ratio = between / max(within, 1e-9)
        phase_fit = float(beta[2] / beta[1]) if beta[1] > 0 else float("nan")
        if np.isfinite(phase_fit):
            phase_fit %= 1.0
        median_error = float(np.median(er))
        med_width = float(np.median([wp] * len(prim) + [ws] * len(sec)))
        if (np.isfinite(apsidal_z) and abs(apsidal_z) >= SLOPE_ALERT_Z and
                np.isfinite(pz) and np.isfinite(sz) and pz * sz < 0 and
                abs(pz) >= OPPOSED_SLOPE_Z and abs(sz) >= OPPOSED_SLOPE_Z):
            label = "APSIDAL-LIKE"
        elif np.isfinite(between) and between >= CHI2_ALERT and ratio >= 2.0:
            label = "SECTOR-SHIFTS"
        elif (np.isfinite(pz) and np.isfinite(sz) and pz * sz > 0 and
              abs(pz) >= SLOPE_ALERT_Z and abs(sz) >= SLOPE_ALERT_Z):
            label = "COMMON-DRIFT"
        elif (median_error > 0.25 * med_width or
              max([v for v in (prim_chi, sec_chi, common_chi, diff_chi) if np.isfinite(v)] or [0]) >= CHI2_ALERT):
            label = "NOISY"
        else:
            label = "CLEAN"
        out = {
            "tic": row["tic"], "list": row["list"], "label": label,
            "fits_sectors": str(len(series)), "timings_total": str(len(events)),
            "primary_n": str(len(prim)), "secondary_n": str(len(sec)), "paired_n": str(len(pairs)),
            "period_fit_d": f"{beta[1]:.10g}", "period_fit_se_d": f"{math.sqrt(max(cov[1,1],0)):.6g}",
            "epoch_fit_btjd": f"{beta[0]:.10g}", "secondary_phase_fit": f"{phase_fit:.8g}",
            "primary_redchi2": f"{prim_chi:.6g}", "secondary_redchi2": f"{sec_chi:.6g}",
            "common_redchi2": f"{common_chi:.6g}", "difference_redchi2": f"{diff_chi:.6g}",
            "between_sector_redchi2": f"{between:.6g}", "within_sector_redchi2": f"{within:.6g}",
            "between_over_within": f"{ratio:.6g}", "primary_slope_d_per_year": f"{pslope:.7g}",
            "primary_slope_se": f"{pse:.7g}", "primary_slope_z": f"{pz:.5g}",
            "secondary_slope_d_per_year": f"{sslope:.7g}", "secondary_slope_se": f"{sse:.7g}",
            "secondary_slope_z": f"{sz:.5g}", "primary_minus_secondary_slope_d_per_year": f"{-apsidal_slope:.7g}",
            "primary_minus_secondary_slope_se": f"{apsidal_se:.7g}", "primary_minus_secondary_slope_z": f"{-apsidal_z:.5g}",
            "common_slope_d_per_year": f"{dslope:.7g}", "common_slope_se": f"{dse:.7g}",
            "common_slope_z": f"{dz:.5g}", "median_timing_error_d": f"{median_error:.7g}",
            "median_event_width_d": f"{med_width:.7g}",
        }
    time_rows = []
    for e in events:
        time_rows.append({
            "kind": str(e["kind"]), "cycle": str(e["cycle"]), "sector": str(e["sector"]),
            "predicted_btjd": f"{float(e['predicted_btjd']):.10f}",
            "time_btjd": f"{float(e['time_btjd']):.10f}", "sigma_d": f"{float(e['sigma_d']):.9g}",
            "depth_frac": f"{float(e['depth_frac']):.8g}", "snr": f"{float(e['snr']):.6g}",
            "local_redchi2": f"{float(e['local_redchi2']):.6g}",
            "clock_resid_d": f"{float(e.get('clock_resid_d', float('nan'))):.10g}",
        })
    return out, time_rows


def main() -> int:
    print("effective_root=", ROOT)
    print("effective_output=", OUT)
    if not SOURCE.is_file():
        print("ERROR: allowed blind38 input not found")
        return 2
    input_rows = rows_without_comments(SOURCE)
    fence = {r["tic"]: r for r in rows_without_comments(ROOT / "targets" / "r1_targets.csv")}
    quarantine = {r["design_tic"] for r in rows_without_comments(ROOT / "research" / "astra" / "tools" / "fence_catalog" / "scene_quarantine_2026-12-03.csv")}
    for r in input_rows:
        m = fence.get(r["tic"])
        if m is None or m["list"] != r["list"] or m["design_seen"] != "1" or r["tic"] in quarantine:
            print("ERROR: design fence identity check failed; no light opened")
            return 3
    if len(input_rows) != 38:
        print("ERROR: expected 38 authorized design rows; no light opened")
        return 4
    OUT.mkdir(parents=True, exist_ok=True)
    TIMES_OUT.mkdir(parents=True, exist_ok=True)
    summaries = []
    label_counts: dict[str, int] = defaultdict(int)
    for i, row in enumerate(input_rows, start=1):
        path = TIMES_OUT / f"{row['tic']}.csv"
        if path.is_file():
            with path.open("r", encoding="utf-8", newline="") as f:
                times = list(csv.DictReader(f))
            summary = summarize_saved(row, times)
        else:
            summary, times = time_one_star(row)
            fields = list(times[0].keys()) if times else ["kind", "cycle", "sector", "predicted_btjd", "time_btjd", "sigma_d", "depth_frac", "snr", "local_redchi2", "clock_resid_d"]
            with path.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader(); w.writerows(times)
            progress("running", i, len(input_rows), "new star complete")
        summaries.append(summary)
        label_counts[summary["label"]] += 1
    fields = list(dict.fromkeys(k for r in summaries for k in r.keys()))
    with SUMMARY.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(summaries)
    progress("complete", len(input_rows), len(input_rows), "summary and per-eclipse times written")
    print("stars=", len(input_rows), "labels=", dict(sorted(label_counts.items())))
    print("timed_events=", sum(int(r.get("timings_total", 0)) for r in summaries))
    print("summary_written=", SUMMARY)
    print("per_star_time_files=", len(list(TIMES_OUT.glob("*.csv"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
