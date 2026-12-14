"""Private plots (data/t200/plots) of the two deep Petrova tier-1 events on timing-oddity stars, plus the 14.495 d twin id."""
import pathlib, sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/t197"))
import run_t197 as L
tl = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); tl = tl[tl.design_seen == 1].drop_duplicates("tic").set_index("tic")
clk = pd.read_csv(ROOT / "data/clocks/clocks_all_v1.csv").drop_duplicates("tic").set_index("tic")
lab = pd.read_csv(ROOT / "data/t200/odd19_claude_labels.csv")
twin = [int(t) for t in lab[(lab.P - 14.495).abs() < 0.01].tic]
print("14.495 d ids:", twin, "TESS mags:", [tl.loc[t].get("tmag", np.nan) for t in twin])
cases = [(219771659, 23, 1935.792), (229689154, 80, 3500.461)] + [(t, 23, 1935.792) for t in twin if t != 219771659]
fig, ax = plt.subplots(len(cases), 1, figsize=(11, 3.2 * len(cases)))
for k, (tic, s, tc) in enumerate(cases):
    files = L.pick_files(ROOT / "data" / tl.loc[tic, "list"] / str(tic))
    if s not in files: ax[k].set_title(f"{tic}: sector {s} not available"); continue
    t, f = L.load(files[s][1], files[s][0]); m = np.isfinite(f) & np.isfinite(t); t, f = t[m], f[m] / np.nanmedian(f[m])
    if len(t) < 100: ax[k].set_title(f"{tic} sector {s}: no usable flux in {files[s][1][-40:]}", fontsize=8); continue
    c = clk.loc[tic]; ax[k].plot(t, f, ".", ms=1.5, color="k")
    for n in range(int((t.min() - c.T0) / c.P) - 1, int((t.max() - c.T0) / c.P) + 2):
        for t0, w, col in ((c.T0 + n * c.P, c.wp, "C0"), (c.T0 + (n + c.phs) * c.P, c.ws, "C1")):
            ax[k].axvspan(t0 - w / 2, t0 + w / 2, color=col, alpha=0.15)
    ax[k].axvline(tc, color="r", lw=0.8); ax[k].set_xlim(tc - 6, tc + 6)
    lo = np.nanpercentile(f[(t > tc - 6) & (t < tc + 6)], 0.5); ax[k].set_ylim(max(lo - 0.005, 0.5), 1.01)
    ax[k].set_title(f"TIC {tic} sector {s} ({['SPOC','TESS-SPOC','QLP'][files[s][0]]}), P {c.P:.3f} d; blue primary, orange secondary windows; red = Petrova event", fontsize=9)
plt.tight_layout(); plt.savefig(ROOT / "data/t200/plots/odd19_deep_events.png", dpi=90); print("saved")
