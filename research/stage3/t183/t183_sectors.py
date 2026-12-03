"""T183 Day 1 (Claude, 3 Dec 2026): sectors on silicon for the 120 drawn stars, from MAST TESScut (FFI cutout availability).
These are LISTED sectors only (rules: never 'usable' before the file passes). Output data/t183_day1_2026-12-03/sectors_listed.csv."""
import time, pandas as pd
from astropy.coordinates import SkyCoord
from astroquery.mast import Tesscut
import sys
D = sys.argv[1] if len(sys.argv) > 1 else "D:/second-sun/data/t183_day1_2026-12-03"
LANES = sys.argv[2].split(",") if len(sys.argv) > 2 else ["tess", "gaia"]
d = pd.read_csv(f"{D}/draw_120.csv"); d = d[d.lane.isin(LANES)]; out = []
for r in d.itertuples():
    for a in range(3):
        try:
            t = Tesscut.get_sectors(coordinates=SkyCoord(r.ra, r.dec, unit="deg")); break
        except Exception as e:
            print("retry", r.tic, type(e).__name__, flush=True); time.sleep(10)
    else:
        out.append(dict(tic=r.tic, lane=r.lane, n=-1, sectors="FAILED")); continue
    s = sorted(set(int(x) for x in t["sector"])) if len(t) else []
    out.append(dict(tic=r.tic, lane=r.lane, n=len(s), sectors=" ".join(map(str, s))))
    print(r.lane, len(out), len(s), flush=True)
o = pd.DataFrame(out); o.to_csv(f"{D}/sectors_listed.csv", index=False)
print(o.groupby("lane").n.describe())
print("stars with 0 listed sectors:", o.groupby("lane").apply(lambda x: int((x.n == 0).sum())).to_dict())
