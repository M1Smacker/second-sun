"""Tuning (Claude, 15 Dec 2026): for every REFUSED clock in Census batches, does the fallback catalogue/seed ephemeris (P, T0) actually line up with the
eclipses in the light? Fold depth at phase 0 with the seed vs with the light-measured BLS ephemeris (periodcheck). Usage: seed_check.py k [k ...]"""
import sys, pathlib
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import numpy as np, pandas as pd, seed2 as S, periodcheck as PC
def fold(t, f, P, T0, w):
    d = np.abs(((t - T0) / P + 0.5) % 1 - 0.5) * P; i, o = d < w, d > 3 * w
    return (1 - np.median(f[i]) / np.median(f[o])) * 1e6 if i.sum() > 5 and o.sum() > 5 else np.nan
rows = []
for k in sys.argv[1:]:
    c = pd.read_csv(f'data/census/clocks_b{k}.csv'); c = c[c.status == 'REFUSE']
    for r in c.itertuples():
        try:
            t, f = S.train(pathlib.Path(rf'D:/second-sun/data/census/lc/{int(r.tic)}'), heldout=-1); m = PC.measure(t, f)
        except Exception as e:
            continue
        w = max(m['dur'] / 2, 0.04)
        ds, dm = fold(t, f, r.P, r.T0, w), fold(t, f, m['P'], m['T0'], w)
        rows.append(dict(batch=k, tic=int(r.tic), seed_P=round(r.P, 4), light_P=round(m['P'], 4), seed_depth=round(ds), light_depth=round(dm), ratio=round(dm / ds, 1) if ds and ds > 0 else np.inf))
X = pd.DataFrame(rows); X.to_csv('data/census/seed_check.csv', index=False)
bad = X[(X.light_depth > 2000) & ((X.seed_depth < 0.3 * X.light_depth))]
print('refused clocks checked', len(X), '| seed misses the eclipses (seed fold < 30% of light fold, light fold > 2,000 ppm):', len(bad))
print(bad.to_string(index=False))
