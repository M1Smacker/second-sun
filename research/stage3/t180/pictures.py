r"""T180: one picture per lead, from saved numbers (and the star's own light for L5 and L6's repeats). Pictures stay in data/t180/."""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import full_check as F
from explore import sectors_of

plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
REPEAT = dict(L5=(15.1412, "Same light every 15.141 days"), L6=(4.66875, "Same place in the 4.669-day orbit"), L4=(None, "Same place in the pair's 39.73-day orbit"), L2=(None, "Same place in the pair's 7.86-day orbit"))
TITLE = dict(L2="L2: the lost light is about 34 arcsec away", L4="L4: the pair's own eclipse", L5="L5: repeats every 15.14 days, likely another star",
             L6="L6: second eclipse, likely a system of four stars")
for n in ("L2", "L4", "L5", "L6"):
    star, sec, c, dh, dep, old, found, *_ = F.LEADS[n]
    d = dh / 24
    r = json.loads((F.D / f"{n}.json").read_text())
    z = np.load(F.D / f"{n}.npz")
    fig, ax = plt.subplots(4, 1, figsize=(8, 19), constrained_layout=True, height_ratios=[1, 1, 1.2, 1.5])
    col = next(k for k in z.files if k.startswith(f"t|{found}|") and k.split("|")[2] in ("PDCSAP_FLUX", "DET_FLUX", "KSPSAP_FLUX")).split("|")[2]
    t, f = z[f"t|{found}|{col}"], z[f"f|{found}|{col}"]
    bt, bf = F.bin30(t, f)
    ax[0].plot(bt, (bf - 1) * 100, ".", ms=3, color="#33658a")
    ax[0].axvspan(c - d / 2, c + d / 2, color="#f26419", alpha=.35)
    ax[0].set(title=f"TIC {star}, sector {sec}: the whole sector\n({found} cleaned, 30-min means, lead in orange)", ylabel="change in light, %", xlabel="TESS day")
    w = max(.8, 2 * d + .4)
    k = np.abs(t - c) < w
    ax[1].plot((t[k] - c) * 24, (f[k] - np.median(f[k])) * 100, ".", ms=2, color="#aac4d8")
    bt, bf = F.bin30(t[k], f[k])
    ax[1].plot((bt - c) * 24, (bf - np.median(f[k])) * 100, "o", ms=5, color="#33658a")
    ax[1].axvspan(-dh / 2, dh / 2, color="#f26419", alpha=.25)
    lim = np.nanpercentile(np.abs((bf - np.median(f[k])) * 100), 98) * 2 + .05
    ax[1].set(ylim=(-lim, lim), title="Close-up (dots: 30-min means)", xlabel="hours from the middle of the lead", ylabel="change in light, %")
    secs, _ = sectors_of(star)
    P, name = REPEAT[n]
    P = P or r["period"]["P"]
    offs, i, used = [], 0, 0
    step = max(3.0 * dep * 1e-4, .4)
    for s, t, f in secs:
        for m in range(int(np.ceil((t[0] - c) / P)), int(np.floor((t[-1] - c) / P)) + 1):
            x = c + m * P
            q = np.abs(t - x) < w
            if F.box(t, f, x, d, float(np.median(np.diff(t)))) is None:
                continue
            a, b = F.bin30(t[q], f[q])
            offs.append((s, m, (a - x) * 24, (b / np.median(b) - 1) * 100))
    here = [o for o in offs if o[1] == 0]
    rest = [o for o in offs if o[1] != 0]
    if len(rest) > 11:
        rest = [rest[int(i)] for i in np.linspace(0, len(rest) - 1, 11)]
    for i, (s, m, a, b) in enumerate(here + rest):
        ax[2].plot(a, np.clip(b, -1.5 * step, 1.5 * step) - i * step, ".-", ms=4, lw=.7, color="#f26419" if m == 0 else "#33658a")
        ax[2].annotate(f"s{s}", (w * 24 * 1.01, -i * step), fontsize=10, va="center", annotation_clip=False)
    ax[2].axvspan(-dh / 2, dh / 2, color="#f26419", alpha=.12)
    ax[2].set(title=f"{name}\n(lead on top; {len(rest)} of {len(offs) - len(here)} other measurable ones below)", xlabel="hours from that moment", yticks=[], ylabel="change in light, shifted down")
    im = z["img"] if "img" in z.files else np.full(z["mean"].shape, np.nan)
    h = ax[3].imshow(im, origin="lower", cmap="viridis")
    fig.colorbar(h, ax=ax[3], label="light lost in the dip (electrons/s)", shrink=.8)
    yy, xx = np.nonzero(z["aperture"])
    ax[3].plot(xx, yy, "s", ms=5, mfc="none", mec="white", alpha=.7, label="measuring area")
    g, could, ratio = z["gaia_xy"], z["gaia_could"].astype(bool), z["gaia_ratio"]
    if len(g):
        ax[3].scatter(g[could, 0], g[could, 1], s=40 + 500 * ratio[could], facecolors="none", edgecolors="cyan", linewidths=1.8, label="neighbour bright enough to cause it")
    px = r["pixel_detail"]
    ax[3].plot(*px["star"], "*", ms=24, color="white", mec="black", label="the lead's star")
    if "fit" in px:
        ax[3].plot(px["fit"][1], px["fit"][2], "X", ms=17, color="#ff5a36", mec="black", label="middle of the lost light")
    ax[3].set(xlim=(-.5, im.shape[1] - .5), ylim=(-.5, im.shape[0] - .5), title=f"Which star dims?\nFixed pixel answer: {r['pixels']} (1 pixel = 21 arcsec)")
    ax[3].legend(loc="upper center", bbox_to_anchor=(.5, -.06), fontsize=11, ncol=2, facecolor="#8899aa", framealpha=1)
    fig.suptitle(f"{TITLE[n]}\n(fixed result: {r['word']})", fontsize=15, weight="bold")
    fig.savefig(F.D / f"{n}.png", dpi=90)
    plt.close(fig)
    print(n, "picture saved;", len(offs), "measurable moments")
