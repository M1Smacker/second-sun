"""Period from MY four dips in sectors 7, 8, 34 only; then test later sectors in raw pixels."""
import io
import zipfile
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord

mine = np.array([1497.534, 1512.680, 1527.847, 2239.472])
k = np.round((mine - mine[0]) / 15.14)
P, T0 = np.polyfit(k, mine, 1)
print(f'fit from my dips only: P = {P:.5f} d, T0 = {T0:.4f} BTJD, cycles {k.astype(int).tolist()}')

w = Path(r'D:\second-sun-donnie\work\016')
files = []
for name in ('cut', 'late'):
    files += sorted(Path((w / f'path-{name}.txt').read_text().strip()).glob('*.zip'))
files += sorted(Path(r'D:\second-sun\data\t180\pixels').glob('*151267228*'))
sky = {'L5': SkyCoord(118.623015964149, -35.867112985185, unit='deg'),
       'neighbour': SkyCoord(118.61229374604, -35.86649942551, unit='deg')}
KEYS = {'CTYPE1': '1CTYP5', 'CTYPE2': '2CTYP5', 'CRPIX1': '1CRPX5', 'CRPIX2': '2CRPX5', 'CRVAL1': '1CRVL5',
        'CRVAL2': '2CRVL5', 'CDELT1': '1CDLT5', 'CDELT2': '2CDLT5', 'PC1_1': '11PC5', 'PC1_2': '12PC5',
        'PC2_1': '21PC5', 'PC2_2': '22PC5'}


def measure(t, v, c):
    d = np.abs(t - c)
    ins = d <= 1.5 / 24
    side = (d > 2.25 / 24) & (d <= 9 / 24)
    if ins.sum() < 2 or (side & (t < c)).sum() < 3 or (side & (t > c)).sum() < 3:
        return None
    base = np.polyfit(t[side], v[side], 1)
    r = v - np.polyval(base, t)
    sig = 1.4826 * np.median(np.abs(r[side] - np.median(r[side])))
    loss = -r[ins].mean()
    return loss, loss / (sig * np.sqrt(1 / ins.sum() + 1 / side.sum()))


done = set()
for f in files:
    if f.suffix == '.zip':
        with zipfile.ZipFile(f) as z:
            nm = [n for n in z.namelist() if n.endswith('.fits')]
            if len(nm) != 1:
                continue
            src = io.BytesIO(z.read(nm[0]))
    else:
        src = f
    with fits.open(src, memmap=False) as h:
        sec = int(h[0].header['SECTOR'])
        if sec in (7, 8, 34) or sec in done:
            continue
        e = h[1]
        head = fits.Header()
        for a, b in KEYS.items():
            if b in e.header:
                head[a] = e.header[b]
        if 'CTYPE1' not in head:
            continue
        xy = {n: np.rint(WCS(head).all_world2pix([[s.ra.deg, s.dec.deg]], 0))[0].astype(int) for n, s in sky.items()}
        t = np.array(e.data['TIME'], float)
        F = np.array(e.data['FLUX'], float)
        ok = np.isfinite(t) & (np.array(e.data['QUALITY']) == 0)
        done.add(sec)
        for n in range(int(np.floor((t[ok].min() - T0) / P)), int(np.ceil((t[ok].max() - T0) / P)) + 1):
            for label, c in (('PREDICTED', T0 + n * P), ('control +3 d', T0 + n * P + 3.0)):
                row = []
                for star in ('neighbour', 'L5'):
                    x, y = xy[star]
                    v = F[:, y, x]
                    m = ok & np.isfinite(v)
                    r = measure(t[m], v[m], c)
                    row.append('no data' if r is None else f'{r[0]:8.2f} e-/s ({r[1]:5.1f} sigma)')
                if row[0] != 'no data':
                    print(f'S{sec:<3d} cycle {n:3d} {label:12s} neighbour pixel loss {row[0]} | L5 pixel loss {row[1]}')
print('later sectors tested:', sorted(done))
