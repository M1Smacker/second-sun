"""T201 step 4: final clock per star on ALL light (seed2 start, builder v1), plus TIC Tmag and radius, for the census runner. Claude, 14 Dec 2026."""
import sys, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/t201"))
import seed2 as S
from astroquery.mast import Catalogs
sel = pd.read_csv(ROOT / "data/clocks/t201g/selection.csv"); sel = sel[sel.heldout > 0]
dos = pd.read_csv(r"D:\second-sun-donnie\work\free-30\fifteen-dossier-20261207\15-HOST-DOSSIER-PRIVATE.csv").set_index("tic")
tic = Catalogs.query_criteria(catalog="Tic", ID=[str(int(x)) for x in sel.tic]).to_pandas().set_index("ID")
rows = []
for r in sel.itertuples():
    t, f = S.train(ROOT / "data/t201/lc" / str(r.tic), heldout=-1)
    sg = float(dos.loc[r.tic, "period_sigma_d"]); sg = sg if np.isfinite(sg) else 0.0
    Pb, T0, dur = S.seed(t, f, r.P, sg)
    b = S.C1.build(t, f, dict(P=Pb, T0=T0, wp=dur, phs=np.nan, ws=np.nan))
    use = b if b["status"] == "OK" else dict(P=Pb, T0=T0, eT0=np.nan, eP=np.nan, wp=dur, ws=np.nan, phs=np.nan)
    ti = tic.loc[str(int(r.tic))]
    rows.append(dict(tic=int(r.tic), status=b["status"], reason=b.get("reason", ""), P=use["P"], T0=use["T0"], eT0=use["eT0"], eP=use["eP"], wp=use["wp"],
                     ws=use["ws"], phs=use["phs"], tmag=float(ti.Tmag), rad=float(ti.rad) if pd.notna(ti.rad) else np.nan))
    print(rows[-1]["tic"], b["status"], round(use["P"], 6), round(use["wp"] * 24, 2), "h", "phs", use["phs"], flush=True)
pd.DataFrame(rows).to_csv(ROOT / "data/t201/clocks_final_ten.csv", index=False)
