"""Gaia DR3 eclipsing binaries within 10" of our hunt stars (Claude, 20 Dec 2026). The full table (2.2 M rows) is capped at 50,000 by the ESA archive while it is degraded,
and a lead check only needs our stars. Upload stars_<date>.csv in chunks of 1,000; join gaia_source (cone 10") with vari_eclipsing_binary. Output gaia_ecl_ours_<date>/gaia_ecl_ours.csv."""
import sys, io, datetime, hashlib, pathlib, warnings; warnings.filterwarnings("ignore")
import pandas as pd
from astropy.table import Table
from astroquery.gaia import Gaia
Gaia.ROW_LIMIT = -1
st = pd.read_csv(sys.argv[1]); out = []
q = ("SELECT t.tic, g.source_id, g.phot_g_mean_mag, DISTANCE(POINT('ICRS', g.ra, g.dec), POINT('ICRS', t.ra, t.dec)) * 3600 AS sep, "
     "e.frequency, 1 / e.frequency AS period_d, e.global_ranking, e.model_type, e.derived_primary_ecl_depth, e.derived_secondary_ecl_depth "
     "FROM tap_upload.t AS t JOIN gaiadr3.gaia_source AS g ON 1 = CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', t.ra, t.dec, 10.0 / 3600)) "
     "JOIN gaiadr3.vari_eclipsing_binary AS e ON e.source_id = g.source_id")
for i in range(0, len(st), 1000):
    tb = Table.from_pandas(st.iloc[i:i + 1000][["tic", "ra", "dec"]])
    for k in range(3):
        try: out.append(Gaia.launch_job_async(q, upload_resource=tb, upload_table_name="t").get_results().to_pandas()); break
        except Exception as e: print("retry", k, str(e)[:120], flush=True)
    print(i + len(tb), "of", len(st), flush=True)
d = pd.concat(out) if out else pd.DataFrame()
o = pathlib.Path(r"E:\second-sun-data\literature") / f"gaia_ecl_ours_{datetime.date.today():%Y%m%d}"; o.mkdir(parents=True, exist_ok=True); d.to_csv(o / "gaia_ecl_ours.csv", index=False)
b = (o / "gaia_ecl_ours.csv").read_bytes()
(o / "SOURCE.txt").write_text(f"ESA Gaia archive TAP, upload join: {q}\nstars {sys.argv[1]} ({len(st)})\nrows {len(d)}\nstars matched {d.tic.nunique() if len(d) else 0}\nsha256 {hashlib.sha256(b).hexdigest()}\nutc {datetime.datetime.utcnow():%Y-%m-%dT%H:%MZ}\n", encoding="utf-8")
print("rows", len(d), "stars matched", d.tic.nunique() if len(d) else 0, "->", o)
