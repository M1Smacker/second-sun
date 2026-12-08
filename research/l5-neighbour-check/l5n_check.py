"""Claude's own check of the L5 neighbour dips. Finds dips without using Donnie's times or period."""
from pathlib import Path
import numpy as np
from astropy.io import fits

w = Path(r'D:\second-sun-donnie\work\016')
arc = Path((w / 'path-meta.txt').read_text().strip()) / 'inputs-prf'
IDS = {'neighbour': 5545411844161226240, 'L5': 5545411844161218944}


def load(g, col):
    out = {}
    for f in sorted(arc.glob(f'hlsp_tglc*gaiaid-{g}-*llc.fits')):
        with fits.open(f) as h:
            a = h[1].data
            sec = int(h[0].header['SECTOR'])
            t = np.array(a['TIME'], float)
            y = np.array(a[col], float)
            ok = np.isfinite(t) & np.isfinite(y) & (a['TESS_flags'] == 0) & (a['TGLC_flags'] == 0)
            t, y = t[ok], y[ok]
            out[sec] = (t, y / np.median(y) - 1)
    return out


def depth_at(t, y, c, half=1.5 / 24, flank=8 / 24):
    d = np.abs(t - c)
    ins, side = d <= half, (d > half * 1.5) & (d <= flank)
    left, right = side & (t < c), side & (t > c)
    if ins.sum() < 2 or left.sum() < 3 or right.sum() < 3:
        return None
    base = np.polyfit(t[side], y[side], 1)
    r = y - np.polyval(base, t)
    sig = 1.4826 * np.median(np.abs(r[side] - np.median(r[side])))
    dep = -np.mean(r[ins])
    return dep, dep / (max(sig, 1e-4) * np.sqrt(1 / ins.sum() + 1 / side.sum())), int(ins.sum())


def find(lc, sign):
    ev = []
    for s, (t, y) in lc.items():
        yy = sign * y
        hits = []
        for c in np.arange(t[0], t[-1], 0.5 / 24):
            r = depth_at(t, yy, c)
            if r and r[0] > 0.04 and r[1] > 6:
                hits.append((r[1], c, r[0]))
        taken = []
        for snr, c, dep in sorted(hits, reverse=True):
            if all(abs(c - x[1]) > 0.5 for x in taken):
                taken.append((snr, c, dep))
        ev += [(c, dep, snr, s) for snr, c, dep in taken]
    return sorted(ev)


for col in ('CAL_PSF_FLUX', 'CAL_APER_FLUX'):
    print('=====', col)
    n, o = load(IDS['neighbour'], col), load(IDS['L5'], col)
    print('sectors with files:', sorted(n))
    ev = find(n, 1)
    print('dips over 4% on neighbour (BTJD, depth %, snr, sector, L5 depth %):')
    for c, dep, snr, s in ev:
        r = depth_at(*o[s], c) if s in o else None
        print(f'  {c:9.3f} {100*dep:5.1f} {snr:5.1f} S{s}', 'L5', 'no data' if r is None else f'{100*r[0]:5.2f}')
    print('same search, light turned upside down:', len(find(n, -1)), 'events')
    if len(ev) < 3:
        continue
    times = np.array([e[0] for e in ev])
    P = np.arange(2.0, 40.0, 0.0002)
    t0 = times[np.argmax([e[2] for e in ev])]
    res = []
    for p in P:
        ph = ((times - t0 + p / 2) % p) - p / 2
        m = np.abs(ph) < 0.1
        res.append((int(m.sum()), p))
    best = max(r[0] for r in res)
    good = [p for k, p in res if k == best]
    print(f'periods fitting the most dips ({best} of {len(times)}): {min(good):.4f} to {max(good):.4f} d')
    p = max(good)
    # of the good periods take the longest group, then count windows that should hold a dip
    for trial in (p, p / 2, p / 3, 2 * p):
        seen = dips = 0
        for s, (t, y) in n.items():
            k0 = int(np.floor((t[0] - t0) / trial))
            for k in range(k0, k0 + int(30 / trial) + 3):
                r = depth_at(t, y, t0 + k * trial, half=1.5 / 24)
                if r:
                    seen += 1
                    dips += r[0] > 0.04
        print(f'  period {trial:8.4f} d: {dips} deep dips in {seen} checkable windows')
