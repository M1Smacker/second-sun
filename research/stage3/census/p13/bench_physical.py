"""FIX 142 (Claude, 17 Dec 2026): report the T156 bench count twice, on all plants and on PHYSICAL plants only (depth <= (0.2 Rsun / R*)^2,
a 2-Jupiter-radius body, R* from the TESS file header). The plant list itself is unchanged (it defines T156). Usage: bench_physical.py <scored dir>"""
import sys, glob, json, numpy as np
from astropy.io import fits
rad = {}
def R(c, s):
    if (c, s) not in rad:
        v = np.nan
        for f in sorted(glob.glob(f"D:/second-sun-astra/data/{c}/{s}/*.fits"))[:3]:
            try:
                x = fits.getheader(f, 0).get("RADIUS")
                if x not in (None, "") and float(x) > 0: v = float(x); break
            except Exception: pass
        rad[(c, s)] = v
    return rad[(c, s)]
tot = {"all": [0, 0, 0], "physical": [0, 0, 0], "no radius": [0, 0, 0]}   # plants, found (any tier), top tier (setting B)
for f in sorted(glob.glob(sys.argv[1] + "/T156_new-*-B.json")):
    for r in json.load(open(f))["rows"]:
        c = r["campaign"]; rr = R(c, r["star"]); k = "no radius" if rr != rr else ("physical" if r["depth_ppm"] <= 1e6 * (0.2 / rr) ** 2 else None)
        tot["all"][0] += 1; tot["all"][1] += r["real_found"]; tot["all"][2] += bool(r["real"][0])
        if k: tot[k][0] += 1; tot[k][1] += r["real_found"]; tot[k][2] += bool(r["real"][0])
for k, (n, f, t) in tot.items(): print(f"{k:10s}: plants {n}, found {f}, top tier {t}")
