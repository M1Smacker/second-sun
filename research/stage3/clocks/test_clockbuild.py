"""Tests for clock builder v0, on made-up light only. Claude, 13 Dec 2026. Run: python test_clockbuild.py"""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import clockbuild as C

SECTORS = [1400, 1750, 2100, 2450, 3150]           # five TESS-like sectors over about 5 years
PT, T0T, W = 7.3, 1410.2, 0.15                     # true clock


def ecl(t, cen, depth, w):
    """Trapezoid eclipse, total width w, flat bottom w/3."""
    x = np.abs(t - cen); out = np.zeros_like(t)
    a, b = w / 6, w / 2
    out[x <= a] = depth
    m = (x > a) & (x < b); out[m] = depth * (b - x[m]) / (b - a)
    return out


def light(P=PT, T0=T0T, d1=0.01, d2=0.004, phs=0.44, noise=1e-3, sectors=SECTORS, etv_min=0.0, seed=1, d_odd=None):
    rng = np.random.default_rng(seed)
    t = np.concatenate([np.arange(s, s + 27, 10 / 1440) for s in sectors])
    f = np.ones_like(t)
    for n in range(int((t.min() - T0) / P) - 2, int((t.max() - T0) / P) + 3):
        jit = rng.normal(0, etv_min / 1440) if etv_min else 0.0
        dd = d1 if (d_odd is None or n % 2 == 0) else d_odd
        f -= ecl(t, T0 + n * P + jit, dd, W)
        if d2:
            f -= ecl(t, T0 + (n + phs) * P + jit, d2, W * 0.9)
    return t, f + rng.normal(0, noise, len(t))


def held_out_error(res, sector=SECTORS[-1]):
    """Prediction error (days) and its sigma for the first true primary in the held-out sector."""
    n = np.ceil((sector - T0T) / PT); true = T0T + n * PT
    k = np.round((true - res["T0"]) / res["P"]); pred = res["T0"] + k * res["P"]
    sig = np.hypot(res["eT0"], k * res["eP"])
    return pred - true, sig


def test_drifted_prior_is_fixed():
    t, f = light()
    t, f = t[t < SECTORS[-1]], f[t < SECTORS[-1]]           # last sector held out
    prior = dict(P=PT * (1 + 1e-4), T0=T0T + 0.25, wp=W)      # prior 6 h off at the start and drifting 4 h more across the span
    r = C.build(t, f, prior)
    assert r["status"] == "OK", r
    err, sig = held_out_error(r)
    assert abs(err) * 1440 < 15, (err * 1440, r)
    assert abs(r["P"] - PT) < 3 * r["eP"] + 1e-7, (r["P"], r["eP"])


def test_secondary_off_centre_found():
    t, f = light(phs=0.44)
    r = C.build(t, f, dict(P=PT, T0=T0T, wp=W))
    assert r["status"] == "OK" and np.isfinite(r["phs"]) and abs(r["phs"] - 0.44) < 0.015, r


def test_noise_refused():
    t, f = light(d1=0.0, d2=0.0)
    r = C.build(t, f, dict(P=PT, T0=T0T, wp=W))
    assert r["status"] == "REFUSE", r


def test_upside_down_refused():
    t, f = light()
    r = C.build(t, 2 - f, dict(P=PT, T0=T0T, wp=W))
    assert r["status"] == "REFUSE", r


def test_half_period_alias_doubled():
    # true period 2 PT: deep (1%) and shallow (0.5%) eclipses alternate; the prior says PT
    t, f = light(d2=0.0, d_odd=0.005)
    r = C.build(t, f, dict(P=PT, T0=T0T, wp=W))
    assert r["status"] == "OK" and abs(r["P"] - 2 * PT) < 1e-3, r
    assert any("alias" in x for x in r["flags"]), r
    ph = ((T0T - r["T0"]) / r["P"]) % 1.0                    # the deep eclipse (n even) must be phase 0
    assert min(ph, 1 - ph) < 0.01, (ph, r)


def test_errors_are_honest_with_timing_jitter():
    # 4-minute random timing jitter per eclipse (unmodelled): sigma must grow so the held-out pull stays under 3
    pulls = []
    for seed in range(6):
        t, f = light(etv_min=4.0, seed=seed, noise=5e-4)
        t, f = t[t < SECTORS[-1]], f[t < SECTORS[-1]]
        r = C.build(t, f, dict(P=PT, T0=T0T, wp=W))
        assert r["status"] == "OK", r
        err, sig = held_out_error(r)
        pulls.append(abs(err) / sig)
    assert np.median(pulls) < 2.0 and max(pulls) < 4.0, pulls


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except AssertionError as e:
                fails += 1; print("FAIL", name, str(e)[:300])
    print("all passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
