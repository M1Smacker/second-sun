"""Independent orbit check for lead TIC 286779918 (Claude, 15 Dec 2026; does NOT use Donnie's code). Keplerian, coplanar-ish: binary (P 14.29605 d,
e cos w = -0.0627, e sin w = 0 assumed) and an outer body on a Keplerian orbit about the binary barycentre. Sky x along the orbit line, y from inclination.
A crossing = planet in front of a star with sky separation < R_star + R_p. Accept a trial if: a crossing of the same star covers BTJD 1818.062 and 2929.582
(centre within 0.3 h), each 3.0 to 4.6 h long, and NO other crossing of either star while TESS observed (QLP good times, 4 sectors). Prints counts."""
import glob, numpy as np
from astropy.io import fits
G = 4 * np.pi**2 / 365.25**2                        # AU^3 / (Msun d^2)
RS = 0.00465047                                     # Rsun in AU
MA, MB, RA, RB = 1.0, 1.3, 1.134, 1.935             # Donnie's radii; masses assumed (total 2.3)
PB, T0B = 14.29605, 1820.0225; eB = 0.0627; wB = np.pi; iB = np.radians(88.0)
aB = (G * (MA + MB) * PB**2 / (4 * np.pi**2)) ** (1 / 3)
def kepler(M, e):
    E = M.copy()
    for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
def binary(t):                                       # positions of A and B (x sky, y sky, z toward observer)
    fc = np.pi / 2 - wB; Ec = 2 * np.arctan(np.sqrt((1 - eB) / (1 + eB)) * np.tan(fc / 2)); tp = T0B - (Ec - eB * np.sin(Ec)) / (2 * np.pi) * PB
    f = kepler(2 * np.pi * (t - tp) / PB, eB); r = aB * (1 - eB**2) / (1 + eB * np.cos(f)); u = f + wB
    x, y, z = -r * np.cos(u), -r * np.sin(u) * np.cos(iB), r * np.sin(u) * np.sin(iB)
    qa, qb = MB / (MA + MB), MA / (MA + MB)          # A at -qa * rel, B at +qb * rel (rel = B - A)
    return (-qa * x, -qa * y, -qa * z), (qb * x, qb * y, qb * z)
T = []
for fn in glob.glob('data/census/lc/286779918/*qlp*.fits'):
    h = fits.open(fn)[1].data; t = h['TIME']; g = np.isfinite(t) & (h['QUALITY'] == 0); T.append(t[g])
T = np.unique(np.round(np.concatenate(T) / 0.01) * 0.01)        # 15-min grid of covered times
t1, t2 = 1818.062, 2929.582; rng = np.random.default_rng(1)
NT = 60000; NG = 720; Rp = 0.18 * RS                  # trials x grid of periastron times; ~1.9 R_Jup body
P0 = np.exp(rng.uniform(np.log(50), np.log(600), NT)); e0 = rng.uniform(0, 0.45, NT); w0 = rng.uniform(0, 2 * np.pi, NT); i0 = np.radians(90 + rng.normal(0, 1.5, NT))
def ppos(t, P, e, w, ip, tp):
    a = (G * (MA + MB) * P**2 / (4 * np.pi**2)) ** (1 / 3); f = kepler(2 * np.pi * (t - tp) / P, e); r = a * (1 - e**2) / (1 + e * np.cos(f)); u = f + w
    return -r * np.cos(u), -r * np.sin(u) * np.cos(ip), r * np.sin(u) * np.sin(ip)
A1, B1 = binary(np.array([t1]))
cand = []                                               # (P, e, w, ip, tp, host) with planet crossing the host's x at t1 in front
for c0 in range(0, NT, 2000):
    P = np.repeat(P0[c0:c0 + 2000], NG); e = np.repeat(e0[c0:c0 + 2000], NG); w = np.repeat(w0[c0:c0 + 2000], NG); ip = np.repeat(i0[c0:c0 + 2000], NG)
    tp = (np.tile(np.arange(NG) / NG, 2000)) * P + t1
    px, py, pz = ppos(np.full(len(P), t1), P, e, w, ip, tp)
    for host, S in ((0, A1), (1, B1)):
        dx = (px - S[0][0]).reshape(2000, NG); front = (pz > S[2][0]).reshape(2000, NG)
        sc = (np.sign(dx[:, :-1]) != np.sign(dx[:, 1:])) & front[:, :-1]
        ii, jj = np.nonzero(sc)
        for i, j in zip(ii, jj):
            k = c0 + i; t_lo, t_hi = j / NG * P0[k] + t1, (j + 1) / NG * P0[k] + t1
            for _ in range(40):                          # bisection on tp
                tm = 0.5 * (t_lo + t_hi); x1 = ppos(np.array([t1]), P0[k], e0[k], w0[k], i0[k], np.array([t_lo]))[0][0] - S[0][0]
                xm = ppos(np.array([t1]), P0[k], e0[k], w0[k], i0[k], np.array([tm]))[0][0] - S[0][0]
                if np.sign(x1) == np.sign(xm): t_lo = tm
                else: t_hi = tm
            cand.append((P0[k], e0[k], w0[k], i0[k], 0.5 * (t_lo + t_hi), host))
print('configurations crossing a star exactly at dip 1:', len(cand))
dt = np.arange(-0.3, 0.3001, 1 / 288)
def crossing(c, tt):
    P, e, w, ip, tp, host = c; tg = tt + dt; A, B = binary(tg); S = A if host == 0 else B; R = (RA if host == 0 else RB) * RS
    px, py, pz = ppos(tg, P, e, w, ip, np.full(len(tg), tp)); m = (np.hypot(px - S[0], py - S[1]) < R + Rp) & (pz > S[2])
    return m.sum() / 288 * 24, (dt[m].mean() * 24 if m.any() else 99)
good = []; n1 = n2 = 0
for c in cand:
    d1, c1 = crossing(c, t1)
    if not (3.0 <= d1 <= 4.6 and abs(c1) < 0.3): continue
    n1 += 1; d2, c2 = crossing(c, t2)
    if not (3.0 <= d2 <= 4.6 and abs(c2) < 0.3): continue
    n2 += 1; clean = True
    for h2 in (0, 1):
        A, B = binary(T); S = A if h2 == 0 else B; R = (RA if h2 == 0 else RB) * RS
        px, py, pz = ppos(T, c[0], c[1], c[2], c[3], np.full(len(T), c[4])); hit = T[(np.hypot(px - S[0], py - S[1]) < R + Rp) & (pz > S[2])]
        if len(hit[(np.abs(hit - t1) > 0.3) & (np.abs(hit - t2) > 0.3)]): clean = False; break
    if clean: good.append(c)
print('dip-1 duration right:', n1, '| also dip 2 (time and duration):', n2, '| and no other crossing in any covered TESS time:', len(good))
for c in sorted(good)[:15]: print('  host %s  P %.1f d  e %.2f  tilt %+.2f deg' % ('AB'[c[5]], c[0], c[1], np.degrees(c[3]) - 90))
