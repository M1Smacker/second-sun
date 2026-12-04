from pixel_fetch import *
from zipfile import ZipFile
DROOT=droot()
rows=json.loads((W/'pixel-lock.json').read_text())['rows']
with (DROOT/'cut-small-receipt.jsonl').open('x',encoding='utf8') as f:
 for y in rows:
  i=y['tic'];s=y['sector'];x=sh.G[i]
  if (DROOT/Path(y['file']).name.replace('_lc.fits','_tp.fits')).exists() or (DROOT/f'{i}-{s}-cut.fits').exists():continue
  n=f'{i}-{s}-small.zip'
  q='https://mast.stsci.edu/tesscut/api/v0.1/astrocut?'+urlencode(dict(ra=x['ra'],dec=x['dec'],x=7,y=7,units='px',sector=s))
  try:
   o=fetch(DROOT,n,q,60_000_000)
   with ZipFile(DROOT/n) as z:
    k=[a for a in z.infolist() if a.filename.lower().endswith('.fits')]
    assert len(k)==1 and k[0].file_size<120_000_000
    (DROOT/f'{i}-{s}-cut.fits').write_bytes(z.read(k[0]))
  except Exception as e:o=dict(file=n,url=q,error=repr(e))
  print(o,flush=True);f.write(json.dumps(o)+'\n');f.flush()

