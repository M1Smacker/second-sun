"""Targeted orbit fit for lead TIC 286779918 (Claude, 15 Dec 2026; independent of Donnie's code). Same Keplerian model as orbit_check.py.
For many starts, least-squares on (tp, w, e, P, tilt) so the planet's sky x equals the host's x at BOTH dip times (in front); then keep fits with
crossing centres within 0.3 h, durations 3.0 to 4.6 h, and no other crossing of either star in covered TESS time."""
import glob, numpy as np
from astropy.io import fits
from scipy.optimize import least_squares
G = 4 * np.pi**2 / 365.25**2; RS = 0.00465047
MA, MB, RA, RB = 1.0, 1.3, 1.134, 1.935; PB, T0B, eB, wB, iB = 14.29605, 1820.0225, 0.0627, np.pi, np.radians(88.0)
aB = (G * (MA + MB) * PB**2 / (4 * np.pi**2)) ** (1 / 3); Rp = 0.18 * RS; t1, t2 = 1818.062, 2929.582
def kep(M, e):
    E = np.array(M, float)
    for _ in range(40): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
def binary(t):
    fc = np.pi / 2 - wB; Ec = 2 * np.arctan(np.sqrt((1 - eB) / (1 + eB)) * np.tan(fc / 2)); tp = T0B - (Ec - eB * np.sin(Ec)) / (2 * np.pi) * PB
    f = kep(2 * np.pi * (t - tp) / PB, eB); r = aB * (1 - eB**2) / (1 + eB * np.cos(f)); u = f + wB
    x, y, z = -r * np.cos(u), -r * np.sin(u) * np.cos(iB), r * np.sin(u) * np.sin(iB); qa, qb = MB / (MA + MB), MA / (MA + MB)
    return (-qa * x, -qa * y, -qa * z), (qb * x, qb * y, qb * z)
def ppos(t, P, e, w, ip, tp):
    a = (G * (MA + MB) * P**2 / (4 * np.pi**2)) ** (1 / 3); f = kep(2 * np.pi * (t - tp) / P, e); r = a * (1 - e**2) / (1 + e * np.cos(f)); u = f + w
    return -r * np.cos(u), -r * np.sin(u) * np.cos(ip), r * np.sin(u) * np.sin(ip)
T = []
for fn in glob.glob('data/census/lc/286779918/*qlp*.fits'):
    h = fits.open(fn)[1].data; t = h['TIME']; g = np.isfinite(t) & (h['QUALITY'] == 0); T.append(t[g])
T = np.unique(np.round(np.concatenate(T) / 0.01) * 0.01)
def host(t, h): A, B = binary(t); return (A if h == 0 else B), (RA if h == 0 else RB) * RS
def resid(p, h):
    P, e, w, di, tp = p; out = []
    for tt in (t1, t2):
        S, R = host(np.array([tt]), h); px, py, pz = ppos(np.array([tt]), P, e, w, np.radians(90 + di), tp)
        out += [(px[0] - S[0][0]) / R, max(0, abs(py[0] - S[1][0]) - 0.8 * R) / R, 0 if pz[0] > S[2][0] else 5.0]
    return out
dt = np.arange(-0.3, 0.3001, 1 / 288)
def crossing(p, h, tt):
    P, e, w, di, tp = p; tg = tt + dt; S, R = host(tg, h); px, py, pz = ppos(tg, P, e, w, np.radians(90 + di), tp)
    m = (np.hypot(px - S[0], py - S[1]) < R + Rp) & (pz > S[2]); return m.sum() / 288 * 24, (dt[m].mean() * 24 if m.any() else 99)
def clean(p):
    P, e, w, di, tp = p
    for h2 in (0, 1):
        S, R = host(T, h2); px, py, pz = ppos(T, P, e, w, np.radians(90 + di), tp); hit = T[(np.hypot(px - S[0], py - S[1]) < R + Rp) & (pz > S[2])]
        if len(hit[(np.abs(hit - t1) > 0.3) & (np.abs(hit - t2) > 0.3)]): return False
    return True
rng = np.random.default_rng(7); good = []; nfit = 0
for k in range(6000):
    h = k % 2; P0 = np.exp(rng.uniform(np.log(55), np.log(400))); p0 = [P0, rng.uniform(0, 0.4), rng.uniform(0, 2 * np.pi), rng.normal(0, 0.8), t1 - rng.uniform(0, P0)]
    try:
        r = least_squares(resid, p0, args=(h,), bounds=([50, 0, -10, -4, t1 - 500], [500, 0.6, 10, 4, t1 + 500]), max_nfev=200)
    except Exception: continue
    if r.cost > 1e-3: continue
    nfit += 1; p = r.x; d1, c1 = crossing(p, h, t1); d2, c2 = crossing(p, h, t2)
    if 3.0 <= d1 <= 4.6 and 3.0 <= d2 <= 4.6 and abs(c1) < 0.3 and abs(c2) < 0.3 and clean(p): good.append((h, *p, d1, d2))
print('starts 6000 | orbits through both dip times:', nfit, '| with right durations and no extra crossing in covered TESS light:', len(good))
for g in sorted(good, key=lambda x: x[1])[:15]: print('  host %s P %.1f d e %.2f tilt %+.2f deg | durations %.1f h, %.1f h' % ('AB'[g[0]], g[1], g[2], g[4], g[6], g[7]))
