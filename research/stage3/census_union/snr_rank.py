"""D6-4 follow-up (Claude, 14 Dec 2026): rank the Census union by expected single-transit S/N = depth_6Re_ppm / noise_6.5h(Tmag, product family),
noise from OUR OWN audits (G2 + G3 audit_all.csv noise_6.5h_ppm) on design_seen == 1 stars only (FENCE B: unseen stars' tables not used), G1 never read.
Noise model: median per 0.5-mag Tmag bin, separately for 2-min SPOC and FFI products (TESS-SPOC/QLP). Census stars are scored with the FFI curve (most have no 2-min light)."""
import pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = r1[(r1.design_seen == 1) & r1.list.isin(["g2", "g3"])][["tic", "tmag"]]
a = pd.concat([pd.read_csv(ROOT / f"data/{s}/audit/audit_all.csv", usecols=["tic", "product", "noise_6.5h_ppm", "status"]) for s in ("g2", "g3")])
a = a.merge(seen, on="tic"); a = a[np.isfinite(a["noise_6.5h_ppm"]) & (a["noise_6.5h_ppm"] > 0)]
a["fam"] = np.where(a["product"].astype(str).str.upper().str.contains("SPOC") & ~a["product"].astype(str).str.upper().str.contains("TESS-SPOC"), "2min", "ffi")
a["bin"] = (a.tmag * 2).round() / 2
model = a.groupby(["fam", "bin"])["noise_6.5h_ppm"].agg(["median", "size"]).reset_index()
print("seen stars", seen.tic.nunique(), "star-sectors", len(a), "by family", a.fam.value_counts().to_dict())
print(model[model["size"] >= 20].pivot(index="bin", columns="fam", values="median").round(0).to_string())
ffi = model[(model.fam == "ffi") & (model["size"] >= 20)].sort_values("bin")
u = pd.read_csv(ROOT / "data/census_depth/eb_union_depth.csv")
u["noise_ffi_ppm"] = np.interp(u.tic_tmag, ffi.bin, ffi["median"])
u["snr1_6Re"] = u.depth_6Re_ppm / u.noise_ffi_ppm
u.to_csv(ROOT / "data/census_depth/eb_union_snr.csv", index=False)
b = u[u.tic_tmag < 13].dropna(subset=["snr1_6Re"])
top = {k: set(b.nlargest(1000, c).tic) if k != "bright" else set(b.nsmallest(1000, "tic_tmag").tic) for k, c in (("bright", None), ("depth", "depth_6Re_ppm"), ("snr", "snr1_6Re"))}
print("Tmag<13 with S/N:", len(b), "| single-transit S/N >= 7:", int((b.snr1_6Re >= 7).sum()), ">= 3:", int((b.snr1_6Re >= 3).sum()))
print("top-1000 overlap: snr & bright", len(top["snr"] & top["bright"]), "| snr & depth", len(top["snr"] & top["depth"]))
t = b.nlargest(1000, "snr1_6Re"); print("top-1000 by S/N: median Tmag", round(t.tic_tmag.median(), 1), "median radius", round(t.tic_rad.median(), 2), "median S/N", round(t.snr1_6Re.median(), 1))
