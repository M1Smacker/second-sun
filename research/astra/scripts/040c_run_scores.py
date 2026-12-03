"""One-worker choosing scores; no new planet draws or confirmation data."""
from datetime import datetime,timedelta,timezone
import json
import os
from pathlib import Path
import subprocess

ROOT=Path('D:/second-sun-astra')
OUT=ROOT/'data/astra/040c'
PY='D:/second-sun/.venv/Scripts/python.exe'


def main():
    now=datetime.now(timezone(timedelta(hours=3)))
    state=dict(status='running',started=now.isoformat(),expected_finish=(now+timedelta(hours=2)).isoformat(),
               estimate='Unmeasured conservative two-hour saved-score estimate',workers=1)
    def save():
        (OUT/'score-progress.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    save()
    try:
        for mode in ('V0','V2'):
            for campaign in ('g2','g3'):
                state['stage']=f'{campaign}/{mode}'
                save()
                with (OUT/f'score-{campaign}-{mode}.log').open('w',encoding='utf-8') as log:
                    result=subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/040c_score.py'),campaign,mode],
                        cwd=ROOT,env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'),stdout=log,stderr=subprocess.STDOUT)
                if result.returncode:
                    raise RuntimeError('Score failed: '+state['stage'])
        state['status']='complete'
    except Exception as e:
        state.update(status='failed',error=str(e))
        raise
    finally:
        save()


if __name__=='__main__':
    main()
