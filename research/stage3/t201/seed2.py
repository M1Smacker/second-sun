"""T201 seed revision (Claude, 14 Dec 2026): starting clock by Box Least Squares on TRAINING light over P +- 3 sigma (min +-0.002 d) and durations 2 to 10 h.
Primary = the deepest box. Not blind on the first five (they motivated it)."""
import sys, pathlib
import numpy as np, pandas as pd
from astropy.timeseries import BoxLeastSquares
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/t197"), str(ROOT / "research/stage3/clocks")]
import run_t197 as L, clockbuild1 as C1


def train(d, heldout):
    files = L.pick_files(d); T, F = [], []
    for s in sorted(files):
        if s == heldout:
            continue
        t, f = L.load(files[s][1], files[s][0])
        if t is not None and len(t) >= 100:
            m = np.isfinite(f); T.append(t[m]); F.append(f[m] / np.nanmedian(f[m]))
    t = np.concatenate(T); f = np.concatenate(F); o = np.argsort(t); return t[o], f[o]


def seed(t, f, P, sig):
    w = max(3 * sig, 0.002); per = np.linspace(P - w, P + w, 61)
    r = BoxLeastSquares(t, f).power(per, np.array([2, 3, 4, 6, 8, 10]) / 24, objective="snr")
    i = int(np.argmax(r.depth_snr)); Pb, T0, dur = r.period[i], r.transit_time[i], r.duration[i]
    mid = np.median(t); T0 = T0 + np.round((mid - T0) / Pb) * Pb
    return Pb, T0, dur


if __name__ == "__main__":
    sel = pd.read_csv(ROOT / "data/clocks/t201f/selection.csv")
    dos = pd.read_csv(r"D:\second-sun-donnie\work\free-30\fifteen-dossier-20261207\15-HOST-DOSSIER-PRIVATE.csv").set_index("tic")
    for r in sel.itertuples():
        if int(r.tic) not in map(int, sys.argv[1:]):
            continue
        t, f = train(ROOT / "data/clocks/t201f/lc" / str(r.tic), r.heldout)
        Pb, T0, dur = seed(t, f, r.P, float(dos.loc[r.tic, "period_sigma_d"]) if np.isfinite(dos.loc[r.tic, "period_sigma_d"]) else 0.0)
        b = C1.build(t, f, dict(P=Pb, T0=T0, wp=dur, phs=np.nan, ws=np.nan))
        print(r.tic, f"seed P {Pb:.6f} (cat {r.P:.6f}) T0 {T0:.4f} dur {dur*24:.1f} h ->", b["status"], b.get("reason", "")[:120], flush=True)
