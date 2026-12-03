r"""T183 (Claude, 3 Dec 2026): how many acquire30 TESS-lane stars (all CALNet, no period in the draw) can get a period and Tmag
from METADATA only (no light): Gaia DR3 vari EB by CALNet Gaia id; Gaia DR4 VariEclipsingBinary by Gaia id (local CDN parquet)."""
import re, glob, pathlib, pandas as pd, pyarrow.dataset as ds
R = pathlib.Path("D:/second-sun"); D = R / "data"
d = pd.read_csv(D / "t183_day1_2026-12-03/draw_120.csv")
t = d[(d.lane == "tess") & d.acquire30].copy()
lines = (D / "calnet_2026-11-07/newecl.dat").read_text(encoding="utf-8", errors="replace").splitlines()
sp = [(m.start(), m.end()) for m in re.finditer(r"-+", lines[1])]; nm = [lines[0][a:b].strip() for a, b in sp]
cal = pd.DataFrame([{n: l[a:b].strip() for n, (a, b) in zip(nm, sp)} for l in lines[2:] if l.strip()])
cal = cal[cal.TIC.str.isdigit()]; cal["tic"] = cal.TIC.astype("int64")
t = t.merge(cal[["tic", "Gaia", "Gmag", "Disp"]], on="tic", how="left")
gp = pd.read_csv(D / "calnet_2026-11-07/gaia_dr3_vari_eb_for_calnet.csv", dtype={"source_id": str})
t["P_dr3"] = t.Gaia.map(dict(zip(gp.source_id, 1 / gp.frequency)))
fs = sorted(glob.glob(str(D / "gaia_dr4_cdn_2026-12-03/**/*.parquet"), recursive=True))
ids = [int(x) for x in t.Gaia.dropna() if x.isdigit()]
g4 = ds.dataset(fs).to_table(columns=["source_id", "frequency", "model_type"], filter=ds.field("source_id").isin(ids)).to_pandas()
t["P_dr4"] = t.Gaia.map(dict(zip(g4.source_id.astype(str), 1 / g4.frequency)))
print(t[["draw_rank", "tic", "Gaia", "Gmag", "Disp", "P_dr3", "P_dr4"]].to_string())
print("with Gaia id", t.Gaia.fillna("").str.isdigit().sum(), "| DR3 period", t.P_dr3.notna().sum(), "| DR4 period", t.P_dr4.notna().sum(),
      "| either", (t.P_dr3.notna() | t.P_dr4.notna()).sum(), "| either and > 7 d", ((t.P_dr3 > 7) | (t.P_dr4 > 7)).sum())
