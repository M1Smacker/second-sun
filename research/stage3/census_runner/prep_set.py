"""Prepare a census set for the pinned runner (T205). Usage: python prep_set.py <set> <src_lc_dir> <clocks_csv>
src_lc_dir/<tic>/*.fits; clocks_csv columns tic, P, T0 (BTJD), eT0, eP, wp, ws (days), phs, tmag, rad (TIC radius, Rsun).
Writes DATA/<tic>/ files + _done, manifest.csv, chain_targets.csv (G3-style columns + clock), stars.csv, and copies the G3 union SPOC window table into AUDIT. Claude, 14 Dec 2026."""
import sys, json, shutil, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
name, src, clk = sys.argv[1], pathlib.Path(sys.argv[2]), pd.read_csv(sys.argv[3])
cfg = {k: ROOT / v for k, v in json.load(open(ROOT / "research/stage3/census_runner/sets" / f"{name}.json")).items()}
for k in ("DATA", "AUDIT", "RUNS", "PREP"):
    cfg[k].mkdir(parents=True, exist_ok=True)
man = []
for r in clk.itertuples():
    d = cfg["DATA"] / str(int(r.tic)); d.mkdir(exist_ok=True)
    sd = (ROOT / "data" / r.list / str(int(r.tic))) if str(src) == "bylist" else (src / str(int(r.tic)))   # re-hunt (15 Dec): light stays in data/g2 or data/g3
    for p in sorted(sd.glob("*.fits")):
        q = d / p.name                                     # FIX 152 (Codex 066 B2): hard link when source and batch folder share a drive (Census 3 on E:), else copy
        if q.exists(): q.unlink()
        try:
            if p.drive.upper() != q.drive.upper(): raise OSError
            __import__("os").link(p, q)
        except OSError:
            shutil.copy2(p, q)
        a = "QLP" if "_qlp_" in p.name else "TESS-SPOC" if "tess-spoc" in p.name else "SPOC"
        man.append(dict(tic=int(r.tic), author=a, file=p.name, bytes=p.stat().st_size, path=str(d / p.name)))
    (d / "_done").write_text("ok")
pd.DataFrame(man).to_csv(cfg["DATA"] / "manifest.csv", index=False)
tg = pd.DataFrame(dict(kic=-1, tic=clk.tic.astype(int), tmag=clk.tmag, p_bin_d=clk.P, bjd0=clk.T0 + 57000, morph=-1.0,
                       tic_radius_rsun=clk.rad, dur_pri_h=clk.wp * 24, dur_sec_h=clk.ws * 24, slice="census",
                       P=clk.P, T0=clk.T0, eT0=clk.eT0, eP=clk.eP, wp=clk.wp, ws=clk.ws, phs=clk.phs))
with open(cfg["TARGETS"], "w", encoding="utf-8", newline="") as f:
    f.write(f"# census set {name} chain targets (T205 prep_set.py); bjd0 = T0 + 57000 (Villanova convention, BJD - 2400000); clock columns P..phs read by the pinned petrova_mask\n")
    tg.to_csv(f, index=False)
tg[["tic", "kic", "tmag", "morph"]].to_csv(cfg["TIC_LIST"], index=False)
shutil.copy2(ROOT / "data/g3/audit/spoc_windows.pkl", cfg["AUDIT"] / "spoc_windows.pkl")
print(f"{name}: {len(tg)} stars, {len(man)} files ->", cfg["DATA"])
