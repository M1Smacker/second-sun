"""All Second Sun hunt stars (Census 1 and 2 batch lists, Census 3 batches 300-364) with TIC coordinates from MAST (Claude, 20 Dec 2026).
Writes E:\\second-sun-data\\literature\\stars_<date>.csv (tic, ra, dec, tmag, source). Star ids are not private (Ahmed, 14 Nov 2026)."""
import sys, glob, datetime, pathlib, warnings; warnings.filterwarnings("ignore")
import pandas as pd
sys.path.insert(0, r"D:\second-sun\research\stage3\census"); import batch
from astroquery.mast import Catalogs
src = {}
for f in glob.glob(r"D:\second-sun\data\census\b*\stars.csv"):
    for t in pd.read_csv(f).tic: src.setdefault(int(t), "census1-2")
for k in range(300, 365):
    s = batch.stars(k)
    for t in (s["tic"] if hasattr(s, "columns") else s): src.setdefault(int(t), "census3")
tics = sorted(src); rows = []
for i in range(0, len(tics), 500):
    r = Catalogs.query_criteria(catalog="Tic", ID=tics[i:i + 500]).to_pandas()
    rows.append(r[["ID", "ra", "dec", "Tmag"]]); print(i + len(tics[i:i + 500]), "of", len(tics), flush=True)
d = pd.concat(rows).rename(columns={"ID": "tic", "Tmag": "tmag"}); d["tic"] = d.tic.astype(int); d["source"] = d.tic.map(src)
out = pathlib.Path(r"E:\second-sun-data\literature") / f"stars_{datetime.date.today():%Y%m%d}.csv"; d.to_csv(out, index=False)
print("wrote", out, len(d), "stars", d.source.value_counts().to_dict())
