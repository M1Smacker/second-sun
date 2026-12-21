"""Tests of the Petrova 2.0 draft repairs (FIX 165, 166, 168) on invented light. Usage: test_p20.py <pin dir>. Must FAIL on pinned_p19 and pass on pinned_p20."""
import sys, os, tempfile, pathlib, numpy as np
from astropy.io import fits
os.environ.setdefault("SS_SET", "c_census398"); os.environ.setdefault("VESPER_OPTS", "c6,p1"); sys.path.insert(0, sys.argv[1]); import stage2_search as S
sys.path.insert(0, r"D:\second-sun\research\stage3\census"); import refine_period as RP
rng = np.random.default_rng(3); bad = []
def check(n, ok, info=""): print("PASS" if ok else "FAIL", n, info); ok or bad.append(n)
def write(d, name, col, t, y, sec):
    c = [fits.Column(name="TIME", format="D", array=t), fits.Column(name=col, format="E", array=y), fits.Column(name="QUALITY", format="J", array=np.zeros(len(t), int))]
    h = fits.PrimaryHDU(); h.header["SECTOR"] = sec; fits.HDUList([h, fits.BinTableHDU.from_columns(c)]).writeto(d / name)
SP = lambda s: f"tess2020000000000-s{s:04d}-0000000012345678-0000-s_lc.fits"; QL = lambda s: f"hlsp_qlp_tess_ffi_s{s:04d}-0000000012345678_tess_v01_llc.fits"
t2, tq = np.arange(2000., 2025., 2/1440), np.arange(2000., 2025., 10/1440); flat = lambda t: 1000 + rng.normal(0, .5, len(t))
# FIX 165: empty preferred file, and gappy preferred file, must not hide the healthy QLP file
for lab, y in (("empty preferred file", np.full(len(t2), np.nan)), ("gappy preferred file", np.where(t2 < 2003, flat(t2), np.nan)), ("zero-median preferred file", np.zeros(len(t2)))):
    d = pathlib.Path(tempfile.mkdtemp()); write(d, SP(30), "PDCSAP_FLUX", t2, y, 30); write(d, QL(30), "SAP_FLUX", tq, flat(tq), 30)
    r = S.star_light([str(d / "x.fits")]); q = S.deep_light([str(d / "x.fits")])
    check(f"star_light, {lab}", r is not None and np.isfinite(r[1]).all() and len(r[0]) == len(tq), 0 if r is None else len(r[0])); check(f"deep_light, {lab}", q is not None and len(q[0]) == len(tq), 0 if q is None else len(q[0]))
d = pathlib.Path(tempfile.mkdtemp()); write(d, SP(30), "PDCSAP_FLUX", t2, flat(t2), 30); write(d, QL(30), "SAP_FLUX", tq, flat(tq), 30)
check("healthy preferred file still wins", len(S.star_light([str(d / "x.fits")])[0]) == len(t2))
# FIX 166: a fitted period must not veto a dip from one earlier eclipse; two orbits may; the binary's own clock still may with one
def light(cs, dep=.01):
    y = 1 + rng.normal(0, 3e-4, len(t2))
    for c in cs: y[np.abs(t2 - c) < .1] -= dep
    return t2, y
S.clock_periods = lambda tic: []; S.second_periods = lambda *a: []
ev = dict(center=2022., depth_ppm=1000.); hit = lambda r: bool(r.get("rep_f") is not None and r["rep_f"] >= .5 and r["rep_s"] >= 8)
S.light_periods = lambda *a: [18.]; check("one earlier eclipse on a fitted period does not veto", not hit(S.rep_fields(light([2004.]), 1, ev, "real")))
S.light_periods = lambda *a: [9.]; check("two earlier eclipses on a fitted period do veto", hit(S.rep_fields(light([2004., 2013.]), 1, ev, "real")))
S.light_periods = lambda *a: []; S.clock_periods = lambda tic: [18.]; check("one earlier eclipse on the binary's own clock vetoes", hit(S.rep_fields(light([2004.]), 1, ev, "real")))
# FIX 168: refined clock keeps the true epoch when an unrelated dip is deepest; two dips of one cycle count once
P, T = 5.013, 1001.; d = pathlib.Path(tempfile.mkdtemp()); n = 0
for s, a in ((10, 1000.), (12, 1055.), (40, 1810.)):
    t = np.arange(a, a + 25, 10/1440); y = 1000 + rng.normal(0, .5, len(t))
    for k in range(200): y[np.abs(t - (T + k * P)) < .08] -= 100
    if s == 40: y[np.abs(t - (T + 165 * P + 1.7)) < .08] -= 200
    write(d, QL(s), "SAP_FLUX", t, y, s)
r = RP.refine(d, 5.0); ph = None if r is None else abs((r["T0"] - T) / P - round((r["T0"] - T) / P)) * P
check("refined clock: right period and an epoch on a real eclipse", r is not None and abs(r["P"] - P) < 1e-3 and ph < .1, r and (round(r["P"], 4), round(ph, 3)))
check("two dips of one cycle count once", RP.count(np.array([0., .02, 10., 10.02, 20.]), 0., 10.) == 3, RP.count(np.array([0., .02, 10., 10.02, 20.]), 0., 10.))
print("FAILED: " + ", ".join(bad) if bad else "ALL P20 TESTS PASS"); sys.exit(bool(bad))
