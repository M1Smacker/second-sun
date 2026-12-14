"""FIX 119 guard tests (made-up file names only; no light opened)."""
import os, sys, pathlib
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), r"D:\second-sun\pipeline"]
import run_t197 as L
BAD = ["hlsp_qlp_tess_ffi_s0099-0000000012345678_tess_v01_llc.fits", "hlsp_qlp_tess_ffi_s0102-0000000012345678_tess_v01_llc.fits", "hlsp_qlp_tess_ffi_s0104-0000000012345678_tess_v01_llc.fits"]
OK = ["hlsp_qlp_tess_ffi_s0098-0000000012345678_tess_v01_llc.fits", "hlsp_qlp_tess_ffi_s0105-0000000012345678_tess_v01_llc.fits", "hlsp_qlp_tess_ffi_s0102-0000000012345678_tess_v02_llc.fits",
      "hlsp_tess-spoc_tess_phot_0000000012345678-s0102_tess_v1_lc.fits", "tess2026137223500-s0104-0000000012345678-0306-s_lc.fits", "hlsp_qlp_tess_ffi_s0010-0000000012345678_tess_v01_llc.fits"]
def test_off_by_default():
    os.environ.pop("CLOCK_REFUSE_QLP119", None); assert not any(L.refuse_qlp_v01(n) for n in BAD)
def test_on():
    os.environ["CLOCK_REFUSE_QLP119"] = "1"
    assert all(L.refuse_qlp_v01(n) for n in BAD), [n for n in BAD if not L.refuse_qlp_v01(n)]
    assert not any(L.refuse_qlp_v01(n) for n in OK), [n for n in OK if L.refuse_qlp_v01(n)]
    assert L.load("D:/nowhere/" + BAD[1], 2) == (None, None)
if __name__ == "__main__":
    test_off_by_default(); print("PASS off"); test_on(); print("PASS on")
