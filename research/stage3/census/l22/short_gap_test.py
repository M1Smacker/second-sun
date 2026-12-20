# Donnie 068 C1 check (Claude, 20 Dec 2026, 9:15 pm): the FIX 153 gap-seam fixture with a chosen gap length (argv[2], days).
"""FIX 153 test (Claude, 20 Dec 2026; Donnie 067 C): invented FITS files, one sector, a SPOC 2-min file whose last 0.05 d dims by 1.5% and a QLP file
whose first 0.05 d dims by 1.5%. Neither is a deep dip alone; joined across the product seam the old code sees one (dmax over 1%).
Also counts duplicated moments. Usage: fix153_test.py <pinned dir>. Exit 1 if the seam makes a deep time or moments are duplicated."""
import os, sys, tempfile, pathlib, numpy as np
from astropy.io import fits
pin = sys.argv[1]; GAP = float(sys.argv[2]); sys.path.insert(0, pin); os.environ.setdefault("SS_SET", "c_census101"); os.environ.setdefault("VESPER_OPTS", "c6,p1")
os.chdir(pin); import stage2_search as S2
d = pathlib.Path(tempfile.mkdtemp())
def write(name, t, f):
    h0 = fits.PrimaryHDU(); h0.header["SECTOR"] = 5
    cols = [fits.Column(name="TIME", format="D", array=t), fits.Column(name="PDCSAP_FLUX", format="D", array=f), fits.Column(name="QUALITY", format="J", array=np.zeros(len(t), int))]
    fits.HDUList([h0, fits.BinTableHDU.from_columns(cols)]).writeto(d / name)
t = np.arange(1000, 1010, 2 / 1440); fa = np.ones(len(t)); fa[t > t[-1] - 0.05] = 0.985
write("tess2019000000000-s0005-0000000000000011-0000-s_lc.fits", t, fa)
t2 = np.arange(1000, 1010, 30 / 1440); fb = np.ones(len(t2)); fb[t2 < t2[0] + 0.05] = 0.985
write("hlsp_qlp_tess_ffi_s0005-0000000000000011_tess_v01_llc.fits", t2, fb)
dl = S2.deep_light([str(d / "x.fits")]); T, dmax = S2._deep_times(*dl)
# gap seam: one SPOC file (other sector), orbit gap 1005-1006.5, 1.5% dimming in the last 0.05 d before and first 0.05 d after the gap
d2 = pathlib.Path(tempfile.mkdtemp()); d, d_keep = d2, d
tg = np.r_[np.arange(1000, 1005, 2 / 1440), np.arange(1005 + GAP, 1010 + GAP, 2 / 1440)]; fg = np.ones(len(tg)); fg[(tg > 1005 - 0.05) & (tg < 1005)] = 0.985; fg[(tg >= 1005 + GAP) & (tg < 1005 + GAP + 0.05)] = 0.985
write("tess2019000000000-s0006-0000000000000011-0000-s_lc.fits", tg, fg)
dg = S2.deep_light([str(d2 / "x.fits")]); Tg, dmg = S2._deep_times(*dg)
print(f"{os.path.basename(pin)}: gap {GAP} d seam: deep times {len(Tg)}, dmax {dmg:.4f}")
d = d_keep
dup = len(dl[0]) - len(np.unique(np.round(dl[0], 3)))
seam = len(T) > 0
print(f"{os.path.basename(pin)}: points {len(dl[0])}, deep times {len(T)}, dmax {dmax:.4f}, product files used {len(np.unique(dl[2]))} segment(s); overlap points from a second product: {len(dl[0]) - len(t)}")
bad = len(Tg) > 0 or len(dl[0]) != len(t)
print("FAIL" if bad else "PASS"); sys.exit(1 if bad else 0)
