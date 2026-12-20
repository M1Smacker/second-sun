"""Per-star literature snapshot (Claude, 20 Dec 2026; Ahmed: keep literature on disk, cap 100 GB). Waits on its own until CDS answers (tests every 30 min, up to 72 h; no
manual checking), then for every star in stars_<date>.csv: SIMBAD objects within 60" (one TAP upload query, chunks of 1,000), the papers naming objects within 10" (bibcode, year,
title), and the VizieR catalogues listing the star within 30" (catalogue id, description, rows). Output E:\\second-sun-data\\literature\\snapshot_<date>\\ (simbad.csv, refs.csv,
vizier.csv, SOURCE.txt). Usage: python snapshot.py <stars.csv> [--no-vizier]"""
import sys, time, datetime, pathlib, urllib.request, warnings; warnings.filterwarnings("ignore")
import pandas as pd
from astropy.table import Table
CDS = "https://simbad.cds.unistra.fr/simbad/sim-tap"
def up():
    try:
        with urllib.request.urlopen(CDS + "/capabilities", timeout=60) as r: return r.status == 200
    except Exception: return False
t0 = time.time()
while not up():
    if time.time() - t0 > 72 * 3600: sys.exit("CDS not back within 72 h")
    print(f"{datetime.datetime.now():%H:%M} CDS down, next test in 30 min", flush=True); time.sleep(1800)
print(f"{datetime.datetime.now():%H:%M} CDS up, starting", flush=True)
import pyvo
from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord
tap = pyvo.dal.TAPService(CDS)
stars = pd.read_csv(sys.argv[1]); out = pathlib.Path(r"E:\second-sun-data\literature") / f"snapshot_{datetime.date.today():%Y%m%d}"; out.mkdir(parents=True, exist_ok=True)
S, R = [], []
for i in range(0, len(stars), 1000):
    up_t = Table.from_pandas(stars.iloc[i:i + 1000][["tic", "ra", "dec"]])
    q = ("SELECT t.tic, b.oid, b.main_id, b.otype, b.nbref, b.sp_type, b.ra, b.dec, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', t.ra, t.dec)) * 3600 AS sep "
         "FROM basic AS b JOIN TAP_UPLOAD.t AS t ON 1 = CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', t.ra, t.dec, 60.0 / 3600))")
    for k in range(5):
        try: S.append(tap.run_async(q, uploads={"t": up_t}).to_table().to_pandas()); break
        except Exception as e: print("  simbad retry", k, str(e)[:100], flush=True); time.sleep(120)
    print(f"simbad {i + len(up_t)} of {len(stars)}", flush=True)
s = pd.concat(S) if S else pd.DataFrame(); s.to_csv(out / "simbad.csv", index=False)
near = sorted(set(s.loc[s.sep <= 10, "oid"].astype(int))) if len(s) else []
for i in range(0, len(near), 500):
    ids = ",".join(map(str, near[i:i + 500]))
    q = f"SELECT h.oidref AS oid, r.bibcode, r.year, r.title FROM has_ref AS h JOIN ref AS r ON h.oidbibref = r.oidbib WHERE h.oidref IN ({ids})"
    for k in range(5):
        try: R.append(tap.run_async(q).to_table().to_pandas()); break
        except Exception as e: print("  refs retry", k, str(e)[:100], flush=True); time.sleep(120)
r = pd.concat(R) if R else pd.DataFrame(); r.to_csv(out / "refs.csv", index=False)
print(f"simbad rows {len(s)}, objects within 10\" {len(near)}, paper links {len(r)}", flush=True)
if "--no-vizier" not in sys.argv:
    V = Vizier(row_limit=1, columns=["*"]); rows = []
    for j, x in enumerate(stars.itertuples()):
        for k in range(3):
            try:
                res = V.query_region(SkyCoord(x.ra, x.dec, unit="deg"), radius=30 * u.arcsec)
                rows += [(int(x.tic), key, res[key].meta.get("description", "")[:120]) for key in res.keys()]; break
            except Exception: time.sleep(30)
        if j % 250 == 0:
            print(f"vizier {j} of {len(stars)}", flush=True); pd.DataFrame(rows, columns=["tic", "catalogue", "description"]).to_csv(out / "vizier.csv", index=False)
        time.sleep(0.5)
    pd.DataFrame(rows, columns=["tic", "catalogue", "description"]).to_csv(out / "vizier.csv", index=False)
(out / "SOURCE.txt").write_text(f"stars {sys.argv[1]} ({len(stars)})\nsimbad {CDS} radius 60 arcsec; refs for objects within 10 arcsec\nvizier all catalogues radius 30 arcsec\nfinished {datetime.datetime.utcnow():%Y-%m-%dT%H:%MZ}\n", encoding="utf-8")
print("SNAPSHOT_DONE", out, flush=True)
