"""Free 02 v2: new-seed synthetic test of cross-visit binary phase profiling."""
import json, hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
W=Path(__file__).resolve().parent
out=W/'synthetic-v2'; out.mkdir(exist_ok=False)
cfg=dict(dt=.125,binary=8.8,q=.5,period_range=[34,70,.75],phase_step=.375,
  phase_width_d=.24, min_reference_cadences=12, K=1000, plants_per_depth=400,
  depths=[2.5,3.5,4.5], budgets=[.05], seeds=[594231,621344,145986],
  scenarios=['quiet','stable','drifting'],script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(out/'LOCK.json').write_text(json.dumps(cfg,indent=2))
s=(W/'synthetic_v1.py').read_text(encoding='utf-8-sig')
s=s[s.index("dt=cfg['dt'];"):s.index("def noise(")]
g={'cfg':cfg,'np':np}; exec(s,g)
t,pb,ok,ix,n,bank,cells=[g[k] for k in ('t','pb','ok','ix','n','T','cells')]
assert len(bank)==6573
width=cfg['phase_width_d']; nb=int(np.ceil(pb/width)); bins=np.floor((t%pb)*nb/pb).astype(int)
vis=np.full(t.shape,-1,int)
for i,(lo,hi) in enumerate(g['windows']):vis[(t>=lo)&(t<=hi)]=i
assert (vis[ok]>=0).all()
ref=[(np.flatnonzero(ok&(vis==i)&(bins==b)),np.flatnonzero(ok&(vis!=i)&(bins==b)))
      for i in range(len(g['windows'])) for b in range(nb)]
ref=[(a,b) for a,b in ref if len(a) and len(b)>=cfg['min_reference_cadences']]
def residualize(z):
    result=z.copy()
    for a,b in ref:result[:,a]-=np.median(z[:,b],axis=1)[:,None]
    return result
def bg(rng,k,case):
    z=gaussian_filter1d(rng.normal(size=(k,len(t))),sigma=1.4,axis=1,mode='wrap')
    z/=z.std(axis=1,keepdims=True)
    if case=='quiet':return z
    p=rng.choice([.46,.72,1.06,3.31,5.06],(k,1))
    a=rng.lognormal(.3,.48,(k,1))
    for i in range(len(g['windows'])):
        h=vis==i
        mu=p+(rng.normal(0,.26,(k,1)) if case=='drifting' else 0.)
        d=(t[h]-mu+pb/2)%pb-pb/2
        z[:,h]+=a*np.exp(-.5*(d/.22)**2)
    use=np.flatnonzero(ok)
    for zz in z:
        for j in rng.choice(use,5,replace=False):
            zz+=rng.uniform(1,4)*np.exp(-.5*((np.arange(len(t))-j)/1.5)**2)
    return z
def stat(z):
    a=np.argmax(np.where(ok,z,-np.inf),axis=1)
    v=z[np.arange(len(z)),a]
    ixbest=[]; joint=[]
    for row in z:
        f=np.append(row,0)[ix].sum(axis=1)/np.sqrt(n)
        i=np.argmax(f); ixbest.append(i); joint.append(f[i])
    return np.array(a),np.array(ixbest),np.c_[v,joint]
def evaluate(x):
    a0,_,f0=stat(x); a1,b1,f1=stat(residualize(x))
    return a0,a1,b1,np.c_[f0[:,0],f1]
def pct(f,q):
    return np.column_stack([np.searchsorted(q[:,i],f[:,i],side='right')/len(q) for i in range(3)])
def rules(P):
    return np.c_[P[:,0],P[:,1],P[:,1:].max(axis=1)]
count=np.sum([len(a) for a,b in ref])
expected=ok.sum()
assert count>.90*expected
allrows={}
for i,case in enumerate(cfg['scenarios']):
    cal,held,pr=[np.random.default_rng(k+10000*i) for k in cfg['seeds']]
    K=cfg['K']
    qs=np.sort(evaluate(bg(cal,K,case))[-1],axis=0)
    bar=np.quantile(rules(pct(evaluate(bg(cal,K,case))[-1],qs)),.95,axis=0,method='higher')
    nh=(rules(pct(evaluate(bg(held,K,case))[-1],qs))>bar).sum(axis=0)
    result=dict(held_alarms=nh.tolist(),cutoffs=bar.tolist(),plants={})
    truth=[]
    for amp in cfg['depths']:
        z=bg(pr,cfg['plants_per_depth'],case)
        plants=[]
        for row in z:
            while True:
                p=pr.uniform(34,69); e=pr.uniform(0,p); gamma=pr.uniform(-.13,.13); mf=pr.uniform(.28,.38)
                j=cells(p,e,gamma,mf)
                if len(j)>=2:break
            for k in j:row+=amp*np.exp(-.5*((np.arange(len(t))-k)/1.4)**2)
            plants.append((p,e,gamma,mf,j))
        a,b,c,f=evaluate(z)
        ranks=pct(f,qs); outcomes=[]
        for k,(p,e,gamma,mf,j) in enumerate(plants):
            raw,clean,joint=ranks[k]
            m0=np.min(abs(j-a[k]))<=2; m1=np.min(abs(j-b[k]))<=2
            m2=(np.min(abs(j[:,None]-bank[c[k]][None,:]),axis=0)<=2).sum()>=2
            outcomes.append([raw>bar[0] and m0,clean>bar[1] and m1,(clean>bar[2] and m1) or (joint>bar[2] and m2)])
            truth.append(dict(amp=amp,p=p,e=e,gamma=gamma,mf=mf,true=j.tolist(),picked=[int(a[k]),int(b[k]),int(c[k])],
                      ranks=ranks[k].tolist(),outcome=[bool(v) for v in outcomes[-1]]))
        v=np.array(outcomes,dtype=bool)
        result['plants'][amp]=dict(recovered=v.sum(axis=0).tolist(),new_mix=int(sum(v[:,2]&~v[:,1])),lost_mix=int(sum(v[:,1]&~v[:,2])))
    (out/f'{case}-truth.json').write_text(json.dumps(truth))
    allrows[case]=result
(out/'aggregate.json').write_text(json.dumps(allrows,indent=2))
print(json.dumps(allrows))

