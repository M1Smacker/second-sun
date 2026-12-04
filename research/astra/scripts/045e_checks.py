"""Made-up amendment-2 witnesses, red mutations and actual kill/resume."""
import ast
import importlib
import inspect
from pathlib import Path
import sys
import textwrap
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045e_runtime')
U = D.U


def amendment_checks():
    D.adapter().physical_guard()
    import numpy as np
    import pandas as pd
    Science = importlib.import_module('045e_science')
    # Execute the exact frozen function, without importing the live pipeline.
    tree = ast.parse((U.ROOT/'pipeline/stage3_core.py').read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'common_moment_n')
    ns = dict(np=np, COMMON_D=.1)
    exec(compile(ast.Module(body=[node], type_ignores=[]), '<frozen common function>', 'exec'), ns)
    C = SimpleNamespace(common_moment_n=ns['common_moment_n'])
    scorer = object.__new__(Science.Scorer)
    scorer.runtime = SimpleNamespace(C=C, campaign='madeup')
    scorer.pd, scorer.explained = pd, []
    def rank(frame):
        frame = frame.copy()
        frame['common_n'] = C.common_moment_n(frame)
        frame['common'] = frame.common_n >= 1
        frame['tier'] = ['2' if c else '1B' for c in frame.common]
        frame['accepted'] = [dict(B=not c, K=not c) for c in frame.common]
        return frame.to_dict('records')
    scorer.rank = rank
    event = dict(raw_id='neighbour', tic=-2, sector=1, camera=1, kind='flip',
                 primary=True, center=0., snr=8.)
    plant = dict(event, raw_id='plant', tic=-1, kind='real', center=.09)
    full = rank(pd.DataFrame([event]))
    scorer.identity_check(full, full, pd.DataFrame([event]),
                          dict(star=-1, trial=-1, observed=[], changed=[]), 'real')
    frame = pd.DataFrame([event, plant])
    after = rank(frame)
    record = dict(star=-1, trial=-1, observed=[(.09, .2)], changed=[1])
    scorer.identity_check(full, after, frame, record, 'real')
    assert len(scorer.explained) == 1
    assert all(scorer.explained[0]['acceptance'][r] == dict(before=True, after=False) for r in ('B', 'K'))
    negatives = 0
    def refused(f, a, frm):
        nonlocal negatives
        try:
            scorer.identity_check(f, a, frm, record, 'real')
        except RuntimeError:
            negatives += 1
            return
        raise AssertionError('Unexplained difference accepted')
    # No common change may excuse a changed measured input.
    altered = [dict(e, snr=9.) if e['raw_id'] == 'neighbour' else e for e in after]
    refused(full, altered, pd.DataFrame([dict(event, snr=9.), plant]))
    refused(full, [e for e in after if e['raw_id'] == 'plant'], pd.DataFrame([plant]))
    # A removed host event changes the neighbour count but has no after
    # witness, so it must stop under the literal amendment.
    removed_full = rank(frame)
    bare = pd.DataFrame([event])
    removed_after = rank(bare)
    refused(removed_full, removed_after, bare)
    # Same time in a different camera, or exactly 0.1 d away, never enters
    # the common window. Verify the existing function's strict inequality.
    for wrong in (dict(plant, camera=2), dict(plant, center=.1)):
        assert list(C.common_moment_n(pd.DataFrame([event, wrong]))) == [0, 0]
    # Deliberately remove the actual no-witness refusal. The removal fixture
    # above must become an erroneous pass, so its original assertion is red.
    source = textwrap.dedent(inspect.getsource(Science.Scorer.identity_check))
    source = source.replace("raise RuntimeError('Unexplained untouched difference: no planted-event common-window witness')", 'pass')
    scope = dict(Science.__dict__)
    exec(compile(source, '<deliberate missing common witness mutation>', 'exec'), scope)
    mutant = scope['identity_check']
    mutant(scorer, removed_full, removed_after, bare, record, 'real')
    mutation_red = True
    U.save('amendment-checks.json', dict(status='passed', positive_explained=1,
        negative_refusals=negatives, strict_boundary_and_camera=True,
        removed_event_without_after_witness_refused=True, actual_guard_mutation_red=mutation_red,
        identical_no_plant_fixture_passed=True, zero_injection_exception=False, seed_accessed=False))
    print(dict(amendment_checks='passed', negative_refusals=negatives, mutation_red=mutation_red))


if __name__ == '__main__':
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use -I -B')
    if '--amendment-only' in sys.argv:
        amendment_checks()
    else:
        source = (U.SCRIPTS/'045d_checks.py').read_text(encoding='utf-8').replace("'045d_runtime'", "'045e_runtime'")
        exec(compile(source, '<045e inherited checks>', 'exec'), dict(__name__='__main__', __file__=__file__))
        if '--resume-child' not in sys.argv:
            amendment_checks()
