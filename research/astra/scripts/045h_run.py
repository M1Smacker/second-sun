"""Recipe K unqualified orchestration draft, with an unconditional CLI refusal.

The execution seal must be producer-qualified and Claude-merged before run.
Every child uses seven-way partitioning and one numerical thread.
"""
import argparse
from collections import Counter, defaultdict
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
D = importlib.import_module('045h_runtime')
U = D.U
PY = r'D:\second-sun\.venv\Scripts\python.exe'
PRESEED_BLOCKER = 'Complete driver qualification and execution read closure remain required; no seed permitted.'
REQUIRED = ('amendments', 'choosing', 'raw_identity', 'full_zero', 'known',
            'synthetic', 'driver_resume', 'aggregation', 'read_closure', 'timing')


def sources():
    paths = list(HERE.glob('045*.py')) + [HERE/'033_radii.py', HERE/'033_policy.py']
    return {p.relative_to(U.ROOT).as_posix():U.digest(p) for p in sorted(paths)}


def build_seal(qualification):
    """Close the project read set before seed access; generated outputs excluded."""
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')
    hashes = {k:v['sha256'] for k, v in pins['files'].items()}
    hashes.update(pins['sources'])
    hashes.update(sources())
    extra = list((U.ROOT/'research/astra/k-confirmation').glob('LOCK*.md'))
    extra += [U.ROOT/'data/astra/045'/n for n in ('hosts.json', 'visits.json', 'package.json', 'input-hashes.json')]
    extra += list((U.ROOT/'research/astra/tools/fence_catalog').glob('*.csv'))
    extra += [U.ROOT/'research/astra/tools/fence_catalog_check.py']
    # Exact frozen first-SPOC-per-sector references, used for dump times only.
    import csv
    for campaign in ('g2', 'g3'):
        seen = set()
        with (U.ROOT/f'data/{campaign}/manifest.csv').open(encoding='utf-8-sig') as stream:
            for row in csv.DictReader(stream):
                name = row['file']
                if row['author'] != 'SPOC':
                    continue
                if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*[.]fits', name):
                    raise PermissionError('Unsafe dump reference filename')
                sec = int(name.split('-s')[1][:4])
                if sec not in seen:
                    seen.add(sec)
                    extra.append(U.ROOT/'data'/campaign/row['tic']/name)
    for path in extra:
        key = path.relative_to(U.ROOT).as_posix()
        hashes[key] = U.digest(path)
    qualified = all(qualification.get(k) is True for k in REQUIRED)
    seal = dict(status='QUALIFIED_AWAITING_CLAUDE_MERGE' if qualified else 'INCOMPLETE_NO_SEED',
        qualification=qualification, sources=sources(), sha256=hashes,
        workers=7, numba_threads=1, seed_accessed=False,
        boundary='All project science inputs and sources; generated immutable outputs are marker-verified',
        runtime_boundary='Installed interpreter and third-party packages are outside project-input seal')
    U.save('execution-seal.json', seal)
    return seal


def read_guard(seal):
    """Reject project input reads outside the execution manifest, including imports."""
    sys.pycache_prefix = str(U.OUT/'pycache')
    data = (U.ROOT/'data').resolve()
    out = U.OUT.resolve()
    allowed = {(U.ROOT/p).resolve():sha for p, sha in seal['sha256'].items()}
    verified = set()
    active = False
    def audit(event, args):
        nonlocal active
        if active or event != 'open' or isinstance(args[0], int):
            return
        path, _, flags = args
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            return  # The existing harness enforces all writes.
        resolved = Path(os.path.abspath(os.fsdecode(path))).resolve()
        if resolved.is_relative_to(out):
            return  # Sources derived from sealed copies and marker-checked outputs.
        if not (resolved.is_relative_to(U.ROOT) or resolved.is_relative_to(data)):
            return  # Interpreter imports only; not a claim of environment sealing.
        expected = allowed.get(resolved)
        if expected is None:
            raise PermissionError('Unsealed project read refused')
        if resolved not in verified:
            active = True
            try:
                if U.digest(resolved) != expected:
                    raise RuntimeError('Sealed project read bytes changed')
                verified.add(resolved)
            finally:
                active = False
    sys.addaudithook(audit)
    return verified


def authorize(ref):
    # This checked-in refusal cannot be waived by editing a private receipt.
    # Resolving it requires a new reviewed pre-seed source build and qualification.
    raise RuntimeError(PRESEED_BLOCKER)


def proposed_authorization(ref):
    """Unqualified continuation draft, intentionally unreachable from the CLI."""
    if not re.fullmatch('[0-9a-f]{40}', ref or ''):
        raise RuntimeError('Full Claude execution merge SHA required')
    U.git('merge-base', '--is-ancestor', ref, 'main')
    seal = U.read(U.OUT/'execution-seal.json')
    if seal['status'] != 'QUALIFIED_AWAITING_CLAUDE_MERGE':
        raise RuntimeError('Execution seal incomplete; seed refused')
    if seal['sources'] != sources() or not all(seal['qualification'].get(k) is True for k in REQUIRED):
        raise RuntimeError('Source or qualification changed; seed refused')
    # Every execution Python source must exist in the reviewed merge. Text
    # normalization is permitted only for code; protocol bytes stay exact.
    for path in seal['sha256']:
        if path.endswith('.py') or path.startswith('research/astra/k-confirmation/LOCK'):
            local = (U.ROOT/path).read_bytes()
            merged = U.git('show', ref+':'+path)
            if path.endswith('.py'):
                local, merged = local.replace(b'\r\n', b'\n'), merged.replace(b'\r\n', b'\n')
            if local != merged:
                raise RuntimeError('Execution merge source/protocol mismatch')
    U.load('045_verify').verify(U.LOCK_REF)
    D.adapter().physical_guard()
    for path, expected in seal['sha256'].items():
        if U.digest(U.ROOT/path) != expected:
            raise RuntimeError('Execution input bytes differ')
    return seal


def seed_and_plan(ref, seal):
    path = U.OUT/'seed.bin'
    journal = U.OUT/'seed-journal.json'
    identity = dict(merge=ref, execution_seal_sha256=U.digest(U.OUT/'execution-seal.json'))
    if path.exists():
        if not journal.exists():
            raise RuntimeError('Seed without completed journal; no replacement draw')
        old = U.read(journal)
        if any(old.get(k) != v for k, v in identity.items()):
            raise RuntimeError('Seed execution identity mismatch')
        seed = path.read_bytes()
        if len(seed) != 32 or hashlib.sha256(seed).hexdigest() != old['seed_sha256']:
            raise RuntimeError('Seed bytes changed')
    else:
        if journal.exists():
            raise RuntimeError('Journal without seed; no replacement draw')
        import secrets
        seed = secrets.token_bytes(32)
        with path.open('xb') as stream:
            stream.write(seed)
            stream.flush()
            os.fsync(stream.fileno())
        U.save('seed-journal.json', dict(identity, seed_sha256=hashlib.sha256(seed).hexdigest()))
    hosts = U.read(U.ROOT/'data/astra/045/hosts.json')
    visits = U.read(U.ROOT/'data/astra/045/visits.json')
    def order(coordinates):
        return hashlib.sha256(seed+b'\0'+json.dumps(coordinates, separators=(',', ':'),
            ensure_ascii=True, allow_nan=False).encode()).digest()
    plan = U.load('045c_driver').plan(hosts, visits, order, lambda c:U.uniform(seed, c))
    plan.update(execution_authorized=True, execution=identity)
    if (U.OUT/'attempt-plan.json').exists():
        if U.read(U.OUT/'attempt-plan.json') != plan:
            raise RuntimeError('Resumed plan changed')
    else:
        U.save('attempt-plan.json', plan)
    return plan, seed


def completed_task(dest, identity, producer):
    """Shared transaction for background, trial and interruption fixtures."""
    marker = dest+'/complete.json'
    if (U.OUT/marker).exists():
        previous = U.read(U.OUT/marker)
        if U.marker(marker, identity, list(previous['sha256'])):
            return 'resumed'
    files = producer()
    if not files or len(files) != len(set(files)):
        raise RuntimeError('Producer did not provide a unique closed output set')
    U.finish(marker, identity, files)
    return 'completed'


def background_worker(campaign, slot):
    Science = importlib.import_module('045h_science')
    runtime = D.open_runtime(campaign)
    for star, sector in sorted(runtime.by_visit)[slot::7]:
        dest = f'background/{campaign}/{star}/{sector}'
        identity = dict(campaign=campaign, star=star, sector=sector, sources=sources())
        marker = dest+'/complete.json'
        if (U.OUT/marker).exists() and U.marker(marker, identity, list(U.read(U.OUT/marker)['sha256'])):
            continue
        events, files = Science.generated(runtime, dest, star, sector)
        U.save(dest+'/events.json', events)
        completed_task(dest, identity, lambda:files+[dest+'/events.json'])


def background_events(runtime):
    events = []
    for star, sector in sorted(runtime.by_visit):
        dest = f'background/{runtime.campaign}/{star}/{sector}'
        receipt = U.read(U.OUT/dest/'complete.json')
        identity = dict(campaign=runtime.campaign, star=star, sector=sector, sources=sources())
        U.marker(dest+'/complete.json', identity, list(receipt['sha256']))
        events.extend(U.read(U.OUT/dest/'events.json'))
    return events


def trial_worker(campaign, slot):
    Science = importlib.import_module('045h_science')
    Results = importlib.import_module('045h_results')
    runtime = D.open_runtime(campaign)
    baseline = background_events(runtime)
    scorer = Science.Scorer(runtime)
    radii = Results.radius_provenance(runtime, scorer)
    cameras = defaultdict(set)
    for event in baseline:
        cameras[event['tic'], event['sector']].add(event['camera'])
    plan = U.read(U.OUT/'attempt-plan.json')
    if plan.get('execution_authorized') is not True:
        raise RuntimeError('Authorized plan missing')
    for attempt in [a for a in plan['attempts'] if a['campaign'] == campaign][slot::7]:
        dest = f'trials/{attempt["population"]}/{campaign}/{attempt["trial"]}'
        identity = dict(attempt=attempt, sources=sources())
        marker = dest+'/complete.json'
        if (U.OUT/marker).exists() and U.marker(marker, identity, list(U.read(U.OUT/marker)['sha256'])):
            continue
        record = Science.materialize(runtime, attempt, baseline, cameras)
        cap = next(h['original_cap_ppm'] for h in runtime.hosts if int(h['tic']) == record['star'])
        record['original_possible'] = cap is None or record['depth_ppm'] <= cap
        record = Results.annotate(runtime, record, radii[record['star']])
        result, files = Science.replay(runtime, baseline, record, dest)
        if attempt['population'] == 'possible':
            parent = dict(record, depth_ppm=record['parent_depth_ppm'])
            parent['original_possible'] = cap is None or parent['depth_ppm'] <= cap
            parent = Results.annotate(runtime, parent, radii[record['star']])
            if parent['depth_ppm'] != record['depth_ppm']:
                _, more = Science.replay(runtime, baseline, parent, dest+'/parent')
                files.extend(more)
            else:
                U.save(dest+'/parent/outcome.json', dict(result, population='parent', reused=True))
                files.append(dest+'/parent/outcome.json')
        completed_task(dest, identity, lambda:files)


def summary_worker(campaign):
    Science = importlib.import_module('045h_science')
    Results = importlib.import_module('045h_results')
    runtime = D.open_runtime(campaign)
    baseline = background_events(runtime)
    scorer = Science.Scorer(runtime)
    ranked = scorer.rank(scorer.frame(baseline))
    mapping = Results.family_map(runtime, ranked)
    covered = Counter()
    for c, star, sector, product in mapping:
        family = mapping[c, star, sector, product]
        if product.endswith('-SAP'):
            family += '-SAP'
        covered[family] += 1
        covered['era_pre56' if sector < 56 else 'era_56_93' if sector <= 93 else 'era_94plus'] += 1
    alarm = Results.alarm_report(ranked, mapping, covered, retain_baseline=True)
    U.save(f'background-summary-{campaign}.json', alarm)
    if campaign == 'g2':
        U.save('known-windows-confirmation.json', Science.known_windows(runtime, baseline))


def launch_stage(mode, campaign):
    env = dict(os.environ, NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
    processes, streams = [], []
    started = time.monotonic()
    try:
        for slot in range(7 if mode != 'summary' else 1):
            handles = [(U.OUT/f'{mode}-{campaign}-{slot}.{arm}.log').open('ab') for arm in ('stdout', 'stderr')]
            streams.extend(handles)
            processes.append(subprocess.Popen([PY, '-I', '-B', str(HERE/'045h_run.py'), mode,
                '--campaign', campaign, '--slot', str(slot)], cwd=U.ROOT, env=env,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), stdout=handles[0], stderr=handles[1]))
        codes = [p.wait() for p in processes]
    finally:
        for stream in streams:
            stream.close()
    if any(codes):
        raise RuntimeError('Worker stage failed; seed and identical completed markers preserved')
    return time.monotonic()-started


def run(ref):
    seal = authorize(ref)
    read_guard(seal)
    plan, seed = seed_and_plan(ref, seal)
    now = datetime.now(timezone(timedelta(hours=3)))
    U.save('progress.json', dict(status='running', started=now.isoformat(), workers=7,
        expected_finish=(now+timedelta(hours=96)).isoformat()))
    stages = {}
    try:
        for mode in ('background', 'trials', 'summary'):
            for campaign in ('g2', 'g3'):
                stages[mode+'-'+campaign] = launch_stage(mode, campaign)
                U.save('progress.json', dict(status='running', stages=stages, workers=7,
                    expected_finish=(now+timedelta(hours=96)).isoformat()))
        rows = importlib.import_module('045h_results').collect(U, plan)
        hosts = sorted((h['campaign'], int(h['tic'])) for h in U.read(U.ROOT/'data/astra/045/hosts.json'))
        weights = U.load('045c_inference').host_weights(hosts, lambda c:U.uniform(seed, c))
        alarms = [U.read(U.OUT/f'background-summary-{c}.json') for c in ('g2', 'g3')]
        combined = dict(campaigns=dict(zip(('g2','g3'), alarms)), background={r:{a:sum(x['background'][r][a] for x in alarms) for a in ('real', 'flip')}
                                   for r in ('B', 'K')},
            new_alarms={a:sum(x['new_alarms'][a] for x in alarms) for a in ('real', 'flip')},
            protected_alarms={}, alarm_coverage_complete=True)
        for alarm in alarms:
            for label, counts in alarm['protected_alarms'].items():
                dest = combined['protected_alarms'].setdefault(label, dict(B_flip=0, K_flip=0, covered_visits=0))
                for key in dest:
                    dest[key] += counts[key]
        combined['alarm_coverage_complete'] = all(v['covered_visits'] > 0 for v in combined['protected_alarms'].values())
        result = importlib.import_module('045h_results').inference(rows, hosts, weights, combined)
        U.save('inference.json', result)
        U.save('progress.json', dict(status='complete', stages=stages, adoption='NOT ESTABLISHED'))
    except BaseException as error:
        U.save('progress.json', dict(status='failed', stages=stages, error=str(error), resume='identical tasks only'))
        raise


def main():
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use project Python -I -B')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('run', 'background', 'trials', 'summary'))
    p.add_argument('--merged-ref')
    p.add_argument('--campaign', choices=('g2', 'g3'))
    p.add_argument('--slot', type=int, choices=range(7), default=0)
    p.add_argument('--workers', type=int, choices=(7,), default=7)
    p.add_argument('--output', default='data/astra/045h')
    a = p.parse_args()
    if (U.ROOT/a.output).resolve() != U.OUT.resolve():
        raise PermissionError('Only 045h output permitted')
    print('ROOT='+str(U.ROOT), 'OUTPUT='+str(U.OUT), flush=True)
    if a.mode == 'run':
        run(a.merged_ref)
    else:
        raise RuntimeError(PRESEED_BLOCKER)
        seal = U.read(U.OUT/'execution-seal.json')
        if seal['status'] != 'QUALIFIED_AWAITING_CLAUDE_MERGE':
            raise RuntimeError('Unqualified worker execution refused')
        read_guard(seal)
        if a.mode == 'background':
            background_worker(a.campaign, a.slot)
        elif a.mode == 'trials':
            trial_worker(a.campaign, a.slot)
        else:
            summary_worker(a.campaign)


if __name__ == '__main__':
    main()
