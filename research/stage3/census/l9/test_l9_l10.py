"""Lessons L9 (close-binary quadrature hump guard) and L10 (SYS_RM keeps X%) tests (Claude, 17 Dec 2026, 12:00 am).
Census 2 leads files b101-142, tier-1 events of both arms. Planted-planet harm from the saved T156 bench (data/astra/033).
L9 rule (fixed from the batch 8 mining note before this run): binary P < 7 d AND eclipse width ecl_w > 0.15 of the orbit AND event phase from
primary in 0.15-0.35 or 0.65-0.85. Bench records carry no eclipse width, so bench harm counts every P < 7 d plant in the phase band: an UPPER bound.
L10 rule: QLP sector >= 56 tier-1 events; depth in SYS_RM_FLUX vs SAP_FLUX (1 d running median, +-0.06 d window); flag if SYS_RM keeps < 50%.
Bench harm for L10 is taken from the 13 Dec study (4 of 455 plants under half), not re-measured here."""
import glob, json, numpy as np, pandas as pd
from astropy.io import fits
L = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/census/leads_c_census1*_PRIVATE.csv"))], ignore_index=True)
T = L[L.tier.astype(str).isin(["1A", "1L", "1B"])].copy()
print("ecl_w sample:", T.ecl_w.describe().round(3).to_dict())
ph = ((T.center - T.p1_T0) / T.p1_P) % 1
band = ((ph > 0.15) & (ph < 0.35)) | ((ph > 0.65) & (ph < 0.85))
g = (T.p1_P < 7) & (T.ecl_w > 0.15) & band
nr, nf = (T.kind == "real").sum(), (T.kind == "flip").sum()
print(f"tier-1 b101-142: real {nr}, upside-down {nf}")
print(f"L9 guard: real {(g & (T.kind=='real')).sum()} | upside-down {(g & (T.kind=='flip')).sum()}  (P<7 & band only: real {((T.p1_P<7)&band&(T.kind=='real')).sum()} | upside-down {((T.p1_P<7)&band&(T.kind=='flip')).sum()})")
tot = hit = 0
for c in ("g2", "g3"):
    base = {r["trial"]: r for r in json.load(open(f"data/astra/033/baseline-T156-{c}-V0.json"))["rows"]}
    for d in json.load(open(f"data/astra/033/records/T156_old-{c}.json")):
        r = base.get(d["trial"])
        if r is None or not r["real"][0]: continue
        p = d["phase_fraction"] % 1; tot += 1; hit += (d["period"] < 7) and ((0.15 < p < 0.35) or (0.65 < p < 0.85))
print(f"L9 bench harm (upper bound): {hit} of {tot} caught plants = {100*hit/max(tot,1):.1f}%")
# L10
rows = []
for r in T[(T["product"] == "QLP") & (T.sector >= 56)].itertuples():
    fs = glob.glob(f"data/census/lc/{r.tic}/hlsp_qlp*s{r.sector:04d}*.fits")
    if not fs: continue
    with fits.open(fs[0]) as h:
        d = h[1].data; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"]); dep = {}
        for col in ("SAP_FLUX", "SYS_RM_FLUX"):
            f = np.asarray(d[col], float); ok = np.isfinite(t) & np.isfinite(f) & (q == 0); tt, ff = t[ok], f[ok] / np.nanmedian(f[ok])
            cad = np.nanmedian(np.diff(tt)); tr = pd.Series(ff).rolling(max(5, int(1 / cad)), center=True, min_periods=3).median().values; ff = ff / tr
            i = np.abs(tt - r.center) < 0.06; o = (np.abs(tt - r.center) > 0.3) & (np.abs(tt - r.center) < 1.5)
            dep[col] = np.nanmedian(ff[o]) - np.nanmedian(ff[i]) if i.sum() > 3 else np.nan
    rows.append((r.kind, dep["SYS_RM_FLUX"] / dep["SAP_FLUX"] if dep["SAP_FLUX"] > 0 else np.nan))
K = pd.DataFrame(rows, columns=["kind", "keep"])
for k in ("real", "flip"):
    s = K[K.kind == k]; print(f"L10 {k}: QLP S56+ tier-1 {len(s)}, measurable {s.keep.notna().sum()}, SYS_RM keeps < 50%: {(s.keep < 0.5).sum()}")
