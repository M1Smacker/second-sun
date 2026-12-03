"""T183 Day 1 (Claude, 3 Dec 2026): 40 design control stars with TESS sectors we have not searched.
Pool: the 696 clean design stars (design_seen 1 minus FIX 108 deny and scene quarantine). Order: sha256('T183|2026-12-03|design|tic').
Searched = any sector in data/g2 or data/g3 manifest.csv for that TIC (manifest rows only, filtered to design TICs; no light).
Listed = MAST TESScut sectors. Take stars in order until 40 have at least one listed, unsearched sector. Output data/t183_day1_2026-12-03/design_controls.csv."""
import hashlib, re, time, pandas as pd
from astropy.coordinates import SkyCoord
from astroquery.mast import Tesscut
R = "D:/second-sun"; D = f"{R}/data/t183_day1_2026-12-03"
t = pd.read_csv(f"{R}/targets/r1_targets.csv", comment="#").drop_duplicates("tic")
q = pd.read_csv(f"{R}/research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv", comment="#")
bad = set(q.design_tic) | {1883519478}
des = sorted(set(t[t.design_seen == 1].tic) - bad); assert len(des) == 696, len(des)
pos = pd.read_csv(f"{R}/research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv").set_index("tic")
searched = {}
for s in ("g2", "g3"):
    m = pd.read_csv(f"{R}/data/{s}/manifest.csv")
    m = m[m.tic.isin(des)]
    for r in m.itertuples():
        x = re.search(r"[-_]s(\d{4})", str(r.file))
        if x: searched.setdefault(int(r.tic), set()).add(int(x[1]))
order = sorted(des, key=lambda x: hashlib.sha256(f"T183|2026-12-03|design|{x}".encode()).hexdigest())
out = []
for k, tic in enumerate(order):
    if sum(o["new"] > 0 for o in out) >= 40: break
    for a in range(3):
        try: tb = Tesscut.get_sectors(coordinates=SkyCoord(pos.loc[tic, "ra_deg"], pos.loc[tic, "dec_deg"], unit="deg")); break
        except Exception as e: print("retry", tic, type(e).__name__, flush=True); time.sleep(10)
    else: continue
    lst = sorted(set(int(v) for v in tb["sector"])) if len(tb) else []
    new = [v for v in lst if v not in searched.get(tic, set())]
    out.append(dict(order=k + 1, tic=tic, listed=len(lst), searched=len(searched.get(tic, set())), new=len(new), new_sectors=" ".join(map(str, new))))
    print(k + 1, tic, len(lst), len(new), flush=True)
o = pd.DataFrame(out); o.to_csv(f"{D}/design_controls_tried.csv", index=False)
o[o.new > 0].head(40).to_csv(f"{D}/design_controls.csv", index=False)
print("tried", len(o), "| chosen", int((o.new > 0).sum()), "| median new sectors of chosen", o[o.new > 0].new.median())
