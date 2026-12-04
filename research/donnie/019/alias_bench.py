from guard import *
from orbit_alias import Clock,fit,predict,solve_request
from collections import Counter
def counts(c,obs,x,vis,truth):
 t=[z[0] for z in obs];u=[z[1] for z in obs]
 F=fit(c,t,u,*x);V=predict(c,t,u,F,[q for q in vis if q[1]>max(t)])
 tk=truth['period'];tc=truth['held'][1]
 return dict(input=list(zip(t,u)),families=F,visits=V,best_visit=max(V,key=lambda z:(z['splits'],-sum(b-a for a,b in z['windows'])))['visit'],true_period=any(a-1e-8<=tk<=b+1e-8 for a,b in [f['period'] for f in F]),true_window=any(a<=tc<=b for a,b in V[-1]['windows']))
def k47():
 t=np.array([418.04185,604.43883,790.88576,977.36103,1163.84405,1350.36851]);r=np.array([8.93,5.69,16.08,4.98])/1440
 # Earlier timings only. Fixed 3x published errors + 0.03d approximation floor.
 # Future boxes correspond to fixed 27-day Kepler blocks defined independently of transit center.
 visits=[['Q12 proxy',972,999],['Q14 proxy',1161,1188],['Q16 proxy',1350,1377]]
 c=dict(pb=7.44837568,epoch=4963.246137-5000,mass_ratio=.3569)
 e=-.019895;v=-.0208
 res=[]
 for n in (2,3):
  for ecc,om,branch in [(0.,0.,'circular'),(float(np.hypot(e,v)),float(np.arctan2(v,e)),'published binary e components')]:
   req=dict(binary=dict(c,ecc=ecc,omega=om),times=t[:n].tolist(),errors=(3*r[:n]+.03).tolist(),period=[100.,450.],visits=visits)
   # Scope separate branches: a broad period prior is clipped only by the monotonicity certificate,
   # not by Kepler-47 d's known period or held times.
   try:o=solve_request(req)
   except ValueError:
    req['period']=[100.,350.];o=solve_request(req)
   res.append(dict(n=n,branch=branch,request=req,prediction=o))
 save('kepler-alias-predictions.json',res)
 for v in res:
  zz=v['prediction']['visits']
  print('K47',v['n'],v['branch'],'families',len(v['prediction']['families']), 'windows',[len(x['windows']) for x in zz], 'held',[any(a<=q<=b for a,b in x['windows']) for q,x in zip(t[-3:],zz)],'best visit',v['prediction']['best_visit'],flush=True)
def geometry(clk,pc,ep,vis):
 out=[]
 for y,(t,f,dt,c) in vis:
  a,b=t[0],t[-1]
  k=range(int(np.floor((a-4-ep)/pc)),int(np.ceil((b+4-ep)/pc))+1)
  o=[]
  for n in k:
   tt=clk.transit(ep+n*pc,pc)
   if a+.4<tt<b-.4 and sum(abs(t-tt)<1.2/24)*dt/(2.4/24)>.80 and not PM.windows(np.array([tt]),y['clock'])[0][0]:
    o.append([n,float(tt)])
  out.append(o)
 return out
def measure(row,v,tc,h,ppm):
 t,f,dt,c=v
 w=(abs(t-tc)<.34)
 if w.sum()<40:return None
 z=np.clip((h/48-abs(t-tc))/(.20*h/24),0.,1.)
 new=f*(1.-z*ppm*1e-6)
 rm=PM.remove(t,new,[row['clock']['P']],row['clock'])
 use=w&(~rm)
 t,f,new=t[use],f[use],new[use]
 if len(t)<40 or sum(abs(t-tc)<h/48)*dt/(h/24)<.65:return None
 xx=t-tc
 vv=abs(xx)>.12
 if vv.sum()<20 or not (np.any(xx[vv]<0) and np.any(xx[vv]>0)):return None
 C=np.column_stack((np.ones(len(t)),xx))
 best=None
 for drift in np.arange(-.12,.121,.008):
  u=np.clip((h/48-abs(xx-drift))/(.20*h/24),0.,1.)
  if u.sum()<4:continue
  A=np.column_stack((C,-u));beta,*_=np.linalg.lstsq(A,new,rcond=None)
  err=new-A@beta
  rms=np.sqrt(np.mean(err**2));s=rms*np.sqrt(np.linalg.pinv(A.T@A)[-1,-1])
  if beta[-1]<=0 or s<=0:continue
  zz=float(beta[-1]/s)
  if best is None or rms<best[0]:best=(rms,float(tc+drift),zz,float(beta[-1]*1e6))
 if best is None or best[2]<4 or abs(tc-best[1])>.112:return None
 return dict(tc=best[1],err=.045,z=best[2],depth=best[3],native_cadence_min=dt*1440)
if __name__=='__main__':
 k47()
 p=W.parent/'018'/'forecast-lock.json'
 O=json.loads(p.read_text())['rows'];D={r['tic']:r for r in O}
 v=[a for a in O if a['set']=='validation' and a['tic'] in sh.G and float(a['mag'])<12.]
 v=sorted(v,key=lambda r:rank('alias019',r['tic']))[:12]
 save('alias-design-lock.json',v)
 with (W/'alias-design-results.jsonl').open('x',encoding='utf8') as f:
  for row in v:
   i=row['tic'];vs=[]
   for v in row['visits']:
    v=dict(v,clock=row['eclipse'])
    try:vs.append((v,prep(v)))
    except Exception as e:print('prep',i,v['sector'],repr(e),flush=True)
   if len(vs)<4:continue
   pb=row['eclipse']['P'];ep0=row['eclipse']['T0'];rng=np.random.default_rng(int(rank('alias019-truth',i)[:16],16))
   visits=[[f"S{y['sector']}",float(x[0][0]),float(x[0][-1])] for y,x in vs[-3:]]
   for trial in range(250):
    pc=rng.uniform(5.6*pb,8*pb);ep=vs[0][1][0][0]+rng.uniform(0,pc);q=rng.uniform(.25,.55)
    ecc=rng.uniform(.02,.12);om=rng.uniform(-np.pi,np.pi)
    clk=Clock(pb,ep0,q,ecc,om);G=geometry(clk,pc,ep,vs)
    if not G[-1]:continue
    h=G[-1][0]; seen={h[0]}; earlier=[]
    for k,g in enumerate(G[:-1]):
     for n,tt in g:
      if n not in seen:seen.add(n);earlier.append((k,n,tt));break
    if len(earlier)<3:continue
    w=float(rng.uniform(1.6,3.2));d=(3500.,6500.)[trial%2]
    truth=dict(tic=i,period=float(pc),epoch=float(ep),binary=dict(pb=pb,epoch=ep0,mass_ratio=float(q),ecc=float(ecc),omega=float(om)),width_h=w,depth_ppm=d,earlier=earlier,held=h,visits=visits)
    m=[measure(*vs[k],t,w,d) for k,n,t in earlier]
    choices=[p for p in m if p]
    res=dict(truth=truth,measurements=m,results={})
    # The time-only check supplies exact input times; the flux branch supplies measured times.
    for n in (2,3):
     obs=[(t,.045) for k,n0,t in earlier[:n]]
     res['results'][f'exact{n}']=counts(clk,obs,[5.6*pb,8*pb],visits,truth)
     if len(choices)>=n:
      obs=[(p['tc'],p['err']) for p in choices[:n]]
      res['results'][f'flux{n}']=counts(clk,obs,[5.6*pb,8*pb],visits,truth)
    f.write(json.dumps(res,default=sh.enc)+'\n');f.flush()
    if trial>=0:break # one preselected geometry-positive draw per star, same case for 2 and 3
   print(now(),i,len(vs),flush=True)

