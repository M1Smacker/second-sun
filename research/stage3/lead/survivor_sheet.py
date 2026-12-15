"""One picture sheet of the shallow unexplained survivors (Claude, 15 Dec 2026, 2:12 pm): detrended light +-1.5 d around each event (grey, binned 1 h black),
event window shaded. Private: data/survivor_sheet_PRIVATE.png"""
import sys, pathlib, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import seed2 as S, os
PRE = os.environ.get("SURV", "survivors_rs2_g1"); POST = os.environ.get("SURVOUT", "survivors")
def lcdir(r):
    if str(r.set).startswith("c_census"): return pathlib.Path(f"D:/second-sun/data/census/lc/{r.tic}")
    base = "rs2" if r.set.startswith("c_rs2") else "g1run"; return pathlib.Path(f"D:/second-sun/data/{base}/s{r.set.split('_')[-1]}/lc/{r.tic}")
sv = pd.read_csv(f"data/{PRE}_PRIVATE.csv"); fo = pd.read_csv(f"data/{POST}_fold_PRIVATE.csv")
d = sv.merge(fo[["tic", "center", "verdict"]], on=["tic", "center"])
d = d[d.verdict.str.startswith("no repeat") & (d.depth < 5000) & (d.tic != 14040050)].reset_index(drop=True)
n = len(d); cols = 4; rows = int(np.ceil(n / cols)); fig, ax = plt.subplots(rows, cols, figsize=(16, 2.6 * rows)); ax = ax.ravel()
for i, r in d.iterrows():
    base = "rs2" if r.set.startswith("c_rs2") else "g1run"; k = r.set.split("_")[-1]
    t, f = map(np.asarray, S.train(lcdir(r), heldout=-1))
    m = np.abs(t - r.center) < 1.5; x = (t[m] - r.center) * 24; y = (f[m] - np.nanmedian(f[m])) * 1e6
    ax[i].plot(x, y, ".", ms=1.5, color="0.7")
    if m.sum() > 5:
        b = np.arange(-36, 37, 1.0); idx = np.digitize(x, b); yb = [np.nanmedian(y[idx == j]) if (idx == j).sum() else np.nan for j in range(1, len(b))]
        ax[i].plot(b[:-1] + 0.5, yb, "k-", lw=1)
    ax[i].axvspan(-r.dur / 2, r.dur / 2, color="C1", alpha=0.2)
    lo = np.nanpercentile(y, 1) if m.sum() else -1; ax[i].set_ylim(min(lo, -1.5 * r.depth), max(-lo / 2, r.depth / 2))
    ax[i].set_title(f"{i}: TIC {r.tic} S{int(r.sector)} {r['product']} {r.depth} ppm {r.dur} h snr {r.snr:.0f}", fontsize=8)
for j in range(n, len(ax)): ax[j].axis("off")
fig.tight_layout(); fig.savefig(f"data/{POST}_sheet_PRIVATE.png", dpi=70); print(n, "panels")
