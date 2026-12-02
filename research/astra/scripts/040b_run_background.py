"""One-worker background-only stack price, no healthy-job polling."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess

ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040b'
PY = 'D:/second-sun/.venv/Scripts/python.exe'


def main():
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='running',stage='choosing background stacks',started=now.isoformat(),
                 expected_finish=(now+timedelta(minutes=15)).isoformat(),
                 estimate='Conservative unmeasured 15-minute estimate; four one-worker saved-event rescores',workers=1)
    def save():
        (OUT/'progress.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    save()
    try:
        for floor in ('7','6'):
            for campaign in ('g2','g3'):
                state['stage'] = f'background {campaign} floor {floor}'
                save()
                with (OUT/f'background-{campaign}-{floor}.log').open('w',encoding='utf-8') as log:
                    result = subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/040b_background.py'),campaign,floor],
                        cwd=ROOT,env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'),stdout=log,stderr=subprocess.STDOUT)
                if result.returncode:
                    raise RuntimeError('Worker failed: '+state['stage'])
        state['status']='complete'
    except Exception as error:
        state.update(status='failed',error=str(error))
        raise
    finally:
        save()


if __name__=='__main__':
    main()
