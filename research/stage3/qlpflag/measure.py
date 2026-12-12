"""Depth kept by QLP's detrended flux (KSPSAP) relative to raw SAP, at known transits of confirmed planets.
Claude, 13 Dec 2026. Output data/qlpflag_ratio.csv. Same measure as the G1 probe, with a local linear baseline."""
import glob, os, pathlib
import numpy as np, pandas as pd
from astropy.io import fits
ROOT = pathlib.Path(r"D:\second-sun")
P = pd.read_csv(ROOT / "data" / "qlpflag_planets.csv")


def depth(tt, ff, c, w):
    inn = np.abs(tt - c) <= w / 2
    ring = (np.abs(tt - c) > 0.75 * w) & (np.abs(tt - c) <= 2.5 * w)
    if inn.sum() < 3 or ring.sum() < 10 or (tt[ring] < c).sum() < 4 or (tt[ring] > c).sum() < 4:
        return np.nan, np.nan
    a, b = np.polyfit(tt[ring] - c, ff[ring], 1)
    res = ff[ring] - (a * (tt[ring] - c) + b)
    sig = 1.4826 * np.median(np.abs(res - np.median(res)))
    dep = b - np.mean(ff[inn] - a * (tt[inn] - c))
    return dep, dep / (sig / np.sqrt(inn.sum())) if sig > 0 else np.nan


def main():
  rows = []
  for r in P.itertuples():
      tic = str(r.tic_id).replace("TIC", "").strip()
      for path in glob.glob(str(ROOT / "data" / "qlpflag_lc" / tic / "**" / "*_llc.fits"), recursive=True):
          with fits.open(path) as h:
              d = h[1].data; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"])
              raw = np.asarray(d["SAP_FLUX"], float)
              dcol = "KSPSAP_FLUX" if "KSPSAP_FLUX" in d.names else "DET_FLUX"      # QLP renamed it from sector 56
              ksp = np.asarray(d[dcol], float)
              sysrm = np.asarray(d["SYS_RM_FLUX"], float) if "SYS_RM_FLUX" in d.names else np.full(len(t), np.nan)
              sec = h[0].header.get("SECTOR")
          ok = np.isfinite(t) & np.isfinite(raw) & np.isfinite(ksp) & (q == 0)
          t, raw, ksp, sysrm = t[ok], raw[ok] / np.nanmedian(raw[ok]), ksp[ok] / np.nanmedian(ksp[ok]), sysrm[ok]
          if np.isfinite(sysrm).sum() > 100:
              sysrm = sysrm / np.nanmedian(sysrm)
          if len(t) < 100:
              continue
          w = r.pl_trandur / 24; T0 = r.pl_tranmid - 2457000.0; Per = r.pl_orbper
          for n in range(int(np.ceil((t.min() - T0) / Per)), int(np.floor((t.max() - T0) / Per)) + 1):
              c0 = T0 + n * Per
              # re-centre on the raw dip (ephemerides can drift): best box of the transit width within +-max(3 h, w/2)
              best = (np.inf, None)
              for c in np.arange(c0 - max(0.125, w / 2), c0 + max(0.125, w / 2) + 1e-9, 5 / 1440):
                  k = np.abs(t - c) <= w / 2
                  if k.sum() >= 3:
                      m = raw[k].mean()
                      if m < best[0]:
                          best = (m, c)
              if best[1] is None:
                  continue
              dr, zr = depth(t, raw, best[1], w); dk, zk = depth(t, ksp, best[1], w)
              ds, _ = depth(t[np.isfinite(sysrm)], sysrm[np.isfinite(sysrm)], best[1], w) if np.isfinite(sysrm).sum() > 100 else (np.nan, np.nan)
              rows.append(dict(planet=r.pl_name, tic=tic, sector=sec, dur_h=r.pl_trandur, dep_cat_ppm=r.pl_trandep * 1e4, center=best[1],
                               dep_raw=dr * 1e6 if np.isfinite(dr) else np.nan, z_raw=zr, dep_ksp=dk * 1e6 if np.isfinite(dk) else np.nan, z_ksp=zk,
                               dcol=dcol, ratio_sysrm=ds / dr if (np.isfinite(dr) and dr > 0 and np.isfinite(ds)) else np.nan,
                               ratio=dk / dr if (np.isfinite(dr) and dr > 0 and np.isfinite(dk)) else np.nan))
  df = pd.DataFrame(rows); df.to_csv(ROOT / "data" / "qlpflag_ratio.csv", index=False)
  g = df[df.z_raw >= 7]
  print("transits", len(df), "with raw z>=7", len(g), "planets", g.planet.nunique())
  for lo, hi in ((4, 6), (6, 9), (9, 30)):
      s = g[(g.dur_h >= lo) & (g.dur_h < hi)]
      if len(s):
          print(f"dur {lo}-{hi} h: n {len(s)}, ratio median {s.ratio.median():.2f}, p10 {s.ratio.quantile(.1):.2f}, under 0.5: {(s.ratio < 0.5).sum()}, under 0.7: {(s.ratio < 0.7).sum()}")
  for col in ("KSPSAP_FLUX", "DET_FLUX"):
      s = g[g.dcol == col]
      if len(s):
          print(f"{col}: n {len(s)}, ratio median {s.ratio.median():.2f}, p10 {s.ratio.quantile(.1):.2f}, under 0.5: {(s.ratio < 0.5).sum()}")
  s = g[g.ratio_sysrm.notna()]
  print(f"SYS_RM_FLUX: n {len(s)}, ratio median {s.ratio_sysrm.median():.2f}, p10 {s.ratio_sysrm.quantile(.1):.2f}, under 0.5: {(s.ratio_sysrm < 0.5).sum()}")
  print("all: under 0.5", int((g.ratio < 0.5).sum()), "of", len(g), "; per planet median ratio min", round(g.groupby('planet').ratio.median().min(), 2))


if __name__ == "__main__":
    main()
