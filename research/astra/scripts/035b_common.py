"""Strict paths, sample/fence checks and FITS reader for brief 035b."""
import csv
import hashlib
import json
import os
from pathlib import Path

os.environ.update(NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
import numpy as np
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/035b'
OLD = ROOT/'data/astra/035'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, obj):
    path = Path(path)
    if not path.resolve().is_relative_to(OUT.resolve()):
        raise PermissionError('Write outside 035b')
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False), encoding='utf-8')
    tmp.replace(path)


def sample():
    def rows(path):
        with path.open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(x for x in f if not x.startswith('#')))
    r1 = rows(ROOT/'targets/r1_targets.csv')
    banned = {int(x['tic']) for x in r1 if x['list'] == 'g1' or
              (x['list'] in ('g2', 'g3') and x['design_seen'] == '0')}
    banned |= {int(x['tic']) for x in rows(ROOT/'targets/g1_targets.csv')}
    selected = read(OLD/'sample.json')['selected']
    ids = {int(x['tic']) for x in selected}
    if len(ids) != 150 or len(selected) != 150 or ids & banned:
        raise PermissionError('Sample size or fence mismatch')
    for path, expected in read(OLD/'sample.json')['source_hashes'].items():
        if digest(ROOT/path) != expected:
            raise RuntimeError('Selection source changed')
    return selected


def input_path(item, star, allowed):
    if star not in allowed:
        raise PermissionError('Unselected star')
    path = ROOT/item['path']
    roots = [ROOT/'data'/campaign/str(star) for campaign in ('g2', 'g3')]
    roots.append(OUT/'lc'/str(star))
    if not any(path.resolve().parent == r.resolve() for r in roots):
        raise PermissionError('Input path escape')
    return path


def load(item, star, allowed, flux=False):
    path = input_path(item, star, allowed)
    if path.stat().st_size != item['bytes']:
        raise RuntimeError('FITS size changed')
    with fits.open(path, memmap=False) as h:
        a, b = h[0].header, h[1].header
        dt = float(b.get('TIMEDEL', a.get('TIMEDEL', 0)))
        if int(a.get('TICID', -1)) != star or abs(dt*86400-120) > 1:
            raise PermissionError('FITS identity or cadence mismatch')
        if int(a.get('SECTOR', -1)) != item['sector']:
            raise PermissionError('FITS sector mismatch')
        ref = float(b.get('BJDREFI', 0))+float(b.get('BJDREFF', 0))
        if ref != 2457000 or b.get('TIMESYS') != 'TDB' or b.get('TIMEUNIT') != 'd':
            raise ValueError('Unsupported time convention')
        t = np.array(h[1].data['TIME'], dtype=float)
        good = np.isfinite(t) & (h[1].data['QUALITY'] == 0)
        if flux:
            f = np.array(h[1].data['PDCSAP_FLUX'], dtype=float)
            good &= np.isfinite(f)
        order = np.argsort(t[good])
        times = t[good][order]
        return (times, f[good][order], dt) if flux else (times, dt)
