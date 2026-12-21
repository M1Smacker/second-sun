"""Read every FITS file on E: in full and verify stored checksums (Claude, 21 Dec 2026, after chkdsk). Read only on E:."""
import os, sys, warnings, collections
from concurrent.futures import ProcessPoolExecutor
def one(p):
    from astropy.io import fits
    try:
        if os.path.getsize(p) == 0 or os.path.getsize(p) % 2880: return 'bad size', p
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            with fits.open(p, checksum=True, memmap=False) as h:
                has = any('DATASUM' in x.header or 'CHECKSUM' in x.header for x in h)
                for x in h: x.data
        if any('hecksum' in str(i.message) or 'atasum' in str(i.message) for i in w): return 'checksum mismatch', p
        return ('ok, checksum verified' if has else 'ok, readable, no checksum stored'), p
    except Exception as e: return 'unreadable ' + type(e).__name__, p
if __name__ == '__main__':
    F = [os.path.join(d, f) for d, _, fs in os.walk('E:/second-sun-data') for f in fs if f.endswith('.fits')]
    c = collections.Counter(); bad = []
    with ProcessPoolExecutor(2) as ex:
        for r, p in ex.map(one, F, chunksize=50):
            c[r] += 1
            if not r.startswith('ok'): bad.append((r, p))
    print('fits files', len(F), dict(c)); [print(*b) for b in bad[:40]]
