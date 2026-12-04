"""Background qualification driver. No polling. All child output is private.

Run project Python -I -B research/astra/scripts/044d_identity_job.py.
This is not the paired-plant science runner.
"""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/044d'
PY=r'D:\second-sun\.venv\Scripts\python.exe'


def save(state):
    temporary=OUT/'progress.pending.json'
    temporary.write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    temporary.replace(OUT/'progress.json')


def main():
    now=datetime.now(timezone(timedelta(hours=3)))
    state=dict(status='running',stage='raw-light g3 identity',started=now.isoformat(),
               expected_finish=(now+timedelta(minutes=30)).isoformat(),
               estimate='Unmeasured conservative allowance',workers=1,
               science_started=False)
    save(state)
    try:
        with (OUT/'identity-g3.log').open('w',encoding='utf-8') as log:
            result=subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/044d_qualify.py'),
                                   'identity','g3'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                                   env=dict(os.environ,NUMBA_NUM_THREADS='2'))
        if result.returncode:
            raise RuntimeError('g3 qualification refused; inspect private identity-g3.log')
        state.update(status='complete',stage='raw group identity complete; science not started')
    except Exception as exc:
        state.update(status='failed',error=str(exc))
        raise
    finally:
        state['finished']=datetime.now(timezone(timedelta(hours=3))).isoformat()
        save(state)


if __name__=='__main__':main()
