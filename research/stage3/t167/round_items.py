"""T167 amendment 3 (Claude, 30 Nov 2026): put every stored pixel value of EVERY item on the same grid, before Codex gets any item.

Planting subtracts a model and rounds to 32-bit numbers, which left a faint mark in the last bits. All flux and median-image values, for
all groups and both sets, are rounded to 1/64 electron per second. The key and labels do not change and are not needed here.
Writes to a new folder, checks every file, and only then swaps the folders. The old copies stay in data/t167/items-before-rounding."""
import glob, os, shutil, sys
import numpy as np

T = 'D:/second-sun/data/t167'
OLD, NEW, KEEP = T + '/items', T + '/items-rounded', T + '/items-before-rounding'
STEP = 64.0
if os.path.exists(NEW) or os.path.exists(KEEP):
    sys.exit('STOP: a folder from an earlier run exists')
files = sorted(glob.glob(OLD + '/g*/*.npz'))
if len(files) != 431:
    sys.exit(f'STOP: {len(files)} items, expected 431')
worst, off_grid = 0.0, 0
for p in files:
    with np.load(p) as d:
        data = {k: d[k] for k in d.files}
    out = dict(data)
    for k in ('flux', 'median_image'):
        # 64-bit rounding first, so a multiple of 1/64 stays exact in 32 bits (values stay below 2**18)
        out[k] = (np.round(data[k].astype(np.float64) * STEP) / STEP).astype(np.float32)
        ok = np.isfinite(data[k])
        if np.abs(data[k][ok]).max(initial=0) >= 2 ** 18:
            off_grid += 1
        worst = max(worst, float(np.abs(out[k][ok].astype(np.float64) - data[k][ok]).max(initial=0)))
    q = p.replace('\\', '/').replace(OLD, NEW)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    np.savez_compressed(q, **out)
    with np.load(q) as e:
        for k in data:
            same = np.array_equal(e[k], out[k], equal_nan=e[k].dtype.kind == 'f')
            if not same or (k not in ('flux', 'median_image') and not np.array_equal(e[k], data[k], equal_nan=data[k].dtype.kind == 'f')):
                sys.exit('STOP: a written item differs from what it should be')
shutil.copy2(OLD + '/labels-g2.json', NEW + '/labels-g2.json')
if sorted(os.listdir(OLD)) != sorted(os.listdir(NEW)):
    sys.exit('STOP: the folders hold different names')
print(f'items {len(files)}; largest change {worst:.5f} e/s (half a step is {0.5 / STEP:.5f}); items with a value of 2^18 or more (could not be held exactly): {off_grid}')
os.rename(OLD, KEEP)
os.rename(NEW, OLD)
print('swapped; old copies in items-before-rounding')
