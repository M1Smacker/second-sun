"""T167: can the details that travel with each item (no pixels) name its group? G2 only. The G3 key is never opened.

Written 30 Nov 2026 before Codex got any item. Whole-star cross-validation: items with the same magnitude are one star.
A made-up leak must be found (the check can fail), and shuffled labels must give about 0.5."""
import collections, glob, json, os, sys
import numpy as np

OUT = 'D:/second-sun/data/t167/items'
NAMES = ['tmag', 'length', 'frames', 'share flagged', 'sector time', 'star column', 'star row', 'step (cadence)', 'id number']


def features(path):
    with np.load(path) as z:
        t = z['time']
        return [float(z['tmag']), float(z['length_d']), len(t), float(np.mean(z['quality'] != 0)), float(z['centre']),
                float(z['xy'][0]), float(z['xy'][1]), float(np.median(np.diff(t))), float(os.path.basename(path)[:-4])]


def auc(y, s):
    """Chance that a random item of the group scores above a random one outside it (ties count half)."""
    a, b = s[y], s[~y]
    return float(np.mean((a[:, None] > b[None]) + 0.5 * (a[:, None] == b[None])))


def knn(X, y, star, k=9):
    """Share of the k nearest items (ranked details, other stars only) in the group. No fitting, so nothing is tuned."""
    R = np.column_stack([np.argsort(np.argsort(c)) / len(c) for c in X.T])
    D = np.abs(R[:, None] - R[None]).sum(2)
    D[star[:, None] == star[None]] = np.inf
    return np.array([y[np.argsort(d, kind='stable')[:k]].mean() for d in D])


def report(X, g, star, title):
    print(title)
    worst = 0.
    for a, b in (('P', 'O'), ('P', 'B'), ('P', 'K'), ('O', 'B')):
        m = np.isin(g, (a, b))
        y = g[m] == a
        each = {n: auc(y, X[m][:, j]) for j, n in enumerate(NAMES)}
        top = sorted(each.items(), key=lambda kv: -abs(kv[1] - .5))[:3]
        joint = auc(y, knn(X[m], y, star[m]))
        worst = max(worst, joint)
        print(f'  {a} ({y.sum()}) against {b} ({(~y).sum()}): all details together {joint:.2f}; strongest single ones', ', '.join(f'{n} {v:.2f}' for n, v in top))
    return worst


def main():
    labels = json.load(open(OUT + '/labels-g2.json'))
    files = sorted(glob.glob(OUT + '/g2/*.npz'))
    ids = [os.path.basename(p)[:-4] for p in files]
    if sorted(ids) != sorted(labels):
        sys.exit('STOP: labels and item files differ')
    X = np.array([features(p) for p in files])
    g = np.array([labels[i] for i in ids])
    star = X[:, 0].copy()
    print('items', len(g), dict(collections.Counter(g)), '| stars (by magnitude)', len(set(star)), '| keys in a file', sorted(np.load(files[0]).files))
    report(X, g, star, 'REAL labels, G2 (0.5 = no help, 1.0 = names the group):')
    # T167's own cut, with the details alone: 10% of the planets fail. 70% removal of O and of B is needed to pass.
    for title, yy in (('REAL', g), ('SHUFFLED', np.random.default_rng(2026113007).permutation(g))):
        s = knn(X, yy == 'P', star, k=25) + 1e-6 * np.random.default_rng(1).random(len(g))      # tiny noise breaks ties evenly
        cut = np.quantile(s[yy == 'P'], 0.10)
        print(f'{title}: details alone at the 10% planet cut remove', {k: f'{100 * np.mean(s[yy == k] < cut):.0f}%' for k in 'OBK'})
    steps = np.round(X[:, 7] * 1440 * 3) / 3
    print('frame spacing (minutes) by group', {k: dict(sorted(collections.Counter(np.round(steps[g == k], 1).tolist()).items())) for k in 'POBK'})
    rng = np.random.default_rng(2026113006)
    report(X, rng.permutation(g), star, 'SHUFFLED labels (should be about 0.5):')
    fake = X.copy()
    fake[:, 1] += 5. * (g == 'P')
    worst = report(fake, g, star, 'MADE-UP leak in the length (must be found):')
    if worst < 0.75:
        sys.exit('STOP: the check did not find the made-up leak')
    print('check found its made-up leak')


if __name__ == '__main__':
    main()
