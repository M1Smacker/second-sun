"""Free-02 Phase A: prospectively held visit phase prediction, no event detections."""
import json, hashlib, re, sys, warnings
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
import numpy as np
from astropy.io import fits
from lightkurve.utils import TessQualityFlags
import runpy
W=Path(__file__).resolve().parent
O=W/'phase-a'; O.mkdir(exist_ok=False)
z=runpy.run_path(str(W/'catalogue_inventory.py'))
R=z['R']; rows=z['rows']; guard=z['guarded']; x=z['x']; rr=z['rr']; unit=z['unit']
sys.path.insert(0,str(R/'pipeline'))
import petrova_mask as pm
time_lock=json.loads((W/'time-geometry-lock-private.json').read_text())
pool=set(i for a in time_lock['selections'].values() for i in a) & guard
files=defaultdict(dict)
for g in ('g2','g3'):
    for m in rows(f'data/{g}/manifest.csv'):
        i=int(m['tic'])
        if i not in pool or rr[i]['list']!=g or m['author']!='SPOC':continue
        fn=m['file']
        k=re.search(r'-s(\d{4})-',fn)
        if not k or not fn.endswith('_lc.fits') or Path(fn).name!=fn or f'{i:016d}' not in fn:continue
        p=R/'data'/g/str(i)/fn
        if str(p)!=m['path']:continue
        s=int(k[1]); val=(fn,str(p),int(m['bytes']))
        if s not in files[i] or val<files[i][s]:files[i][s]=val
candidate=[i for i,v in files.items() if len(v)>=6]
candidate.sort(key=lambda i:hashlib.sha256(f'free02-phase-a-v1|{i}'.encode()).digest())
roster={}
for i in candidate[:36]:
    ss=sorted(files[i]); pool=ss[:-2]
    train=[pool[j] for j in np.rint(np.linspace(0,len(pool)-1,4)).astype(int)]
    roster[i]={k:[(s,files[i][s][1],files[i][s][2]) for s in vv] for k,vv in [('train',train),('hold',ss[-2:])]}
cfg=dict(utc=datetime.now(timezone.utc).isoformat(), code_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 slices=['4 earlier evenly spaced SPOC visits','last 2 SPOC visits held'],
 gate='At least 6 hosts, with >=5% drop in held 95th absolute normalized 8h medians, no increase in upper or lower sign tails vs raw, and smaller held Q95 abs than circular 0.283P phase-shift control, on both held visits. Otherwise NO for broad work on this version.',
 bins_d=.24,phase_shift=.283,window_d=1/3,roster=roster,available=len(candidate))
with (O/'LOCK-private.json').open('x',encoding='utf-8') as f:json.dump(cfg,f,indent=2)
cat={g:pm.load_catalogue(g,R/'targets'/f'{g}_chain_targets.csv') for g in ('g2','g3')}
def read(i,s,f,n,c):
    p=Path(f); assert i in guard and p.parent==R/'data'/rr[i]['list']/str(i)
    for q in [p,*p.parents]:
        if q==Path(q.anchor):continue
        assert q.exists() and not getattr(q.lstat(),'st_file_attributes',0)&0x400
    assert p.stat().st_nlink==1 and p.stat().st_size==n
    with fits.open(p,mode='readonly',memmap=True) as h:
        a,b=h[0].header,h[1].header
        get=lambda k,d=None:a.get(k,b.get(k,d))
        assert int(get('TICID',-1))==i and int(get('SECTOR',-1))==s
        assert int(b.get('BJDREFI',a.get('BJDREFI',-1)))==2457000 and str(b.get('TIMESYS',a.get('TIMESYS',''))).upper()=='TDB'
        v=unit({'ra_deg':get('RA_OBJ'),'dec_deg':get('DEC_OBJ')})
        assert sum(j*k for j,k in zip(unit(x[i]),v))>=np.cos(np.deg2rad(2/3600))
        d=h[1].data
        t=np.asarray(d['TIME'],float); quality=np.asarray(d['QUALITY']).astype(np.int64)
        assert np.isfinite(t).sum()>100
        f=np.asarray(d['PDCSAP_FLUX'],float)
        keep=np.isfinite(t)&np.isfinite(f)&((quality&TessQualityFlags.HARD_BITMASK)==0)
        t,f=t[keep],f[keep]
        assert len(t)>100 and np.all(np.diff(t)>0)
        cadence=np.median(np.diff(t)); assert 0<cadence<=3/1440
        use=~pm.windows(t,c)[0]; t,f=t[use],f[use]
        assert len(t)>100 and np.median(f)>0
        return t,f/np.median(f)-1,cadence
def med(z):return float(np.median(z))
def fold(t,v,P,T,n):
    idx=(np.floor(((t-T)%P)*n/P)).astype(int)
    return np.array([med(v[idx==j]) if sum(idx==j)>=20 else np.nan for j in range(n)])
def prep(c,d):
    P,T=c['P'],c['T0']; n=int(np.ceil(P/.24))
    a=np.array([fold(t,v,P,T,n) for t,v,cad in d])
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        template=np.nanmedian(a,axis=0)
    good=np.isfinite(a).sum(axis=0)>=3
    assert good.sum()>=n//2
    template-=med(template[good]); template[~good]=np.nan
    return template
def evaluate(c,d,model):
    t,f,cad=d; n=len(model)
    p=(t-c['T0'])/c['P']; sel=np.floor((p%1)*n).astype(int); bad=np.floor(((p+.283)%1)*n).astype(int)
    keep=np.isfinite(model[sel])&np.isfinite(model[bad]); t,f,sel,bad=t[keep],f[keep],sel[keep],bad[keep]
    series=np.stack([f,f-model[sel],f-model[bad]])
    metrics=[]
    for origin in (0.,1/6): # two fixed offsets; only first is used for pass/fail
        edge=np.arange(np.floor(t[0]*3)/3+origin,t[-1]+1/3,1/3)
        l,r=np.searchsorted(t,edge[:-1]),np.searchsorted(t,edge[1:])
        sel=(r-l)>=.8/3/cad; l,r=l[sel],r[sel]
        assert len(l)>=12
        q=np.array([[med(col[a:b]) for a,b in zip(l,r)] for col in series])
        q=q-np.median(q,axis=1,keepdims=True)
        p95=np.quantile(abs(q),.95,axis=1)
        neg=-np.quantile(q,.05,axis=1); pos=np.quantile(q,.95,axis=1)
        passed=bool((p95[1]<=.95*p95[0]) and (p95[1]<p95[2]) and (neg[1]<=neg[0]) and (pos[1]<=pos[0]))
        metrics.append(dict(windows=len(l),q95_abs=p95.tolist(),neg=neg.tolist(),pos=pos.tolist(),passes=passed))
    return metrics
res=[]
with (O/'scored-private.jsonl').open('x',encoding='utf-8') as of:
    for i,q in roster.items():
        r={'tic':i}
        try:
            c=cat[rr[i]['list']][i]; assert np.isfinite([c[k] for k in ('P','T0','wp')]).all() and c['wp']>0
            before=[read(i,*a,c) for a in q['train']]
            model=prep(c,before)
            r['visits']=[evaluate(c,read(i,*a,c),model) for a in q['hold']]
        except (AssertionError,KeyError,ValueError,OSError,TypeError) as e:r['error']=type(e).__name__
        res.append(r); of.write(json.dumps(r)+'\n'); of.flush()
q=[a for a in res if 'error' not in a]
primary=[v[0] for a in q for v in a['visits']]
wins=sum(all(v[0]['passes'] for v in a['visits']) for a in q)
out=dict(available=cfg['available'],selected=len(res),assessed=len(q),both_passed=wins,
 visits_passing=sum(a['passes'] for a in primary),visits=len(primary),
 alternate_both_passed=sum(all(v[1]['passes'] for v in a['visits']) for a in q),
 median_relative_q95_change=float(np.median([a['q95_abs'][1]/a['q95_abs'][0]-1 for a in primary])) if primary else None,
 pairs_median_relative_q95_change=float(np.median([np.median([k[0]['q95_abs'][1]/k[0]['q95_abs'][0]-1 for k in a['visits']]) for a in q])) if q else None,
 check_counts=dict(unsupported=len(res)-len(q)))
(O/'aggregate.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out))

