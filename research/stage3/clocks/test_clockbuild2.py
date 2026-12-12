"""Tests for clock builder v1 on made-up light. Claude, 13 Dec 2026."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import clockcore2 as C0
import clockbuild2 as C1
from test_clockbuild import ecl


def light(P, T0, sectors, q=0.0, d1=0.01, d2=0.006, phs=0.5, w=0.2, noise=8e-4, seed=3):
    rng = np.random.default_rng(seed)
    t = np.concatenate([np.arange(s, s + 27, 10 / 1440) for s in sectors]); f = np.ones_like(t)
    for n in range(int((t.min() - T0) / P) - 2, int((t.max() - T0) / P) + 3):
        c = T0 + n * P + q * n * n
        f -= ecl(t, c, d1, w)
        f -= ecl(t, c + phs * P, d2, w)
    return t, f + rng.normal(0, noise, len(t))


def pred_ok(r, P, T0, sector, q=0.0, tol_min=15):
    n = np.ceil((sector - T0) / P); true = T0 + n * P + q * n * n
    k = np.round((true - r["T0"]) / r["P"]); pred = r["T0"] + k * r["P"]
    sig = np.hypot(r["eT0"], k * r["eP"])
    return abs(pred - true) <= max(3 * sig, tol_min / 1440), (pred - true) * 1440, sig * 1440


def test_long_period_needs_secondaries():
    P, T0 = 31.7, 1403.0                    # chosen so only 3 primaries (and 4 secondaries) fall in the data
    sec = [1400, 1750, 2100, 2450]
    t, f = light(P, T0, sec)
    prior = dict(P=P, T0=T0 + 0.05, wp=0.2, phs=0.5, ws=0.2)
    r0 = C0.build(t, f, prior)
    assert r0["status"] == "REFUSE", ("v0 should refuse here, test not hard enough", r0["n_timed"])
    r1 = C1.build(t, f, prior)
    assert r1["status"] == "OK", r1
    ok, err, sig = pred_ok(r1, P, T0, 3150)
    assert ok, (err, sig, r1)
    assert abs(r1["phs"] - 0.5) < 0.01, r1["phs"]


def test_nonlinear_timing_local_clock():
    P, T0, q = 7.3, 1410.2, 7.2e-7          # about 1 h of curvature across the span
    sec = [1400, 1750, 2100, 2450]
    t, f = light(P, T0, sec, q=q, d2=0.0, w=0.15, noise=4e-4)
    prior = dict(P=P, T0=T0, wp=0.15)
    r0 = C0.build(t, f, prior)
    ok0 = r0["status"] == "OK" and pred_ok(r0, P, T0, 3150, q)[0]
    r1 = C1.build(t, f, prior)
    assert r1["status"] == "OK", r1
    ok1, err, sig = pred_ok(r1, P, T0, 3150, q)
    assert ok1, (err, sig, r1["flags"])
    assert any("local clock" in x for x in r1["flags"]), r1["flags"]
    assert not ok0 or r0["chi2r"] > C1.CHI_NL, "v0 already fine: test not exercising the fix"


def test_linear_star_unchanged():
    P, T0 = 7.3, 1410.2
    t, f = light(P, T0, [1400, 1750, 2100, 2450], d2=0.004, phs=0.44, w=0.15)
    prior = dict(P=P, T0=T0, wp=0.15)
    r0 = C0.build(t, f, prior); r1 = C1.build(t, f, prior)
    assert r0["status"] == r1["status"] == "OK" and r0["P"] == r1["P"] and r0["T0"] == r1["T0"], (r0["flags"], r1["flags"])


def test_noise_still_refused():
    t, f = light(29.3, 1405.0, [1400, 1750, 2100, 2450], d1=0, d2=0)
    assert C1.build(t, f, dict(P=29.3, T0=1405.0, wp=0.2, phs=0.5, ws=0.2))["status"] == "REFUSE"



def test_few_eclipses_not_overconfident():
    # 5 or so primaries with 3-min unmodelled jitter, projected about 3 years ahead: the pull must stay under 3 in most seeds
    P, T0 = 14.9, 1402.0
    pulls = []
    for seed in range(8):
        rng = np.random.default_rng(100 + seed)
        sec = [1400, 1750, 2100]
        t = np.concatenate([np.arange(s, s + 27, 10 / 1440) for s in sec]); f = np.ones_like(t)
        for n in range(-2, 60):
            f -= ecl(t, T0 + n * P + rng.normal(0, 3 / 1440), 0.01, 0.2)
        f += rng.normal(0, 3e-4, len(t))
        r = C1.build(t, f, dict(P=P, T0=T0, wp=0.2))
        if r["status"] != "OK":
            continue
        ok, err, sig = pred_ok(r, P, T0, 3150, tol_min=0)
        pulls.append(abs(err) / sig)
    assert len(pulls) >= 6 and sum(p > 3 for p in pulls) <= 1, pulls



if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except AssertionError as e:
                fails += 1; print("FAIL", name, str(e)[:400])
    print("all passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)

