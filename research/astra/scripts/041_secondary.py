"""T190 preparation only: metadata draw and synthetic lookup contract tests.
No light curves, search outputs, or pipeline modules are imported.
"""
import ast
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/041'

def extracted():
    path=ROOT/'pipeline/petrova_mask.py'
    tree=ast.parse(path.read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'load_catalogue','windows'}]
    ns=dict(np=np,pd=pd,ROOT=ROOT,PADF=1.5,G2RATIO=1.44)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns,hashlib.sha256(path.read_bytes()).hexdigest()

def clock(c, training, validation):
    """Epoch records: (visit, absolute centre, uncertainty days, width days).
    Contract only: measurements must come from the preregistered early fitter.
    """
    result=dict(c)
    if len(training)<2 or validation is None: return result,False
    allrows=training+[validation]
    if len({r[0] for r in allrows})!=len(allrows): return result,False
    if not all(np.isfinite(r[1:]).all() and r[2]>=0 and r[3]>0 for r in allrows): return result,False
    if validation[1]<=max(r[1] for r in training): return result,False
    P=c['P']; phases=np.array([(r[1]-c['T0'])/P%1 for r in training])
    phase=np.angle(np.mean(np.exp(2j*np.pi*phases)))/(2*np.pi)%1
    width=float(np.median([r[3] for r in training]))
    tol=min(width/4,0.5/24)
    delta=lambda ph: abs((ph-phase+0.5)%1-0.5)*P
    # Require timing uncertainty itself inside the tolerance; no widening.
    if any(delta(ph)+3*r[2]>tol for ph,r in zip(phases,training)): return result,False
    if delta((validation[1]-c['T0'])/P%1)+3*validation[2]>tol: return result,False
    result.update(phs=phase,ws=width)
    return result,True

def fixtures(ns):
    c=dict(P=10.,T0=0.,eT0=0.,eP=0.,wp=4/24,ws=np.nan,phs=np.nan)
    train=[('early1',4.36,0.0001,4/24),('early2',24.36,0.0001,4/24)]
    valid=('later',54.36,0.0001,4/24)
    revised,ok=clock(c,train,valid); assert ok
    test=np.array([4.36,5.,24.36,25.])
    expected=np.array([True,False,True,False])
    assert np.array_equal(ns['windows'](test,revised)[0],expected)
    # Stock fallback is the wrong-code mutant and must fail this requirement.
    assert not np.array_equal(ns['windows'](test,c)[0],expected)
    assert not clock(c,[],None)[1]
    assert not clock(c,train,('early1',54.36,0.0001,4/24))[1]
    assert not clock(c,train,('later',54.4,0.0001,4/24))[1]
    assert not clock(c,train,('later',54.36,0.1,4/24))[1]
    eccentric=[('e1',3.1,0.0001,4/24),('e2',23.1,0.0001,4/24)]
    ec,ok=clock(c,eccentric,('e3',53.1,0.0001,4/24)); assert ok
    assert ns['windows'](np.array([3.1,5.]),ec)[0].tolist()==[True,False]
    times=np.linspace(0,60,30001)
    # Flux is deliberately absent from the lookup and window interfaces.
    f=1-0.01*np.cos(times)
    def arm_mask(flux,mutant=False):
        mask=ns['windows'](times,revised)[0]
        return mask & (flux<1) if mutant else mask
    assert np.array_equal(arm_mask(f),arm_mask(2-f))
    assert not np.array_equal(arm_mask(f,True),arm_mask(2-f,True))
    # Execute a bypass-validation mutant through the negative acceptance test.
    def negative_test(fn):
        assert not fn(c,train,('later',54.4,0.0001,4/24))[1]
    negative_test(clock)
    try:
        negative_test(lambda cat, early, later: clock(cat,early,valid))
    except AssertionError:
        pass
    else:
        raise AssertionError('validation-bypass mutant survived')
    return dict(check_groups=8,mutants_rejected=3,
                limitation='Contract tests only; no raw-flux estimator or detector test')

def draw(ns):
    target=ROOT/'targets/r1_targets.csv'
    frame=pd.read_csv(target,comment='#').drop_duplicates('tic')
    quarantine=ROOT/'research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv'
    scenes=pd.read_csv(quarantine,comment='#')
    # Read the existing explicit deny constant as data, not an imported module.
    tree=ast.parse((ROOT/'research/astra/tools/fence_catalog_check.py').read_text(encoding='utf-8'))
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='DENY' for t in n.targets))
    deny=set(ast.literal_eval(node.value.args[0]))
    deny.update(scenes['design_tic'].astype(int))
    clean=frame[(frame['design_seen']==1)&frame['list'].isin(['g2','g3'])&~frame.tic.isin(deny)]
    assert len(clean)==696
    records=[]
    for name in ['g2','g3']:
        cat=ns['load_catalogue'](name,target)
        for r in clean[clean['list']==name].to_dict('records'):
            c=cat.get(int(r['tic']))
            if c is None or not np.isfinite(c['wp']) or c['wp']<=0: continue
            if np.isfinite(c['phs']) and np.isfinite(c['ws']) and c['ws']>0: continue
            key=hashlib.sha256(('T190-041-v1:'+str(int(r['tic']))).encode()).hexdigest()
            records.append(dict(tic=int(r['tic']),campaign=name,order_hash=key,**c))
    records.sort(key=lambda r:r['order_hash'])
    selected=pd.DataFrame(records[:20]); assert len(selected)==20
    dest=OUT/'secondary_draw.csv'; selected.to_csv(dest,index=False)
    return dict(clean=696,eligible=len(records),selected=20,draw_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    print('ROOT',ROOT,'OUTPUT',OUT)
    ns,sha=extracted()
    result=dict(frozen_source_sha256=sha,fixtures=fixtures(ns),draw=draw(ns))
    (OUT/'secondary_preparation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))
