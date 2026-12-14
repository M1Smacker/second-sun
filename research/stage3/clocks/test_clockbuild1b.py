"""Tests for clock builder v1b (T204 phase seed). Claude, 14 Dec 2026."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import clockbuild1 as C1
import clockbuild1b as C1B
from test_clockbuild1 import light, pred_ok


def test_eccentric_secondary_rescued():
    P, T0 = 31.7, 1403.0
    t, f = light(P, T0, [1400, 1750, 2100, 2450], phs=0.44, d2=0.006)
    prior = dict(P=P, T0=T0 + 0.05, wp=0.2, phs=np.nan, ws=np.nan)
    assert C1.build(t, f, prior)["status"] == "REFUSE", "v1 already copes: test not exercising the seed"
    r = C1B.build(t, f, prior)
    assert r["status"] == "OK" and r["flags"][0].startswith("v1b"), r
    ok, err, sig = pred_ok(r, P, T0, 3150)
    assert ok and abs(err) < 15 and sig < 20, (err, sig)
    assert abs(r["phs"] - 0.44) < 0.01, r["phs"]


def test_noise_still_refused():
    t, f = light(29.3, 1405.0, [1400, 1750, 2100, 2450], d1=0, d2=0)
    assert C1B.build(t, f, dict(P=29.3, T0=1405.0, wp=0.2, phs=np.nan, ws=np.nan))["status"] == "REFUSE"


def test_no_secondary_still_refused():
    P, T0 = 31.7, 1403.0
    t, f = light(P, T0, [1400, 1750, 2100, 2450], d2=0.0)
    r = C1B.build(t, f, dict(P=P, T0=T0, wp=0.2, phs=np.nan, ws=np.nan))
    assert r["status"] == "REFUSE", r


def test_v1_ok_unchanged():
    P, T0 = 7.3, 1410.2
    t, f = light(P, T0, [1400, 1750, 2100, 2450], d2=0.004, phs=0.44, w=0.15)
    p = dict(P=P, T0=T0, wp=0.15)
    a, b = C1.build(t, f, p), C1B.build(t, f, p)
    assert a["status"] == b["status"] == "OK" and a["P"] == b["P"] and a["T0"] == b["T0"]


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except AssertionError as e:
                fails += 1; print("FAIL", name, e)
    print("all passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
