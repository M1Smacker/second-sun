r"""T174: turns one piece of searched light into a Blind review item (numbers only). Every kind of item uses exactly this code. This file opens no real light.
It is kept apart from Rehearsal's maker for two reasons, both found on 1 Dec 2026 at 7:28 pm by reading the code:
  - Rehearsal's close-up uses 6-minute steps and leaves a step empty when no point falls in it. With 30-minute light, neither line could be drawn. Here, an empty step takes
    the nearest point, if it is within 0.6 of one exposure spacing. Real gaps stay empty;
  - the close-up's height is 8 noise units each way. A wavy star could run off the picture. Here, the unit grows until 99% of the close-up fits.
Upside-down items are turned over (2 - light) BEFORE this code, so it never knows which way up the light is.
selftest (made-up light only): .venv\Scripts\python.exe -B -X utf8 research\stage3\t174\panels.py"""
import math, sys
import numpy as np

KEYS = ["id", "p1", "p2", "ecl", "tc", "box_h", "t_lo", "t_hi", "sigma", "phase", "wp", "ws"]
STEP = 1 / 240                                          # days: six minutes, as the page expects


def cadence(t):
    return float(np.median(np.diff(t)))


def hourly(t, f, lo):
    """the whole sector: 28 days in one-hour means (None = no light)"""
    n = 28 * 24
    k = np.floor((t - lo) * 24).astype(int)
    ok = (k >= 0) & (k < n)
    c = np.bincount(k[ok], minlength=n)
    s = np.bincount(k[ok], weights=(f[ok] - 1) * 1e6, minlength=n)
    return [int(round(s[i] / c[i])) if c[i] else None for i in range(n)]


def close_up(t, f, lo, hi):
    """six-minute steps: the mean of the points in a step, or else the nearest point within 0.6 of one exposure spacing"""
    n = int(round((hi - lo) / STEP))
    k = np.floor((t - lo) / STEP).astype(int)
    ok = (k >= 0) & (k < n)
    c = np.bincount(k[ok], minlength=n)
    s = np.bincount(k[ok], weights=f[ok], minlength=n)
    reach = 0.6 * cadence(t)
    out = []
    for i in range(n):
        if c[i]:
            v = s[i] / c[i]
        else:
            mid = lo + (i + 0.5) * STEP
            j = int(np.searchsorted(t, mid))
            near = min((q for q in (j - 1, j) if 0 <= q < len(t)), key=lambda q: abs(t[q] - mid))
            v = f[near] if abs(t[near] - mid) <= reach else None
        out.append(None if v is None else int(round((v - 1) * 1e6)))
    return out


def noise_30(t, f):
    """point-to-point noise of 30-minute means, in ppm (the same for every cadence)"""
    k = np.floor((t - t[0]) * 48 + 1e-6).astype(int)
    u, inv = np.unique(k, return_inverse=True)
    v = np.bincount(inv, weights=f) / np.bincount(inv)
    d = np.diff(v)[np.diff(u) == 1]
    return 1e6 * 1.4826 * float(np.median(np.abs(d - np.median(d)))) / math.sqrt(2)


def make(item_id, t, f, centre, dur_h, t0, P, wp, ws):
    """one item, or None (with no light close to the dip, or no eclipse times). t0 and P in the light's own time; wp and ws are eclipse lengths in phase"""
    o = np.argsort(t, kind="stable")
    t, f = np.asarray(t, float)[o], np.asarray(f, float)[o]
    k = np.isfinite(t) & np.isfinite(f)
    t, f = t[k], f[k]
    if len(t) < 200 or not all(np.isfinite(x) and x > 0 for x in (P, wp, ws)) or not np.isfinite(t0):
        return None
    start = float(np.floor(t[0]))
    half = max(1.0, 3 * dur_h / 24)
    lo, hi = centre - half, centre + half
    p2 = close_up(t, f, lo, hi)
    real = np.array([v for v in p2 if v is not None], float)
    inside = [v for i, v in enumerate(p2) if v is not None and abs(lo + (i + .5) * STEP - centre) <= dur_h / 48]
    if len(inside) < 3 or len(real) < 20:
        return None
    unit = max(noise_30(t, f), 1.05 * float(np.percentile(np.abs(real - np.median(real)), 99)) / 8, 1.0)
    ecl = []
    for j in range(int((t[0] - t0) // P) - 1, int((t[-1] - t0) // P) + 2):
        for off, w in ((0, wp), (0.5, ws)):
            c, h = t0 + (j + off) * P, max(w * P, 0.04) / 2
            if c + h > t[0] and c - h < t[-1]:
                ecl.append([round(max(c - h - start, 0), 3), round(min(c + h - start, 28), 3)])
    return dict(id=item_id, p1=hourly(t, f, start), p2=p2, ecl=sorted(ecl), tc=round(centre - start, 4), box_h=round(float(dur_h), 2), t_lo=round(lo - start, 4), t_hi=round(hi - start, 4),
                sigma=round(unit, 1), phase=round(((centre - t0) / P) % 1.0, 4), wp=round(wp, 4), ws=round(ws, 4))


def selftest():
    chk = []

    def light(step, seed, wave=0.0, gap=(2012.4, 2013.4), sd=1e-3):
        r = np.random.default_rng(seed)
        t = 2000.2 + np.arange(0, 26, step / 1440)
        t = t[(t < gap[0]) | (t > gap[1])]
        return t, 1 + r.normal(0, sd * math.sqrt(30 / step), len(t)) + wave * np.sin(2 * np.pi * t / 3.1)

    def dip(t, f, c, h, depth):
        return f - depth * np.clip((h / 48 - np.abs(t - c)) / (.1 * h / 24), 0, 1)

    for step in (30, 10, 200 / 60, 2):
        t, f = light(step, 1)
        f = dip(t, f, 2006.0, 10, 0.02)
        x = make("a" * 16, t, f, 2006.0, 10, 2001.0, 7.3, .03, .03)
        p2, n = np.array([np.nan if v is None else v for v in x["p2"]]), len(x["p2"])
        chk.append((f"{step:.1f}-minute light: the close-up has no empty steps", np.isfinite(p2).all()))
        # depth and place on nearly quiet light with a strict limit. The first version used 3 hours of noisy light, where chance alone is about 400 ppm, and an
        # 800 ppm limit. It failed at 10 and 2 minutes.
        tq, fq = light(step, 1, sd=2e-5)
        q = np.array(make("a" * 16, tq, dip(tq, fq, 2006.0, 10, 0.02), 2006.0, 10, 2001.0, 7.3, .03, .03)["p2"], float)
        chk.append((f"{step:.1f}-minute quiet light: the dip has the right depth and place", abs(np.mean(q[n // 2 - 20:n // 2 + 20]) + 20000) < 100 and abs(np.mean(q[:30])) < 100
                    and abs(np.mean(q[-30:])) < 100))
        five = sum(sum(v is not None for v in x["p2"][i:i + 5]) >= 3 for i in range(0, n - 4, 5))
        chk.append((f"{step:.1f}-minute light: the page can draw its thick line at every step", five == n // 5))
        chk.append((f"{step:.1f}-minute light: 99% of the close-up fits", np.mean(np.abs(p2 - np.median(p2)) <= 8 * x["sigma"]) >= .99))
        chk.append((f"{step:.1f}-minute light: the same 30-minute noise at each cadence", abs(noise_30(*light(step, 5)) / 1000 - 1) < .1))
    t, f = light(30, 2)
    x = make("b" * 16, t, f, 2012.3, 10, 2001.0, 7.3, .03, .03)
    p2 = np.array([np.nan if v is None else v for v in x["p2"]])
    times = x["t_lo"] + 2000 + (np.arange(len(p2)) + .5) * STEP
    chk.append(("a real gap stays empty", np.isnan(p2[(times > 2012.43) & (times < 2013.37)]).all() and np.isfinite(p2[times < 2012.37]).all()))
    chk.append(("the page's lengths: 672 hours and 240 steps per day", len(x["p1"]) == 672 and len(x["p2"]) == round((x["t_hi"] - x["t_lo"]) * 240)))
    chk.append(("only the fields the page allows", list(x) == KEYS))
    t, f = light(10, 3, wave=.02)
    x = make("c" * 16, t, f, 2006.0, 10, 2001.0, 7.3, .03, .03)
    p2 = np.array(x["p2"], float)
    chk.append(("a wavy star fits in the close-up", np.mean(np.abs(p2 - np.median(p2)) <= 8 * x["sigma"]) >= .99))
    chk.append(("its height is set by the wave, not only by the noise", x["sigma"] > 1.5 * noise_30(t, f)))
    a, b = make("d" * 16, t, f, 2006.0, 10, 2001.0, 7.3, .03, .03), make("d" * 16, t, 2 - f, 2006.0, 10, 2001.0, 7.3, .03, .03)
    chk.append(("upside-down light gives the same item, turned over", a["p2"] == [-v for v in b["p2"]] and {k: v for k, v in a.items() if k not in ("p1", "p2")} == {k: v for k, v in b.items() if k not in ("p1", "p2")}))
    chk.append(("a dip in a gap or without eclipse times is refused", make("e" * 16, t, f, 2012.9, 6, 2001.0, 7.3, .03, .03) is None and make("e" * 16, t, f, 2006.0, 10, float("nan"), 7.3, .03, .03) is None
                and make("e" * 16, t, f, 2006.0, 10, 2001.0, 7.3, float("nan"), .03) is None))
    chk.append(("the dip's phase and the eclipse bands are right", a["phase"] == round((5 / 7.3) % 1, 4) and any(abs(sum(e) / 2 - 1.0) < .02 for e in a["ecl"]) and any(abs(sum(e) / 2 - 4.65) < .02 for e in a["ecl"])))
    # mutation: Rehearsal's way of filling steps leaves 30-minute light almost empty, and its fixed height cuts off a wavy star
    t30, f30 = light(30, 1)
    k = np.unique(np.floor((t30[(t30 > 2005) & (t30 < 2007)] - 2005) / STEP).astype(int))
    chk.append(("mutation: Rehearsal's step rule leaves most 30-minute steps empty", len(k) < 0.3 * 480))
    chk.append(("mutation: a height set by noise alone cuts off a wavy star", np.mean(np.abs(p2 - np.median(p2)) <= 8 * noise_30(t, f)) < .99))
    for name, good in chk:
        print("pass" if good else "FAIL", "|", name)
    print(f"{sum(bool(g) for _, g in chk)} of {len(chk)} checks passed")
    sys.exit(0 if all(g for _, g in chk) else 1)


if __name__ == "__main__":
    selftest()
