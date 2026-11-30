"""T170 synthetic-only reproduction and causal decomposition. No pipeline imports.

Run with the project venv, -I -B, and --seeds 30. All output is under 039.
The generator preserves T169's random draw order for a comparable experiment;
the regression and depth measurement are independently implemented below.
"""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'):
    os.environ[key] = '2'
import argparse
import ast
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from scipy.linalg import solve

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/039'
SOURCE = ROOT / 'research/stage3/t169/pixel_light.py'


def make_star(seed, shared=True, noise=True, wings=True):
    rng = np.random.default_rng(seed)
    t = 1500 + np.arange(0, 25, 1/48)
    t = t[(t < 1511.5) | (t > 1513)]
    yy, xx = np.indices((35, 35))
    sky = 20 + 60*rng.random((35, 35))
    for _ in range(30):
        y, x, amplitude = rng.uniform(0, 35), rng.uniform(0, 35), 10**rng.uniform(2, 3.6)
        sky += amplitude*np.exp(-((yy-y)**2+(xx-x)**2)/1.62)
    profile = np.exp(-((yy-17)**2+(xx-17)**2)/1.62)
    profile /= profile.sum()
    cube = np.broadcast_to(sky+6000*profile, (len(t), 35, 35)).copy()
    if shared:
        for k in range(3):
            slow = np.convolve(rng.standard_normal(len(t)+48), np.ones(24)/np.sqrt(24), 'same')[:len(t)]
            loading = 1 + .6*(np.cos(k)*(xx-17)+np.sin(k)*(yy-17))/17 + .2*rng.standard_normal((35,35))
            cube *= 1 + .0015*slow[:,None,None]*loading
    random_noise = rng.standard_normal(cube.shape) if noise else np.zeros_like(cube)
    if not wings:
        profile[(np.abs(xx-17)>1) | (np.abs(yy-17)>1)] = 0
    shape = np.clip(((13/24)/2-np.abs(t-1518))/(.1*13/24), 0, 1)
    def planted(sign):
        raw = cube - sign*.004*6000*shape[:,None,None]*profile
        return raw + random_noise*np.sqrt(np.maximum(raw, 1)/900)
    return t, planted


def fit(t, cube, lam=.1, bg=True, predictor='near', fixed=None, leak=False):
    n = len(t)
    flat = cube.reshape(n, -1)
    if bg:
        darkest = np.argsort(np.median(flat, axis=0))[:100]
        flat = flat - np.median(flat[:,darkest], axis=1)[:,None]
    med = np.median(flat, axis=0)
    yy, xx = np.indices((35,35))
    days = np.floor(t-t.min()).astype(int)
    direct = np.zeros(n)
    offset = np.zeros(n)
    meanpart = np.zeros(n)
    slopepart = np.zeros(n)
    choices = []
    for y in range(16,19):
        for x in range(16,19):
            j = y*35+x
            eligible = np.flatnonzero((med>0) & ~((np.abs(yy.ravel()-y)<=5)&(np.abs(xx.ravel()-x)<=5)))
            selected = eligible[np.argsort(np.abs(med[eligible]-med[j]), kind='stable')[:256]]
            if predictor == 'index':
                selected = eligible[:256]
            if fixed is not None:
                selected = fixed['choices'][len(choices)]
            choices.append(selected)
            scale = med[selected] if fixed is None else fixed['med'][selected]
            design = flat[:,selected]/scale-1
            target = flat[:,j]
            direct += target
            offset += med[j]
            for day in np.unique(days):
                test = days == day
                train = np.ones(n, bool) if leak else ((t<t[test].min()-1)|(t>t[test].max()+1))
                assert train.sum() >= 300
                xm = design[train].mean(axis=0)
                ym = target[train].mean()
                z = design[train]-xm
                # Raw target units avoid target-median scaling; algebraically equivalent.
                coef = solve(z.T@z+lam*np.eye(256), z.T@(target[train]-ym), assume_a='pos')
                meanpart[test] += ym
                slopepart[test] += (design[test]-xm)@coef
    output = direct + offset - meanpart - slopepart
    return dict(output=output, plain=direct, offset=offset, means=meanpart,
                slopes=slopepart, med=med, choices=np.array(choices))


def measure(t, original, planted, protected=False):
    distance = np.abs(t-1518)-13/48
    inside = distance<=0
    nearby = (distance>.5)&(distance<=2)
    if protected:
        days = np.floor(t-t.min()).astype(int)
        for day in np.unique(days):
            test = days==day
            train = (t<t[test].min()-1)|(t>t[test].max()+1)
            if np.any(train & inside):
                nearby[test] = False
    assert inside.sum()>=5 and nearby.sum()>=20
    def contrast(a):
        return float(a[inside].mean()-a[nearby].mean())
    denominator = contrast(original['plain']-planted['plain'])
    values = {key:contrast(original[key]-planted[key])/denominator
              for key in ('output','plain','offset','means','slopes')}
    values['near_frames'] = int(nearby.sum())
    # Same training means in both arms: a diagnostic ablation, not a production fix.
    values['fixed_training_mean'] = values['output']+values['means']
    return values


def copied_reference():
    # Only these pure functions are compiled, never the module or its command line.
    tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {'background','pixel_light','kept_share'}]
    assert len(nodes)==3
    from scipy.linalg import cho_factor, cho_solve
    scope = dict(np=np, cho_factor=cho_factor, cho_solve=cho_solve, PRED=256, GUARD=1., MIN_TRAIN=300)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), 'exec'), scope)
    return scope


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--seeds',type=int,default=30)
    parser.add_argument('--ablations',action='store_true')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    print('ROOT', ROOT, 'OUTPUT', OUT, flush=True)
    start=time.monotonic()
    records=[]
    modes = ['baseline'] if not args.ablations else ['no_background','no_shared','no_wings','fixed_medians_choices','index_predictors','ridge_001','ridge_10','no_photon_noise','leak']
    ref=copied_reference()
    for seed in range(1,args.seeds+1):
        for mode in modes:
            t,maker=make_star(seed,shared=mode!='no_shared',noise=mode!='no_photon_noise',wings=mode!='no_wings')
            kw=dict(bg=mode!='no_background', predictor='index' if mode=='index_predictors' else 'near',
                    lam=.001 if mode=='ridge_001' else 10 if mode=='ridge_10' else .1,leak=mode=='leak')
            zero=fit(t,maker(0),**kw)
            if mode=='fixed_medians_choices':
                kw['fixed']=zero
            for sign in (1,-1):
                injected=fit(t,maker(sign),**kw)
                result=dict(seed=seed,mode=mode,sign=sign,**measure(t,zero,injected))
                result['protected']=measure(t,zero,injected,True)['output']
                result['choices_changed']=int(np.sum(zero['choices']!=injected['choices']))
                if mode=='baseline' and seed==1:
                    a,p=ref['pixel_light'](t,maker(0),17,17,.1)
                    b,q=ref['pixel_light'](t,maker(sign),17,17,.1)
                    result['reference_share']=ref['kept_share'](t,a,b,p,q,1518,13)
                    result['max_reference_error']=float(np.max(np.abs(a-zero['output'])))
                    assert np.allclose(a,zero['output'],atol=1e-8,rtol=0)
                    assert abs(result['reference_share']-result['output'])<1e-9
                assert abs(result['output']-(1+result['offset']-result['means']-result['slopes']))<1e-9
                records.append(result)
        print('seed completed',seed,flush=True)
    name='ablations' if args.ablations else 'baseline'
    payload=dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),seconds=time.monotonic()-start,rows=records)
    (OUT/(name+'.json')).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    for mode in modes:
        for sign in (1,-1):
            rows=[r for r in records if r['mode']==mode and r['sign']==sign]
            print(mode,sign,{key:np.quantile([r[key] for r in rows],[0,.5,1]).tolist() for key in ('output','protected','means','slopes')},flush=True)
    print('COMPLETE seconds',payload['seconds'],flush=True)


if __name__=='__main__':
    main()
