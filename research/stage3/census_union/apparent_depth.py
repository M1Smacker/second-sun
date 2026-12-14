"""D6-4 (Donnie pass 6 task 12): apparent transit depth column for the Census union (Claude, 14 Dec 2026).
depth_6Re_ppm = 1e6 (6 R_earth / R_TIC)^2 / (1 + contratio): planet across the TIC (blended) radius, diluted by catalogued contamination.
NOT component-resolved (Donnie's dossier formula needs R1, R2, Teff1, Teff2; the union has none): for a twin binary the true primary-transit depth is about half
of this, so the column RANKS stars, it is not a detection limit. TIC from MAST (Catalogs.query_criteria, batches of 500). Output data/census_depth/eb_union_depth.csv."""
import pathlib, time
import numpy as np, pandas as pd
from astroquery.mast import Catalogs
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data/census_depth"
u = pd.read_csv(ROOT / "data/census_union/eb_union.csv"); tics = u.tic.astype(int).unique().tolist(); got = []
part = OUT / "tic_meta_partial.csv"
done = set(pd.read_csv(part).ID.astype(int)) if part.exists() else set()
todo = [t for t in tics if t not in done]
for i in range(0, len(todo), 500):
    b = todo[i:i + 500]
    for k in range(3):
        try:
            r = Catalogs.query_criteria(catalog="Tic", ID=[str(x) for x in b]).to_pandas()[["ID", "rad", "Teff", "contratio", "Tmag", "lumclass"]]
            r.to_csv(part, mode="a", header=not part.exists(), index=False); break
        except Exception as e:
            print("retry", i, repr(e)[:80], flush=True); time.sleep(20)
    print(f"{min(i + 500, len(todo))}/{len(todo)}", flush=True)
m = pd.read_csv(part).drop_duplicates("ID"); m["ID"] = m.ID.astype(int)
u = u.merge(m.rename(columns={"ID": "tic", "rad": "tic_rad", "Teff": "tic_teff", "Tmag": "tic_tmag"}), on="tic", how="left")
u["depth_6Re_ppm"] = 1e6 * (6 / 109.08 / u.tic_rad) ** 2 / (1 + u.contratio.fillna(0))
u.to_csv(OUT / "eb_union_depth.csv", index=False)
d = u.depth_6Re_ppm
print("rows", len(u), "with radius", int(d.notna().sum()), "median depth", round(float(d.median())), "ppm; >=1000:", int((d >= 1000).sum()), ">=3000:", int((d >= 3000).sum()))
