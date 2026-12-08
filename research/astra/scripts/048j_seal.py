"""Producer-qualified pre-seed seal from completed evidence; no authorization."""
import ast
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
Q = importlib.import_module('048j_qualification')
U = Q.U


def main():
    Q.install()
    stage = U.read(U.OUT/'remaining-stages.json')
    assert stage['status'] == 'complete' and len(stage['stages']) == 18
    assert all(s['exit_code'] == 0 for s in stage['stages'])
    assert U.read(U.OUT/'source-check.json')['byte_mismatches'] == 0
    assert U.read(U.OUT/'choosing-manifest-checks.json')['status'] == 'passed'
    raw = U.read(U.OUT/'qualification-runtime.json')
    assert raw['status'] == 'complete' and raw['exit_codes'] == [0]*7
    for c in ('g2', 'g3'):
        assert U.read(U.OUT/f'full-zero-{c}.json')['status'] == 'passed'
        plants = U.read(U.OUT/f'bounded-plants-{c}.json')
        assert plants['status'] == 'complete' and plants['raw_plant_signs'] == 2
    sky = U.read(U.OUT/'sky-check.json')
    assert sky['status'] == 'passed_with_authorized_exclusions' and sky['excluded_files'] == 2
    for name in ('input-guard-checks', 'amendment-checks', 'integration-checks', 'driver-checks'):
        assert U.read(U.OUT/(name+'.json'))['status'] == 'passed'
    assert U.read(U.OUT/'synthetic-checks.json')['status'] == 'MADE_UP_CHECKS_PASS'
    mutation = U.read(U.OUT/'mutation-checks.json')
    assert all(mutation[k]['fixed_passed'] for k in ('catalog', 'lexical'))
    replay = U.read(U.OUT/'verification.json')
    assert all(not n for c in replay['campaigns'].values()
               for recipe in c['mismatches'].values() for n in recipe.values())
    known = U.read(U.OUT/'known-context-qualification.json')
    assert known['windows'] and known['placebo'] == 'NOT AVAILABLE, amendment 2: sealed source has no definition'
    assert all(set(row[arm]) == {'B', 'K'} for row in known['windows'] for arm in ('real', 'flip'))
    timing = U.read(U.OUT/'throughput.json')
    assert timing['workers'] == 7 and timing['wall_seconds'] > 0
    candidate = U.read(U.OUT/'execution-seal.json')
    choosing_hashes = {c:candidate['sha256'][f'data/astra/033/records/choosing-{c}.json']
                       for c in ('g2', 'g3')}
    checked = 0
    for path, expected in candidate['sha256'].items():
        if U.digest(U.ROOT/path) != expected:
            raise RuntimeError('Candidate input changed before seal: '+path)
        checked += 1
    import subprocess
    for campaign in ('g2','g3'):
        with (U.OUT/f'dump-pin-{campaign}-final.stdout.log').open('wb') as stdout, (U.OUT/f'dump-pin-{campaign}-final.stderr.log').open('wb') as stderr:
            subprocess.run([sys.executable,'-I','-B',str(HERE/'048j_qualification.py'),
                'dump-pins',campaign,'final'],cwd=U.ROOT,stdout=stdout,stderr=stderr,check=True)
    assert sum(U.read(U.OUT/f'dump-pin-{c}-final.json')['checked'] for c in ('g2','g3')) == 56
    checked += 56
    assert len(candidate['dump-only-references']) == 56
    assert U.read(U.OUT/'dump-mutation.json')['status'] == 'passed'
    parsed = 0
    for path in HERE.glob('048j*.py'):
        ast.parse(path.read_text(encoding='utf-8'))
        parsed += 1
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    assert all(U.digest(U.ROOT/f'pipeline/{name}.py') == pins[f'pipeline/{name}.py'] for name in frozen)
    assert not (U.OUT/'seed.bin').exists() and not (U.OUT/'seed-journal.json').exists()
    run = importlib.import_module('048jq_run')
    execution_sources = dict(run.sources(), **{p.relative_to(U.ROOT).as_posix():U.digest(p)
                                              for p in HERE.glob('048j*.py')})
    assert candidate['sources'] == execution_sources
    flags = {key:True for key in run.REQUIRED}
    names = ['dump-mutation', 'manifest-recount', 'dump-pin-verification', 'verification', 'qualified-remaining-stages', 'source-check', 'choosing-manifest-checks',
             'bounded-plants-g2', 'bounded-plants-g3', 'known-windows-qualification',
             'known-context-qualification', 'mutation-checks', 'input-guard-checks',
             'amendment-checks', 'synthetic-checks', 'integration-checks',
             'driver-checks', 'qualification-runtime', 'full-zero-g2', 'full-zero-g3',
             'sky-check', 'throughput']
    names += [f'dump-pin-{c}-{label}' for c in ('g2','g3') for label in ('before','final')]
    evidence = {name+'.json':U.digest(U.OUT/(name+'.json')) for name in names}
    evidence.update({p.name:U.digest(p) for p in U.OUT.glob('dump-opens-*.jsonl')})
    seal = dict(candidate, status='QUALIFIED_AWAITING_CLAUDE_MERGE', qualification=flags,
                qualification_evidence_sha256=evidence,
                evidence_scope='Producer verification of bounded guarded paths and synthetic orchestration; independent review required',
                limitations=['No full confirmation run or measured full-run wall time',
                             'Placebo unavailable under amendment 2',
                             'Production CLI retains unconditional pre-seed refusal'])
    U.save('execution-seal.json', seal)
    result = dict(status=seal['status'], parsed_sources=parsed, pinned_input_byte_matches=checked,
        frozen_byte_matches=12, choosing_hashes=choosing_hashes,
        raw_visits=raw['planned_visits'], raw_wall_seconds=raw['wall_seconds'],
        known_windows=len(known['windows']), execution_seal_sha256=U.digest(U.OUT/'execution-seal.json'),
        seed_accessed=False, confirmation_launched=False, independent_review=False)
    U.save('delivery.json', result)
    U.save('progress.json', result)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
