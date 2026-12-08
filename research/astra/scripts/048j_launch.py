"""Owned coordinator; synchronous children, terminal receipt, never seed access."""
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/048j'
PY=r'D:\second-sun\.venv\Scripts\python.exe'


def main():
    now=datetime.now().astimezone()
    receipt=dict(status='running',pid=os.getpid(),started=now.isoformat(),
        expected_finish=(now+timedelta(hours=1)).isoformat(),
        timing_uncertain=True,seed_accessed=False,steps=[])
    def save():
        (OUT/'controller.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    save()
    env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    for mode in ('scan','finish'):
        with (OUT/f'controller-{mode}.stdout.log').open('wb') as stdout, (OUT/f'controller-{mode}.stderr.log').open('wb') as stderr:
            code=subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/048j_control.py'),mode],
                cwd=ROOT,env=env,stdout=stdout,stderr=stderr).returncode
        receipt['steps'].append(dict(mode=mode,exit_code=code))
        if code:
            receipt['status']='STOPPED'
            break
    else:
        progress=json.loads((OUT/'progress.json').read_text(encoding='utf-8'))
        receipt['status']=progress['status']
    receipt['finished']=datetime.now().astimezone().isoformat()
    receipt['children_ended']=True
    save()
    print(json.dumps(receipt),flush=True)


if __name__=='__main__':
    main()
