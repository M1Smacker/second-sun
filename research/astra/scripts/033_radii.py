"""Use existing FIX96 catalogue downloads, filtered to design stars before use."""
import csv
import importlib
import math
from decimal import Decimal, InvalidOperation
from collections import defaultdict

P = importlib.import_module('033_policy')
H = importlib.import_module('033_harness')


def load(guard, campaign):
    radii = defaultdict(list)
    def number(value):
        try:
            x = float(value)
            return x if math.isfinite(x) and x > 0 else None
        except (ValueError, TypeError):
            return None
    with (H.ROOT/'targets/host_radii_g2_g3.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['set'] == campaign and r['tic'] in guard.seen[campaign]:
                radii[int(r['tic'])].append(number(r['radius_rsun']))
    base = H.DATA/'fix96_radii_2026-11-15'
    tables = {}
    for name in ('tic82.csv', 'gaia_dr3.csv'):
        path = base/name
        assert path.resolve() == guard.data/'fix96_radii_2026-11-15'/name
        guard.reads.add(path.resolve())
        with path.open(encoding='utf-8-sig') as f:
            tables[name] = list(csv.DictReader(f))
    # Match exactly as FIX96: angular distance plus absolute magnitude difference.
    def order(r):
        # Zero is valid for both matching distances.
        def metric(v):
            try:
                x = float(v)
                return abs(x) if math.isfinite(x) else 99.
            except (ValueError, TypeError):
                return 99.
        return metric(r['angular_distance']) + metric(r['magnitude_difference'])
    gaia = {}
    def identifier(value):
        try:
            return str(int(Decimal(value)))
        except (InvalidOperation, ValueError, TypeError, OverflowError):
            return None
    for r in sorted(tables['gaia_dr3.csv'], key=order):
        gaia.setdefault(identifier(r['dr2_source_id']), r)
    for r in tables['tic82.csv']:
        if r['ID'] not in guard.seen[campaign]:
            continue
        star = int(r['ID'])
        radii[star].append(number(r['rad']))
        key = identifier(r['GAIA'])
        g = gaia.get(key) if key is not None else None
        if g:
            radii[star].extend(number(g[k]) for k in ('radius_gspphot', 'radius_flame'))
    return {star: P.depth_cap(values) for star, values in radii.items()}
