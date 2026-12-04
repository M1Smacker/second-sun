# Header-only scan of G3 design-star FITS: header RA/Dec vs fence catalogue (no flux read, design stars only)
import csv, math, pathlib, sys
from astropy.io import fits
R = pathlib.Path(r"D:\second-sun")
rows = [r for r in csv.DictReader(l for l in open(R/"targets/r1_targets.csv") if not l.startswith('#'))]
quar = {int(r['design_tic']) for r in csv.DictReader(l for l in open(R/"research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv") if not l.startswith('#'))}
design = {int(r['tic']) for r in rows if r['list'] == 'g3' and r['design_seen'] == '1'} - quar - {1883519478}
cat = {int(r['tic']): (float(r['ra_deg']), float(r['dec_deg'])) for r in csv.DictReader(open(R/"research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv"))}
def sep(a, b):
    ra1, d1, ra2, d2 = map(math.radians, (*a, *b))
    c = math.sin(d1)*math.sin(d2)+math.cos(d1)*math.cos(d2)*math.cos(ra1-ra2)
    return math.degrees(math.acos(max(-1, min(1, c))))*3600
bad, n, prods = [], 0, {}
for t in sorted(design):
    for f in (R/"data/g3"/str(t)).glob("*.fits"):
        h = fits.getheader(f, 0); n += 1
        ra, dec = h.get('RA_OBJ', h.get('RA')), h.get('DEC_OBJ', h.get('DEC'))
        s = sep((float(ra), float(dec)), cat[t]) if ra is not None and t in cat else float('nan')
        if not (s <= 3.0):
            k = f.name.split('_')[1] if f.name.startswith('hlsp') else 'spoc'
            prods[k] = prods.get(k, 0)+1
            bad.append((t, f.name, round(s, 2), h.get('TICID'), h.get('PMRA'), h.get('PMDEC')))
print('design stars', len(design), 'files', n, 'over 3 arcsec', len(bad), prods)
for b in bad[:20]: print(b)
