# Copy of Codex 065 review.py (astra/065-p17-review), paths made absolute and its 'defect must exist' assert removed, so the regressions run against the fixed 1.7 (Claude, 20 Dec 2026)
"""AST-isolated tests on invented light. --defects exits 1 on defects.

No science file opens and no pipeline module imports.
"""
import ast, json, sys, hashlib
from pathlib import Path
from types import SimpleNamespace
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(r'D:/second-sun/data/census/review065'); OUT.mkdir(exist_ok=True)
SRC=Path(r'D:/second-sun/research/stage3/census_runner/pinned_p17/stage2_search.py')

def extract(names, **extra):
    tree=ast.parse(SRC.read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert len(nodes)==len(names)
    ns=dict(np=np,_DPL={},DP_DUR=4.0,**extra)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(SRC),'exec'),ns)
    return ns

def flag(q):
    return q['of_f'] is not None and q['of_z'] is not None and q['of_f']>=.5 and q['of_z']>=3

def fixture(n1=30,n2=30,seed=1,depth=.004):
    rng=np.random.default_rng(seed)
    t=np.r_[np.linspace(30,40,500),11.5+np.linspace(-.05,.05,n1),21.5+np.linspace(-.05,.05,n2)]
    y=1+rng.normal(0,.001,len(t));y[500:]-=depth
    return (t,y,np.ones(len(t))),dict(center=1.5,depth_ppm=4000)

def main():
    good={}; defects={}
    ns=extract({'offset_fields','deep_rep_fields'})
    dl,e=fixture(); ns['_DPL'][1]=([0,10,20],None)
    real=ns['offset_fields'](dl,1,e,'real'); flip=ns['offset_fields'](dl,1,e,'flip')
    assert flag(real) and not flag(flip)
    assert np.isclose(real['of_f'],-flip['of_f']) and np.isclose(real['of_z'],-flip['of_z'])
    transformed=(dl[0],2-dl[1],dl[2])
    assert np.isclose(ns['offset_fields'](transformed,1,e,'flip')['of_z'],real['of_z'])
    good['offset_sign_units_and_involution']=True
    for times in ([],[0],[0,10]):
        ns['_DPL'][1]=(times,None)
        assert not flag(ns['offset_fields'](dl,1,e,'real'))
    good['at_least_two_other_predictions']=True
    ns['_DPL'][1]=([0,10,20],None)
    warm=ns['offset_fields'](dl,1,e,'real'); ns['_DPL'].clear()
    cold=ns['offset_fields'](dl,1,e,'real')
    defects['cache_order_dependency']=dict(expected_equal=True,observed_equal=cold==warm,
        current_loop_order_correct=True)
    ns['_deep_times']=lambda *a:([0,10,20],.03)
    def broken(*args): raise RuntimeError('invented period solver failure')
    ns['_solve_P']=broken
    ns['deep_rep_fields'](dl,1,e,'real')
    after=ns['offset_fields'](dl,1,e,'real')
    defects['period_solver_failure_erases_valid_offset_times']=dict(expected_flag=True,observed_flag=flag(after))
    # Equal-weight mean of two medians requires sum of their variances / 4.
    # Independent Gaussian draws, no event inserted in either prediction.
    z=[]; balanced=[]; false=0
    for seed in range(600):
        for sizes,store in (((3,300),z),((30,30),balanced)):
            light,event=fixture(*sizes,seed=seed,depth=0)
            ns['_DPL'][1]=([0,10,20],None)
            event['depth_ppm']=1000
            q=ns['offset_fields'](light,1,event,'real');store.append(q['of_z'])
            if sizes==(3,300):false+=int(flag(q))
    spread=float(np.std(z,ddof=1)); balanced_spread=float(np.std(balanced,ddof=1))
    defects['unequal_coverage_error']=dict(expected_null_z_sd_near_one=True,
        measured_null_z_sd=spread,balanced_null_z_sd=balanced_spread,
        positive_false_flags=false,null_trials=600,
        analytic_error_underestimate=float(np.sqrt(303*(1/3+1/300))/2))
    assert .7<balanced_spread<1.4
    # L24 witness must beat a larger ratio that fails significance.
    rng=np.random.default_rng(26); t=np.arange(0,100,.002); y=1+rng.normal(0,.001,len(t))
    e=dict(center=50.0,depth_ppm=4000)
    ph2=np.abs(((t-50)/2+.5)%1-.5)<(.4*4/24)/2
    ph3=np.abs(((t-50)/3+.5)%1-.5)<(.4*4/24)/3
    y[ph2]-=.003; y[ph3]-=.008
    y[ph3]+=rng.normal(0,.15,ph3.sum())
    v=SimpleNamespace(ON={'rw'})
    rep=extract({'rep_fields'},V=v,clock_periods=lambda tic:[2,3])
    alone=[]
    for p in (2,3):
        rep['clock_periods']=lambda tic,p=p:[p]
        alone.append(rep['rep_fields']((t,y),1,e,'real'))
    rep['clock_periods']=lambda tic:[2,3]
    q=rep['rep_fields']((t,y),1,e,'real')
    passing=[r for r in alone if r['rep_f']>=.5 and r['rep_s']>=8]
    assert passing and q==max(passing,key=lambda r:r['rep_s'])
    v.ON=set(); old=rep['rep_fields']((t,y),1,e,'real')
    assert old!=q, 'fixture must reject rw-off mutation'
    good['l24_passing_witness_and_switch_off_mutation']=True
    result=dict(source_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),passes=good,defects=defects,
        caveat='invented light; no evidence of frequency or outcome impact on real data')
    (OUT/'review_tests.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))
    if '--regression' in sys.argv:
        case=sys.argv[sys.argv.index('--regression')+1]
        if case=='solver': assert flag(after), 'period-free test lost valid times on solver exception'
        elif case=='coverage': assert .7<spread<1.4, 'null significance is not calibrated with uneven coverage'
        elif case=='order': assert cold==warm, 'offset depends on unrelated prior cache population'
        else: raise ValueError('unknown regression')

if __name__=='__main__':main()
