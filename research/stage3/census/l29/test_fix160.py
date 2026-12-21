"""FIX 160 test (Claude, 21 Dec 2026): one sector stored as a SPOC 2-min file and a QLP file with the same times. star_light must count each moment once.
Usage: python test_fix160.py <pin dir>. Exit 1 on failure."""
import sys, tempfile, pathlib, numpy as np
from astropy.io import fits
sys.path.insert(0, sys.argv[1]); import stage2_search as S
d = pathlib.Path(tempfile.mkdtemp()); t = np.arange(2000.0, 2010.0, 2 / 1440); rng = np.random.default_rng(1)
for name, col in (("tess2020000000000-s0030-0000000012345678-0000-s_lc.fits", "PDCSAP_FLUX"), ("hlsp_qlp_tess_ffi_s0030-0000000012345678_tess_v01_llc.fits", "SAP_FLUX")):
    y = 1000 + rng.normal(0, 1, len(t))
    cols = [fits.Column(name="TIME", format="D", array=t), fits.Column(name=col, format="E", array=y), fits.Column(name="QUALITY", format="J", array=np.zeros(len(t), int))]
    h0 = fits.PrimaryHDU(); h0.header["SECTOR"] = 30; fits.HDUList([h0, fits.BinTableHDU.from_columns(cols)]).writeto(d / name)
tt, yy = S.star_light([str(d / "x.fits")])
n_t = len(t); print("points", len(tt), "expected", n_t)
sys.exit(0 if len(tt) == n_t else 1)
