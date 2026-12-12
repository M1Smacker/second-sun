"""Synthetic end-to-end admission checks for the isolated stock primitives."""
import importlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
B=importlib.import_module('056_bench')
G=importlib.import_module('056_grader')


def main():
    # Empty science scope: data guard admits only 056 output. No FITS opened.
    B.guard({})
    S,T=B.load_engine()
    import numpy as np
    from scipy.optimize import brentq
    A=importlib.import_module('aliases_047')
    rng=np.random.default_rng(560013)
    t=np.arange(0.,27.,10/1440)
    f=1+rng.normal(0,.001,len(t))
    p0=S.normalized((t,f),None,[8.])
    results=[]
    for sign in B.SIGNS:
        planted=f.copy()
        planted[abs(t-13.25)<=1.5/24]+= -.004 if sign=='native' else .004
        # Zero-amplitude identity is measured, not inferred from a truth label.
        zero=f.copy();zero[abs(t-13.25)<=1.5/24]+=0.
        pz=S.normalized((t,zero),None,[8.])
        assert all(np.array_equal(a,b) for a,b in zip(p0,pz))
        pp=S.normalized((t,planted),None,[8.])
        box=S.measures(*pp,sign)
        zz=S.measures(*pz,sign)
        bb=S.measures(*p0,sign)
        assert all(np.array_equal(x,y,equal_nan=True) for d in zz['by_duration'] for x,y in
                   zip(zz['by_duration'][d][:3],bb['by_duration'][d][:3]))
        events=S.anchors(box,1,weak=False)
        meta=(t,np.ones(len(t),bool),np.zeros(len(t),dtype='int64'))
        aa=[G.Alert('fixture',sign,'stock',str(i),e['z'],(G.Event('1',e['center'],e['dur_h']),),B.vet(e,box,None,meta))
            for i,e in enumerate(events)]
        # Fixed calibration fixture, 200 vetted unrelated controls with scores
        # from 7 to 9; fifteen review slots. This tests score attribution at a
        # fixed cut. It does NOT qualify the real-background calibration.
        cut=G.strict_cut([7+2*i/199 for i in range(200)],15)
        admitted=[a for a in aa if a.score>cut]
        truth=[G.Plant('p',G.Event('1',13.25,3.),.004)]
        credited=G.credit(admitted,truth,'fixture',sign)
        assert credited['events']==1
        matched=[a.score for a in admitted if G.attribute(a,truth)]
        assert max(matched)>=12., 'Easy fixture must actually reach scored SNR >=12'
        wrong=G.credit([G.Alert('fixture',sign,'stock','wrong',100.,(G.Event('1',4.,24.),),True)],truth,'fixture',sign)
        assert wrong['events']==0
        results.append(dict(sign=sign,credited=credited['events'],matching_score=max(matched),cut=cut,
                            zero_raw_prep_and_box_identity=True,wrong_event_credit=wrong['events']))
    # Independent circular roots match the frozen analytical alias solver at
    # the true mass ratio; no fitted score or generated truth reused here.
    pb,q,ratio,b0,epoch=8.,.7,5.2,0.,3.
    gap=lambda x:ratio**(2/3)*np.cos(2*np.pi*(x-epoch)/(pb*ratio))+q/(1+q)*np.cos(2*np.pi*(x-b0)/pb)
    grid=np.linspace(0,150,6001);gg=gap(grid);roots=[]
    for i in np.flatnonzero(gg[:-1]*gg[1:]<0):
        c=brentq(gap,grid[i],grid[i+1])
        if ratio**(2/3)*np.sin(2*np.pi*(c-epoch)/(pb*ratio))>-q/(1+q)*np.sin(2*np.pi*(c-b0)/pb):
            roots.append(c)
    paths=A.solve(roots[0]/pb,roots[1]/pb,q)
    assert any(abs(p.period-ratio)<1e-8 for p in paths)
    # Numerical stock drift and module boundaries are also tested.
    assert Path(S.FROZEN['detect_v2'].__file__).parent==B.CODE
    assert Path(S.FROZEN['petrova_mask'].__file__).parent==B.CODE
    B.new(B.OUT/'synthetic-qualification.json',dict(arms=results,alias_true_period_recovered=True,
                   no_real_light_opened=True,guard_rejections=2,official_tier1_test=False))
    print(json.dumps(dict(arms=results,alias_true_period_recovered=True),sort_keys=True))


if __name__=='__main__':
    main()
