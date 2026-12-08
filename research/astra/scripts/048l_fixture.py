"""Synthetic services for the real CLI/orchestrator, never production authority.

The unchanged driver plans all 4400 slots, workers use the unchanged transaction
and partitioning code, and collect/inference/decision use their real functions.
Only light generation, radius catalogues and runtime data are made up.
"""
import importlib
import json
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
P = importlib.import_module('048l_preflight')
REF = 'a'*40
SEED = b'SYNTHETIC-K-CLI-REHEARSAL-ONLY!!!'


def guard(output):
    """Refuse every real data open and every write outside this scratch child."""
    importlib.import_module('048l2_scratch_guard').install(output,P.ROOT/'data')
    import secrets
    def refused(*args, **kwargs):
        raise PermissionError('Rehearsal real seed generator refused')
    secrets.token_bytes = refused


def authority(args, output):
    path = P.member(P.ROOT, args.execution_seal)
    if path.resolve() != (output/'fixture-seal.json').resolve():
        raise PermissionError('Rehearsal requires its own fixture seal')
    root = output/'inputs'
    seal = P.read(path)
    if seal.get('synthetic_only') is not True:
        raise PermissionError('Rehearsal requires synthetic-only authority')
    for name in seal['sources']:
        if (root/name).read_bytes() != (P.ROOT/name).read_bytes():
            raise RuntimeError('Fixture source differs from executing source')
    def git(*parts):
        if parts == ('merge-base', '--is-ancestor', REF, 'main'):
            return b''
        if parts[0] == 'show' and parts[1].startswith(REF+':'):
            return (output/'objects'/parts[1][41:]).read_bytes()
        raise RuntimeError('Wrong merge SHA in fixture Git authority')
    def lock(ref):
        # Real original verifier against an explicitly miniature package/store.
        V = importlib.import_module('045_verify')
        V.ROOT, V.OUT = root, root/'data/astra/045'
        original = V.subprocess.run
        def run(command, **kwargs):
            if command[0] != 'git':
                raise RuntimeError('Fixture lock unexpected subprocess')
            return types.SimpleNamespace(stdout=git(*command[1:]))
        V.subprocess.run = run
        try:
            V.verify(ref)
        finally:
            V.subprocess.run = original
    return P.authority(path, args.seal_sha256, args.merged_ref,
                       root=root, git_read=git, lock_verify=lock, rehearsal=True)


def install(output):
    U = importlib.import_module('045c_common')
    U.ROOT, U.OUT = output/'inputs', output
    D = types.ModuleType('045h_runtime')
    D.U = U
    sys.modules[D.__name__] = D
    Run = importlib.import_module('045h_run')
    # Change the provider at exactly the original seed call site, keeping the
    # real journal creation, identity and deterministic plan code unchanged.
    import inspect
    text = inspect.getsource(Run.seed_and_plan)
    anchor = 'seed = secrets.token_bytes(32)'
    assert text.count(anchor) == 1
    def fixed(size):
        if size != 32:
            raise ValueError('Unexpected synthetic seed length')
        return (SEED+b'0'*32)[:32]
    Run.fixture_seed_bytes = fixed
    exec(compile(text.replace(anchor, 'seed = fixture_seed_bytes(32)'),
                 str(HERE/'045h_run.py'), 'exec'), Run.__dict__)

    class Runtime:
        def __init__(self, campaign):
            self.campaign = campaign
            self.hosts = [h for h in U.read(U.ROOT/'data/astra/045/hosts.json')
                          if h['campaign'] == campaign]
            self.visits = [v for v in U.read(U.ROOT/'data/astra/045/visits.json')
                           if v['campaign'] == campaign]
            self.by_visit = {(int(h['tic']), 1): [] for h in self.hosts}
    D.open_runtime = Runtime
    S = types.ModuleType('045h_science')
    class Scorer:
        def __init__(self, runtime):
            pass
        def frame(self, events):
            return events
        def rank(self, events):
            return events
    S.Scorer = Scorer
    def generated(runtime, dest, star, sector):
        # Pause once in one owned worker, allowing a genuine interrupted task.
        if (output/'kill-request.json').exists() and not (output/'kill-reached.json').exists():
            if (star, sector) == sorted(runtime.by_visit)[0] and runtime.campaign == 'g2':
                U.save('kill-reached.json', dict(pid=os.getpid(), stage='producer', dest=dest))
                import time
                time.sleep(45)
        U.save(dest+'/synthetic-light.json', dict(synthetic=True, cadences=32))
        return [], [dest+'/synthetic-light.json']
    S.generated = generated
    def materialize(runtime, attempt, baseline, cameras):
        return dict(attempt, changed=[1], observed=True, depth_ppm=4000.,
                    parent_depth_ppm=4000., duration_h=10.)
    S.materialize = materialize
    def replay(runtime, baseline, record, dest):
        caught = dict(B=False, K=False)
        journals = {a:{k:dict(historical=[], full=[], unresolved=[])
                       for k in ('B', 'K')} for a in ('real', 'flip')}
        ledger = dict(changes=[], after={k:dict(real=0, flip=0) for k in ('B','K')})
        row = dict(record, real=caught, flip=caught, real_attributed=caught,
                   flip_attributed=caught, journals=journals,
                   neighbour_alarms={a:ledger for a in ('real', 'flip')})
        U.save(dest+'/outcome.json', row)
        return row, [dest+'/outcome.json']
    S.replay = replay
    S.equal = lambda x,y: x == y
    S.known_windows = lambda runtime, baseline: dict(synthetic=True, windows=[])
    sys.modules[S.__name__] = S
    Results = importlib.import_module('045h_results')
    Results.radius_provenance = lambda runtime, scorer: {
        int(h['tic']):dict(cap_ppm=None, pattern='synthetic') for h in runtime.hosts}
    Results.family_map = lambda runtime, events: {
        (runtime.campaign, star, sector, 'SPOC'): 'SPOC' for star, sector in runtime.by_visit}
    # Real annotate, alarm_report, collect, inference and decision remain intact.
    return Run
