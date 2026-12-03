"""Adversarial synthetic checks and static checks for the 040c wrappers."""
import ast
import importlib
import itertools
from pathlib import Path
import sys

ROOT=Path('D:/second-sun-astra')
SCRIPTS=ROOT/'research/astra/scripts'
sys.path.insert(0,str(SCRIPTS))
M=importlib.import_module('040c_matching')
R=importlib.import_module('040c_rules')
W=importlib.import_module('040c_score')


def main():
    checks=M.checks()+R.checks()
    # Exhaustive small assignment oracle, independently enumerated.
    toy=dict(campaign='toy',tic=0,sector=0,kind='real',center=0.,dur_h=0.,product='a')
    for a in itertools.product((-.12,0.,.08),repeat=3):
        for b in itertools.product((-.06,.07),repeat=2):
            new=[dict(toy,center=t) for t in a]
            old=[dict(toy,center=t) for t in b]
            possibilities=[]
            for assigned in itertools.product(range(-1,len(old)),repeat=len(new)):
                used=[j for j in assigned if j>=0]
                if len(used)!=len(set(used)) or any(j>=0 and not M.compatible(new[i],old[j]) for i,j in enumerate(assigned)):
                    continue
                possibilities.append((len(used),sum(abs(new[i]['center']-old[j]['center']) for i,j in enumerate(assigned) if j>=0)))
            optimum=max(n for n,_ in possibilities)
            assert len(new)-len(M.new_indices(new,old,True))==optimum
    checks.append('108 exhaustive three-versus-two matching graphs')
    e=dict(tic=0,sector=0,kind='real',product='a',primary=True,center=10.,dur_h=3.,depth_ppm=10.,snr=9.,
           gap_dump=True,ramp=True,ecl_overlap=False,c5=False,flags='gap edge',lift_pre=0.,lift_post=0.,p1_off=0.)
    tier=lambda v: '2' if any(v.get(k,False) for k in ('gap_dump','ramp','ecl_overlap','c5','step')) else '1B'
    R.CAT={}
    R.CAP4={0:100.}
    r=R.decision(e,0,{0:e},{},100.,tier)
    assert not r[0] and r[R.CONFIGS.index('cap4 +ramp +gap')]
    assert R.decision(dict(e,kind='flip'),0,{0:dict(e,kind='flip')},{},100.,tier)==r
    assert not any(R.decision(e,0,{0:e},{0:[(9.,11.)]},100.,tier))
    assert not R.decision(dict(e,flags='momentum dump'),0,{0:e},{},100.,tier)[R.CONFIGS.index('cap4 +ramp +gap')]
    assert not R.decision(dict(e,depth_ppm=101.),0,{0:e},{},100.,tier)[R.CONFIGS.index('cap4 +ramp +gap')]
    checks += ['release arm symmetry','known-interval protection','dump protection','cap enforcement']
    class Ephem:
        by={0:[(0.,20.,1.)]}
    R.EPHEM=Ephem()
    R.CAT={0:dict(P=20.,phs=.3,wp=.2,ws=.1)}
    assert R.secondary(dict(e,center=6.))['c5']
    assert not R.secondary(dict(e,center=10.,c5=True,ecl_overlap=True))['c5']
    assert not R.secondary(dict(e,center=10.,c5=True,ecl_overlap=True))['ecl_overlap']
    checks.append('secondary synthetic shifted-phase hold and false-half-phase release')
    # Mutation control: reuse as a supposedly one-to-one implementation fails.
    repeated=[dict(toy,center=.01),dict(toy,center=.02)]
    assert len(M.new_indices(repeated,[toy],False)) != 1
    checks.append('many-to-one mutant rejected by required new count')
    # Execute only extracted pure frozen functions on made-up events. No pipeline
    # module import, real light, or catalogue load takes place in these fixtures.
    import numpy as np
    import pandas as pd
    def pure(path,names,env):
        t=ast.parse(path.read_text(encoding='utf-8'))
        nodes=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in names]
        assert len(nodes)==len(names)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'<frozen synthetic functions>','exec'),env)
    scope=dict(np=np,LOCK_BOX=1.6,LOCK_DEPTH=2.)
    pure(ROOT/'pipeline/stage3_core.py',{'lock_pair','orbit_locked'},scope)
    pure(ROOT/'pipeline/petrova_mask.py',{'veto_events'},scope)
    scope.update(VETO_PSLOW=13.,VETO_NMIN=2,VETO_TOL_H=1.,VETO_DUR_R=2.5,VETO_DEP_R=3.)
    for arm in ('real','flip'):
        rows=[dict(tic=0,kind=arm,sector=s,center=100.+20*s,dur_h=8.,depth_ppm=1000.,tier='1B',
                   p1_P=20.,p1_T0=0.,p1_off=0.) for s in (0,1)]
        before=pd.DataFrame(rows)
        after=before.copy()
        after.loc[0,'depth_ppm']=4000.
        reduced=before.iloc[:1]
        assert not scope['orbit_locked'](reduced,{0:[20.]})[0]
        assert scope['orbit_locked'](before,{0:[20.]})[0]
        assert not scope['orbit_locked'](after,{0:[20.]})[0]
        assert not scope['veto_events'](reduced)[0]
        assert scope['veto_events'](before)[0]
        assert not scope['veto_events'](after)[0]
        # Legacy prior removes the newly strengthened event; full prior does not.
        old_prior=not scope['orbit_locked'](reduced,{0:[20.]})[0]
        full_prior=not scope['orbit_locked'](before,{0:[20.]})[0]
        recovered=not scope['orbit_locked'](after,{0:[20.]})[0]
        assert not (recovered and not old_prior) and (recovered and not full_prior)
    checks.append('actual frozen orbit and phase vetoes reproduce context imbalance on both arms')
    pure(ROOT/'pipeline/petrova_mask.py',{'windows'},scope)
    scope['PADF']=1.5
    catalogue=dict(P=20.,T0=0.,wp=.2,ws=.1,phs=.3,eT0=0.,eP=0.)
    inside,used=scope['windows'](np.array([0.,6.,10.,26.]),catalogue)
    assert used and inside.tolist()==[True,True,False,True]
    checks.append('actual frozen mask already uses the measured secondary phase')
    # Compile the transformed D2 scorer without data, imports or execution.
    text=(SCRIPTS/'040c_d2_score.py').read_text(encoding='utf-8')
    tree=ast.parse(text)
    body=next(n.body for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    start=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='text')
    stop=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='ns')
    env=dict(SCRIPTS=SCRIPTS,W=W)
    exec(compile(ast.Module(body=body[start:stop],type_ignores=[]),'<D2 source adaptation check>','exec'),env)
    ast.parse(env['text'])
    assert "full_before = tiers(context[own | near])" in env['text']
    assert "before = tiers(context[(own & in_sector) | near])" in env['text']
    assert "phase == 'choosing'" in env['text']
    checks.append('D2 transformation anchors and context branches compile')
    gen=ast.parse((SCRIPTS/'040c_generate.py').read_text(encoding='utf-8'))
    body=next(n.body for n in gen.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    start=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='text')
    stop=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='ns')
    env=dict(SCRIPTS=SCRIPTS,W=W)
    exec(compile(ast.Module(body=body[start:stop],type_ignores=[]),'<choosing generator adaptation>','exec'),env)
    ast.parse(env['text'])
    assert "phase == 'choosing'" in env['text'] and "chosen = {'threshold':6.}" in env['text']
    assert '033_draws' not in env['text']
    checks.append('existing-draw generator transformation compiles without a draw generator')
    files=list(SCRIPTS.glob('040c_*.py'))
    for path in files:
        ast.parse(path.read_text(encoding='utf-8'))
    print('PASS:',len(checks),'synthetic/static check groups;',len(files),'scripts parsed')
    for c in checks:
        print(c)


if __name__=='__main__':
    main()
