r"""Checks of three claims the lessons gave without a test (Claude, 30 Nov 2026).

A. Lesson 4.3 said limb darkening is why our straight-sided (trapezoid) fit gives eclipse lengths about 12% too short. Here: draw each
   eclipse from Kostov et al. 2021's sizes and tilt (numerical disc integration), once with uniform discs and once with quadratic limb
   darkening, fit the same trapezoid the lesson uses, and compare the fitted length with the true first-to-last-contact length. The same
   model at other tilts shows how strongly the agreement of our two size limits restricts the tilt.
B. Lesson 5.1 said the noise ratio falls beyond 2 hours because too few blocks fit. Here: pure white noise on the real time stamps,
   through the lesson's own 12-hour running median and block averaging. Without the median the ratio to 1/sqrt(time) must stay near 1
   (the check of the method); with the median, any fall below 1 is caused by the smoothing.
C. Lesson 6.1 measured the depth a 2-day window keeps on a 36% eclipse only. Here: dips of 360,000, 3,000 and 1,000 ppm (13, 15 and 20 h)
   planted at every centre of the same sector whose 2-day window is at least 95% full, with the lesson's median and Petrova's biweight.
Nothing is written. Run: .venv\\Scripts\\python.exe -I -B book\\tools\\lesson_checks_2026_11_30.py
"""
import glob, sys
import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares

ROOT = r"D:\second-sun"
GM, AU, RS = 1.32712440018e20, 1.495978707e11, 6.957e8
P, E, M1, M2, W = 19.658173, 0.44790, 1.2384, 1.2019, np.radians(70.6)
R1 = 1.3846
R2 = R1 / 1.0527
F1 = 0.537                                        # star 1's share of the light (lesson 4.1)

a = (GM * (M1 + M2) * (P * 86400 / (2 * np.pi)) ** 2) ** (1 / 3)
h = np.sqrt(GM * (M1 + M2) * a * (1 - E ** 2))
r_at = lambda f: a * (1 - E ** 2) / (1 + E * np.cos(f))
r = {"primary": r_at(np.pi / 2 - W), "secondary": r_at(3 * np.pi / 2 - W)}
v = {k: h / x for k, x in r.items()}              # m/s


def blocked(R, Rf, d, u1, u2, n=401):
    """Share of a star's (radius R) light hidden by a disc of radius Rf whose centre is d away."""
    g = np.linspace(-R, R, n)
    x, y = np.meshgrid(g, g)
    rr = np.hypot(x, y) / R
    on = rr < 1
    m = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    I = np.where(on, 1 - u1 * (1 - m) - u2 * (1 - m) ** 2, 0)
    tot = I.sum()
    return np.array([I[(x - q) ** 2 + y ** 2 < Rf ** 2].sum() / tot for q in d])


def trap(x, c, depth, t14, t23):
    t23 = min(abs(t23), abs(t14) * 0.999)
    d = np.abs(x - c)
    return np.where(d <= t23 / 2, 1 - depth, np.where(d < t14 / 2, 1 - depth * (t14 / 2 - d) / ((t14 - t23) / 2), 1.0))


def one(which, tilt, u1, u2):
    b = r[which] * np.cos(np.radians(tilt)) / RS
    S = R1 + R2
    if b >= S:
        return None
    true = 2 * np.sqrt(S ** 2 - b ** 2) * RS / v[which] / 3600     # hours
    t = np.arange(-19.2, 19.2, 2 / 60)                             # hours, 2-minute points, +-0.8 d as in the lesson's fit
    d = np.hypot(t * 3600 * v[which] / RS, b)
    back, front, share = (R1, R2, F1) if which == "primary" else (R2, R1, 1 - F1)
    dd = np.linspace(0, S, 160)
    f = 1 - share * np.where(d < S, np.interp(d, dd, blocked(back, front, dd, u1, u2)), 0)
    best = None
    for t0 in (0.3, 0.6, 0.9):
        q = least_squares(lambda z: trap(t, *z) - f, [0, 1 - f.min(), t0 * true, 0.1 * true],
                          bounds=([-2, 0.01, 0.2, 0], [2, 0.95, 24, 12]))
        if best is None or q.cost < best.cost:
            best = q
    return true, best.x[2], best.x[2] * 3600 * v[which] / 2 / RS, 1 - f.min()


print("A. eclipse lengths (our real fits: 5.37 and 13.25 h; depths 43.5% and 35.8%)")
for name, u in (("uniform discs", (0, 0)), ("limb darkening 0.3, 0.2", (0.3, 0.2)), ("limb darkening 0.4, 0.2", (0.4, 0.2))):
    for which in ("primary", "secondary"):
        tr, fit, bound, dep = one(which, 89.4182, *u)
        print(f"   {name:24s} {which:9s}: true {tr:5.2f} h, trapezoid {fit:5.2f} h = {fit/tr:.3f} of it; size limit {bound:.2f}; depth {100*dep:.1f}%")
print("   tilt: size limits from the trapezoid fits (uniform discs), far / near")
for tilt in (90, 89.42, 89, 88.75, 88.5, 88, 87):
    n, s = one("primary", tilt, 0, 0), one("secondary", tilt, 0, 0)
    if n is None or s is None:
        print(f"   {tilt:6.2f} deg: no eclipse at the", "near" if n is None else "far", "one")
        continue
    print(f"   {tilt:6.2f} deg: near {n[2]:.2f}, far {s[2]:.2f}, far / near {s[2]/n[2]:.3f}")

print("\nB. noise against averaging time on the real time stamps, white noise only, 20 draws")
p = glob.glob(ROOT + r"\data\known\172900988\tess2021*-s0046-*_lc.fits")[0]
d = fits.getdata(p, 1)
q = (d["QUALITY"] == 0) & np.isfinite(d["PDCSAP_FLUX"]) & np.isfinite(d["SAP_FLUX"])
t, f = d["TIME"][q], d["PDCSAP_FLUX"][q].astype(float)
f = f / np.median(f)
edges = np.arange(t.min(), t.max() + 30 / 1440, 30 / 1440)
idx = np.digitize(t, edges)
u = np.unique(idx)
tb = np.array([t[idx == i].mean() for i in u])
fb = np.array([np.median(f[idx == i]) for i in u])
t1 = tb[np.argmin(fb)]
ph = ((t - t1) / P) % 1.0 * P
keep = (np.abs(ph) > 0.6) & (np.abs(ph - P) > 0.6)   # both dips are secondaries; no primary in this sector (30 Nov 2026)
print("   dips below 0.8 left in the 'out of eclipse' light used by the lesson (must be 0):", int((f[keep] < 0.8).sum()),
      "| lowest point kept", round(float(f[keep].min()), 4))
t, f = t[keep], f[keep]


def curve(x, mins):
    out = []
    for m in mins:
        k = m // 2
        e = np.arange(t.min(), t.max() + k * 2 / 1440, k * 2 / 1440)
        i = np.digitize(t, e)
        vals = [x[i == j].mean() for j in np.unique(i) if (i == j).sum() == k]
        out.append((np.std(vals), len(vals)))
    return out


lo = np.searchsorted(t, t - 0.25, "right")
hi = np.searchsorted(t, t + 0.25, "left")
med = lambda x: np.array([np.median(x[l:z]) for l, z in zip(lo, hi)])
mins = [2, 32, 62, 122, 182, 236]
rng = np.random.default_rng(20261130)
raw, smo = [], []
for _ in range(20):
    x = 1 + rng.normal(0, 8e-4, len(t))
    raw.append([s for s, _ in curve(x, mins)])
    smo.append([s for s, _ in curve(x / med(x), mins)])
raw, smo = np.mean(raw, 0), np.mean(smo, 0)
exp = 8e-4 / np.sqrt(np.array(mins) / 2)
real = curve(f / med(f), mins)
sap = np.median(d["SAP_FLUX"][q][keep]) * 120
for k, m in enumerate(mins):
    print(f"   {m:4d} min ({real[k][1]:4d} blocks): white noise {raw[k]/exp[k]:.2f} of the expected; after the 12 h median {smo[k]/exp[k]:.2f}; "
          f"real star {real[k][0]*1e6:.0f} ppm = {real[k][0]/(1/np.sqrt(sap*m/2)):.2f} times the photon limit")
if not 0.9 < raw[0] / exp[0] < 1.1:
    sys.exit("check failed: white noise does not reproduce itself at 2 minutes")

print("\nC. lesson 6.1: depth kept by a 2-day window, dips planted in the real sector 46 light (eclipses cut out)")
# Kept share = how much lower the smoothed light is inside the box with the dip than without it, divided by the planted depth. Only
# centres whose whole 2-day window has data (at least 95% of 1,440 points) count. Median as in the lesson; biweight as in Petrova (detect_v2).
from wotan import flatten
n_in = np.searchsorted(t, t + 1.0, "left") - np.searchsorted(t, t - 1.0, "right")
ok = t[n_in >= 0.95 * 1440]
centres = [float(x) for x in ok[::720]] if len(ok) else []
print("   centres:", [round(c - float(t.min()), 1) for c in centres])
if len(centres) < 3:
    sys.exit("check failed: fewer than 3 usable centres")
l2, h2 = np.searchsorted(t, t - 1.0, "right"), np.searchsorted(t, t + 1.0, "left")
med2 = lambda x: x / np.array([np.median(x[i:j]) for i, j in zip(l2, h2)])
bi2 = lambda x: flatten(t, x, method="biweight", window_length=2.0)
for nm, fn in (("median", med2), ("biweight", bi2)):
    base = fn(f.copy())
    for hours in (13, 15, 20):
        row = []
        for depth in (0.36, 0.003, 0.001):
            kept = []
            for c in centres:
                box = np.abs(t - c) < hours / 48
                g = fn(np.where(box, f - depth, f))
                kept.append(float(np.nanmedian((base - g)[box]) / depth))
            row.append(f"{depth*1e6:,.0f} ppm keeps {np.mean(kept):.2f} ({min(kept):.2f} to {max(kept):.2f})")
        print(f"   {nm:8s} {hours} h dip: " + "; ".join(row))
