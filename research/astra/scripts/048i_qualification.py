"""Relocate qualification to 048i and apply exactly approved amendment 6.

No confirmation seed or run is reachable. Original sources remain unchanged.
"""
import importlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

import importlib.util as _spec
_path = Path(__file__).with_name('048i_trace.py')
_s = _spec.spec_from_file_location('trace048i', _path)
_m = _spec.module_from_spec(_s)
_s.loader.exec_module(_m)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('048i_runtime')
U = D.U
decision = (U.ROOT/'research/astra/decisions/SKY-IDENTITY-EXCLUSION-2026-12-05.md').read_text(encoding='utf-8')
star = int(re.search(r'both TIC (\d+)', decision).group(1))
EXCLUDED = [v for v in U.read(U.ROOT/'data/astra/045/visits.json')
            if int(v['tic']) == star and v['sector'] in (1, 2)
            and v['author'] == 'QLP' and v['available']]
if len(EXCLUDED) != 2:
    raise RuntimeError('Approved exclusion population changed')
PATHS = {v['path'] for v in EXCLUDED}
VISITS = {(int(v['tic']), v['sector']) for v in EXCLUDED}
original_open = D.open_runtime


def open_runtime(campaign):
    runtime = original_open(campaign)
    runtime.visits = [v for v in runtime.visits if v['path'] not in PATHS]
    runtime.listed = {k:v for k,v in runtime.listed.items() if k not in PATHS}
    for key, visits in runtime.by_visit.items():
        runtime.by_visit[key] = [v for v in visits if v['path'] not in PATHS]
    check = runtime.check_file
    def checked(path):
        if path.relative_to(U.ROOT).as_posix() in PATHS:
            raise PermissionError('Amendment 6 input excluded before open')
        return check(path)
    runtime.check_file = checked
    passes = runtime.passes
    runtime.passes = lambda host, sector: passes(host, sector) if runtime.by_visit[host, sector] else []
    return runtime


class Loader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith('048iq_'):
            source = HERE/(fullname.replace('048iq_', '045h_', 1)+'.py')
            if source.exists():
                return importlib.util.spec_from_loader(fullname, self, origin=str(source))
        return None

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        path = Path(module.__spec__.origin)
        text = path.read_text(encoding='utf-8').replace('045h', '048iq')
        # Runtime data stays in 048i, while qualified module names stay distinct.
        text = text.replace('data/astra/048iq', 'data/astra/048i')
        text = text.replace("'048iq_", "'048iq_")
        module.__file__ = str(path)
        # Spawn children through this loader, never the unrelocated helpers.
        text = text.replace("str(HERE/'048iq_qualify.py')", "str(HERE/'048i_qualification.py')")
        text = text.replace("'worker', '--slot'", "'raw-worker', '--slot'")
        if path.name == '045h_qualify.py':
            text = text.replace("HERE/name)", "HERE/name.replace('048iq_', '045h_'))")
        if path.name == '045h_run.py':
            # Resolve only for membership. Hash via the requested helper path,
            # preserving the inner guard's mandatory data-junction boundary.
            anchor = 'if U.digest(resolved) != expected:'
            assert text.count(anchor) == 1
            text = text.replace(anchor,
                'if U.digest(Path(os.path.abspath(os.fsdecode(path)))) != expected:')
        exec(compile(text, str(path), 'exec'), module.__dict__)


def install():
    runtime = types.ModuleType('048iq_runtime')
    runtime.U, runtime.adapter, runtime.open_runtime = U, D.adapter, open_runtime
    sys.modules[runtime.__name__] = runtime
    science = importlib.import_module('048i_science')
    saved = science.saved_background
    def background(runtime):
        rows, cameras = saved(runtime)
        rows = [e for e in rows if not ((int(e['tic']), int(e['sector'])) in VISITS
                and e['product'].split('_')[0] == 'QLP')]
        return rows, cameras
    science.saved_background = background
    sys.modules['048iq_science'] = science
    sys.meta_path.insert(0, Loader())
    receipt = dict(status='applied', files=EXCLUDED,
        recipes=['B', 'K'], signs=['real', 'flip'], stages='all inputs and archived event context',
        other_products_retained=True, seed_accessed=False)
    # Parent owns publication; children must only validate the completed receipt.
    if len(sys.argv) > 1 and sys.argv[1] == 'raw-worker':
        if U.read(U.OUT/'amendment6-exclusions.json') != receipt:
            raise RuntimeError('Parent exclusion receipt differs')
    else:
        U.save('amendment6-exclusions.json', receipt)


def main():
    install()
    mode = sys.argv[1]
    if mode == 'manifest':
        run = importlib.import_module('048iq_run')
        # Include actual loader and repaired science in the conservative superset.
        old = run.sources
        run.sources = lambda: dict(old(), **{p.relative_to(U.ROOT).as_posix():U.digest(p)
            for p in HERE.glob('048i*.py')})
        seal = run.build_seal({})
        for p in (U.ROOT/'research/astra/decisions/SKY-IDENTITY-EXCLUSION-2026-12-05.md',
                  U.ROOT/'research/astra/k-confirmation/APPROVALS.md',
                  U.ROOT/'targets/g1_targets.csv'):
            seal['sha256'][p.relative_to(U.ROOT).as_posix()] = U.digest(p)
        for campaign in ('g2', 'g3'):
            p = U.ROOT/f'data/astra/033/records/choosing-{campaign}.json'
            seal['sha256'][p.relative_to(U.ROOT).as_posix()] = U.digest(p)
        U.save('execution-seal.json', seal)
        print(dict(status=seal['status'], pinned_files=len(seal['sha256']), seed_accessed=False))
    elif mode == 'raw':
        sys.argv = [sys.argv[0], 'job']
        importlib.import_module('048iq_qualify').main()
    elif mode == 'raw-worker':
        sys.argv[1] = 'worker'
        importlib.import_module('048iq_qualify').main()
    elif mode in ('full_identity', 'plants'):
        run = importlib.import_module('048iq_run')
        run.read_guard(U.read(U.OUT/'execution-seal.json'))
        importlib.import_module('048iq_'+mode).main(sys.argv[2])
    elif mode == 'sky':
        run = importlib.import_module('048iq_run')
        run.read_guard(U.read(U.OUT/'execution-seal.json'))
        # Revalidate headers with the unchanged guard, record only the two
        # explicitly authorized refusals. No flux arrays are accessed here.
        importlib.import_module('048iq_sky_check').main()
        result = U.read(U.OUT/'sky-check.json')
        if {f['path'] for f in result['failures']} != PATHS or any(
                f['reason'] != 'FITS sky identity mismatch' for f in result['failures']):
            raise RuntimeError('Sky scan differs from exactly authorized two refusals')
        result.update(status='passed_with_authorized_exclusions', excluded_files=2,
                      retained_files=result['checked']-2)
        U.save('sky-check.json', result)
    elif mode == 'metrics':
        importlib.import_module('048iq_metrics').main()
    elif mode == 'known':
        run = importlib.import_module('048iq_run')
        run.read_guard(U.read(U.OUT/'execution-seal.json'))
        science = importlib.import_module('048i_science')
        runtime = open_runtime('g2')
        baseline, _ = science.saved_background(runtime)
        result = science.Old.known_windows(runtime, baseline)
        U.save('known-windows-qualification.json', result)
        print(dict(windows=len(result['windows']), placebo=result['placebo'],
                   seed_accessed=False))
    else:
        raise RuntimeError('Unknown qualification-only mode')


if __name__ == '__main__':
    main()
