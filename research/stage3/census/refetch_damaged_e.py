"""Re-download the 7 light files on E: whose contents were destroyed on 20 Dec 2026 (Claude, 21 Dec). Direct MAST file links (the search service
was failing), to a new folder on D:, checked (opens, right star, right sector, full length, same size as the damaged file), then replaced on E:."""
import re, pathlib, shutil, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
NEW = pathlib.Path('D:/second-sun/data/e_refetch_20261221'); NEW.mkdir(exist_ok=True); LC = pathlib.Path('E:/second-sun-data/census3/lc')
def good(f, tic, sec):
    try:
        with fits.open(f, memmap=False) as h:
            end = max(h.fileinfo(i)['datLoc'] + h.fileinfo(i)['datSpan'] for i in range(len(h)))
            return h[0].header.get('TICID') == tic and h[0].header.get('SECTOR') == sec and len(h[1].data['TIME']) > 100 and os.path.getsize(f) >= end
    except Exception: return False
J = []
for tic in (58142170, 266194572):
    for p in (LC / str(tic)).glob('*.fits'):
        n = p.name; t = f'{tic:016d}'; sec = int(re.search(r'-s(\d{4})[-_]', n)[1])
        uri = f'mast:TESS/product/{n}' if n.startswith('tess') else f'mast:HLSP/tess-spoc/s{sec:04d}/target/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/{n}'
        J.append((tic, sec, p, uri))
def get(j):
    tic, sec, p, uri = j
    if good(p, tic, sec): return p.name, 'already good'
    f = NEW / p.name
    try:
        with urllib.request.urlopen('https://mast.stsci.edu/api/v0.1/Download/file?uri=' + uri, timeout=40) as r: f.write_bytes(r.read())
    except Exception as e: return p.name, 'FAILED ' + repr(e)[:120]
    if not good(f, tic, sec): return p.name, 'BAD download, not used'
    old = p.stat().st_size; shutil.copyfile(f, p)
    return p.name, f'replaced; size {old} -> {f.stat().st_size}; readable on E: {good(p, tic, sec)}; identical {p.read_bytes() == f.read_bytes()}'
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(get, J): print(*r, flush=True)
