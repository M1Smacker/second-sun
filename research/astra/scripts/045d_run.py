"""Recipe K orchestration, seed access disabled until complete qualification.

The seven-worker launch interface is delivered for review. Missing scientific
qualification is an unconditional execution stop, never a command-line bypass.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('045d_runtime')
U = D.U
PY = r'D:\second-sun\.venv\Scripts\python.exe'
REQUIRED = ('zero_injection_all_cells', 'choosing_B_reproduction', 'synthetic_mutations',
            'known_system_and_placebo_replay', 'seven_worker_timing', 'resume_after_kill',
            'full_science_driver', 'full_inference_and_slices')


def sources():
    # These are additional execution dependencies, atop the 508 locked inputs.
    names = [p for p in HERE.glob('045*.py')]
    names += [U.ROOT/'research/astra/tools/fence_catalog_check.py']
    names += list((U.ROOT/'research/astra/tools/fence_catalog').glob('*.csv'))
    return {p.relative_to(U.ROOT).as_posix():U.digest(p) for p in sorted(set(names))}


def candidate_seal():
    U.protocol_bytes()
    D.adapter().physical_guard()
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')
    hashes = {k:v['sha256'] for k, v in pins['files'].items()}
    hashes.update(pins['sources'])
    hashes.update(sources())
    for name in ('package.json', 'hosts.json', 'visits.json', 'input-hashes.json'):
        path = U.ROOT/'data/astra/045'/name
        hashes[path.relative_to(U.ROOT).as_posix()] = U.digest(path)
    for name in ('LOCK.md', 'LOCK-AMENDMENT-1.md'):
        path = U.ROOT/'research/astra/k-confirmation'/name
        hashes[path.relative_to(U.ROOT).as_posix()] = U.digest(path)
    result = dict(status='CANDIDATE_INCOMPLETE_NOT_AN_EXECUTION_SEAL',
        protocol_ref=U.LOCK_REF, sha256=hashes, workers=7, numba_threads_per_worker=1,
        inherited_raw_hashes=len(pins['files']), seed_accessed=False,
        exclusions=['Not a fresh rehash of raw inputs',
                    'Runtime-opened dump references and saved qualification inputs need read-set closure',
                    'Interpreter and third-party runtime not hashed',
                    'Full runtime qualification and execution merge still required'])
    U.save('execution-seal.candidate.json', result)
    return result


def authorize(ref):
    """All validation precedes importing secrets or opening a seed."""
    U.protocol_bytes()
    if not re.fullmatch('[0-9a-f]{40}', ref):
        raise RuntimeError('Full execution merge SHA required')
    U.git('merge-base', '--is-ancestor', ref, 'main')
    for path in sources():
        local = (U.ROOT/path).read_bytes().replace(b'\r\n', b'\n')
        if local != U.git('show', ref+':'+path).replace(b'\r\n', b'\n'):
            raise RuntimeError('Execution source differs from merged source')
    U.load('045_verify').verify(U.LOCK_REF)
    receipt_path = U.OUT/'qualification.json'
    if not receipt_path.exists():
        raise RuntimeError('Complete qualification absent; no seed permitted')
    receipt = U.read(receipt_path)
    if receipt.get('sources') != sources() or any(receipt.get(k) is not True for k in REQUIRED):
        raise RuntimeError('Qualification incomplete or source changed; no seed permitted')
    # This delivery has no complete driver qualification. A forged receipt
    # cannot turn a development build into authorization to draw.
    raise RuntimeError('Development build: complete science qualification is not established; no seed permitted')


def background_worker(campaign, slot, slots):
    Science = importlib.import_module('045d_science')
    runtime = D.open_runtime(campaign)
    keys = sorted(runtime.by_visit)[slot::slots]
    for star, sector in keys:
        dest = f'background/{campaign}/{star}/{sector}'
        identity = dict(campaign=campaign, star=star, sector=sector, sources=sources())
        marker = dest+'/complete.json'
        if (U.OUT/marker).exists():
            files = list(U.read(U.OUT/marker)['sha256'])
            if U.marker(marker, identity, files):
                continue
        events, files = Science.generated(runtime, dest, star, sector)
        U.save(dest+'/events.json', events)
        U.finish(marker, identity, files+[dest+'/events.json'])


def background_events(campaign):
    events = []
    for path in sorted((U.OUT/'background'/campaign).glob('*/*/events.json')):
        marker = path.parent/'complete.json'
        if not marker.exists():
            raise RuntimeError('Incomplete background task')
        receipt = U.read(marker)
        U.marker(marker.relative_to(U.OUT).as_posix(), receipt['identity'], list(receipt['sha256']))
        events.extend(U.read(path))
    return events


def trial_worker(campaign, slot, slots):
    Science = importlib.import_module('045d_science')
    # Source-sealed authorization is a supervisor responsibility. The private
    # plan must already exist. This routine never creates a seed or a plan.
    plan = U.read(U.OUT/'attempt-plan.json')
    if plan.get('execution_authorized') is not True:
        raise RuntimeError('Authorized private plan absent')
    attempts = [a for a in plan['attempts'] if a['campaign'] == campaign][slot::slots]
    runtime = D.open_runtime(campaign)
    baseline = background_events(campaign)
    cameras = defaultdict(set)
    for event in baseline:
        cameras[event['tic'], event['sector']].add(event['camera'])
    for attempt in attempts:
        dest = f'trials/{attempt["population"]}/{campaign}/{attempt["trial"]}'
        identity = dict(attempt=attempt, sources=sources())
        marker = dest+'/complete.json'
        if (U.OUT/marker).exists():
            if U.marker(marker, identity, list(U.read(U.OUT/marker)['sha256'])):
                continue
        record = Science.materialize(runtime, attempt, baseline, cameras)
        host = next(h for h in runtime.hosts if int(h['tic']) == record['star'])
        cap = host['original_cap_ppm']
        record['original_possible'] = cap is None or record['depth_ppm'] <= cap
        result, files = Science.replay(runtime, baseline, record, dest)
        if record['population'] == 'possible':
            parent = dict(record, depth_ppm=record['parent_depth_ppm'])
            parent['original_possible'] = cap is None or parent['depth_ppm'] <= cap
            if parent['depth_ppm'] != record['depth_ppm']:
                companion, companion_files = Science.replay(runtime, baseline, parent, dest+'/parent')
                files.extend(companion_files)
            else:
                companion = dict(result)
                U.save(dest+'/parent/outcome.json', companion)
                files.append(dest+'/parent/outcome.json')
        U.finish(marker, identity, files)


def main():
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use project Python -I -B')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--merged-ref')
    p.add_argument('--workers', type=int, default=7, choices=(7,))
    p.add_argument('--output', default='data/astra/045d')
    p.add_argument('--candidate-seal', action='store_true')
    a = p.parse_args()
    if (U.ROOT/a.output).resolve() != U.OUT.resolve():
        raise PermissionError('Only 045d output permitted')
    print('ROOT='+str(U.ROOT), 'OUTPUT='+str(U.OUT), flush=True)
    if a.candidate_seal:
        receipt = candidate_seal()
        print(json.dumps(dict(status=receipt['status'], pinned_files=len(receipt['sha256']), seed_accessed=False)))
    else:
        if not a.merged_ref:
            raise RuntimeError('Merged execution ref required')
        authorize(a.merged_ref)


if __name__ == '__main__':
    main()
