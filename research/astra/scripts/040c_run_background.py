"""Sequential saved-event background rescores, one worker and no new draws."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess

ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040c'
PY = 'D:/second-sun/.venv/Scripts/python.exe'


def main():
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='running', started=now.isoformat(), expected_finish=(now+timedelta(minutes=20)).isoformat(),
                 estimate='Unmeasured conservative estimate for four saved background rescores', workers=1)
    def save():
        (OUT/'background-progress.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    save()
    try:
        for floor in ('7','6'):
            for campaign in ('g2','g3'):
                state['stage'] = f'{campaign} floor {floor}'
                save()
                with (OUT/f'background-{campaign}-{floor}.log').open('w',encoding='utf-8') as log:
                    p = subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/040c_background.py'),campaign,floor],
                        cwd=ROOT,env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'),stdout=log,stderr=subprocess.STDOUT)
                if p.returncode:
                    raise RuntimeError('Background worker failed: '+state['stage'])
        state['status'] = 'complete'
    except Exception as e:
        state.update(status='failed',error=str(e))
        raise
    finally:
        save()


if __name__ == '__main__':
    main()
