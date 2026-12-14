"""FIX 126 (Claude, 14 Dec 2026): run_t197.load must keep 10-min and 30-min FFI light (it dropped every pre-S56 FFI sector)."""
import sys, pathlib, tempfile, numpy as np
from astropy.io import fits
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run_t197 as L


def fake(cad_min, days=25.0):
    t = np.arange(1500.0, 1500.0 + days, cad_min / 1440); f = 1 + np.random.default_rng(1).normal(0, 1e-3, len(t))
    cols = [fits.Column(name="TIME", format="D", array=t), fits.Column(name="SAP_FLUX", format="D", array=f), fits.Column(name="PDCSAP_FLUX", format="D", array=f),
            fits.Column(name="KSPSAP_FLUX", format="D", array=f), fits.Column(name="QUALITY", format="J", array=np.zeros(len(t), int))]
    p = pathlib.Path(tempfile.mkdtemp()) / f"hlsp_qlp_tess_ffi_s0010-x_{cad_min}.fits"
    fits.HDUList([fits.PrimaryHDU(), fits.BinTableHDU.from_columns(cols)]).writeto(p); return p, len(t)


def test_ffi_cadences_kept():
    for cad, rank in ((30, 2), (10, 2), (10, 1), (200 / 60, 2), (2, 0)):
        p, n = fake(cad)
        t, f = L.load(p, rank)
        expect = n if cad >= 5 else n * cad / 10
        assert t is not None and len(t) >= 0.9 * expect, (cad, rank, n, None if t is None else len(t))


if __name__ == "__main__":
    test_ffi_cadences_kept(); print("PASS test_ffi_cadences_kept")
