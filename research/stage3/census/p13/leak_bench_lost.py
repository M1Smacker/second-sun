"""Which T156 found plants the chosen repeat rule (period P only, repeat >= 0.5 of depth at >= 8 sigma) would lose, with star, depth,
star radius and whether the plant is physically possible (depth <= (0.2/R)^2). Claude, 17 Dec 2026."""
import glob, numpy as np
from astropy.io import fits
src = open("research/stage3/census/p13/leak_bench.py", encoding="utf-8").read().split("R = []")[0]; exec(src)
for c, r in rows:
    t, y = light(c, r["star"])
    if len(t) < 200: continue
    d = ns["best"](t, y, r["time"], r["period"], r["depth_ppm"], "P")
    if any(f >= 0.5 and s >= 8 for f, s in d):
        R0 = None
        for f in glob.glob(f"D:/second-sun-astra/data/{c}/{r['star']}/*.fits"):
            R0 = fits.getheader(f, 0).get("RADIUS")
            if R0: break
        phys = (R0 is not None and r["depth_ppm"] <= 1e6 * (0.2 / R0) ** 2)
        print(c, "trial", r["trial"], "star", r["star"], "P", round(r["period"], 3), "depth", round(r["depth_ppm"]), "R*", R0, "physical", phys, "repeat", [(round(f, 2), round(s, 1)) for f, s in d])
