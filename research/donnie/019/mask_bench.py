from guard import *
from stage3_core import GRID_V5
WIDTHS=(.75,1.5,2.4,4.5)
GRID=tuple(sorted(set(GRID_V5+(.75,1.,1.5,2.,2.5))))
PBINS=np.array([5,10,14,20,30,50])
def period_bin(p):return int(PBINS[np.argmin(abs(PBINS-p))])
def arm(y):return ((('QLP<56' if y['sector']<56 else 'QLP56-93' if y['sector']<94 else 'QLP94+') if y['product']=='QLP' else y['product']),period_bin(y['clock']['P']))
def lock():
 I=inventory();g=defaultdict(list)
 for k,y in I.items():
  if not (3<=y['clock']['P']<=65):continue
  if y['product']=='QLP' and (k[0],k[1],'SPOC') not in I:continue
  g[arm(y)].append(dict(y,own=I.get((k[0],k[1],'SPOC')) if y['product']=='QLP' else None))
 all=[]
 for kk,grp in sorted(g.items()):
  used=set()
  for y in sorted(grp,key=lambda y:rank('mask019',y['tic'],y['sector'])):
   if y['tic'] in used:continue
   all.append(dict(y,stratum=kk));used.add(y['tic'])
   if len(used)==2:break
 save('mask-lock.json',dict(rows=all,pool={str(k):len(v) for k,v in g.items()},when=now(),script=sh.sha(Path(__file__))))
 return all
def masked(t,f,periods,c,pad):
 old=PM.PADF;PM.PADF=pad
 try:return PM.remove(t,f,periods,c)
 finally:PM.PADF=old
def stats(t,f,rm,tc,w,sign=1):
 if np.sum(~rm)<250:return (None,None)
 p=S.Prod(t[~rm],f[~rm],sign)
 best=-np.inf;bw=None
 for h in GRID:
  a,z,_=p.scores(h)
  g=np.isfinite(z)&(abs(a-tc)<=max(10/1440,w/48))
  if g.any():
   v=np.max(z[g])
   if v>best:best=float(v);bw=h
 return (None,None) if bw is None else (best,bw)
def alarms(t,f,rm,s):
 if np.sum(~rm)<250:return []
 p=S.Prod(t[~rm],f[~rm],s)
 events=[]
 for h in GRID:
  a,z,_=p.scores(h);g=np.flatnonzero(np.isfinite(z)&(z>=7))
  events.extend((float(z[j]),float(a[j]),h) for j in g)
 events.sort(reverse=True);out=[]
 for zz,a,h in events:
  if not any(abs(a-b)<=max(w,h)/48+.1 for b,w in out):out.append((a,h))
 return out
def run(y,ebs):
 t,f,dt,m=prep(y,y['own'])
 if len(t)<350:return dict(status='short_input',n=len(t))
 c=y['clock'];P=c['P'];T=c['T0'];wp=c['wp'];sec=np.isfinite(c['phs']) and np.isfinite(c['ws']) and c['ws']>0
 co=c['phs'] if sec else .5; ws=c['ws'] if sec else wp
 ps=ebs.get(y['tic'],[P]); pads=(1.5,1.2 if sec else 1.5)
 baseline=[masked(t,f,ps,c,h) for h in pads]
 bg=[]
 for s in (1,-1):
  a,b=[alarms(t,f,r,s) for r in baseline]
  bg.append(dict(sign=s,old=len(a),new=len(b),added=sum(not any(abs(i-j)<=.1+max(h,k)/48 for j,k in a) for i,h in b)))
 dates=[]
 for which,phase,w0 in [('primary',0.,wp),('secondary',co,ws)]:
  n=np.arange(int(np.floor((t[0]-T)/P))-1,int(np.ceil((t[-1]-T)/P))+2)
  circ=T+(n+phase)*P
  # One per eclipse type selected by fixed times only. Prefer interior with complete comparison offset span.
  ix=np.flatnonzero((circ>=t[0])&(circ<=t[-1]))
  if not len(ix):continue
  k=max(ix,key=lambda q:min(circ[q]-t[0],t[-1]-circ[q]))
  cen=float(circ[k]); cyc=int(n[k])
  sign=1 if rank('mask019-side',y['tic'],y['sector'],which)[0] in '01234567' else -1
  ep=lambda key:float(c[key]) if np.isfinite(c.get(key,np.nan)) else 0.
  ehalf=.75*w0+3*np.hypot(ep('eT0'),cyc*ep('eP'))
  for loc,dd in [('inside',0.),('edge',ehalf),('1width',w0),('2width',2*w0),('4width',4*w0)]:
   tc=cen+sign*dd
   for h in WIDTHS:
    hh=h/48
    # analytic cadence integration for a rectangular pulse; not pixel injection
    pulse=np.maximum(0,np.minimum(t+.5*dt,tc+hh)-np.maximum(t-.5*dt,tc-hh))/dt
    support=float(pulse.sum()*dt/(2*hh))
    dep=3500.
    truth=dict(center=tc,hour=h,depth_ppm=dep,profile='exposure-averaged box',eclipse=which,clock_fallback=(which=='secondary' and not sec),reference_center=cen,reference_width_d=w0,offset_d=tc-cen,position=loc,nominal_coverage=support)
    if support<.8:
     dates.append(dict(truth=truth,assessment='input_uncovered'));continue
    fp=f*(1-dep*1e-6*pulse)
    vals=[]
    for pad,blank in zip(pads,baseline):
     rr=masked(t,fp,ps,c,pad)
     kept=float(pulse[~rr].sum()/pulse.sum())
     zz,hw=stats(t,fp,rr,tc,h) if kept>0 else (None,None)
     zz0,_=stats(t,f,blank,tc,h) if zz is not None and zz>=7 else (None,None)
     vals.append(dict(kept=kept,finite=zz is not None,score=zz,best_width_h=hw,blank_already_detected=(zz0 is not None and zz0>=7),passes=(zz is not None and zz>=7 and not (zz0 is not None and zz0>=7))))
    dates.append(dict(truth=truth,assessment='assessable',variants=vals))
 return dict(status='ok',column=m['column'],cadence_d=dt,secondary_verified=bool(sec),alarms=bg,plates=dates)
if __name__=='__main__':
 p=W/'mask-lock.json'; all=json.loads(p.read_text())['rows'] if p.exists() else lock()
 print('locked',len(all),sh.sha(p),flush=True)
 ebs=defaultdict(list)
 for z in sh.rows(R/'data/xmatch/ebs.csv'):
  if z['Per']:ebs[int(z['TIC'])].append(float(z['Per']))
 out=W/'mask-results.jsonl'
 with out.open('x',encoding='utf8') as f:
  for y in all:
   try:z=run(y,ebs)
   except Exception as e:z=dict(status='error',message=repr(e));import traceback;traceback.print_exc()
   z.update(tic=y['tic'],sector=y['sector'],stratum=y['stratum'])
   print(now(),y['stratum'],z['status'],len(z.get('plates',[])),z.get('message',''),flush=True)
   f.write(json.dumps(z,default=sh.enc)+'\n');f.flush()

