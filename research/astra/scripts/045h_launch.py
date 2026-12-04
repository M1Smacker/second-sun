"""Launch only pre-seed qualification as a detached, hidden Windows process."""
from datetime import datetime, timedelta, timezone
import importlib
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045h_runtime')
U = D.U


def main():
    if os.name != 'nt' or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Windows project Python -I -B required')
    path = U.OUT/'launch.json'
    if path.exists():
        raise RuntimeError('Qualification already launched; refuse duplicate')
    # Do not launch qualification before the local regression suite completes.
    for name in ('amendment-checks.json', 'input-guard-checks.json',
                 'integration-checks.json', 'driver-checks.json'):
        if U.read(U.OUT/name)['status'] != 'passed':
            raise RuntimeError('Missing passing check: '+name)
    command = [r'D:\second-sun\.venv\Scripts\python.exe', '-I', '-B',
               str(U.SCRIPTS/'045h_chain.py')]
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='launching', command=command, started=now.isoformat(),
        expected_finish=(now+timedelta(hours=8)).isoformat(),
        estimate='UNCERTAIN pre-seed qualification only', seed_accessed=False)
    U.save('progress.json', state)
    with (U.OUT/'chain.stdout.log').open('wb') as out, (U.OUT/'chain.stderr.log').open('wb') as err:
        child = subprocess.Popen(command, cwd=U.ROOT, stdin=subprocess.DEVNULL,
            stdout=out, stderr=err, close_fds=True,
            env=dict(os.environ, NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
                     OMP_NUM_THREADS='1', MKL_NUM_THREADS='1'),
            creationflags=(subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
                           | subprocess.CREATE_BREAKAWAY_FROM_JOB))
    state.update(status='launched', pid=child.pid)
    U.save('launch.json', state)
    print(dict(status='preseed_qualification_launched', pid=child.pid,
        expected_finish=state['expected_finish'], seed_accessed=False), flush=True)


if __name__ == '__main__':
    main()
