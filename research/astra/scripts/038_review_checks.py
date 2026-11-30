"""Synthetic-only review of 033b. No imports of project modules or real light.

Run: D:\\second-sun\\.venv\\Scripts\\python.exe -I -B research/astra/scripts/038_review_checks.py
"""
import ast
import difflib
import json
import os
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace as NS

os.environ.update(NUMBA_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', OMP_NUM_THREADS='2')
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/038'
OUT.mkdir(parents=True, exist_ok=True)
DATA = OUT / 'synthetic'
DATA.mkdir(exist_ok=True)
print('READ git objects and pipeline source in', ROOT)
print('WRITE synthetic files only in', OUT)
BRANCH = 'astra/033-d2-cap-budget'
results = {}


def source(path, ref=BRANCH):
    return subprocess.check_output(['git', 'show', f'{ref}:{path}'], cwd=ROOT).decode('utf-8')


def extract(text, name, scope):
    node = next(n for n in ast.parse(text).body if getattr(n, 'name', None) == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), '<extracted>', 'exec'), scope)
    return scope[name]


fix_text = source('research/astra/scripts/033_inputs.py')
guard_text = source('research/astra/scripts/033_harness.py')
frozen = source('pipeline/stage2_search.py')
scope = {'H': NS(DATA=DATA)}
fix = extract(fix_text, 'frozen_dump_references', scope)
Guard = extract(guard_text, 'Guard', {'Path': Path, 'os': os, 'DATA': DATA, 'OUT': OUT})


class Manifest:
    def __init__(self, rows):
        self.rows = rows

    def drop_duplicates(self, column):
        seen, rows = set(), []
        for row in self.rows:
            if getattr(row, column) not in seen:
                rows.append(row)
                seen.add(getattr(row, column))
        return Manifest(rows)

    def itertuples(self):
        return iter(self.rows)


def row(host='reference', file='tess-s0001-reference_lc.fits', author='SPOC'):
    return NS(tic=host, file=file, author=author)


def build(rows=None, function=fix, fail=False, extra=None):
    g = Guard.__new__(Guard)
    g.data, g.out, g.reads = DATA.resolve(), (OUT / 'worker').resolve(), set()
    g.seen = {'g2': {'design'}, 'g3': {'design'}}
    s = NS(S={'dumps': {}}, calls=0)

    def reader(path, quality_bitmask):
        assert quality_bitmask == 'none'
        g.audit('open', (str(path), 'r', os.O_RDONLY))
        with open(path, encoding='utf-8') as stream:
            assert stream.read() == 'synthetic'
        s.calls += 1
        if extra:
            extra(g, path)
        if fail:
            raise RuntimeError('synthetic reader error')
        return NS(time=NS(value=np.array([2., 3., np.nan, 4.])),
                  quality=NS(value=np.array([32, 0, 32, 32])))

    s.dumps_for = extract(frozen, 'dumps_for', {'S': s.S, 'np': np, 'lk': NS(read=reader)})
    function(g, 'g2', s, Manifest(rows or [row(), row('design', 'tess-s0001-design_lc.fits')]))
    return g, s


for host, filename in [('reference', 'tess-s0001-reference_lc.fits'), ('design', 'tess-s0001-design_lc.fits')]:
    p = DATA / 'g2' / host / filename
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('synthetic', encoding='utf-8')


def blocked(g, path):
    try:
        g.audit('open', (str(path), 'r', os.O_RDONLY))
    except PermissionError:
        return True
    return False


def ordinary(function=fix):
    g, s = build(function=function)
    p = Path(s.S['spoc_by_sector'][1])
    assert p.parent.name == 'reference'
    assert blocked(g, p)
    assert np.array_equal(s.dumps_for(1), [2., 4.])
    assert blocked(g, p)
    s.dumps_for(1)
    assert s.calls == 1 and blocked(g, p)
    assert s.dumps_for(999).size == 0 and not g.reads


ordinary()
results['normal_selection_bit_filter_cache_missing_sector_cleanup'] = 'PASS'
g, s = build(fail=True)
try:
    s.dumps_for(1)
except RuntimeError:
    assert not g.reads and not s.S['dumps']
else:
    raise AssertionError('error not raised')
results['exception_cleanup'] = 'PASS'
g, s = build()
p = Path(s.S['spoc_by_sector'][1]).resolve()
g.reads.add(p)
s.dumps_for(1)
assert p in g.reads
results['preexisting_permission_preserved'] = 'PASS'

for label, old, new in [
    ('design_only_mutation', "if r.author == 'SPOC':", "if r.author == 'SPOC' and str(r.tic) in guard.seen[campaign]:"),
    ('leaked_permission_mutation', 'guard.reads.discard(path)', 'pass'),
]:
    mutant = extract(fix_text.replace(old, new), 'frozen_dump_references', scope.copy())
    try:
        ordinary(mutant)
    except AssertionError:
        results[label] = 'CAUGHT'
    else:
        raise AssertionError('mutation survived')

# The temporary grant is a whole-file permission, not a column permission.
def whole_file(g, p):
    assert not blocked(g, p)
    assert Path(p).read_text(encoding='utf-8') == 'synthetic'
    with ThreadPoolExecutor(max_workers=1) as pool:
        assert pool.submit(blocked, g, p).result() is False
g, s = build(extra=whole_file)
s.dumps_for(1)
assert not g.reads
results['arbitrary_read_during_grant'] = 'CONFIRMED, also permitted from another thread'

veto = extract(source('pipeline/detect_v2.py'), 'veto',
               dict(np=np, GAP_D=.5, DUMP_D=.25, PRE_DUMP_D=.5, FLIP_D=.3))
event = dict(center=0., dur_h=3., depth_ppm=1000., snr=8.)
left = veto([event], np.array([]), np.array([.499]), [], 'flag')[0][0]
right = veto([event], np.array([]), np.array([.501]), [], 'flag')[0][0]
assert left['flags'] and not right['flags']
assert {k:v for k,v in left.items() if k != 'flags'} == {k:v for k,v in right.items() if k != 'flags'}
results['synthetic_dump_boundary_changes_only_flag'] = 'PASS'

# Simulate a stale dump cache from a previous reference assignment.
g, s = build()
s.S['dumps'][1] = np.array([999.])
assert np.array_equal(s.dumps_for(1), [999.]) and s.calls == 0
results['prepopulated_dump_cache_not_invalidated'] = 'CONFIRMED, current callers initialize empty'

# A crafted absolute manifest filename can select another campaign inside DATA.
fake = DATA / 'g1' / 'invented' / 'tess-s0001-fake_lc.fits'
fake.parent.mkdir(parents=True, exist_ok=True)
fake.write_text('synthetic', encoding='utf-8')
g, s = build(rows=[row(file=str(fake).replace('second-sun', 'SECOND-SUN'))])
assert Path(s.S['spoc_by_sector'][1]) == fake
assert np.array_equal(s.dumps_for(1), [2., 4.])
assert blocked(g, fake)
results['absolute_manifest_filename_cross_campaign'] = 'ACCEPTED, policy gap reproduced'

for label, bad in [('parent_traversal', '../tess-s0001-escape.fits'),
                   ('absolute_outside_data', str(OUT / 'tess-s0001-outside.fits'))]:
    try:
        build(rows=[row(file=bad)])
    except (PermissionError, ValueError):
        results[label] = 'REJECTED'
    else:
        raise AssertionError('escape accepted')

# Model a preexisting redirected parent with Path.resolve, without making a link.
original_resolve = Path.resolve
target = DATA / 'g2/reference/tess-s0001-reference_lc.fits'
def redirected(self, *args, **kwargs):
    if self == target:
        return DATA / 'g2/elsewhere/tess-s0001-reference_lc.fits'
    return original_resolve(self, *args, **kwargs)
Path.resolve = redirected
try:
    try:
        build()
    except PermissionError:
        results['modeled_preexisting_symlink'] = 'REJECTED'
    else:
        raise AssertionError('redirect accepted')
finally:
    Path.resolve = original_resolve

# Compare tracked ancestor copies, not prohibited running copies.
names = ['stage2_search','detect_v2','audit_all','audit_paths','common_time',
         'stage3_core','stage3','sap_twin','stage3_report','dataset','vopts','petrova_mask']
diffs = []
for name in names:
    a = source(f'pipeline/{name}.py')
    b = source(f'research/astra/scripts/harness/sprint027/{name}.py')
    diffs.extend(difflib.unified_diff(a.splitlines(True), b.splitlines(True),
                                    fromfile=f'pipeline/{name}.py', tofile=f'sprint027/{name}.py'))
(OUT / 'ancestor-source.diff').write_text(''.join(diffs), encoding='utf-8')

# Read ONLY the five explicitly authorized failed-attempt files. Emit no raw logs.
failed = ROOT / 'data/astra/033/attempt-1-failed-0324'
logs = {}
for slot in range(3):
    text = (failed / f'033_generate-g2-{slot}-3-background-7.log').read_text(encoding='utf-8')
    logs[str(slot)] = {'identity_failure': 'N1-off raw replay identity failed' in text}
text = (failed / 'supervisor.stderr.log').read_text(encoding='utf-8')
logs['supervisor'] = {'worker_failure': 'failed; inspect its private log' in text}
state = json.loads((failed / 'progress.json').read_text(encoding='utf-8'))
logs['progress'] = {'failed': state.get('status') == 'failed'}
results['authorized_failed_attempt_logs'] = logs
(OUT / 'checks.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results, indent=2))
