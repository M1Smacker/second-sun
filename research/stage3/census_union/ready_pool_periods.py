r"""How long are the binary periods of the 495 'ready' Census stars? (Claude, 30 Nov 2026; catalogue columns only, no light, no downloads.)
Same selection as ttc_ffi_coverage.py. Stops if the pool is not 495 unique stars. The chance uses RS-046's own rate (0.00030 to 0.00048
planets per star, from slower binaries), so it is only an optimistic reference for a faster pool, not a forecast.
Run: .venv\Scripts\python.exe -I -B research\stage3\census_union\ready_pool_periods.py"""
import math
import numpy as np, pandas as pd
u = pd.read_csv(r"D:\second-sun\data\census_union\eb_union.csv")
b = u[u.searched.isna() & (u.p_bin_d > 5) & u.has_ephemeris & u.has_width & (u.tmag <= 13.5) & (u.source == "ttc_t3")]
assert len(b) == 495 and b.tic.nunique() == 495, (len(b), b.tic.nunique())
p = b.p_bin_d.to_numpy()
edges = [5, 7, 10, 20, np.inf]
n = [int(((p > lo) & (p <= hi)).sum()) for lo, hi in zip(edges, edges[1:])]
assert sum(n) == 495
print("periods (over, up to):", dict(zip(("5-7", "7-10", "10-20", "20+"), n)), "min", round(p.min(), 4), "median", round(float(np.median(p)), 3), "max", round(p.max(), 3))
for name, chance in (("1,400 stars (RS-039 A5)", (.36, .52)), ("3,000 stars (RS-039 A5)", (.59, .76))):
    print(name, "-> planets per star", [round(-math.log(1 - c) / int(name.split()[0].replace(",", "")), 5) for c in chance])
for k in (495, sum(n[1:])):
    print(k, "stars at 0.00030 to 0.00048 per star:", [f"{100 * (1 - math.exp(-k * r)):.1f}%" for r in (.00030, .00048)])
