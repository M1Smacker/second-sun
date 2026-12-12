"""Depth kept by QLP SYS_RM_FLUX (and DET/KSPSAP) relative to raw SAP at the saved bench's background alarms (config B,
option 0), QLP alarms only. Real alarms measured as dips, upside-down alarms as bumps (2 - f), same code. Claude, 13 Dec 2026."""
import glob, json, os, pathlib, sys
import numpy as np, pandas as pd
from astropy.io import fits
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from measure import depth
ROOT = pathlib.Path(r"D:\second-sun"); A = ROOT / "data" / "astra" / "033"
rows = []
for camp in ("g2", "g3"):
    for e in json.load(open(A / f"baseline-planets-{camp}-V0.json"))["background"]:
        if not e["options"][0] or e["product"] != "QLP":
            continue
        fs = [p for p in glob.glob(str(ROOT / "data" / camp / str(e["tic"]) / "*qlp*.fits")) if f"s{int(e['sector']):04d}" in os.path.basename(p)]
        row = dict(camp=camp, tic=e["tic"], sector=e["sector"], camera=e["camera"], kind=e["kind"], snr=e["snr"], dur_h=e["dur_h"])
        if not fs:
            rows.append({**row, "note": "no file"}); continue
        with fits.open(fs[0]) as h:
            d = h[1].data; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"])
            raw = np.asarray(d["SAP_FLUX"], float)
            det = np.asarray(d["KSPSAP_FLUX" if "KSPSAP_FLUX" in d.names else "DET_FLUX"], float)
            sysrm = np.asarray(d["SYS_RM_FLUX"], float) if "SYS_RM_FLUX" in d.names else None
        sg = 1 if e["kind"] == "real" else -1
        res = {}
        for name, f in (("raw", raw), ("det", det), ("sysrm", sysrm)):
            if f is None:
                continue
            ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
            ff = f[ok] / np.nanmedian(f[ok])
            if sg < 0:
                ff = 2 - ff
            dd, z = depth(t[ok], ff, e["center"], e["dur_h"] / 24)
            res[name] = dd
        rows.append({**row, "dep_raw": res.get("raw"), "r_det": res.get("det", np.nan) / res["raw"] if res.get("raw") else np.nan,
                     "r_sysrm": (res["sysrm"] / res["raw"]) if ("sysrm" in res and res.get("raw")) else np.nan})
df = pd.DataFrame(rows); df.to_csv(ROOT / "data" / "qlpflag_bench_alarms.csv", index=False)
print("QLP background alarms:", df.kind.value_counts().to_dict(), "no file:", int((df["note"] == "no file").sum()) if "note" in df else 0)
for k in ("real", "flip"):
    s = df[(df.kind == k)]
    s56 = s[s.r_sysrm.notna()]
    print(f"{k}: QLP {len(s)}; with SYS_RM (S56+) {len(s56)}: r_sysrm < 0.5 -> {(s56.r_sysrm < 0.5).sum()}; median {s56.r_sysrm.median():.2f}; "
          f"pre-56 det < 0.5 -> {(s[s.r_sysrm.isna()].r_det < 0.5).sum()} of {s.r_sysrm.isna().sum()}")
