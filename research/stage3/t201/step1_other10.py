"""T201 fifteen fresh, other ten, STEP 1 (metadata only, no light): fences, target lists, MAST product inventory. Claude, 14 Dec 2026."""
import glob, pathlib, json
import pandas as pd
from astroquery.mast import Observations
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "t201"
FIRST5 = [6926230, 306384700, 351701483, 300000680, 103098373, 277566483, 303592908, 265469420, 126700850, 52281550]
lists = {}
for p in glob.glob(str(ROOT / "targets" / "*.csv")):
    try:
        d = pd.read_csv(p, comment="#")
    except Exception as e:
        print("SKIPPED", p, e); continue
    for c in d.columns:
        if c.lower() in ("tic", "tic_id", "ticid"):
            for x in pd.to_numeric(d[c], errors="coerce").dropna().astype(int):
                lists.setdefault(int(x), set()).add(pathlib.Path(p).name)
rows = []
for tic in FIRST5:
    inv = Observations.query_criteria(target_name=str(tic), provenance_name=["SPOC", "TESS-SPOC", "QLP"])
    secs = {}
    for o in inv:
        s = int(o["sequence_number"]) if o["sequence_number"] else None
        if s:
            secs.setdefault(s, set()).add(str(o["provenance_name"]))
    rows.append(dict(tic=tic, in_lists=";".join(sorted(lists.get(tic, []))) or "none", fenced=tic == 1883519478,
                     n_sectors=len(secs), sectors=" ".join(f"{s}:{'/'.join(sorted(v))}" for s, v in sorted(secs.items()))))
    print(tic, rows[-1]["in_lists"], rows[-1]["n_sectors"], flush=True)
pd.DataFrame(rows).to_csv(OUT / "step1_other10.csv", index=False)
