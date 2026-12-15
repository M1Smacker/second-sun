"""Census 2 lock prep (Claude, 15 Dec 2026): snr1_6Re with the SAME FFI noise model as Census 1 (snr_rank.py: seen G2+G3 audits only, FENCE B kept),
TESS sectors per star (tess-point, sectors 1 to 99 pointing table of the installed version), drop stars with 0 sectors. Output data/census2_tic_2026-12-15/c2_ranked.csv; counts only."""
import pathlib, numpy as np, pandas as pd
from tess_stars2px import tess_stars2px_function_entry as t2p
ROOT = pathlib.Path(r"D:\second-sun"); D = ROOT / "data/census2_tic_2026-12-15"
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = r1[(r1.design_seen == 1) & r1.list.isin(["g2", "g3"])][["tic", "tmag"]]
a = pd.concat([pd.read_csv(ROOT / f"data/{s}/audit/audit_all.csv", usecols=["tic", "product", "noise_6.5h_ppm"]) for s in ("g2", "g3")]).merge(seen, on="tic")
a = a[np.isfinite(a["noise_6.5h_ppm"]) & (a["noise_6.5h_ppm"] > 0)]
a = a[~(a["product"].astype(str).str.upper().str.contains("SPOC") & ~a["product"].astype(str).str.upper().str.contains("TESS-SPOC"))]
a["bin"] = (a.tmag * 2).round() / 2; m = a.groupby("bin")["noise_6.5h_ppm"].agg(["median", "size"]).reset_index(); m = m[m["size"] >= 20]
e = pd.read_csv(D / "c2_draft.csv")
e["noise_ffi_ppm"] = np.interp(e.Tmag_tic, m.bin, m["median"]); e["snr1_6Re"] = e.depth_6Re_ppm / e.noise_ffi_ppm
out = t2p(e.tic.values, e.ra.values, e.dec.values); sec = pd.DataFrame({"tic": out[0], "sector": out[3]}).drop_duplicates()
n = sec.groupby("tic").sector.nunique(); e["n_sectors"] = e.tic.map(n).fillna(0).astype(int)
e["late_sectors"] = e.tic.map(sec[sec.sector >= 27].groupby("tic").sector.nunique()).fillna(0).astype(int)
print("eligible", len(e), "| 0 sectors", int((e.n_sectors == 0).sum()), "| median sectors", int(e.n_sectors.median()))
e = e[e.n_sectors > 0].sort_values("snr1_6Re", ascending=False, kind="stable")
for lo in (7, 5, 3, 2): print(f"  snr1_6Re >= {lo}: {int((e.snr1_6Re >= lo).sum())} (P >= 7 d: {int(((e.snr1_6Re >= lo) & (e.P >= 7)).sum())})")
e.to_csv(D / "c2_ranked.csv", index=False); print("Census 1 for comparison: 415 stars, 31 with snr1_6Re >= 7")
