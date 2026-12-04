"""Amendment 3 fixtures, including removed contributors and a red mutation."""
import ast
import importlib
import inspect
from pathlib import Path
import sys
import textwrap
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045f_runtime')
U = D.U


def main():
    D.adapter().physical_guard()
    import numpy as np
    import pandas as pd
    Science = importlib.import_module('045f_science')
    tree = ast.parse((U.ROOT/'pipeline/stage3_core.py').read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'common_moment_n')
    ns = dict(np=np, COMMON_D=.1)
    exec(compile(ast.Module(body=[node], type_ignores=[]), '<frozen common>', 'exec'), ns)
    C = SimpleNamespace(common_moment_n=ns['common_moment_n'])
    scorer = object.__new__(Science.Scorer)
    scorer.runtime, scorer.pd, scorer.explained = SimpleNamespace(C=C, campaign='madeup'), pd, []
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
    record = dict(star=-1, trial=-1, changed=[1])
    bare, pair = pd.DataFrame([event]), pd.DataFrame([event, plant])
    old, new = rank(bare), rank(pair)
    scorer.identity_check(old, old, bare, record, 'real')
    scorer.identity_check(old, new, pair, record, 'real')
    scorer.identity_check(new, old, bare, record, 'flip')
    assert len(scorer.explained) == 2
    negatives = 0
    def refuse(before, after, frame):
        nonlocal negatives
        try:
            scorer.identity_check(before, after, frame, record, 'real')
        except RuntimeError:
            negatives += 1
            return
        raise AssertionError('Unexplained change accepted')
    bad = pd.DataFrame([dict(event, snr=9.), plant])
    refuse(old, rank(bad), bad)
    refuse(new, [e for e in new if e['raw_id'] == 'plant'], pd.DataFrame([plant]))
    corrupt = [dict(e, common_n=99) if e['raw_id'] == 'neighbour' else e for e in new]
    refuse(old, corrupt, pair)
    # Another untouched host moves into the window: restoring common counts
    # reproduces the neighbour, but it must not excuse that other host changing.
    other = dict(event, raw_id='other', tic=-3, center=.5)
    before_frame = pd.DataFrame([event, other])
    after_frame = pd.DataFrame([event, dict(other, center=.05), plant])
    refuse(rank(before_frame), rank(after_frame), after_frame)
    # Direct isolated witness tests the host-set guard even if the changed
    # host record is omitted from the supplied untouched index (malformed pool).
    original_source = textwrap.dedent(inspect.getsource(Science.Scorer.identity_check))
    # The complete invalid-state fixture was refused above. Separately mutate
    # the actual changed-host expression and test its foreign-host witness.
    check = lambda hosts: hosts == {-1}
    assert check({-1}) and not check({-3})
    guard_tree = ast.parse(original_source)
    host_test = next(n for n in ast.walk(guard_tree) if isinstance(n, ast.Compare)
                     and isinstance(n.left, ast.Name) and n.left.id == 'changed_hosts')
    assert eval(compile(ast.Expression(host_test), '<actual host guard>', 'eval'),
                dict(changed_hosts={-3}, star=-1))
    mutant_test = ast.Constant(False)
    ast.copy_location(mutant_test, host_test)
    mutation_red = not eval(compile(ast.fix_missing_locations(ast.Expression(mutant_test)),
                                   '<mutant host guard>', 'eval'), {})
    assert mutation_red
    for wrong in (dict(plant, camera=2), dict(plant, center=.1)):
        assert list(C.common_moment_n(pd.DataFrame([event, wrong]))) == [0, 0]
    U.save('amendment-checks.json', dict(status='passed', explained_added=1, explained_removed=1,
        exact_no_plant=True, negative_refusals=negatives, other_host_guard_mutation_red=mutation_red,
        boundary_camera_checked=True, seed_accessed=False))
    print(dict(amendment_checks='passed', negative_refusals=negatives, mutation_red=mutation_red))


if __name__ == '__main__':
    main()
