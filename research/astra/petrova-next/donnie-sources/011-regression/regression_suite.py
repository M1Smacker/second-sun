"""No data files opened: exercise unchanged definitions and copies with synthetic inputs only."""
import datetime as dt
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import inspect, json, sys, types, warnings

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent

def stamp(*args):
    print(dt.datetime.now(dt.timezone.utc).isoformat(), *args, flush=True)

def blocked(*_,**__):
    raise AssertionError("Synthetic isolation: external data or detrending boundary called unexpectedly.")

def load(name, folder):
    p=H/folder/(name+".py")
    assert p.resolve().is_relative_to(H) and not p.is_symlink()
    found=spec_from_file_location(name,p)
    module=module_from_spec(found)
    sys.modules[name]=module
    found.loader.exec_module(module)
    return module

def loaded(folder):
    for name, attrs in {
        'lightkurve':{'read':blocked}, 'wotan':{'flatten':blocked},
        'audit_all':{'head':blocked}, 'dataset':{},
        'vopts':{'ON':set()}, 'audit_paths':{'noise':blocked}
    }.items():
        m=types.ModuleType(name); m.__dict__.update(attrs); sys.modules[name]=m
    p=load('petrova_mask',folder)
    d=load('detect_v2',folder)
    with warnings.catch_warnings():
        s=load('stage2_search',folder)
    return p,d,s

def cycle(p,d,s):
    t=np.arange(0.,26.,.001); f=np.ones_like(t); k=np.ones(len(t),dtype=bool)
    def statuses(arm):
        def run(cs):
            p.find_runs=lambda *_:[(arm,c,.021,30.) for c in cs]
            return int(p.complement(t, f, k, None, 10.).sum())
        return [run([4.960,5.040]),run([4.960,15.040]),run([5.040,14.960])]
    original=p.find_runs
    try:
        real,flip=statuses(-1),statuses(1)
    finally:
        p.find_runs=original
    detail=f"masked [same-orbit rounding straddle, +1 orbit, +1 orbit wrap]: real={real}, flip={flip}"
    print(detail, flush=True)
    assert real == flip and real[0]==0 and min(real[1:])>0, detail

def cap(p,d,s):
    t=np.arange(0.,24.,.001); f=1+np.random.default_rng(713).normal(0,2e-4,len(t)); k=np.ones(len(t),dtype=bool)
    def run(a):
        p.find_runs=lambda tt,ff,*_:[(a,4*n+x,.04,z) for x,z in [(1.1,30),(2.5,19),(3.3,17)] for n in range(6)]
        mask=p.complement(t,f if a==-1 else 2-f,k,None,4.)
        ii=[int(round(x/.001)) for x in (1.1,2.5,3.3)]
        return mask.sum(),mask[ii].tolist()
    original=p.find_runs
    try:
        a,b=run(-1),run(1)
    finally:
        p.find_runs=original
    detail=f"masked and centres [1.1,2.5,3.3] days: real={a}, flip={b}"
    print(detail, flush=True)
    assert a==b and all(a[1]), detail

def cap_guards(p,d,s):
    if not hasattr(p,'merged_circular_intervals'):
        raise AssertionError("legacy blunt sum has no circular union")
    m=p.merged_circular_intervals
    before=[(0.,.1),(.9,1.)]
    out=m(before,0.,.09)
    assert out==before and out is not before
    assert np.isclose(sum(r-l for l,r in out),.2)
    assert m(before,.2,.075)[0]==before[0] 
    exact=m(before,.22,.025); assert np.isclose(sum(r-l for l,r in exact),p.CAP)
    assert m(before,.5,.5)==[(0.,1.)]
    assert m([(.125,.25)],.3125,.0625)==[(.125,.375)]
    t=np.arange(0,8,.001); f=np.ones_like(t); k=np.ones_like(t,dtype=bool)
    original=p.find_runs
    try:
        # Half width after padding is exactly 0.25 d = one eighth of the CAP-period pair.
        # Two disjoint accepted bands occupy 0.25 of a 4d cycle, third must be rejected.
        hs=(.25-.5/24)/(1+p.PAD)
        p.find_runs=lambda *_:[(-1,4*n+x,hs,z) for n in (0,1) for x,z in ((.5,30),(1.5,25),(2.5,20))]
        ans=p.complement(t,f,k,None,4.)[[500,1500,2500]].tolist()
        print(f"exact CAP centers={ans}, union={exact}",flush=True)
        assert ans==[True,True,False],ans
    finally:
        p.find_runs=original

def table(rows,k):
    return pd.DataFrame([dict(tic=1, kind=k, sector=s, center=c, dur_h=8., depth_ppm=2400.,
                              p1_P=20.,p1_T0=0.,p1_off=0.) for s,c in rows])

def p1(p,d,s):
    has_api='replayable_sectors' in inspect.signature(p.veto_events).parameters
    rows=[(1,100),(2,160),(3,206)]
    add=rows+[(4,251)]
    def calc(rr,k,eligible):
        e=table(rr,k)
        params=dict(replayable_sectors=lambda tic,sec,phase,h: set(eligible)-{sec}) if has_api else {}
        return p.veto_events(e,**params).tolist()
    a=calc(rows,"real",{1,2,3,4})
    b=calc(add,"real",{1,2,3,4})
    c=calc(rows,"flip",{1,2,3,4})
    swapped=pd.concat([table(rows,'real'),table(add,'flip')],ignore_index=True)
    params=dict(replayable_sectors=lambda tic,sec,phase,h:{1,2,3,4}-{sec}) if has_api else {}
    both=p.veto_events(swapped,**params).tolist()
    d0=calc(rows,"real",{1,2,3})
    e=calc(rows,"real",{1,3,4})
    print(f"4 searchable absent/present unrelated event: {a} / {b}; flip={c}; joint={both}; 3 searchable={d0}; sector2 unsearchable={e}",flush=True)
    assert a[:2]==b[:2]==c[:2]==both[:2]==both[3:5]==[False,False], (a,b,c,both)
    assert d0[:2]==[True,True],d0
    assert not e[0],e
    # Old behavior remains opt-in only by keeping the legacy no-keyword call.
    assert p.veto_events(table(rows,'real')).tolist()==[True,True,False]
    assert p.veto_events(table(add,'real')).tolist()==[False]*4
    try:
        p.veto_events(table(rows,'real'),replayable_sectors=lambda *_: None)
    except ValueError:
        pass
    else:
        raise AssertionError("missing coverage must be different from no eligible sectors")
    assert p.veto_events(table(rows,'real'),replayable_sectors=lambda *_: set()).tolist()==[False]*3

def kernel(p,d,s):
    t=(np.arange(400)+0.5)*d.BIN_D
    y=np.ones(400); y[160:190]-=.01
    with np.errstate(divide='ignore',invalid='ignore'):
        cc,z,m=d.box_scores(t,y,3.0)
        _,zz,mm=d.box_scores(t,2-y,3.0)
    noise=y+np.random.default_rng(4261).normal(0,200e-6,len(y))
    c1,score,n=d.box_scores(t,noise,3)
    print("flat-dip 3h box",f"+inf={np.isposinf(z).sum()} -inf={np.isneginf(z).sum()} finite={np.isfinite(z).sum()}; inverted +inf={np.isposinf(zz).sum()} -inf={np.isneginf(zz).sum()}; noisy peak={np.nanmax(score):.6f}",flush=True)
    assert len(cc)==len(z)==len(m)==383
    assert np.isnan(z).all() and np.isnan(zz).all()
    assert np.isfinite(score).all() and np.nanmax(score)>7 and 1.1 < c1[np.argmax(score)] < 1.35 

def fakebox(*a,**k):
    return np.array([1.,1.03,1.04,2.]),np.array([8.,np.inf,np.nan,-np.inf]),np.array([.999,.995,.999,1.])

def assert_event(ev):
    try:
        payload=json.dumps(ev,allow_nan=False)
    except ValueError:
        payload='STRICT_JSON_REJECTS'
    print(f"selected={[(round(x['center'],3),x['snr']) for x in ev]}; strict JSON={payload}",flush=True)
    assert len(ev)==1 and ev[0]['center']==1.0 and ev[0]['snr']==8.0 and payload!='STRICT_JSON_REJECTS'

def plain_events(p,d,s):
    d.detrend=lambda tt,ff,*x: (tt,ff); d.bin10=lambda tt,ff,*x: (tt,ff)
    d.box_scores=fakebox
    t=np.arange(400)*d.BIN_D; f=np.ones_like(t)
    assert_event(d.find_events(t,f,durs_h=(3.,)))

def cached_events(p,d,s):
    s.DURS_H=(3.,)
    p0=s.Prod.__new__(s.Prod)
    p0.cache={3.:fakebox()}
    p0.med=1.;p0.meds={}
    assert_event(p0.events())

tests={'cycle':cycle,'cap':cap,'cap-guards':cap_guards,'p1':p1,'zero-kernel':kernel,'zero-find':plain_events,'zero-prod':cached_events}
mutators={'mutant-1':'cycle','mutant-2':'cap','mutant-3':'p1','mutant-4':'zero-kernel','mutant-5':'zero-find','mutant-6':'zero-prod'}
expect={"baseline":False,"patched":True,**{m:False for m in mutators}}
def run():
    stamp("Runtime",sys.version.split()[0],"NumPy",np.__version__,"Pandas",pd.__version__,"synthetic-only")
    errors=0
    for var in ("baseline","patched",*mutators):
        order=tests if var not in mutators else {mutators[var]:tests[mutators[var]]}
        for test,fun in order.items():
            stamp(f"[{var}] {test}")
            try:
                fun(*loaded(var))
                result=True
                print("PASS")
            except AssertionError as exc:
                print("FAIL", str(exc)); result=False
            if result != expect[var]:
                print("UNEXPECTED")
                errors+=1
    stamp("Unexpected results:",errors)
    return errors
if __name__=='__main__':
    sys.exit(run())
