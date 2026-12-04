from pathlib import Path
import sys,os,re,json,hashlib,csv
from datetime import datetime,timezone
from collections import defaultdict,Counter
import numpy as np
from astropy.io import fits
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent/'015'))
import shadow_replay as sh
R=sh.R;D=sh.dv;PM=sh.PM;S=sh.S2
def now():return datetime.now(timezone.utc).isoformat()
def rank(*v):return hashlib.sha256('|'.join(map(str,v)).encode()).hexdigest()
def save(p,o):
 with (W/p).open('x',encoding='utf8') as f:json.dump(o,f,default=sh.enc,indent=1)
def inventory():
 all=defaultdict(dict)
 for g in ('g2','g3'):
  for row in sh.rows(R/f'data/{g}/manifest.csv'):
   i=int(row['tic']);fn=row['file'];prod=row['author'];m=re.search(r'[-_]s(\d{4})(?:[-_])',fn)
   if i not in sh.G or sh.G[i]['g']!=g or not m or prod not in ('SPOC','TESS-SPOC','QLP'):continue
   c=sh.CAT[g].get(i)
   if c is None or not (np.isfinite(c['wp']) and c['wp']>0):continue
   p=R/'data'/g/str(i)/fn
   if str(p)!=row['path'] or f'{i:016d}' not in fn:continue
   try:sh.safe(p,int(row['bytes']))
   except (AssertionError,OSError):continue
   sec=int(m[1]);x=dict(tic=i,sector=sec,product=prod,file=str(p),bytes=int(row['bytes']),g=g,clock=c)
   key=i,sec,prod
   if key not in all or rank(p.name)<rank(all[key]['file']):all[key]=x
 return all
def guarded(y):
 p=Path(y['file']);i=y['tic'];x=sh.G[i];sh.safe(p,y['bytes'])
 assert p.parent==R/'data'/x['g']/str(i)
 with fits.open(p,memmap=True) as h:
  a,b=h[0].header,h[1].header
  assert int(a.get('TICID',b.get('TICID',-1)))==i
  assert int(a.get('SECTOR',b.get('SECTOR',-1)))==y['sector']
  assert int(b.get('BJDREFI',a.get('BJDREFI',-1)))==2457000 and str(b.get('TIMESYS',a.get('TIMESYS',''))).upper()=='TDB'
  ar=a.get('RA_OBJ',b.get('RA_OBJ')); de=a.get('DEC_OBJ',b.get('DEC_OBJ'))
  assert ar is not None and de is not None
  off=float(np.rad2deg(np.arccos(np.clip(sh.uvec(ar,de)@sh.uvec(x['ra'],x['dec']),-1,1)))*3600)
  assert off<=2 and x['nearest']-off>=498
  raw=np.asarray(h[1].data['TIME'],float);raw=raw[np.isfinite(raw)]
  assert len(raw)>15 and np.all(np.diff(raw)>0)
  dt=float(np.median(np.diff(raw)))
 return dt
def prep(y,own=None):
 dt=guarded(y); t,f,n,m=D.load(y['file'],info=True)
 assert m['product']==y['product'] and np.all(np.diff(t)>0)
 if y['product']=='QLP':
  assert own and own['tic']==y['tic'] and own['sector']==y['sector'] and own['product']=='SPOC'
  guarded(own);k=D.in_windows(t,D.good_windows(own['file']));t,f=t[k],f[k]
 return t,f,dt,m

