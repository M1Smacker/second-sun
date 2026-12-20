"""FIX 159 prevalence (Claude, 20 Dec 2026): for each star folder, per sector, is the best-ranked product (SPOC 2-min > TESS-SPOC > QLP) unusable
(read error or under 100 QUALITY-0 finite points) while a lower-ranked product of that sector is usable? Same rules as pinned_p18 deep_light. Usage: python fix159_count.py <lc_root> [max_stars]"""
import sys, glob, pathlib, numpy as np
from astropy.io import fits
rank = lambda n: 0 if (n.startswith("tess") and n.endswith("-s_lc.fits")) else 1 if "tess-spoc" in n else 2 if "_qlp_" in n else 9
def usable(fn):
    try:
        with fits.open(fn) as h:
            d = h[1].data; cn = d.columns.names; col = next(c for c in ("KSPSAP_FLUX", "PDCSAP_FLUX", "SAP_FLUX") if c in cn)
            t = np.array(d["TIME"], float); f = np.array(d[col], float); q = np.array(d["QUALITY"]) if "QUALITY" in cn else np.zeros(len(t))
        return int((np.isfinite(t) & np.isfinite(f) & (q == 0)).sum()) >= 100
    except Exception: return False
stars = sorted(glob.glob(sys.argv[1] + "/*/"))[: int(sys.argv[2]) if len(sys.argv) > 2 else None]
n_sec = n_bad = n_lost = 0; ex = []
for s in stars:
    by = {}
    for fn in glob.glob(s + "*.fits"):
        try:
            with fits.open(fn) as h: sec = h[0].header.get("SECTOR")
        except Exception: continue
        if rank(pathlib.Path(fn).name) < 9: by.setdefault(sec, []).append(fn)
    for sec, fs in by.items():
        fs.sort(key=lambda f: rank(pathlib.Path(f).name)); n_sec += 1
        if not usable(fs[0]):
            n_bad += 1
            if any(usable(f) for f in fs[1:]): n_lost += 1; ex.append((pathlib.Path(s).name, sec))
print(f"{sys.argv[1]}: stars {len(stars)}, star-sectors {n_sec}, preferred unusable {n_bad}, of which a lower product was usable (sector lost by FIX 159) {n_lost}; examples {ex[:5]}")
