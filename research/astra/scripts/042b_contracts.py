"""Additional integration contracts, synthetic identity, and source receipts."""
import ast
import hashlib
import importlib
import json
from pathlib import Path
import sys
import types
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).parent))
T=importlib.import_module('042b_checks')


def main():
    base=T.BASE/'candidates/baseline'
    bundle=T.BASE/'candidates/bundle'
    old=T.module((base/'stage3_core.py').read_text(encoding='utf-8'),'core')
    new=T.module((bundle/'stage3_core.py').read_text(encoding='utf-8'),'core')
    identity=0;fallback=0
    for P in (5.,10.,14.,20.,30.,50.):
        tg=pd.DataFrame([dict(tic=1,bjd0=57100.,p_bin_d=P,tic_radius_rsun=1.)])
        for widths in ({},{1:(.02,.01)}):
            a=old.Ephem(tg,widths);b=new.Ephem(tg,widths)
            for t in np.linspace(0,500,101):
                assert a.dist(1,t)==b.dist(1,t)
                assert a.overlap(1,t,8.)==b.overlap(1,t,8.)
                identity+=1
        for phase,width in ((np.nan,.1),(.3,np.nan),(np.nan,np.nan)):
            cat={1:dict(P=P,T0=100.,wp=.01*P,ws=width,phs=phase)}
            b=new.Ephem(tg,catalogue=cat)
            assert b.dist(1,100.+P*.5)==0
            assert b.overlap(1,100.+P*.5,0.)
            assert b.by==old.Ephem(tg).by
            fallback+=1
    # Execute every production Ephem constructor expression with stubbed data.
    # This verifies wiring in both modules without importing either module.
    wiring=0
    for name in ('stage3.py','stage3_report.py'):
        tree=ast.parse((bundle/name).read_text(encoding='utf-8'))
        calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and
               isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
               and n.func.value.id=='C' and n.func.attr=='Ephem']
        for call in calls:
            for enabled in (False,True):
                sentinel={1:dict(P=10.,T0=100.,wp=.1,ws=.1,phs=.3)}
                stub=types.SimpleNamespace(Ephem=lambda *a,**kw:kw,
                      TARGETS='synthetic',eb_widths=lambda:{},
                      V=types.SimpleNamespace(ON={'sc'} if enabled else set()))
                scope=dict(C=stub,pd=types.SimpleNamespace(read_csv=lambda *a,**kw:None),
                           __import__=lambda name:types.SimpleNamespace(cat=lambda:sentinel))
                got=eval(compile(ast.Expression(call),'constructor','eval'),scope)
                assert got['catalogue']==(sentinel if enabled else None)
                wiring+=1
    _,d,s=T.load(bundle)
    rb=np.array([1.,2.,3.]);rc=np.zeros(3);tb=np.array([1.5,2.5]);tc=np.zeros(2)
    translated,n=s.translate_dump_times(rb,rc,tb,tc)
    assert n==2 and np.array_equal(rb,translated)
    invalid=0
    for args in ((rb,np.zeros(2),tb,tc),(rb,rc,tb[::-1],tc),
                 (rb,rc,np.array([np.nan,2.]),tc),(rb,rc,np.array([2.]),np.zeros(1))):
        try:s.translate_dump_times(*args)
        except ValueError:invalid+=1
        else:raise AssertionError('Invalid support accepted')
    assert invalid==4
    # Production veto API wiring: these callers deliberately remain legacy.
    source=(bundle/'stage3_report.py').read_text(encoding='utf-8')
    calls=[n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Attribute) and n.func.attr=='veto_events']
    missing=sum(not any(k.arg=='replayable_sectors' for k in n.keywords) for n in calls)
    assert len(calls)==missing==1
    # Same supplied synthetic events, production no-keyword path still disagrees
    # with a coverage-aware call. Do not invent coverage from detected events.
    p,_,_=T.load(bundle);suite=T.tests()
    events=suite['table']([(1,100),(2,160),(3,206)],'real')
    legacy=p.veto_events(events).tolist()
    covered=p.veto_events(events,replayable_sectors=lambda *a:{1,2,3,4}).tolist()
    assert legacy!=covered
    hashes=json.loads((T.OUT/'source-manifest.json').read_text(encoding='utf-8'))['frozen_sha256']
    assert all(hashlib.sha256((T.ROOT/'pipeline'/n).read_bytes()).hexdigest()==h for n,h in hashes.items())
    result=dict(synthetic_clock_identity_cases=identity,secondary_fallback_cases=fallback,
                production_clock_constructor_checks=wiring,invalid_dump_support_rejected=invalid,
                endpoint_fallback_checked=True,production_veto_callers_missing_coverage=missing,
                veto_legacy_disagrees_with_coverage=True,frozen_files_unchanged=len(hashes),
                real_identity_not_established_by_these_tests=True)
    (T.OUT/'integration-contracts.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
