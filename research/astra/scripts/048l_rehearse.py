"""Produce fixture, interrupt an owned CLI worker, resume and measure the tree.

No production service is called. Runtime/memory numbers describe synthetic
orchestration, never a forecast of raw-light processing.
"""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
P = importlib.import_module('048l_preflight')
F = importlib.import_module('048l_fixture')
OUT = P.OUT


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8', newline='\n')


def prepare(output):
    output.mkdir(parents=True, exist_ok=False)
    root = output/'inputs'
    package_dir = root/'data/astra/045'
    hosts, visits = [], []
    for i in range(696):
        c, b = ('g2' if i % 2 == 0 else 'g3'), i % 5
        h = dict(tic=str(i+1), campaign=c, period=[7,12,17,24,32][b],
                 binary_epoch=0., original_radius=1., original_cap_ppm=None,
                 possible_input_eligible=True, tmag=13.)
        hosts.append(h)
        visits.append(dict(tic=h['tic'], campaign=c, sector=1, available=True, author='SPOC'))
    save(package_dir/'hosts.json', hosts)
    save(package_dir/'visits.json', visits)
    paths = list(HERE.glob('048l*.py')) + [HERE/(n+'.py') for n in (
        '045_verify','045c_common','045h_run','045h_results','045h_inference',
        '045c_driver','045c_inference','045d_inference','045b_score')]
    sources = {}
    for path in paths:
        name = path.relative_to(P.ROOT).as_posix()
        target = root/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
        sources[name] = P.digest(target)
    save(package_dir/'input-hashes.json', dict(sources=sources, files={}))
    package = dict(status='LOCK_INPUTS_ONLY_NO_SEED', counts=dict(hosts=696),
        artifacts={n:P.digest(package_dir/n) for n in ('hosts.json','visits.json','input-hashes.json')})
    save(package_dir/'package.json', package)
    lock = root/'research/astra/k-confirmation/LOCK.md'
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text('SYNTHETIC ONLY. Package SHA256: `'+P.digest(package_dir/'package.json')+'`\n', encoding='utf-8')
    for name in sources.keys() | {'research/astra/k-confirmation/LOCK.md'}:
        obj = output/'objects'/name
        obj.parent.mkdir(parents=True, exist_ok=True)
        obj.write_bytes((root/name).read_bytes())
    seal = dict(status='QUALIFIED_AWAITING_CLAUDE_MERGE', synthetic_only=True,
        qualification={k:True for k in P.REQUIRED+P.NEW_REQUIRED},
        sources=sources, sha256=dict(sources),
        protocol={'research/astra/k-confirmation/LOCK.md':P.digest(lock)},
        **{'dump-only-references':{}, 'qualification_evidence':{}})
    for path in package_dir.iterdir():
        seal['sha256'][path.relative_to(root).as_posix()] = P.digest(path)
    save(output/'fixture-seal.json', seal)
    return P.digest(output/'fixture-seal.json')


def command(output, digest, *extra):
    return [sys.executable, '-I', '-B', str(HERE/'048l_run.py'), 'run',
        '--rehearsal', '--merged-ref', F.REF, '--execution-seal',
        (output/'fixture-seal.json').relative_to(P.ROOT).as_posix(),
        '--seal-sha256', digest, '--output', output.relative_to(P.ROOT).as_posix(),
        '--workers', '7', *extra]


def main():
    W = importlib.import_module('048l_winmem')
    print('ROOT='+str(P.ROOT), 'OUTPUT='+str(OUT), flush=True)
    P.wait_memory()
    output = OUT/'rehearsal'/('cli-'+str(1+len(list((OUT/'rehearsal').glob('cli-*')))))
    digest = prepare(output)
    save(output/'kill-request.json', dict(synthetic=True))
    env = dict(os.environ, NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
    peak_rss = peak_private = max_children = 0
    min_free = P.free_gib()
    killed = False
    durations = []
    for resume in (False, True):
        started = time.monotonic()
        with (output/('resume.log' if resume else 'first.log')).open('wb') as log:
            proc = subprocess.Popen(command(output, digest, *(['--resume'] if resume else [])),
                cwd=P.ROOT, env=env, stdout=log, stderr=log,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            try:
                while proc.poll() is None:
                    tree = W.children(proc.pid)
                    max_children = max(max_children, len(tree))
                    rss = private = 0
                    for pid in {proc.pid}|tree:
                        r,p = W.memory(pid)
                        rss += r
                        private += p
                    peak_rss = max(peak_rss, rss)
                    peak_private = max(peak_private, private)
                    min_free = min(min_free, P.free_gib())
                    reached = output/'kill-reached.json'
                    if not resume and not killed and reached.exists():
                        pid = P.read(reached)['pid']
                        if pid not in tree:
                            raise RuntimeError('Refusing to stop a process not owned by rehearsal')
                        W.terminate(pid, proc.pid)
                        killed = True
                    if time.monotonic()-started > 600:
                        raise RuntimeError('Bounded rehearsal exceeded ten minutes')
                    time.sleep(.2)
            finally:
                if proc.poll() is None:
                    for child in W.children(proc.pid):
                        W.terminate(child, proc.pid)
                    proc.kill()
                    proc.wait()
        durations.append(time.monotonic()-started)
        if (not resume and (proc.returncode == 0 or not killed)) or (resume and proc.returncode != 0):
            raise RuntimeError('Unexpected CLI result; inspect scratch log')
        if not resume:
            assert P.read(output/'progress.json')['status'] == 'failed'
            seed_hash = P.digest(output/'seed.bin')
            plan_hash = P.digest(output/'attempt-plan.json')
            markers = {p.relative_to(output).as_posix():P.digest(p)
                       for p in output.glob('background/**/complete.json')}
            assert markers
    assert P.digest(output/'seed.bin') == seed_hash
    assert P.digest(output/'attempt-plan.json') == plan_hash
    assert all(P.digest(output/name) == h for name,h in markers.items())
    progress = P.read(output/'progress.json')
    assert progress['status'] == 'complete' and len(progress['stages']) == 6
    result = P.read(output/'inference.json')
    receipts = [P.read(p) for p in output.glob('cli-completed-*.json')]
    assert len(receipts)==31
    for mode in ('background','trials','summary'):
        for campaign in ('g2','g3'):
            selected = [r for r in receipts if r['mode']==mode and r['campaign']==campaign]
            assert sorted(r['slot'] for r in selected)==list(range(1 if mode=='summary' else 7))
            assert all(r['numba_threads']=='1' for r in selected)
    assert result['decision']['adoption'] == 'NOT ESTABLISHED'
    assert result['decision']['prewritten_line'] == 'NOT YET, quantitative gates not established'
    receipt = dict(status='passed', synthetic_only=True, workers=7, peak_descendant_processes=max_children,
        killed_worker_resume=killed, completed_markers_preserved=len(markers),
        original_collect_and_inference=True, original_driver=True,
        seed_and_plan_byte_identity=True, durations_seconds=durations,
        successful_cli_receipts=len(receipts), fixture_output=output.relative_to(P.ROOT).as_posix(),
        peak_tree_rss_gib=peak_rss/2**30, peak_tree_private_gib=peak_private/2**30,
        minimum_free_gib=min_free, stages=progress['stages'],
        worker_modes=['background','trials','summary'],
        verdict=result['decision']['prewritten_line'],
        production_throughput_established=False,
        limitations=['Light/scoring/catalogue services are synthetic',
                    'Synthetic memory and throughput do not predict production science'])
    save(OUT/'cli-rehearsal.json', receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
