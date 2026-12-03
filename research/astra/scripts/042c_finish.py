"""Resume 042b verification without rebuilding its committed candidate sources.

Use Python -I -B. All new outputs are confined to data/astra/042c.
The matrix is an event-identity smoke, NOT the T156 qualification bench.
"""
import ast
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import types

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/042c'
PREVIOUS = ROOT / 'data/astra/042b'
SCRIPTS = ROOT / 'research/astra/scripts'
CODE = ROOT / 'research/astra/petrova-next/candidates'
PYTHON = r'D:\second-sun\.venv\Scripts\python.exe'
VARIANTS = ('baseline', 'bug1', 'bug2', 'bug3', 'bug4', 'fix113', 'fix114', 'bundle')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2), encoding='utf-8')


def verify():
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/042c'
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = read(PREVIOUS/'source-manifest.json')
    checked = 0
    for variant, files in manifest['candidates'].items():
        for name, expected in files.items():
            assert hashlib.sha256((CODE/variant/name).read_bytes()).hexdigest() == expected
            checked += 1
    for name, expected in manifest['frozen_sha256'].items():
        assert hashlib.sha256((ROOT/'pipeline'/name).read_bytes()).hexdigest() == expected
    mutants = 0
    for variant in VARIANTS[1:-1]:
        for name, expected in manifest['candidates']['baseline'].items():
            path = CODE.parent/'mutants'/variant/name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
            ast.parse(path.read_text(encoding='utf-8'))
            mutants += 1
    for variant, files in manifest['candidates'].items():
        for name in files:
            ast.parse((CODE/variant/name).read_text(encoding='utf-8'))
    red = read(PREVIOUS/'baseline-red.json')
    green = read(PREVIOUS/'synthetic-results.json')
    assert sum(len(v) for v in red.values()) == 9
    assert not any(any(v) for v in red.values())
    for name in VARIANTS[1:-1]:
        g, m = green[name]['green'], green[name]['mutant']
        assert all(g if isinstance(g, list) else [g])
        assert not any(m if isinstance(m, list) else [m])
    assert green['bundle']['green']
    contracts = read(PREVIOUS/'integration-contracts.json')
    assert contracts['production_veto_callers_missing_coverage'] == 1
    assert contracts['veto_legacy_disagrees_with_coverage']
    save('source-manifest.json', manifest)
    receipt = dict(candidate_hashes_checked=checked, frozen_hashes_checked=12,
                   mutant_hashes_checked=mutants, source_asts_checked=checked+mutants,
                   inherited_red_checks=9, inherited_green_checks=9,
                   inherited_mutation_red_checks=9, inherited_bundle_checks=9,
                   inherited_contracts=contracts,
                   qualification_bench_completed=False,
                   provenance='042b receipts checked against unchanged candidate bytes; not an independent review')
    save('verification.json', receipt)
    print(json.dumps(receipt))


def runtime(campaign, variant):
    # Load the already reviewed harness with just the output namespace changed.
    source = (SCRIPTS/'042b_runtime.py').read_text(encoding='utf-8')
    source = source.replace('042b', '042c')
    source = source.replace("'runtime'", "'runtime-eventful'").replace("'runtime/baseline'", "'runtime-eventful/baseline'")
    needle = "in guard.seen[campaign]][:limit]"
    assert source.count(needle) == 1
    source = source.replace(needle, "in guard.seen[campaign]]")
    needle = "    assert len(paths)==limit,'Insufficient clean groups'"
    assert source.count(needle) == 1
    source = source.replace(needle, '''    selected = []
    for path in paths:
        guard.allow_design_file(path)
        if json.loads(path.read_text(encoding='utf-8'))['events']:
            selected.append(path)
            if len(selected) == limit:
                break
    paths = selected
    assert len(paths)==limit,'Insufficient clean event-bearing groups'
''')
    source = source.replace('preparation_errors=0,dump_frames={})',
                            'preparation_errors=0,dump_frames={},events=0,statuses={})')
    needle = "            fresh=json.loads(freshpath.read_text(encoding='utf-8'))"
    assert source.count(needle) == 1
    source = source.replace(needle, needle+'''
            result['events'] += len(fresh['events'])
            for m in fresh['meta']:
                status = str(m.get('status'))
                result['statuses'][status] = result['statuses'].get(status, 0) + 1
''')
    module = types.ModuleType('042c_runtime')
    module.__file__ = str(SCRIPTS/'042c_finish.py')
    exec(compile(source, str(SCRIPTS/'042b_runtime.py'), 'exec'), module.__dict__)
    module.main(campaign, variant, 1)


def matrix():
    verify()
    now = datetime.now(timezone(timedelta(hours=3)))
    progress = dict(status='running', started=now.isoformat(),
                    expected_finish=(now+timedelta(minutes=30)).isoformat(),
                    estimate='Conservative unmeasured allowance for 16 event-bearing one-group replays',
                    workers=2, completed=[],
                    scope='identity smoke only; no injections or T156 qualification')
    save('progress.json', progress)

    def run(pair):
        campaign, variant = pair
        tag = variant+'-'+campaign
        marker = OUT/'runtime-eventful'/variant/campaign/'receipt.json'
        if not marker.exists():
            with (OUT/('eventful-'+tag+'.log')).open('w', encoding='utf-8') as stream:
                result = subprocess.run([PYTHON, '-I', '-B', __file__, 'runtime', campaign, variant],
                                        cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                        env=dict(os.environ, NUMBA_NUM_THREADS='2'))
            if result.returncode:
                raise RuntimeError(tag+' failed; see private log')
        return tag

    try:
        progress['completed'].append(run(('g2', 'baseline')))
        progress['completed'].append(run(('g3', 'baseline')))
        save('progress.json', progress)
        with ThreadPoolExecutor(max_workers=2) as pool:
            for tag in pool.map(run, [(c, v) for v in VARIANTS[1:] for c in ('g2', 'g3')]):
                progress['completed'].append(tag)
                save('progress.json', progress)
        rows = [read(OUT/'runtime-eventful'/v/c/'receipt.json') for v in VARIANTS for c in ('g2', 'g3')]
        save('eventful-identity-summary.json', rows)
        progress['status'] = 'complete'
        print(json.dumps(rows))
    except Exception as exc:
        progress.update(status='failed', error=str(exc))
        raise
    finally:
        save('progress.json', progress)


if __name__ == '__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use -I -B'
    if sys.argv[1] == 'verify':
        verify()
    elif sys.argv[1] == 'runtime':
        runtime(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'matrix':
        matrix()
    else:
        raise SystemExit('Expected verify, runtime, or matrix')
