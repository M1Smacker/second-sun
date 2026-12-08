import sys
from pathlib import Path
import importlib
sys.path.insert(0, str(Path(__file__).resolve().parent))
importlib.import_module('048g_qualification').install()
"""Made-up qualification, actual interrupted-child resume and red mutations."""
import argparse
from collections import Counter
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('048gq_runtime')
U = D.U
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def child(interrupt=False):
    name = 'resume-fixture/output.json'
    identity = dict(task='made_up_048gq', version=1)
    if U.marker('resume-fixture/complete.json', identity, [name]):
        return
    U.save(name, dict(value='incomplete'))
    U.save('resume-fixture/started.json', dict(started=True))
    if interrupt:
        time.sleep(60)
    U.save(name, dict(value='complete'))
    U.finish('resume-fixture/complete.json', identity, [name])


def main():
    U.OUT.mkdir(parents=True, exist_ok=True)
    D.adapter().physical_guard()
    import numpy as np
    I = importlib.import_module('045c_inference')
    J = importlib.import_module('045d_inference')
    S = importlib.import_module('045b_score')
    P = importlib.import_module('045c_driver')
    hosts = [('madeup', i) for i in range(696)]
    weights = np.ones((10000, 696), dtype=np.int16)
    weights[:5000, 0] = 2; weights[:5000, 1] = 0
    weights[5000:, 0] = 0; weights[5000:, 1] = 2
    rows = [dict(population='possible', campaign='madeup', trial=2*b+i,
                 bin=b, star=i, observed=True, tmag=12., original_possible=True,
                 depth_ppm=4000., real=dict(B=bool(i), K=not bool(i)),
                 flip=dict(B=not bool(i), K=bool(i))) for b in range(5) for i in (0, 1)]
    out = J.report(rows, hosts, weights)
    assert out['possible']['real']['interval'] == [-100., 100.]
    assert out['strata']['faint']['real_minus_flip_gain']['interval'] == [-200., 200.]
    assert out['protected_recovery']['faint']['n'] == 10
    assert out['strata']['cap:no_cap']['real']['status'] == 'NOT ESTABLISHED'
    # Independent direct loop, no scorer/pipeline imports, same host draws.
    scalar = []
    for w in (weights[0], weights[-1]):
        differences = []
        for b in range(5):
            selected = [r for r in rows if r['bin'] == b]
            num = sum(w[r['star']]*(int(r['real']['K'])-int(r['real']['B'])
                      -int(r['flip']['K'])+int(r['flip']['B'])) for r in selected)
            den = sum(w[r['star']] for r in selected)
            differences.append(100*num/den)
        scalar.append(sum(differences)/5)
    assert sorted(scalar) == out['strata']['faint']['real_minus_flip_gain']['interval']
    fake_hosts = [dict(tic=str(i), campaign='madeup', period=[6, 11, 15, 22, 30][i%5],
                      possible_input_eligible=True, original_cap_ppm=None,
                      original_radius=None, binary_epoch=0., tmag=12.) for i in range(696)]
    visits = [dict(tic=str(i), campaign='madeup', available=True, sector=1) for i in range(696)]
    order = lambda c:hashlib.sha256(json.dumps(c).encode()).digest()
    plan = P.plan(fake_hosts, visits, order, lambda c:.5)
    assert Counter(r['population'] for r in plan['attempts']) == dict(possible=2000, T156=2000, reference=400)
    toy = dict(tic=0, primary=True, kind='real', snr=8., center=0.)
    assert S.recovery_matches(toy, (0., .2), 0, 'real')
    assert not S.recovery_matches(dict(toy, center=.16), (0., .2), 0, 'real')
    # Mutate the actual predicate source, then show the original witness red.
    import inspect
    scope = {}
    mutant = inspect.getsource(S.recovery_matches).replace('<= truth[1]/2', '>= truth[1]/2')
    assert mutant != inspect.getsource(S.recovery_matches)
    exec(compile(mutant, '<deliberately wrong comparator>', 'exec'), scope)
    mutation_red = not scope['recovery_matches'](toy, (0., .2), 0, 'real')
    assert mutation_red
    # A real child is terminated by its creator before a completion marker.
    fixture = U.OUT/'resume-fixture'
    fixture.mkdir(exist_ok=True)
    if (fixture/'complete.json').exists() or (fixture/'started.json').exists():
        raise RuntimeError('Resume fixture already used; preserve evidence instead of rewriting')
    child_process = subprocess.Popen([PY, '-I', '-B', str(Path(__file__)), '--resume-child', '--interrupt'],
        cwd=U.ROOT, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        deadline = time.monotonic()+20
        while not (fixture/'started.json').exists() and time.monotonic() < deadline:
            if child_process.poll() is not None:
                raise RuntimeError('Fixture child exited before interruption')
            time.sleep(.05)
        if not (fixture/'started.json').exists():
            raise RuntimeError('Fixture child never started')
    finally:
        if child_process.poll() is None:
            child_process.terminate()
        killed_code = child_process.wait()
    assert not (fixture/'complete.json').exists()
    subprocess.run([PY, '-I', '-B', str(Path(__file__)), '--resume-child'], cwd=U.ROOT, check=True)
    before = (fixture/'complete.json').read_bytes()
    subprocess.run([PY, '-I', '-B', str(Path(__file__)), '--resume-child'], cwd=U.ROOT, check=True)
    assert (fixture/'complete.json').read_bytes() == before
    assert U.read(fixture/'output.json')['value'] == 'complete'
    U.save('resume-fixture/output.json', dict(value='corrupted'))
    corruption_red = False
    try:
        child()
    except RuntimeError:
        corruption_red = True
    assert corruption_red
    result = dict(status='MADE_UP_CHECKS_PASS', planned_attempts=4400,
        paired_interval=out['possible']['real']['interval'],
        fairness_contrast_interval=out['strata']['faint']['real_minus_flip_gain']['interval'],
        independent_scalar_agrees=True, actual_child_interrupted=True,
        interrupted_child_exit_code=killed_code, resumed_complete=True,
        second_resume_unchanged=True, comparator_mutation_red=mutation_red,
        output_corruption_red=corruption_red, seed_accessed=False,
        exclusions=['Not complete confirmation-driver qualification', 'Not independent review'])
    U.save('synthetic-checks.json', result)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--resume-child', action='store_true')
    p.add_argument('--interrupt', action='store_true')
    a = p.parse_args()
    if a.resume_child:
        child(a.interrupt)
    else:
        main()
