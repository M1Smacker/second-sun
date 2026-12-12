"""T198 tier-1 pixel and neighbour label (Petrova 1.1 candidate, ADVISORY ONLY, never a veto). Claude, 13 Dec 2026.
Why: G1 #0 (SNR 55) was a neighbour's eclipse 16 to 22 arcsec away; one difference image settled it.
What: for one event (tic, sector, centre, duration) take the target pixel file (SPOC TPF, else a TESScut FFI cutout),
make the difference image (out of event minus in event), and compare its centroid with the target's pixel position.
Label: ON TARGET, OFF TARGET or UNRESOLVED, with the offset, its error and the TIC neighbours near the dip.
Fixed before any real case was scored: in-event = central 80% of the duration; out = two side bands each one duration
(at least 6 h) starting 0.75 duration from the centre; OFF needs offset > 3 sigma AND > 0.5 px; ON needs difference
image SNR >= 5 and offset < 2 sigma or < 0.3 px; otherwise UNRESOLVED. Error from bootstrap over out-of-event cadences."""
import numpy as np

PIX_ARCSEC = 21.0
NBOOT = 200


def windows(t, center, dur_d):
    din = np.abs(t - center) <= 0.4 * dur_d
    side = max(dur_d, 0.25)
    dout = (np.abs(t - center) >= 0.75 * dur_d) & (np.abs(t - center) <= 0.75 * dur_d + side)
    return din, dout


def centroid(img, mask):
    w = np.where(mask & (img > 0), img, 0.0)
    s = w.sum()
    if s <= 0:
        return np.nan, np.nan
    yy, xx = np.indices(img.shape)
    return float((w * xx).sum() / s), float((w * yy).sum() / s)


def diff_image(flux, din, dout):
    return np.nanmedian(flux[dout], axis=0) - np.nanmedian(flux[din], axis=0)


def label(t, flux, center, dur_d, target_xy, rng=None):
    """t (N), flux (N, ny, nx) with NaN allowed, target_xy = (col, row) of the target in this cutout (0-based)."""
    rng = rng or np.random.default_rng(198)
    ok = np.isfinite(t) & np.isfinite(flux).any(axis=(1, 2))
    t, flux = t[ok], flux[ok]
    din, dout = windows(t, center, dur_d)
    if din.sum() < 3 or dout.sum() < 6:
        return dict(label="UNRESOLVED", reason="too few cadences", n_in=int(din.sum()), n_out=int(dout.sum()))
    d = diff_image(flux, din, dout)
    # noise per pixel of the difference: scatter of out cadences / sqrt(n) combined for both medians
    sd = np.nanstd(flux[dout], axis=0) * np.sqrt(1.0 / din.sum() + 1.0 / dout.sum()) * 1.2533
    with np.errstate(invalid="ignore", divide="ignore"):
        snr_map = d / sd
    peak = np.nanmax(snr_map)
    region = snr_map >= max(3.0, 0.3 * peak) if np.isfinite(peak) else np.zeros_like(d, bool)
    # total SNR inside the region
    snr = float(np.nansum(d[region]) / np.sqrt(np.nansum(sd[region] ** 2))) if region.any() else 0.0
    cx, cy = centroid(d, region)
    if not np.isfinite(cx):
        return dict(label="UNRESOLVED", reason="no positive difference", snr=snr)
    # bootstrap the out-of-event cadences (and in) for the centroid error
    iin, iout = np.where(din)[0], np.where(dout)[0]
    bx, by = [], []
    for _ in range(NBOOT):
        dd = np.nanmedian(flux[rng.choice(iout, len(iout))], axis=0) - np.nanmedian(flux[rng.choice(iin, len(iin))], axis=0)
        x, y = centroid(dd, region)
        if np.isfinite(x):
            bx.append(x); by.append(y)
    sig = float(np.hypot(np.std(bx), np.std(by))) if len(bx) > 20 else np.inf
    off = float(np.hypot(cx - target_xy[0], cy - target_xy[1]))
    if snr < 5:
        lab, why = "UNRESOLVED", "difference image too weak"
    elif off > 3 * sig and off > 0.5:
        lab, why = "OFF TARGET", ""
    elif off < 2 * sig or off < 0.3:
        lab, why = "ON TARGET", ""
    else:
        lab, why = "UNRESOLVED", "offset between limits"
    return dict(label=lab, reason=why, snr=round(snr, 1), offset_px=round(off, 2), offset_arcsec=round(off * PIX_ARCSEC, 1),
                sigma_px=round(sig, 3), diff_xy=(round(cx, 2), round(cy, 2)), target_xy=tuple(round(v, 2) for v in target_xy),
                n_in=int(din.sum()), n_out=int(dout.sum()))


# ---------------------------------------------------------------- calibrated label (13 Dec 2026, 12:35 am)
# Why: on real TESS pixels the bootstrap error misses pointing and scattered-light systematics. Planted ON-target dips
# in G1 #13's pixel file were called OFF TARGET 8 times out of 18 (offsets 0.5 to 1.5 px at SNR 6 to 23).
# Fix (fixed before the retest): measure the event's depth inside the target aperture, plant NCAL fake on-target dips of
# that depth and duration at random quiet times in the SAME pixel file, and measure their offsets the same way.
# OFF TARGET only if the event's offset is larger than every calibration offset AND > 0.5 px (chance about 1 in NCAL+1
# for a true on-target dip); ON TARGET if SNR >= 5 and the offset is within the 90th percentile of the calibration;
# otherwise UNRESOLVED. Calibration plants scale the out-of-event median image inside 2 px of the target.
NCAL = 30
APER_PX = 2.0


def label_calibrated(t, flux, center, dur_d, target_xy, seed=198):
    rng = np.random.default_rng(seed)
    base = label(t, flux, center, dur_d, target_xy, rng=rng)
    if base.get("label") == "UNRESOLVED" and base.get("reason") in ("too few cadences", "no positive difference"):
        return base
    ok = np.isfinite(t) & np.isfinite(flux).any(axis=(1, 2))
    t, flux = t[ok], flux[ok]
    med = np.nanmedian(flux, axis=0)
    yy, xx = np.indices(med.shape)
    near = np.hypot(xx - target_xy[0], yy - target_xy[1]) <= APER_PX
    din, dout = windows(t, center, dur_d)
    d = diff_image(flux, din, dout)
    depth = float(np.nansum(np.where(near, d, 0)) / np.nansum(np.where(near, med, 0)))
    if not depth > 0:
        base.update(label="UNRESOLVED", reason="no depth inside the target aperture"); return base
    quiet = np.abs(t - center) > max(1.0, 3 * dur_d)
    offs, tries = [], 0
    while len(offs) < NCAL and tries < 5 * NCAL:
        tries += 1
        c = float(rng.choice(t[quiet]))
        if np.abs(c - center) < max(1.0, 3 * dur_d):
            continue
        g = flux.copy()
        g[np.abs(t - c) <= dur_d / 2] -= depth * np.where(near, med, 0)[None]
        r = label(t, g, c, dur_d, target_xy, rng=rng)
        if "offset_px" in r:
            offs.append(r["offset_px"])
    if len(offs) < 10:
        base.update(label="UNRESOLVED", reason="calibration failed"); return base
    offs = np.array(offs)
    off = base.get("offset_px", np.nan)
    if base.get("snr", 0) < 5 or not np.isfinite(off):
        lab = "UNRESOLVED"
    elif off > offs.max() and off > 0.5:
        lab = "OFF TARGET"
    elif off <= np.percentile(offs, 90) and np.percentile(offs, 90) <= 1.0:
        lab = "ON TARGET"          # (12:40 am, after the retest: ON also needs the calibration to localise within 1 px, about 21 arcsec; a stricter rule, never a looser one)
    else:
        lab = "UNRESOLVED"
    base.update(label=lab, reason="" if lab != "UNRESOLVED" else base.get("reason") or "offset inside calibration tail",
                depth_in_aperture=round(depth, 5), cal_n=len(offs), cal_p90_px=round(float(np.percentile(offs, 90)), 2), cal_max_px=round(float(offs.max()), 2))
    return base
