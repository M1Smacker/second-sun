"""Local light around a lead (Claude, 14 Dec 2026): every product's raw normalized flux (quality 0) in 1 h bins from -12 h to +12 h, with the binary's
predicted main (M) and halfway (H) eclipse times from the light-measured ephemeris. Usage: lead_local.py TIC CENTER"""
import sys, glob, pathlib
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import numpy as np, seed2 as S, periodcheck as PC
from astropy.io import fits
tic, c = int(sys.argv[1]), float(sys.argv[2])
t, f = S.train(pathlib.Path((__import__('os').environ.get('LCDIR','D:/second-sun/data/census/lc')+f'/{tic}')+rf''), heldout=-1); m = PC.measure(t, f); P, T0 = m['P'], m['T0']
k = np.round((c - T0) / P); print(f'TIC {tic} lead {c}: nearest main eclipse {(T0 + k*P - c)*24:+.1f} h, halfway {(T0 + (k+0.5)*P - c)*24:+.1f} h / {(T0 + (k-0.5)*P - c)*24:+.1f} h')
for fn in sorted(glob.glob((__import__('os').environ.get('LCDIR','D:/second-sun/data/census/lc')+f'/{tic}')+rf'/*.fits')):
    h = fits.open(fn)[1].data; tt = h['TIME']; col = 'PDCSAP_FLUX' if 'PDCSAP_FLUX' in h.names else 'SAP_FLUX'; ff = h[col]
    g = np.isfinite(tt) & np.isfinite(ff) & (h['QUALITY'] == 0); tt, ff = tt[g], ff[g]
    s = np.abs(tt - c) < 0.5
    if s.sum() < 10: continue
    ff = ff / np.median(ff[s]); b = np.round((tt[s] - c) * 24)
    print(f'  {pathlib.Path(fn).name[:30]} {col[:3]} ' + ' '.join(f'{int(x):+d}:{(np.median(ff[s][b==x])-1)*1e6:.0f}' for x in np.unique(b)))
