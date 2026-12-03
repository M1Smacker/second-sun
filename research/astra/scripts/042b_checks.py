"""Synthetic regression runner. No pipeline imports or light-curve reads.

Run before building candidates (baseline), then with candidates (verify).
Only top-level definitions and literal constants are extracted from sources.
"""
import ast
import contextlib
import hashlib
import inspect
import io
import json
from pathlib import Path
import sys
import types
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'research/astra/petrova-next'
OUT = ROOT / 'data/astra/042b'
SOURCE = BASE / 'donnie-sources/011-regression'


def module(text, name, extra=None):
    scope = dict(np=np, pd=pd, pathlib=__import__('pathlib'),
                 V=types.SimpleNamespace(ON=set()), __name__=name)
    scope.update(extra or {})
    nodes = []
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if name == 'core' and node.name != 'Ephem':
                continue
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            try:
                ast.literal_eval(node.value)
                nodes.append(node)
            except (ValueError, TypeError):
                # Arithmetic numeric constants, never calls or path expressions.
                if all(isinstance(n, (ast.Expression, ast.BinOp, ast.UnaryOp,
                       ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div,
                       ast.USub, ast.Load, ast.Tuple)) for n in ast.walk(node.value)):
                    nodes.append(node)
    result = types.ModuleType(name)
    result.__dict__.update(scope)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), name, 'exec'), result.__dict__)
    return result


def load(folder):
    p = module((folder/'petrova_mask.py').read_text(encoding='utf-8'), 'petrova_mask')
    d = module((folder/'detect_v2.py').read_text(encoding='utf-8'), 'detect_v2')
    s = module((folder/'stage2_search.py').read_text(encoding='utf-8'), 'stage2_search',
               {k:v for k,v in vars(d).items() if not k.startswith('__')})
    return p,d,s


def tests():
    scope = dict(np=np, pd=pd, inspect=inspect, json=json)
    tree = ast.parse((SOURCE/'regression_suite.py').read_text(encoding='utf-8'))
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)
             and n.name not in ('load','loaded','run','stamp')]
    exec(compile(ast.Module(body=funcs, type_ignores=[]), 'supplied_tests', 'exec'), scope)
    return scope


def phase_contract(folder):
    c = module((folder/'stage3_core.py').read_text(encoding='utf-8'), 'core')
    p = module((folder/'petrova_mask.py').read_text(encoding='utf-8'), 'mask')
    shared = 'catalogue' in inspect.signature(c.Ephem).parameters
    for period in (5.,10.,14.,20.,30.,50.):
        for phase in (.3,.99):
            # Deliberately different target clock: passing only phase must fail.
            tg = pd.DataFrame([dict(tic=1,bjd0=57101.,p_bin_d=period*1.01,tic_radius_rsun=np.nan)])
            cat = {1:dict(P=period,T0=100.,wp=.002*period,ws=.003*period,
                          phs=phase,eT0=0.,eP=0.)}
            ep = c.Ephem(tg, {1:(.002,.003)}, **({'catalogue':cat} if shared else {}))
            for cycle in (-2,0,3):
                center=100.+(cycle+phase)*period
                assert p.windows(np.array([center]),cat[1])[0][0]
                assert np.isclose(ep.dist(1,center),0.,atol=1e-10)
                assert ep.overlap(1,center,0.)
    return 36


def dump_contract(folder):
    p,d,s = load(folder)
    rb=np.array([4200.]); corr=599.2/86400.
    dumps=rb
    if hasattr(s,'translate_dump_times'):
        dumps,n=s.translate_dump_times(rb,np.zeros(1),np.array([4199.5,4200.5])+corr,np.full(2,corr))
        assert n==0
    flags=[bool(d.veto([dict(center=t)],np.array([]),dumps,[],flip_action='flag')[0][0]['flags'])
           for t in (4199.5+150/86400,4200.25+150/86400)]
    assert flags==[False,True]
    return 2


def attempt(fun):
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            fun()
            return True
        except AssertionError:
            return False


def main(mode):
    OUT.mkdir(parents=True,exist_ok=True)
    print('ROOT',ROOT,'OUTPUT',OUT,'synthetic definitions only')
    suite=tests()
    names={'bug1':['cycle'],'bug2':['cap','cap_guards'],'bug3':['p1'],
           'bug4':['kernel','plain_events','cached_events']}
    frozen=ROOT/'pipeline'
    receipt={}
    for tag, cases in names.items():
        receipt[tag]=[attempt(lambda f=f:suite[f](*load(frozen))) for f in cases]
    receipt['fix113']=[attempt(lambda:dump_contract(frozen))]
    receipt['fix114']=[attempt(lambda:phase_contract(frozen))]
    assert not any(any(x) for x in receipt.values()), receipt
    (OUT/'baseline-red.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    if mode=='baseline':
        print('Expected baseline failures:',sum(map(len,receipt.values())))
        return
    results={}
    for tag,cases in names.items():
        folder=BASE/'candidates'/tag
        green=[attempt(lambda f=f:suite[f](*load(folder))) for f in cases]
        mutant=[attempt(lambda f=f:suite[f](*load(BASE/'mutants'/tag))) for f in cases]
        assert all(green) and not any(mutant), (tag,green,mutant)
        results[tag]=dict(green=green,mutant=mutant)
    for tag,fun in [('fix113',dump_contract),('fix114',phase_contract)]:
        green=attempt(lambda:fun(BASE/'candidates'/tag))
        mutant=attempt(lambda:fun(BASE/'mutants'/tag))
        assert green and not mutant,(tag,green,mutant)
        results[tag]=dict(green=green,mutant=mutant)
    bundle=BASE/'candidates/bundle'
    for cases in names.values():
        for f in cases:
            assert attempt(lambda f=f:suite[f](*load(bundle))),f
    assert attempt(lambda:dump_contract(bundle))
    assert attempt(lambda:phase_contract(bundle))
    results['bundle']=dict(green=True)
    (OUT/'synthetic-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('9 candidate checks green; 9 mutation checks red; 9 bundle checks green')


if __name__=='__main__':
    main(sys.argv[1])
