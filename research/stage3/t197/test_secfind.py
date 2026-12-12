"""Tests for the T197 secondary-eclipse finder (synthetic light only). Run: python test_secfind.py"""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import secfind as S

rng = np.random.default_rng(197)
P, T0, WP = 10.0, 1000.0, 0.25          # 10 d binary, 6 h primary
C = dict(P=P, T0=T0, wp=WP, ws=np.nan, phs=np.nan, eT0=np.nan, eP=np.nan)


def light(sec_phase=None, sec_depth=0.004, planet_t=None, noise=0.001, days=54):
    t = np.arange(T0 + 3, T0 + 3 + days, 2 / 1440.0)
    f = 1 + rng.normal(0, noise, len(t))
    ph = ((t - T0) / P) % 1.0
    d = np.minimum(ph, 1 - ph)
    f[d < WP / P / 2] -= 0.05                                   # primary
    if sec_phase is not None:
        d2 = np.abs(((ph - sec_phase + 0.5) % 1.0) - 0.5)
        f[d2 < WP / P / 2] -= sec_depth
    if planet_t is not None:
        f[np.abs(t - planet_t) < 0.15] -= 0.004                 # one planet-like dip, same depth
    return t, f


def old_inside(t):
    ph = ((t - T0) / P) % 1.0
    d0 = np.minimum(ph, 1 - ph); d5 = np.abs(ph - 0.5)
    half = 1.5 * WP / P / 2
    return (d0 <= half) | (d5 <= half)                          # Petrova 1.0: primary and 0.5 with the primary width


def test_finds_off_centre_secondary():
    t, f = light(sec_phase=0.44)
    r = S.find(t, f, C, old_inside(t))
    assert r["found"], r
    assert abs(r["phs"] - 0.44) < 0.01, r
    new = S.extra_windows(t, C, r)
    ph = ((t - T0) / P) % 1.0
    assert new[np.abs(ph - 0.44) < 0.005].all()


def test_noise_only_finds_nothing():
    t, f = light()
    assert not S.find(t, f, C, old_inside(t))["found"]


def test_single_planet_dip_never_masked():
    t, f = light(planet_t=T0 + 24.4)                            # phase 0.44 of cycle 2, once
    r = S.find(t, f, C, old_inside(t))
    assert not r["found"], r


def test_secondary_at_half_already_masked():
    t, f = light(sec_phase=0.5)
    assert not S.find(t, f, C, old_inside(t))["found"]


def test_upside_down_light_gives_no_window():
    t, f = light(sec_phase=0.44)
    assert not S.find(t, 2 - f, C, old_inside(t))["found"]     # a bump is not a dip


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except AssertionError as e:
                fails += 1; print("FAIL", name, e)
    print("FAILED" if fails else "ALL PASSED", fails)
    sys.exit(1 if fails else 0)
