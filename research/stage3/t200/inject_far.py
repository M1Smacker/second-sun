"""T200 part 3: calibrated false alarms and injected-companion recovery on REAL design-binary timing series.
Claude, 13 Dec 2026. Common series c = (primary + secondary residual)/2 per cycle (etv_fakes.py output), errors x 1.25
(within-sector chi-square). Search: weighted Lomb-Scargle, outer periods from 4.2 x binary period (Getley eq. 1, circular)
to half the covered span (2 cycles needed, Pulley). Null: 200 draws mixing (a) whole-sector blocks resampled with
replacement and re-placed at the real sector times, (b) permutation of points inside each sector. Threshold = 99th
percentile of null maxima (1% false alarms per star by construction). Real series scored against it (counts only; any
excess is a private lead, data/t200 only, "not checked yet"). Injection: sinusoids added to the real series.
Output data/t200/inject_far.csv. Never counts toward P."""
import glob, pathlib
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "t200"
AMPS = (30, 60, 120, 240, 480)       # seconds
NNULL, NINJ = 200, 12
rng = np.random.default_rng(20261213)
clk = pd.read_csv(ROOT / "data" / "clocks" / "clocks_all_v1.csv").set_index("tic")


def series(p):
    d = pd.read_csv(p); a = d[d.sec == 0].set_index("n"); b = d[d.sec == 1].set_index("n"); both = a.index.intersection(b.index)
    t = a.loc[both, "t"].values; c = ((a.loc[both, "res_s"] + b.loc[both, "res_s"]) / 2).values
    e = 1.25 * 0.5 * np.hypot(a.loc[both, "err_s"], b.loc[both, "err_s"]).values
    o = np.argsort(t); return t[o], c[o], e[o]


def peak(t, y, e, f):
    pw = LombScargle(t, y, e).power(f)
    i = int(np.argmax(pw)); return pw[i], 1 / f[i]


rows = []
for p in sorted(glob.glob(str(OUT / "etv_times" / "*.csv"))):
    tic = int(pathlib.Path(p).stem)
    t, c, e = series(p)
    if len(t) < 8 or tic not in clk.index:
        continue
    P1 = float(clk.loc[tic, "P"]); span = t.max() - t.min()
    pmin, pmax = 4.2 * P1, span / 2
    if pmax <= 1.5 * pmin:
        continue
    f = np.geomspace(1 / pmax, 1 / pmin, 400)
    g = np.r_[0, np.cumsum(np.diff(t) > 10)]; blocks = [np.flatnonzero(g == k) for k in np.unique(g)]
    null = []
    for _ in range(NNULL):
        y = np.empty_like(c)
        for blk in blocks:
            src = blocks[rng.integers(len(blocks))]
            vals = rng.permutation(c[src] - np.average(c[src], weights=1 / e[src] ** 2))
            off = np.average(c[src], weights=1 / e[src] ** 2)
            y[blk] = off + rng.choice(vals, len(blk), replace=True)
        null.append(peak(t, y, e, f)[0])
    thr = float(np.quantile(null, 0.99))
    real_pw, real_P = peak(t, c, e, f)
    row = dict(tic=tic, P1=P1, n=len(t), span_d=span, pmin=pmin, pmax=pmax, thr=thr, real_pw=real_pw, real_excess=bool(real_pw > thr), real_best_P=real_P)
    for A in AMPS:
        hit = 0
        for _ in range(NINJ):
            P2 = float(np.exp(rng.uniform(np.log(pmin), np.log(pmax)))); ph = rng.uniform(0, 2 * np.pi)
            y = c + A * np.sin(2 * np.pi * t / P2 + ph)
            pw, Pb = peak(t, y, e, f)
            hit += bool(pw > thr and abs(Pb / P2 - 1) < 0.05)
        row[f"rec_{A}"] = hit / NINJ
    rows.append(row)
df = pd.DataFrame(rows); df.to_csv(OUT / "inject_far.csv", index=False)
print("stars searched", len(df), "; real series over their own 1% threshold:", int(df.real_excess.sum()), f"(expected about {0.01*len(df):.1f} by chance)")
for A in AMPS:
    print(f"amplitude {A} s: median recovery {df[f'rec_{A}'].median():.2f}, stars with recovery >= 0.5: {(df[f'rec_{A}'] >= 0.5).sum()}")
