"""Repeat the inherited predetermined raw identity slice via the new adapter.

This qualification-only entry cannot create a seed or run confirmation. Seven
one-thread workers use exactly the inherited sample, guards and identity test.
"""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
P = importlib.import_module('048l_preflight')
OUT = P.OUT/'production-probe'


def setup():
    P.wait_memory()
    U = importlib.import_module('045c_common')
    U.OUT = OUT
    seal = P.read(P.OUT/'execution-seal.json')
    importlib.import_module('048j_dump_guard').install(U,seal)
    Run = importlib.import_module('048l_loader').install(OUT,qualification=True)
    Q = importlib.import_module('048jq_qualify')
    return U,Run,Q


def main():
    print('ROOT='+str(P.ROOT),'OUTPUT='+str(OUT),flush=True)
    # Independent outer write fence, before any imported harness can relocate.
    def writes(event,args):
        paths = []
        if event=='open' and not isinstance(args[0],int) and args[2] & (
                os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
            paths = [args[0]]
        elif event in ('os.mkdir','os.remove','os.rmdir','os.chmod','os.utime'):
            paths = [args[0]]
        elif event=='os.rename':
            paths = args[:2]
        for path in paths:
            if not Path(os.path.abspath(os.fsdecode(path))).resolve().is_relative_to(P.OUT.resolve()):
                raise PermissionError('Qualification write outside 048l2 refused')
    sys.addaudithook(writes)
    OUT.mkdir(parents=True,exist_ok=True)
    if len(sys.argv)>1:
        U,Run,Q = setup()
        slot = int(sys.argv[1])
        tasks = U.read(OUT/'schedule.json')[slot]
        Q.worker(slot,tasks)
        return
    W = importlib.import_module('048l_winmem')
    U,Run,Q = setup()
    keys = Q.sample()
    tasks = []
    for campaign,n in (('g2',4),('g3',3)):
        group = [k for k in keys if k[0]==campaign]
        tasks.extend(group[i::n] for i in range(n))
    assert len(tasks)==7 and all(tasks)
    U.save('schedule.json',tasks)
    env = dict(os.environ,NUMBA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
               MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
    children,streams = [],[]
    started = time.monotonic()
    peak_rss = peak_private = 0
    min_free = P.free_gib()
    try:
        for slot in range(7):
            log = (OUT/f'worker-{slot}.log').open('wb')
            streams.append(log)
            children.append(subprocess.Popen([sys.executable,'-I','-B',str(Path(__file__).resolve()),str(slot)],
                cwd=P.ROOT,env=env,stdout=log,stderr=log,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)))
        while any(c.poll() is None for c in children):
            pids = {c.pid for c in children if c.poll() is None}
            for pid in list(pids):
                pids.update(W.children(pid))
            memory = [W.memory(pid) for pid in pids]
            peak_rss = max(peak_rss,sum(m[0] for m in memory))
            peak_private = max(peak_private,sum(m[1] for m in memory))
            min_free = min(min_free,P.free_gib())
            if time.monotonic()-started>600:
                raise RuntimeError('Raw slice exceeded ten-minute bound')
            time.sleep(.2)
        codes = [c.wait() for c in children]
    finally:
        for c in children:
            if c.poll() is None:
                for pid in W.children(c.pid):
                    W.terminate(pid,c.pid)
                c.terminate()
                c.wait()
        for stream in streams:
            stream.close()
    elapsed = time.monotonic()-started
    counts = {}
    for file in OUT.glob('qualification/*/worker*.json'):
        item = U.read(file)
        for k,v in item['counts'].items():
            counts[k] = counts.get(k,0)+v
    receipt = dict(status='passed' if codes==[0]*7 else 'failed',exit_codes=codes,
        workers=7,numba_threads=1,wall_seconds=elapsed,planned_visits=len(keys),counts=counts,
        peak_worker_tree_rss_gib=peak_rss/2**30,peak_worker_tree_private_gib=peak_private/2**30,
        minimum_free_gib=min_free,seed_accessed=False,
        scope='Inherited predetermined raw zero-identity sample via new adapter',
        excludes=['injected trial full context','bootstrap','full-run contention and I/O inventory'])
    U.save('measurement.json',receipt)
    print(json.dumps(receipt),flush=True)
    if codes != [0]*7:
        raise RuntimeError('Raw qualification refused; no execution seal')


if __name__=='__main__':
    main()
