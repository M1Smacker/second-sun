"""Bounded pre-seed qualification, seven isolated one-thread workers.

job detaches nothing itself; use Start-Process with hidden window and logs.
Workers read predetermined input metadata and choosing replays only.
No confirmation seed access or generation exists in this module.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import importlib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('045g_runtime')
U = D.U
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def sample():
    clean, _, _, hosts = D.adapter().physical_guard()
    rows = U.read(U.ROOT/'data/astra/044b/identity-sample.json')['rows']
    keys = sorted({(r['campaign'], int(r['tic']), int(r['sector'])) for r in rows
                   if int(r['tic']) in clean})
    if len(keys) < 7:
        raise RuntimeError('Not enough predetermined bounded visits for seven workers')
    return keys


def worker(slot, tasks):
    Science = importlib.import_module('045g_science')
    counts = Counter()
    started = time.monotonic()
    # Each process owns one campaign. Separate subprocess invocation per
    # campaign prevents mixing cached stage3 globals and audit hooks.
    campaigns = sorted({key[0] for key in tasks})
    if len(campaigns) != 1:
        raise RuntimeError('Worker schedule must be campaign-specific')
    campaign = campaigns[0]
    runtime = D.open_runtime(campaign)
    scorer = Science.Scorer(runtime)
    build = hashlib.sha256(json.dumps(source_hashes(), sort_keys=True).encode()).hexdigest()[:16]
    for index, (_, star, sector) in enumerate(tasks):
        dest = f'qualification/{build}/slot{slot}/visit{index}'
        identity = dict(task=[campaign, star, sector], sources=source_hashes())
        marker = dest+'/complete.json'
        marker_path = U.OUT/marker
        if marker_path.exists():
            done = U.read(marker_path)
            if U.marker(marker, identity, list(done['sha256'])):
                counts['resumed_visits'] += 1
                continue
        before = []
        base = U.ROOT/f'data/stage3_{campaign}/r1dev_{campaign}_seen_bcd29c7aabb0'
        made, files = Science.generated(runtime, dest, star, sector)
        raw_checks = 0
        for kind, _ in runtime.passes(star, sector):
            old = base/kind/f'{star}_{sector}.json'
            runtime.guard.allow_design_file(old)
            group = U.read(old)
            previous = Science.tag(runtime, group, kind)
            actual = [e for e in made if json.loads(e['raw_id'])[3] == kind]
            if Science.canonical(previous) != Science.canonical(actual):
                raise RuntimeError('Zero-injection raw event identity differs')
            before.extend(previous)
            raw_checks += 1
        ranked_before = scorer.rank(scorer.frame(before))
        ranked_after = scorer.rank(scorer.frame(made))
        if Science.canonical(ranked_before) != Science.canonical(ranked_after):
            raise RuntimeError('Zero-injection final event identity differs')
        U.save(dest+'/final.json', dict(before=ranked_before, after=ranked_after))
        files.append(dest+'/final.json')
        U.finish(marker, identity, files)
        counts['new_visits'] += 1
        counts['groups'] += raw_checks
        counts['final_records'] += len(ranked_after)
    U.save(f'qualification/{build}/worker{slot}.json', dict(status='complete', counts=dict(counts),
           seconds=time.monotonic()-started, source_hashes=source_hashes(), seed_accessed=False))


def source_hashes():
    names = ['045g_runtime.py', '045g_science.py', '045g_qualify.py', '045d_science.py', '045g_run.py', '045g_results.py',
             '045c_runtime.py', '045c_common.py', '045b_score.py', '045b_match_contract_check.py',
             '033_harness.py', '033_inputs.py', '033_radii.py', '033_policy.py',
             '033_scoring_rules.py', '040c_score.py', '040c_rules.py']
    return {name:U.digest(HERE/name) for name in names}


def job():
    U.protocol_bytes()
    sample_load = subprocess.run(['powershell.exe','-NoProfile','-Command',
        "$jobs = @(Get-Process python -ErrorAction SilentlyContinue); "
        r"$cpu = (Get-Counter '\Processor(_Total)\% Processor Time' -MaxSamples 1).CounterSamples[0].CookedValue; "
        "@{python_processes=$jobs.Count; cpu_percent=$cpu} | ConvertTo-Json -Compress"],
        cwd=U.ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    load = json.loads(sample_load.stdout)
    U.save('machine-load.json', load)
    if load['cpu_percent'] > 85:
        raise RuntimeError('CPU exceeds 85 percent; no seven-worker start')
    keys = sample()
    # Campaign-contiguous scheduling, assigned before looking at any flux.
    groups = {c:[k for k in keys if k[0] == c] for c in ('g2', 'g3')}
    allocations = {'g2':4, 'g3':3}
    assignments = []
    for campaign in ('g2', 'g3'):
        for slot in range(allocations[campaign]):
            assignments.append(groups[campaign][slot::allocations[campaign]])
    if len(assignments) != 7 or any(not a for a in assignments):
        raise RuntimeError('Seven-worker campaign schedule is empty')
    U.save('qualification-schedule.json', assignments)
    D.adapter().prepare_sources()
    now = datetime.now(timezone(timedelta(hours=3)))
    U.save('progress.json', dict(status='bounded_qualification_running', workers=7,
        started=now.isoformat(), expected_finish=(now+timedelta(minutes=45)).isoformat(),
        seed_accessed=False))
    env = dict(os.environ, NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
    handles, processes = [], []
    started = time.monotonic()
    try:
        for slot in range(7):
            stdout = (U.OUT/f'worker{slot}.stdout.log').open('wb')
            stderr = (U.OUT/f'worker{slot}.stderr.log').open('wb')
            handles.extend((stdout, stderr))
            processes.append(subprocess.Popen([PY, '-I', '-B', str(HERE/'045g_qualify.py'),
                'worker', '--slot', str(slot)], cwd=U.ROOT, env=env, stdout=stdout, stderr=stderr))
        codes = [p.wait() for p in processes]
    finally:
        for stream in handles:
            stream.close()
    elapsed = time.monotonic()-started
    result = dict(status='complete' if codes == [0]*7 else 'failed', exit_codes=codes,
                  workers=7, wall_seconds=elapsed, planned_visits=len(keys),
                  sources=source_hashes(), seed_accessed=False)
    result['build'] = hashlib.sha256(json.dumps(source_hashes(), sort_keys=True).encode()).hexdigest()[:16]
    U.save('qualification-runtime.json', result)
    U.save('progress.json', result)
    print(json.dumps(result), flush=True)
    if codes != [0]*7:
        raise RuntimeError('Bounded qualification failed; inspect completed worker errors')


def main():
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use project Python -I -B')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=('job', 'worker'))
    p.add_argument('--slot', type=int)
    a = p.parse_args()
    print('ROOT='+str(U.ROOT), 'OUTPUT='+str(U.OUT), flush=True)
    if a.command == 'job':
        job()
    else:
        # Read schedule before installing the science audit hook.
        schedule = U.read(U.OUT/'qualification-schedule.json')
        assigned = [tuple(x) for x in schedule[a.slot]]
        Run = importlib.import_module('045g_run')
        Run.read_guard(U.read(U.OUT/'execution-seal.json'))
        worker(a.slot, assigned)


if __name__ == '__main__':
    main()
