"""Re-download the 7 light files on E: whose contents were destroyed on 20 Dec 2026 (Claude, 21 Dec). Fetch to a new folder on D:, check, then replace."""
import pathlib, shutil, warnings, os; warnings.filterwarnings('ignore')
import socket; socket.setdefaulttimeout(120)
import lightkurve as lk
from astropy.io import fits
NEW = pathlib.Path('D:/second-sun/data/e_refetch_20261221'); NEW.mkdir(exist_ok=True); LC = pathlib.Path('E:/second-sun-data/census3/lc')
def good(f):
    try:
        with fits.open(f, memmap=False) as h:
            return h[1].header.get('OBJECT', h[0].header.get('OBJECT')), len(h[1].data['TIME']), os.path.getsize(f) >= max(h.fileinfo(i)['datLoc'] + h.fileinfo(i)['datSpan'] for i in range(len(h)))
    except Exception: return None
for tic in (58142170, 266194572):
    have = {p.name: p for p in (LC / str(tic)).glob('*.fits')}; print(tic, 'on E:', len(have), 'marker', (LC / str(tic) / '_fetched').exists())
    for author in ('SPOC', 'TESS-SPOC', 'QLP'):
        r = lk.search_lightcurve(f'TIC {tic}', author=author)
        if author == 'SPOC' and len(r): r = r[[e == 120 for e in r.exptime.value]]
        names = [str(x) for x in r.table['productFilename']] if len(r) else []
        need = [i for i, n in enumerate(names) if n not in have or good(have[n]) is None]
        print(' ', author, 'archive', len(names), 'need', len(need))
        if need: r[need].download_all(download_dir=str(NEW))
    for f in NEW.rglob(f'*{tic:016d}*.fits'):
        g = good(f)
        if not g or not g[2]: print('  BAD download', f.name); continue
        dst = LC / str(tic) / f.name; size = dst.stat().st_size if dst.exists() else None; shutil.copyfile(f, dst)
        same = dst.read_bytes() == f.read_bytes(); print('  replaced', f.name, g, 'old size', size, 'new', f.stat().st_size, 'copy identical', same)
    print(' ', tic, 'unreadable left:', [p.name for p in (LC / str(tic)).glob('*.fits') if good(p) is None])
