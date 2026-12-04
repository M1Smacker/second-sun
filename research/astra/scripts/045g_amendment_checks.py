"""Three-count causal fixtures with a mutation of the executed host guard."""
import ast
import copy
import importlib
import inspect
from pathlib import Path
import sys
import textwrap
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045g_runtime')
U = D.U


def main():
    D.adapter().physical_guard()
    import numpy as np
    import pandas as pd
    Science = importlib.import_module('045g_science')
    # Use the original source's functions without importing pipeline entry points.
    def extracted(path, names, namespace):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
        assert len(nodes) == len(names)
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)
        return namespace
    C = SimpleNamespace(COMMON_D=.1, BURST_MIN=3, tier_of=lambda row: '2' if row['burst'] else '1B')
    cn = extracted(U.ROOT/'pipeline/stage3_core.py', ['common_moment_n'], dict(np=np, COMMON_D=.1))
    C.common_moment_n = cn['common_moment_n']
    rn = extracted(U.ROOT/'pipeline/stage3_report.py', ['merge_sap'],
                   dict(np=np, pd=pd, C=C, SAP_BURST_D=.1, SAP_BURST_N=3))
    R = SimpleNamespace(merge_sap=rn['merge_sap'], SAP_BURST_D=.1)
    sn = extracted(U.ROOT/'pipeline/stage2_search.py', ['burst_n'],
                   dict(np=np, S={'burst':{}}, BURST_D=.1))
    # The scorer accesses S2.S and the frozen function accesses that same dict.
    S2 = SimpleNamespace(S=sn['S'], burst_n=sn['burst_n'])
    runtime = SimpleNamespace(C=C, R=R, S2=S2, campaign='madeup')
    scorer = object.__new__(Science.Scorer)
    scorer.runtime, scorer.pd, scorer.explained = runtime, pd, []
    def rank(frame):
        frame = frame.copy()
        frame['primary'] = frame['product'] == frame['best']
        frame = R.merge_sap(frame)
        frame['common_n'], frame['common'] = 0, False
        mask = frame.primary
        frame.loc[mask, 'common_n'] = C.common_moment_n(frame[mask])
        frame['common'] = frame.common_n >= 1
        frame['tier'] = ['2' if c else '1B' for c in frame.common]
        frame['accepted'] = [dict(B=not c, K=not c) for c in frame.common]
        return frame.to_dict('records')
    scorer.rank = rank
    event = dict(raw_id='neighbour', tic=-2, sector=1, camera=1, kind='real',
        primary=True, center=0., snr=8., dur_h=3., product='SPOC-SAP', best='SPOC',
        burst_n=0, burst=False, tier='1B')
    plant = dict(event, raw_id='plant', tic=-1, kind='flip', center=.09)
    record = dict(star=-1, trial=-1, changed=[1])
    bare, pair = pd.DataFrame([event]), pd.DataFrame([event, plant])
    old, new = rank(bare), rank(pair)
    scorer.identity_check(old, old, bare, record, 'real')
    scorer.identity_check(old, new, pair, record, 'real')
    scorer.identity_check(new, old, bare, record, 'flip')
    assert len(scorer.explained) == 2
    assert scorer.explained[0]['changed_counts'] == ['common_n', 'sap_burst_n']
    refused = []
    def reject(before, after, frame, label):
        try:
            scorer.identity_check(before, after, frame, record, 'real')
        except RuntimeError:
            refused.append(label)
            return
        raise AssertionError('Accepted invalid fixture: '+label)
    bad = pair.copy(); bad.loc[0,'snr'] = 9
    reject(old, rank(bad), bad, 'non_count_input')
    reject(new, [new[-1]], pd.DataFrame([plant]), 'membership')
    for field in ('common_n', 'sap_burst_n', 'burst_n'):
        corrupt = copy.deepcopy(new); corrupt[0][field] = 99
        reject(old, corrupt, pair, 'invalid_'+field)
    # Foreign host is added to the supplied pool without an untouched record
    # change. Restoration reproduces the neighbour, so only causal guard catches it.
    foreign = dict(plant, tic=-3, raw_id='foreign')
    foreign_frame = pd.DataFrame([event, foreign])
    foreign_new = rank(foreign_frame)
    # Include its unchanged record in the before state, but outside the pool
    # through primary=False and product with no SAP suffix. Its own record
    # would otherwise cause a separate input mismatch before the tested event.
    foreign_old = dict(foreign_new[1])
    before = [old[0], foreign_old]
    # It contributes in both states as written; remove it from the before
    # common pool through a distant centre, then the neighbour is checked first.
    before[1] = dict(foreign_old, center=.5)
    reject(before, foreign_new, foreign_frame, 'foreign_host')
    original_method = Science.Scorer.identity_check
    source = textwrap.dedent(inspect.getsource(original_method))
    assert source.count('changed_hosts != {star}') == 1
    mutated = source.replace('changed_hosts != {star}', 'False')
    ns = dict(Science.__dict__)
    exec(compile(mutated, '<mutated executed causal guard>', 'exec'), ns)
    scorer.identity_check = ns['identity_check'].__get__(scorer, Science.Scorer)
    # Missing the foreign record from old/new indexes isolates the guard.
    # SAP/common pools are supplied with the foreign record, so patching the
    # host guard alone accepts its neighbor before rejecting its own changed row.
    red = False
    try:
        scorer.identity_check(before, foreign_new, foreign_frame, record, 'real')
    except RuntimeError:
        red = any(e['witnesses']['common_n']['after_hosts'] == [-3]
                  for e in scorer.explained if 'common_n' in e['witnesses'])
    assert red, 'Mutation did not change executed acceptance'
    for delta in (.1, -.1):
        boundary = pd.DataFrame([event, dict(plant, center=delta)])
        assert rank(boundary)[0]['common_n'] == rank(boundary)[0]['sap_burst_n'] == 0
    U.save('amendment-checks.json', dict(status='passed', added_removed=2,
        count_fields=['common_n','sap_burst_n','burst_n'], negative_refusals=refused,
        executed_host_guard_mutation_red=red, strict_boundary=True, seed_accessed=False))
    print(dict(amendment_checks='passed', refusals=len(refused), mutation_red=red))

if __name__ == '__main__':
    main()
