"""T201 step 3 prep (lock item 2): selection.csv for the clock forward test, read by clocks/fresh_run.py with FRESH=t201f.
Held-out = latest sector with light. T0 seed: IJspeert same-period SPOC row, else the deepest 0.02-phase bin of the TRAINING light folded at P. Claude, 14 Dec 2026."""
import sys, pathlib, shutil, re
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/t197")]
import run_t197 as L
SRC = ROOT / "data/t201/lc"; F = ROOT / "data/clocks/t201f"; (F / "lc").mkdir(parents=True, exist_ok=True)
dos = pd.read_csv(r"D:\second-sun-donnie\work\free-30\fifteen-dossier-20261207\15-HOST-DOSSIER-PRIVATE.csv").set_index("tic")
IJ = {263931812: 2398.156206, 395182898: 2334.456195}
rows = []
for tic in [451596415, 263931812, 160268701, 395182898, 262126225]:
    d = F / "lc" / str(tic); d.mkdir(exist_ok=True)
    for p in (SRC / str(tic)).glob("*.fits"):
        shutil.copy2(p, d / p.name)
    files = L.pick_files(d); secs = sorted(files)
    if len(secs) < 2:
        rows.append(dict(tic=tic, sectors=" ".join(map(str, secs)), heldout=-1, P=np.nan, T0=np.nan, dur_h=3.6, t0_src="too few sectors")); continue
    ho = secs[-1]; P = float(dos.loc[tic, "period_d"])
    if tic in IJ:
        T0, src = IJ[tic], "IJspeert SPOC"
    else:
        T, Fl = [], []
        for s in secs[:-1]:
            t, f = L.load(files[s][1], files[s][0])
            if t is not None and len(t) >= 100:
                T.append(t); Fl.append(f / np.nanmedian(f))
        t = np.concatenate(T); f = np.concatenate(Fl); ok = np.isfinite(t) & np.isfinite(f); t, f = t[ok], f[ok]
        ph = (t / P) % 1.0; b = np.floor(ph / 0.02).astype(int)
        med = np.array([np.median(f[b == i]) if (b == i).sum() >= 5 else np.inf for i in range(50)])
        ph0 = (np.argmin(med) + 0.5) * 0.02; mid = np.median(t); T0 = (np.round((mid - ph0 * P) / P)) * P + ph0 * P; src = "training fold"
    rows.append(dict(tic=tic, sectors=" ".join(map(str, secs)), heldout=ho, P=P, T0=T0, dur_h=3.6, t0_src=src))
    print(tic, rows[-1]["sectors"], "heldout", ho, src, round(T0, 3), flush=True)
pd.DataFrame(rows).to_csv(F / "selection.csv", index=False)
