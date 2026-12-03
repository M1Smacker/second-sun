"""T183 Day 1, Gaia lane (Claude, 3 Dec 2026): TIC ids for Gaia DR4 eclipsing binaries with P > 5 d and G median < 13.
Input: local DR4 VariEclipsingBinary CDN copy (data/gaia_dr4_cdn_2026-12-03). Query: MAST TIC v8.2 by GAIA id (TIC holds DR2 ids;
DR4 ids that changed since DR2 are MISSES, counted, never guessed: UNCERTAIN carry-over). Output new folder data/t183_dr4_tic_2026-12-03."""
import glob, json, pathlib, time
import pandas as pd, pyarrow.dataset as ds
from astroquery.mast import Catalogs
D = pathlib.Path(r"D:\second-sun\data"); OUT = D / "t183_dr4_tic_2026-12-03"; OUT.mkdir(exist_ok=False)
fs = sorted(set(glob.glob(str(D / "gaia_dr4_cdn_2026-12-03/**/*.parquet"), recursive=True)))
cols = ["source_id", "frequency", "g_median", "model_type", "sample_classification", "classification_score", "reference_time",
        "derived_primary_ecl_phase", "derived_primary_ecl_duration", "derived_primary_ecl_depth",
        "derived_secondary_ecl_phase", "derived_secondary_ecl_duration", "derived_secondary_ecl_depth"]
g = ds.dataset(fs).to_table(columns=cols, filter=(ds.field("frequency") < 0.2) & (ds.field("g_median") < 13.0)).to_pandas()
g["P"] = 1 / g.frequency; g["source_id"] = g.source_id.astype("int64").astype(str)
ids = g.source_id.tolist(); rows = []; failed = 0
for k, i in enumerate(range(0, len(ids), 500)):
    chunk = ids[i:i + 500]
    for attempt in range(3):
        try:
            t = Catalogs.query_criteria(catalog="Tic", GAIA=chunk); break
        except Exception as e:
            print("retry", k, attempt, type(e).__name__, flush=True); time.sleep(15)
    else:
        failed += 1; print("batch failed", k, flush=True); continue
    if len(t):
        rows.append(t[["ID", "GAIA", "Tmag", "ra", "dec", "pmRA", "pmDEC", "objType", "disposition", "duplicate_id"]].to_pandas())
    print("batch", k, "asked", len(chunk), "got", len(t), flush=True)
x = pd.concat(rows).rename(columns={"ID": "tic", "GAIA": "source_id"})
x["source_id"] = x.source_id.astype(str)
out = g.merge(x, on="source_id", how="left")
out.to_csv(OUT / "dr4_p5_g13_tic.csv", index=False)
s = dict(rows=len(g), p_over_7=int((g.P > 7).sum()), batches_failed=failed, with_tic=int(out.tic.notna().sum()),
         source_ids_with_2plus_tic=int(out[out.tic.notna()].source_id.duplicated().sum()),
         artifact=int((out.disposition.fillna("") == "ARTIFACT").sum()), split_or_dup=int(out.disposition.fillna("").isin(["SPLIT", "DUPLICATE"]).sum()))
json.dump(s, open(OUT / "summary.json", "w"), indent=1); print(json.dumps(s))
