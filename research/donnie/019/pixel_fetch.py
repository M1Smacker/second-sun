from guard import *
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
def droot():
 p=W/'pixel-data-path.txt'
 if p.exists():return Path(p.read_text())
 dest=sh.M/'data'/('019-pixels-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));dest.mkdir()
 p.write_text(str(dest),encoding='utf8')
 return dest
def fetch(dest,name,url,cap):
 p=dest/name
 with urlopen(Request(url,headers={'User-Agent':'Second Sun research / Python'}),timeout=22) as f:b=f.read(cap+1)
 assert 0<len(b)<=cap
 p.write_bytes(b)
 return dict(url=url,bytes=len(b),sha256=sh.sha(p),file=name)
def pixelplan():
 mm=json.loads((W/'mask-lock.json').read_text())['rows'];vv={}
 for z in mm:
  if z['product']!='SPOC':continue
  i=z['tic'];guarded(z)
  with fits.open(z['file'],memmap=True) as f:
   cc=float(f[1].header.get('CROWDSAP',1.))
  if i not in vv or cc<vv[i]['crowding']:vv[i]=dict(z,crowding=cc)
 near=sorted(vv.values(),key=lambda a:a['crowding'])
 v=near[:4]+sorted(near[4:],key=lambda a:rank('pix19',a['tic']))[:4]
 save('pixel-lock.json',dict(rows=v,when=now(),lock='earliest frozen archive selection uses known headers only, no flux morphology'))
 return v
def run():
 dest=droot();p=W/'pixel-lock.json'; S=json.loads(p.read_text())['rows'] if p.exists() else pixelplan()
 tasks=[]
 for v in S:
  i=v['tic'];g=sh.G[i];a,b=g['ra'],g['dec'];product=Path(v['file']).name.replace('_lc.fits','_tp.fits')
  tasks.append((product,'https://mast.stsci.edu/api/v0.1/Download/file?'+urlencode(dict(uri='mast:TESS/product/'+product)),45_000_000))
  q=f"SELECT TOP 1200 source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,phot_rp_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{b},{400/3600}))=1 AND phot_g_mean_mag<18 ORDER BY phot_g_mean_mag"
  tasks.append((f'{i}-gaia.csv','https://gea.esac.esa.int/tap-server/tap/sync?'+urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q)),650_000))
 def service(v):
  try:return fetch(dest,*v)
  except Exception as e:return dict(file=v[0],url=v[1],error=repr(e))
 with ThreadPoolExecutor(max_workers=3) as ex,(dest/'receipt.jsonl').open('a',encoding='utf8') as o:
  for z in ex.map(service,tasks):
   print(z.get('file'),z.get('bytes'),z.get('error',''),flush=True)
   o.write(json.dumps(z)+'\n');o.flush()
if __name__=='__main__':run()

