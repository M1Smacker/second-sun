"""Synthetic tests for the T198 pixel label. Run: python test_pixel_label.py"""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pixel_label as L

rng = np.random.default_rng(7)
NY = NX = 11
T = np.arange(0, 6, 2 / 1440.0)
CEN, DUR = 3.0, 0.2
TGT, NB = (5.0, 5.0), (6.2, 5.6)        # neighbour about 1.3 px (28 arcsec) away


def psf(xy, amp):
    yy, xx = np.indices((NY, NX))
    return amp * np.exp(-((xx - xy[0]) ** 2 + (yy - xy[1]) ** 2) / (2 * 0.9 ** 2))


def cube(dip_on=None, depth=0.01, noise=30.0):
    base = psf(TGT, 20000) + psf(NB, 6000) + 100
    f = np.repeat(base[None], len(T), 0) + rng.normal(0, noise, (len(T), NY, NX))
    inn = np.abs(T - CEN) <= DUR / 2
    if dip_on == "target":
        f[inn] -= depth * psf(TGT, 20000)
    elif dip_on == "neighbour":
        f[inn] -= depth * 3.3 * psf(NB, 6000)        # same total drop as a 1% target dip
    return f


def test_on_target():
    r = L.label(T, cube("target"), CEN, DUR, TGT); assert r["label"] == "ON TARGET", r


def test_off_target_neighbour():
    r = L.label(T, cube("neighbour"), CEN, DUR, TGT); assert r["label"] == "OFF TARGET", r


def test_no_dip_unresolved():
    r = L.label(T, cube(None), CEN, DUR, TGT); assert r["label"] == "UNRESOLVED", r


def test_weak_dip_never_off():
    r = L.label(T, cube("target", depth=0.0004), CEN, DUR, TGT); assert r["label"] != "OFF TARGET", r


def test_calibrated_on_and_off():
    assert L.label_calibrated(T, cube("target"), CEN, DUR, TGT)["label"] == "ON TARGET"
    assert L.label_calibrated(T, cube("neighbour"), CEN, DUR, TGT)["label"] == "OFF TARGET"
    assert L.label_calibrated(T, cube(None), CEN, DUR, TGT)["label"] == "UNRESOLVED"


if __name__ == "__main__":
    fails = 0
    for n, fn in list(globals().items()):
        if n.startswith("test_"):
            try:
                fn(); print("PASS", n)
            except AssertionError as e:
                fails += 1; print("FAIL", n, e)
    print("FAILED" if fails else "ALL PASSED", fails); sys.exit(1 if fails else 0)
