"""Census 2 vetting step 1 (Claude, 15 Dec 2026): TIC rows (rad, Teff, contratio, Tmag, lumclass) for the 5,236 Gaia DR4 bright slow binaries that are
in none of our lists (not targets/*.csv, not the Census 1 union). MAST Catalogs.query_criteria in batches of 500, resumable. Output data/census2_tic_2026-12-15/."""
import pathlib, time
import pandas as pd
from astroquery.mast import Catalogs
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data/census2_tic_2026-12-15"
d = pd.read_csv(ROOT / "data/t183_dr4_tic_2026-12-03/dr4_p5_g13_tic.csv"); d = d[d.tic.notna()]; d["tic"] = d.tic.astype("int64")
used = set(pd.read_csv(ROOT / "data/census_depth/eb_union_snr.csv").tic) | set(pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#").tic)
for p in (ROOT / "targets").glob("*.csv"):
    t = pd.read_csv(p, comment="#"); c = [x for x in t.columns if x.lower() in ("tic", "tic_id", "ticid")]
    if c: used |= set(pd.to_numeric(t[c[0]], errors="coerce").dropna().astype("int64"))
new = d[~d.tic.isin(used)].drop_duplicates("tic"); new.to_csv(OUT / "c2_pool.csv", index=False); print("pool", len(new), flush=True)
part = OUT / "tic_rows.csv"; done = set(pd.read_csv(part).ID.astype("int64")) if part.exists() else set()
todo = [t for t in new.tic if t not in done]
for i in range(0, len(todo), 500):
    b = todo[i:i + 500]
    for a in range(3):
        try:
            r = Catalogs.query_criteria(catalog="Tic", ID=[str(x) for x in b]).to_pandas()[["ID", "rad", "Teff", "contratio", "Tmag", "lumclass"]]
            r.to_csv(part, mode="a", header=not part.exists(), index=False); break
        except Exception as e:
            print("retry", a, repr(e)[:80], flush=True); time.sleep(20)
    print("rows", i + len(b), "of", len(todo), flush=True)
print("TIC DONE", flush=True)
