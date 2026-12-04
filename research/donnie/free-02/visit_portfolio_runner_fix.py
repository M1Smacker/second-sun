"""Time-only policy test: which two later sectors add repeat-conjunction coverage?"""
import hashlib,json,runpy,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from astropy.io import fits
from lightkurve.utils import TessQualityFlags
W=Path(__file__).resolve().parent
O=W/'visit-portfolio-runner-fix'; O.mkdir(exist_ok=False)
g=runpy.run_path(str(W/'catalogue_inventory.py'))
R=g['R']; rr=g['rr']; allowed=g['guarded']; x=g['x']; unit=g['unit']
sys.path.insert(0,str(R/'pipeline'))
import petrova_mask as pm
lock=json.loads((W/'time-geometry-lock-private.json').read_text())
files=defaultdict(list)
for f in lock['files']:
    if f['tic'] in allowed:files[f['tic']].append(f)
def split(v):
    v=sorted(v,key=lambda a:a['sector'])
    n=min(8,max(2,len(v)//2))
    return v[:-n],v[-n:]
train=[5.6,7.,8.]; held=[6.1,6.7,7.4,7.9]; durations=[6.,8.,12.]
cohort={i:split(v) for i,v in files.items() if len(v)>=4}
cfg=dict(code_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), geometry_lock_sha=hashlib.sha256((W/'time-geometry-lock-private.json').read_bytes()).hexdigest(), phase_count=256,
  n_hosts=len(cohort), train=train, held=held, durations=durations,
  ranking='greedy marginal new >=2 windows, ties new >=1 then oldest; compare most recent two, same cost; only timing quality and catalogue mask',
  rule='Route merits a depth-prior audit if gains >=15% relative on held delta W2 versus latest-two under both periodic and moving-star timing; not a detection test.',
  cohort=cohort)
with (O/'LOCK-private.json').open('x',encoding='utf-8') as ff:json.dump(cfg,ff)
cat={s:pm.load_catalogue(s,R/'targets'/f'{s}_chain_targets.csv') for s in ('g2','g3')}
src=(W/'time_geometry.py').read_text(encoding='utf-8-sig')
cut=src[src.index('def read('):src.index('def count(')]
env=dict(np=np,fits=fits,Path=Path,R=R,allowed=allowed,x=x,rr=rr,unit=unit,cat=cat,pm=pm,TessQualityFlags=TessQualityFlags)
exec(compile(cut,'frozen_guarded_time_reader','exec'),env)
def hit(t,q,cad,h):
    a,b,c=np.searchsorted(t,q-h),np.searchsorted(t,q),np.searchsorted(t,q+h)
    return (c-a>=.8*2*h/cad)&(b-a>=.7*h/cad)&(c-b>=.7*h/cad)
def grid(i,start,end,ratios,moving,off):
    c=cat[rr[i]['list']][i]; pb,T0=c['P'],c['T0']
    Q=[]
    for r in ratios:
        P=pb*r
        m=np.arange(-1,int((end-start)/P)+2)[None,:]
        q=start+P*((np.arange(256)[:,None]+off)/256+m)
        if moving:
            v=2*np.pi/P; a=.333333*(pb/P)**(2/3)
            l=q-2*a/v; u=q+2*a/v
            for _ in range(20):
                s=(l+u)/2
                neg=np.sin(v*(s-q))-a*np.sin(2*np.pi*(s-T0)/pb)<0
                l=np.where(neg,s,l);u=np.where(neg,u,s)
            q=(l+u)/2
        Q.append(q)
    return Q
def or_all(x):
    return [np.logical_or.reduce([v[j] for v in x]) for j in range(len(x[0]))]
def add(a,b):
    return [j|k for j,k in zip(a,b)]
def quant(a):
    return (sum(int((v.sum(axis=1)>=2).sum()) for v in a),
            sum(int(np.count_nonzero(v.any(axis=1))) for v in a),
            sum(int((v.sum(axis=1)>=3).sum()) for v in a))
def opportunity(i,base,later):
    r={}
    full={a['sector']:env['read'](i,a['sector'],Path(a['path']),a['bytes']) for a in [*base,*later]}
    assert all(z[0][2] is not None for z in full.values())
    s=min(x[0][0][0] for x in full.values()); e=max(x[0][0][-1] for x in full.values())
    def measure(ratios,moving,off):
        grids=grid(i,s,e,ratios,moving,off)
        return {v:[hit(ts[2],q,cad,h/48) for q in grids for h in durations] for v,(ts,cad) in full.items()}
    geom=measure(train,False,.5)
    bases=[a['sector'] for a in base]; cand=[a['sector'] for a in later]
    opt=or_all([geom[v] for v in bases]); chosen=[]
    for _ in range(2):
        vv=max((v for v in cand if v not in chosen),key=lambda v:(*quant(add(opt,geom[v]))[:2],-v))
        chosen.append(vv); opt=add(opt,geom[vv])
    latest=cand[-2:]
    for mode in ('periodic','moving'):
        G=measure(held,mode=='moving',.25); B=or_all([G[v] for v in bases])
        S=quant(B)
        r[mode]={key:[h-k for h,k in zip(quant(or_all([B,*[G[v] for v in vv]])),S)] for key,vv in [('geometry',chosen),('recency',latest)]}
        r[mode]['base']=S
    return dict(scores=r,chosen=chosen,latest=latest,pool=len(cand),P=cat[rr[i]['list']][i]['P'])
v=[]
with (O/'rows-private.jsonl').open('x',encoding='utf-8') as ff:
    for i,(b,l) in sorted(cohort.items()):
        a=dict(tic=i)
        try:a.update(opportunity(i,b,l))
        except (ValueError,KeyError,AssertionError,OSError,TypeError,IndexError) as e:a['error']=type(e).__name__
        v.append(a);ff.write(json.dumps(a)+'\n');ff.flush()
q=[a for a in v if 'error' not in a]
out=dict(attempted=len(v),assessed=len(q),different=sum(set(a['latest'])!=set(a['chosen']) for a in q),phase_trials_per_host=len(held)*len(durations)*256)
for mode in ('periodic','moving'):
    out[mode]={key:np.sum([a['scores'][mode][key] for a in q],axis=0).tolist() for key in ('base','geometry','recency')}
    out[mode]['per_host_W2_wins_ties_losses']=[sum(np.sign(a['scores'][mode]['geometry'][0]-a['scores'][mode]['recency'][0])==s for a in q) for s in (1,0,-1)]
    out[mode]['zero_gain_geometry']=sum(a['scores'][mode]['geometry'][0]==0 for a in q)
    out[mode]['zero_gain_recency']=sum(a['scores'][mode]['recency'][0]==0 for a in q)
(O/'aggregate.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out))


