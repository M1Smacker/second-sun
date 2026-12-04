"""Mutation checks of the new adapter, no photometry or pipeline imports."""
from pathlib import Path
import types
import numpy as np
import json

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/044d'


def module(source):
    result=types.ModuleType('lane_under_test')
    exec(compile(source,'<adapter-mutation>','exec'),result.__dict__)
    return result


def check(M, enabled):
    calls=[]
    class Stock:
        def events(self,thr):
            calls.append('stock')
            return [dict(center=0.,dur_h=3.,snr=7.,depth_ppm=1.)]
        def scores(self,d):
            calls.append(d)
            return np.array([0.,2.]),np.array([100.,8.]),np.array([.99,.99])
    S=types.SimpleNamespace(Prod=Stock)
    M.install(S,enabled=enabled)
    p=S.Prod();p.bd=30/1440;p.med=1.;p.meds={}
    actual=p.events()
    assert actual[0]==Stock().events(7.)[0]
    if enabled:
        assert len(actual)==2
        assert len([c for c in calls if c!='stock'])==4
        assert actual[1]['center']==2. and actual[1]['dur_h'] in (1.,1.5,2.,2.5)
    else:
        assert len(actual)==1 and all(c=='stock' for c in calls)


def main():
    source=(ROOT/'research/astra/t192/runtime_adapter.py').read_text(encoding='utf-8')
    check(module(source),False);check(module(source),True)
    killed=[]
    for name,before,after,enabled in (
        ('disabled-lane-scored','if not enabled:','if False:',False),
        ('stock-displaced','return stock+added','return added',True),
        ('effective-template-duplicate','widths.setdefault(n, effective)','widths.setdefault(requested, effective)',True),
        ('short-before-stock','for e in stock+added','for e in added',True)):
        assert source.count(before)==1
        try: check(module(source.replace(before,after)),enabled)
        except AssertionError: killed.append(name)
        else: raise RuntimeError('Mutation survived: '+name)
    result=dict(status='passed',groups=2,mutants_rejected=killed,
                scope='New adapter synthetic contracts, no raw-light or science results')
    (OUT/'adapter-mutations.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
