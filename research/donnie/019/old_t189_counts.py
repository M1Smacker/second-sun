"""Forensic counts only: no fitting/scoring the old 20 again."""
from guard import *
old=W.parent/'016'
freeze=json.loads((old/'t189-control-freeze.json').read_text())
score=json.loads((old/'t189-control-scores.json').read_text())
orig={int(x['tic']):x for x in freeze['cases']}
out=[]
for x in score['cases']:
 if x['ok']:continue
 i=int(x['tic']);p=orig[i];g=sh.G[i]
 y=dict(tic=i,sector=p['sector'],file=p['fit_path'],bytes=p['fit_bytes'])
 dt=guarded(y)
 with fits.open(y['file'],memmap=True) as h:
  t=np.asarray(h[1].data['TIME'],float);flags=h[1].data['QUALITY']
  sap=np.asarray(h[1].data['SAP_FLUX']);eval=np.asarray(h[1].data[x['col']])
 for e in x['events']:
  b=e['anchor'];r=np.isfinite(t)&(abs(t-b['catalog'])<=b['width']/2)
  count=dict(tic=i,eclipse=b['which'],raw=int(sum(r)),quality_zero=int(sum(r&(flags==0))),sap=int(sum(r&(flags==0)&np.isfinite(sap))),eval=int(sum(r&(flags==0)&np.isfinite(eval))),old_guard=e['fit'].get('reason','passes'))
  out.append(count);print(count)
save('t189-old-failure-cadences.json',out)

