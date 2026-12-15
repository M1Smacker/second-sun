"""Lead check (Claude, 14 Dec 2026): for one Census lead, the binary's measured period from all its light, the lead's phase, the folded depth at that phase
in all other light, the main and halfway fold depths, and the distance to the end of the last TESS scattered-light flag (bits 2048|4096|32768) before it.
Usage: lead_check.py TIC CENTER"""
import sys, glob, pathlib
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import numpy as np, seed2 as S, periodcheck as PC
from astropy.io import fits
tic, c = int(sys.argv[1]), float(sys.argv[2])
t, f = S.train(pathlib.Path((__import__('os').environ.get('LCDIR','D:/second-sun/data/census/lc')+f'/{tic}')+rf''), heldout=-1)
m = PC.measure(t, f); P, T0, dur = m['P'], m['T0'], m['dur']
ph = ((c - T0) / P) % 1; phase = ((t - T0) / P) % 1
def fold(q, w=dur / 2):
    d = np.abs(((phase - q + 0.5) % 1) - 0.5) * P; i = d < w; o = d > 1.0
    return (1 - np.median(f[i]) / np.median(f[o])) * 1e6, int(i.sum())
away = np.abs(t - c) > 1.0; fa = f[away]; pa = phase[away]
d = np.abs(((pa - ph + 0.5) % 1) - 0.5) * P
other = (1 - np.median(fa[d < 0.1]) / np.median(fa[d > 1.0])) * 1e6 if (d < 0.1).sum() > 5 else np.nan
print(f'TIC {tic} lead {c}: binary P {P:.4f} d (light), eclipse {m["depth"]*1e6:.0f} ppm, {dur*24:.1f} h; lead phase {ph:.3f}')
print(f'  fold at main {fold(0)[0]:.0f} ppm, at halfway {fold(0.5)[0]:.0f} ppm; same phase in OTHER light: {other:.0f} ppm over {(d<0.1).sum()} points')
SL = 2048 | 4096 | 32768
for fn in glob.glob((__import__('os').environ.get('LCDIR','D:/second-sun/data/census/lc')+f'/{tic}')+rf'/*.fits'):
    h = fits.open(fn)[1].data; tt = h['TIME']; ok = np.isfinite(tt)
    if not ((tt[ok].min() <= c) & (tt[ok].max() >= c)): continue
    q = h['QUALITY'][ok]; tt = tt[ok]; prev = tt[((q & SL) != 0) & (tt <= c)]
    print(f'  {pathlib.Path(fn).name[:34]}: scattered-light flag ends {c - prev.max():.2f} d before' if len(prev) else f'  {pathlib.Path(fn).name[:34]}: no scattered-light flag before')
