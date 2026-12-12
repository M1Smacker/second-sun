"""Clean-flux check (T202), advisory vet line. Claude, 13 Dec 2026.
depth_kept(path, center, dur_h, sign=+1): fraction of an event's depth that survives in QLP's SYS_RM_FLUX (sectors 56 on).
Returns (fraction, note). Real transits keep about 1.0 (2 of 360 under 0.5 in RESULT-2026-12-13.md); camera dips should not.
sign=-1 measures a bump (upside-down arm), same code. Never removes an event."""
import numpy as np
from astropy.io import fits
from measure import depth


def depth_kept(path, center, dur_h, sign=1):
    with fits.open(path) as h:
        d = h[1].data
        if "SYS_RM_FLUX" not in d.names:
            return np.nan, "no SYS_RM_FLUX (QLP before sector 56 or not QLP): no clean-flux check"
        t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"])
        raw = np.asarray(d["SAP_FLUX"], float); cl = np.asarray(d["SYS_RM_FLUX"], float)
    out = []
    for f in (raw, cl):
        ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
        ff = f[ok] / np.nanmedian(f[ok])
        if sign < 0:
            ff = 2 - ff
        dd, _ = depth(t[ok], ff, center, dur_h / 24)
        out.append(dd)
    if not (np.isfinite(out[0]) and out[0] > 0 and np.isfinite(out[1])):
        return np.nan, "depth not measurable"
    fr = out[1] / out[0]
    return float(fr), ("clean flux keeps the dip" if fr >= 0.5 else "dip mostly gone in clean flux: camera effect likely")
