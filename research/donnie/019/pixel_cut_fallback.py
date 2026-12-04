from pixel_fetch import *
DROOT=droot()
from zipfile import ZipFile
from io import BytesIO
def fix(y):
 i=y['tic'];s=y['sector'];x=sh.G[i];fn=Path(y['file']).name.replace('_lc.fits','_tp.fits')
 if (DROOT/fn).is_file():return dict(status='spoc',file=fn)
 n=f'{i}-{s}-cut.zip'
 q='https://mast.stsci.edu/tesscut/api/v0.1/astrocut?'+urlencode(dict(ra=x['ra'],dec=x['dec'],x=11,y=11,units='px',sector=s))
 try:
  row=fetch(DROOT,n,q,25_000_000)
  with ZipFile(DROOT/n) as z:
   c=[w for w in z.infolist() if w.filename.lower().endswith('.fits')]
   assert len(c)==1 and c[0].file_size<70_000_000
   fo=f'{i}-{s}-cut.fits'; (DROOT/fo).write_bytes(z.read(c[0]))
   row['fits_extracted']=fo
  return row
 except Exception as e:return dict(status='error',tic=i,sector=s,error=repr(e),url=q)
if __name__=='__main__':
 rows=json.loads((W/'pixel-lock.json').read_text())['rows']
 with ThreadPoolExecutor(max_workers=3) as pool,(DROOT/'cut-receipt.jsonl').open('x',encoding='utf8') as f:
  for a in pool.map(fix,rows):
   print(a,flush=True);f.write(json.dumps(a)+'\n');f.flush()

