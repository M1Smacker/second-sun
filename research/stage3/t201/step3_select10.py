"""T201 other ten, step 3 prep under LOCK REVISION 1: selection.csv for fresh_run (FRESH=t201g). Held-out = latest sector; starting clock (P, T0, width)
from seed2 (BLS on TRAINING light only). Claude, 14 Dec 2026."""
import sys, pathlib, shutil
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/t201"))
import seed2 as S
TEN = [6926230, 306384700, 351701483, 300000680, 103098373, 277566483, 303592908, 265469420, 126700850, 52281550]
F = ROOT / "data/clocks/t201g"; (F / "lc").mkdir(parents=True, exist_ok=True)
dos = pd.read_csv(r"D:\second-sun-donnie\work\free-30\fifteen-dossier-20261207\15-HOST-DOSSIER-PRIVATE.csv").set_index("tic")
rows = []
for tic in TEN:
    d = F / "lc" / str(tic); d.mkdir(exist_ok=True)
    for p in (ROOT / "data/t201/lc" / str(tic)).glob("*.fits"):
        shutil.copy2(p, d / p.name)
    secs = sorted(S.L.pick_files(d))
    P = float(dos.loc[tic, "period_d"]); sg = float(dos.loc[tic, "period_sigma_d"]); sg = sg if np.isfinite(sg) else 0.0
    if len(secs) < 2 or not np.isfinite(P):
        rows.append(dict(tic=tic, sectors=" ".join(map(str, secs)), heldout=-1, P=P, T0=np.nan, dur_h=np.nan, t0_src="untestable")); continue
    t, f = S.train(d, secs[-1]); Pb, T0, dur = S.seed(t, f, P, sg)
    rows.append(dict(tic=tic, sectors=" ".join(map(str, secs)), heldout=secs[-1], P=Pb, T0=T0, dur_h=dur * 24, t0_src="seed2 BLS"))
    print(tic, rows[-1]["sectors"], "heldout", secs[-1], f"P {Pb:.6f} (cat {P:.6f}) dur {dur*24:.1f} h", flush=True)
d = pd.DataFrame(rows); d[d.heldout > 0].to_csv(F / "selection.csv", index=False); d[d.heldout <= 0].to_csv(F / "untestable.csv", index=False)
