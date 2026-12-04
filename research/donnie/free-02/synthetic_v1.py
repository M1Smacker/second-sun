"""Frozen Free 02 score-space test; entirely synthetic, no Petrova run or real light."""
import json, hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
w=Path(__file__).resolve().parent
out=w/'synthetic-v1'
out.mkdir(exist_ok=False)
cfg=dict(dt=.125,binary=8.8,q=.5,period_range=[34,70,.75],phase_step=.375,cal=1000,held=1000,plants_per_depth=350,depths=[2,3,4,5],budget=.05,seeds=[32251,52231,12396],script_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(out/'LOCK.json').write_text(json.dumps(cfg,indent=2))
dt=cfg['dt']; pb=cfg['binary']; m=cfg['q']/(1+cfg['q'])
t=np.arange(0,415,dt)
windows=[(2,51),(76,126),(178,227),(235,278),(334,414)]
ok=np.logical_or.reduce([(t>=a)&(t<=b) for a,b in windows])
ph=((t+pb/2)%pb)-pb/2
ok&=(abs(ph)>.3)&(abs(abs(ph)-pb/2)>.3)
def moving(epoch,p,gamma=0,mfrac=m):
    nom=epoch+np.arange(-1,15)*p
    v=2*np.pi/p
    a=mfrac*(pb/p)**(2/3)
    lo=nom-2*a/v; hi=nom+2*a/v
    for _ in range(32):
        te=(lo+hi)/2
        f=np.sin(v*(te-nom))-a*np.sin(2*np.pi*te/pb+gamma)
        lo=np.where(f<=0,te,lo); hi=np.where(f>0,te,hi)
    return (lo+hi)/2
def cells(p,e,g=0,f=m):
    tt=moving(e,p,g,f)
    j=np.rint(tt/dt).astype(int)
    j=j[(j>=0)&(j<len(t))]
    return j[ok[j]]
for p in (34,52,69):
    tau=moving(3,p)
    assert np.max(np.abs(np.sin(2*np.pi*(tau-3-np.arange(-1,15)*p)/p)-m*(pb/p)**(2/3)*np.sin(2*np.pi*tau/pb)))<1e-8
T=[]; C=[]
for p in np.arange(*cfg['period_range']):
    for e in np.arange(0,p,cfg['phase_step']):
        j=cells(p,e)
        if len(j)>=2:T.append(j);C.append((p,e))
M=max(map(len,T)); ix=np.full((len(T),M),len(t),dtype=int); n=np.array(list(map(len,T)))
for j,x in enumerate(T):ix[j,:len(x)]=x
def noise(rng,k,mode):
    z=gaussian_filter1d(rng.normal(size=(k,len(t))),sigma=1.4,axis=1,mode='wrap')
    z/=np.std(z,axis=1,keepdims=True)
    if mode=='residual':
        # Stellar residual locked in binary phase, with offsets and sign/strength varying per realization.
        p0=rng.choice([.45,.65,.9,3.7,5.1],(k,1))
        d=(t-p0+pb/2)%pb-pb/2
        z+=np.exp(-.5*(d/.21)**2)*rng.normal(1.6,1.1,(k,1))
        # Same amplitude distribution for all calibrations and tests; no Gaussian-tail assumptions.
        for row in z:
            hits=rng.choice(np.flatnonzero(ok),5,replace=False)
            for j,a in zip(hits,rng.uniform(1,4,len(hits))):row+=a*np.exp(-.5*((np.arange(len(t))-j)/1.5)**2)
    return z
def stat(z):
    zz=np.append(z,0)
    a=zz[ix]
    j=(a.sum(axis=1)/np.sqrt(n)).argmax()
    return int(np.argmax(np.where(ok,z,-np.inf))),int(j),float((a[j].sum()/np.sqrt(n[j])))
def ranks(z):
    x=[stat(row) for row in z]
    return np.array([(z[i,a],v) for i,(a,b,v) in enumerate(x)])
def percent(x,ref):
    return np.array([np.searchsorted(ref[:,i],x[:,i],side='right')/len(ref) for i in range(2)]).T
def calibrate(rng,mode):
    p=np.sort(ranks(noise(rng,1000,mode)),axis=0)
    q=percent(ranks(noise(rng,1000,mode)),p)
    return p,np.quantile(q[:,0],.95,method='higher'),np.quantile(q.max(axis=1),.95,method='higher')
allrows={}
for mn,mode in enumerate(('correlated','residual')):
    cal,held,pr=[np.random.default_rng(j+mn*10000) for j in cfg['seeds']]
    p,base,combo=calibrate(cal,mode)
    q=percent(ranks(noise(held,cfg['held'],mode)),p)
    r=dict(templates=len(T),null_single=int(sum(q[:,0]>base)),null_combo=int(sum(q.max(axis=1)>combo)),scores={})
    truth=[]
    for amp in cfg['depths']:
        outs=np.zeros(5,dtype=int)
        for z in noise(pr,cfg['plants_per_depth'],mode):
            while True:
                p0=pr.uniform(34,69); e0=pr.uniform(0,p0); g0=pr.uniform(-.13,.13); mf=pr.uniform(.28,.38)
                j=cells(p0,e0,g0,mf)
                if len(j)>=2:break
            for k in j:z+=amp*np.exp(-.5*((np.arange(len(t))-k)/1.4)**2)
            a,b,v=stat(z); s,u=percent(np.array([[z[a],v]]),p)[0]
            sm=bool(np.min(abs(j-a))<=2)
            jm=sum(np.min(abs(j[:,None]-T[b][None,:]),axis=0)<=2)>=2
            one=(s>base and sm); both=((s>combo and sm) or (u>combo and jm))
            outs+=np.array([one,both,both and not one,one and not both,u>combo and jm],dtype=int)
            truth.append(dict(mode=mode,amp=amp,p=p0,epoch=e0,gamma=g0,mass_fraction=mf,true_bins=j.tolist(),single_chosen=a,trial_chosen=b,single_rank=s,joint_rank=u,single_recovered=bool(one),team_recovered=bool(both)))
        r['scores'][amp]=outs.tolist()
    (out/f'{mode}-plants-and-matches.json').write_text(json.dumps(truth),encoding='utf-8')
    allrows[mode]=r
(out/'aggregate.json').write_text(json.dumps(allrows,indent=2))
print(json.dumps(allrows))

