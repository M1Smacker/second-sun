"""Fetch QLP light curves (up to 2 latest sectors) of long-transit confirmed planets (NASA Exoplanet Archive list in
data/qlpflag_planets.csv) into data/qlpflag_lc/. Claude, 13 Dec 2026. Logs each file to research/downloads.csv."""
import csv, datetime, pathlib, time
import pandas as pd
from astroquery.mast import Observations
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "qlpflag_lc"
d = pd.read_csv(ROOT / "data" / "qlpflag_planets.csv").drop_duplicates("tic_id")
log = open(ROOT / "research" / "downloads.csv", "a", newline=""); w = csv.writer(log)
n_files = 0; n_bytes = 0
for r in d.itertuples():
    tic = str(r.tic_id).replace("TIC", "").strip()
    try:
        obs = Observations.query_criteria(target_name=tic, provenance_name="QLP")
    except Exception as e:
        print(tic, "query failed", e); continue
    if len(obs) == 0:
        print(tic, "no QLP"); continue
    obs = obs[obs["sequence_number"].argsort()][-2:]
    prods = Observations.get_product_list(obs)
    prods = prods[[str(u).endswith("_llc.fits") for u in prods["productFilename"]]]
    for p in prods:
        dest = OUT / tic
        res = Observations.download_products(p, download_dir=str(dest), mrp_only=False, cache=True)
        for path in res["Local Path"]:
            sz = pathlib.Path(path).stat().st_size; n_files += 1; n_bytes += sz
            w.writerow([datetime.datetime.utcnow().isoformat(timespec="seconds"), f"QLP light curve TIC {tic}", str(p["dataURI"]), sz, path,
                        "QLP detrended-flux check: do real long transits survive KSPSAP (camera-dimming flag study)", "qlpflag"])
    log.flush(); time.sleep(0.2)
print("files", n_files, "bytes", n_bytes)
