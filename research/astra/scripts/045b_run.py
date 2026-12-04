"""Recipe K pre-seed build entry point and fail-closed execution boundary.

Run project Python -I -B. --qualify runs bounded producer tests only.
Without --qualify, both merged seals and all qualifications are mandatory.
No confirmation draw is implemented until complete qualification is available.
"""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
U = importlib.import_module('045c_common')
PYTHON = r'D:\second-sun\.venv\Scripts\python.exe'
SOURCES = ('045b_run.py', '045b_score.py', '045c_common.py', '045c_runtime.py', '045c_checks.py',
           '045c_inference.py', '045c_driver.py')


def current_sources():
    return {name:U.digest(HERE/name) for name in SOURCES}


def execution_seal(ref):
    if not re.fullmatch('[0-9a-f]{40}', ref):
        raise RuntimeError('A full merged execution commit is required')
    U.git('merge-base', '--is-ancestor', ref, 'main')
    for name in SOURCES:
        relative = 'research/astra/scripts/'+name
        if (HERE/name).read_bytes().replace(b'\r\n', b'\n') != U.git(
                'show', ref+':'+relative).replace(b'\r\n', b'\n'):
            raise RuntimeError('Execution source differs from merged seal')


def qualification_gate():
    path = U.OUT/'qualification.json'
    if not path.exists():
        raise RuntimeError('Qualification receipt absent; no seed permitted')
    receipt = U.read(path)
    required = ('zero_injection_all_cells', 'choosing_B_reproduction',
                'saved_comparator_reproduction', 'synthetic_mutations',
                'known_system_replay', 'two_worker_timing',
                'full_science_driver', 'full_inference_and_slices')
    if receipt.get('sources') != current_sources():
        raise RuntimeError('Qualification sources changed; no seed permitted')
    missing = [key for key in required if receipt.get(key) is not True]
    if missing:
        raise RuntimeError('Incomplete qualification; no seed permitted: '+', '.join(missing))
    return receipt


def zero_worker(campaign):
    # Qualification workers cannot access seed handling, which is absent here.
    R = importlib.import_module('045c_runtime')
    sample = U.read(U.ROOT/'data/astra/044b/identity-sample.json')['rows']
    runtime = R.Runtime(campaign)
    source = U.ROOT/f'data/stage3_{campaign}/r1dev_{campaign}_seen_bcd29c7aabb0'
    keys = sorted({(int(r['tic']), int(r['sector'])) for r in sample if r['campaign'] == campaign})
    rows, groups = [], 0
    started = time.monotonic()
    for index, (star, sector) in enumerate(keys):
        identity = dict(source_sha256=current_sources(), campaign=campaign, sample=index)
        marker = f'qualification-markers/{campaign}/{index}.json'
        files = [f'zero/{campaign}/{index}/groups/{star}_{sector}.json']
        # File set also includes SAP when available, discovered before execution.
        if len(runtime.passes(star, sector)) > 1:
            files.append(f'zero/{campaign}/{index}/groups_sap/{star}_{sector}.json')
        if U.marker(marker, identity, files):
            continue
        generated = runtime.generate(f'zero/{campaign}/{index}', star, sector)
        for kind, group, relative in generated:
            old_path = source/kind/f'{star}_{sector}.json'
            runtime.guard.allow_design_file(old_path)
            expected = U.read(old_path)
            canonical = lambda g:sorted(json.dumps(e, sort_keys=True) for e in g['events'])
            if canonical(group) != canonical(expected):
                raise RuntimeError('Untouched frozen-B raw event identity failed')
            groups += 1
            rows.append(dict(sample=index, group=kind, events=len(group['events']),
                             raw_event_identity=True))
        U.finish(marker, identity, [g[2] for g in generated])
    elapsed = time.monotonic()-started
    U.save('zero-'+campaign+'.json', dict(status='complete', visits=len(keys),
        newly_executed_groups=groups, elapsed_seconds=elapsed, rows=rows,
        exclusions=['Cross-host final-tier identity is not established by raw event identity',
                    'K zero injection and complete all-cell coverage require separate qualification']))


def qualify(ref):
    # Full original verifier remains unchanged and is mandatory.
    U.protocol_bytes()
    package = U.load('045_verify').verify(U.LOCK_REF)
    U.save('preflight.json', dict(seal_matches=True, amended_ref=U.LOCK_REF,
                                 counts=package['counts']))
    U.save('qualification-sources.json', current_sources())
    checks = U.load('045c_checks')
    checks.main()
    os.environ.update(NUMBA_NUM_THREADS='2', OPENBLAS_NUM_THREADS='1',
                      OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    started = datetime.now(timezone(timedelta(hours=3)))
    U.save('progress.json', dict(status='qualification_running', started=started.isoformat(),
        expected_finish=(started+timedelta(hours=1)).isoformat(), workers=2,
        confirmation_seed_created=False))
    handles, processes = [], []
    clock = time.monotonic()
    try:
        for campaign in ('g2', 'g3'):
            stdout = (U.OUT/('zero-'+campaign+'.stdout.log')).open('wb')
            stderr = (U.OUT/('zero-'+campaign+'.stderr.log')).open('wb')
            handles.extend((stdout, stderr))
            processes.append(subprocess.Popen([PYTHON, '-I', '-B', str(HERE/'045b_run.py'),
                '--worker', campaign, '--merged-ref', ref, '--output', 'data/astra/045c'],
                cwd=U.ROOT, stdout=stdout, stderr=stderr))
        codes = [p.wait() for p in processes]
    finally:
        for handle in handles:
            handle.close()
    elapsed = time.monotonic()-clock
    U.save('qualification-runtime.json', dict(worker_exit_codes=codes,
        wall_seconds=elapsed, workers=2, scope='Bounded frozen raw identity, not fresh confirmation'))
    if codes != [0, 0]:
        U.save('progress.json', dict(status='qualification_failed', worker_exit_codes=codes))
        raise RuntimeError('Runtime qualification failed; no seed permitted')
    U.save('qualification.json', dict(status='PARTIAL', sources=current_sources(),
        zero_injection_all_cells=False, choosing_B_reproduction=False,
        saved_comparator_reproduction=True, synthetic_mutations=True,
        known_system_replay=False, two_worker_timing=True,
        full_science_driver=False, full_inference_and_slices=False,
        scope='Producer checks only; no confirmation seed or adoption'))
    U.save('progress.json', dict(status='qualification_partial', wall_seconds=elapsed))


def main():
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use project Python -I -B')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--merged-ref', required=True)
    parser.add_argument('--workers', type=int, default=2, choices=(2,))
    parser.add_argument('--output', type=Path, default=Path('data/astra/045c'))
    parser.add_argument('--qualify', action='store_true')
    parser.add_argument('--worker', choices=('g2', 'g3'), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if (U.ROOT/args.output).resolve() != U.OUT.resolve():
        raise PermissionError('Only data/astra/045c output is authorized')
    print('ROOT='+str(U.ROOT), 'OUTPUT='+str(U.OUT), flush=True)
    if args.worker:
        U.protocol_bytes()
        receipt = U.read(U.OUT/'preflight.json')
        if receipt.get('amended_ref') != U.LOCK_REF or not receipt.get('seal_matches'):
            raise RuntimeError('Supervisor input verification missing')
        if U.read(U.OUT/'qualification-sources.json') != current_sources():
            raise RuntimeError('Qualification sources changed')
        zero_worker(args.worker)
    elif args.qualify:
        qualify(args.merged_ref)
    else:
        U.protocol_bytes()
        U.load('045_verify').verify(U.LOCK_REF)
        execution_seal(args.merged_ref)
        qualification_gate()
        # This explicit refusal remains even if a receipt is accidentally edited.
        raise RuntimeError('Full confirmation driver is not implemented; no seed permitted')


if __name__ == '__main__':
    main()
