"""T167: do the stored numbers themselves name a planted planet? G2 only. The G3 key is never opened (Claude, 30 Nov 2026, before Codex got any item).

leak_check.py tests only the details beside the pixels. Planting subtracts a model and rounds back to 32-bit numbers, so it could leave a mark
that has nothing to do with the sky. Tests: file size, share of trailing zero bits, and repeated values, inside the event minus outside it.
0.5 = no help. A planted mark (rounding the event frames) must be found, or the check is worthless."""
import glob, json, os, sys
import numpy as np

OUT = 'D:/second-sun/data/t167/items'


def low_bits(a, n=6):
    """Mean number of zero bits at the low end of each 32-bit number (at most n)."""
    v = a.astype(np.float32).ravel().view(np.uint32)
    z = np.zeros(len(v), int)
    live = np.ones(len(v), bool)
    for k in range(n):
        live &= ((v >> k) & 1) == 0
        z += live
    return float(z.mean())


def features(path, mark=False):
    with np.load(path) as d:
        f, t, c, w = d['flux'].copy(), d['time'], float(d['centre']), float(d['length_d'])
    ins = np.abs(t - c) <= w / 2
    if mark:
        f[ins] = np.round(f[ins], 0)
    a, b = f[ins], f[~ins]
    rep = lambda x: 1 - len(np.unique(x)) / x.size
    return [os.path.getsize(path) / f.size, low_bits(a) - low_bits(b), low_bits(a), rep(a) - rep(b)]


def auc(y, s):
    p, q = s[y], s[~y]
    return float(np.mean((p[:, None] > q[None]) + 0.5 * (p[:, None] == q[None])))


labels = json.load(open(OUT + '/labels-g2.json'))
files = sorted(glob.glob(OUT + '/g2/*.npz'))
g = np.array([labels[os.path.basename(p)[:-4]] for p in files])
names = ['bytes per value', 'low zero bits, inside minus outside', 'low zero bits inside', 'repeated values, inside minus outside']
X = np.array([features(p) for p in files])
print('items', len(files), '| stored type', np.load(files[0])['flux'].dtype)
for k in 'OKB':
    m = np.isin(g, ('P', k))
    print(f'P against {k}:', ', '.join(f'{n} {auc(g[m] == "P", X[m][:, j]):.2f}' for j, n in enumerate(names)))
for j in (1, 3):
    print(names[j], 'median by group', {k: round(float(np.median(X[g == k][:, j])), 4) for k in 'POKB'})
m = np.isin(g, ('P', 'O'))
Y = X.copy()
for i in np.nonzero(g == 'P')[0]:
    Y[i] = features(files[i], mark=True)
found = max(abs(auc(g[m] == 'P', Y[m][:, j]) - 0.5) for j in (1, 3))
print(f'made-up mark (event frames of P rounded to whole numbers): strongest separation {0.5 + found:.2f} (must be 0.9 or more)')
sys.exit(0 if found >= 0.4 else 'STOP: the check cannot see a storage mark')
