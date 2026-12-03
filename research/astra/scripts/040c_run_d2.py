"""One raw replay worker, automatic gates, no model polling or new draws."""
from datetime import datetime,timedelta,timezone
import json
import os
from pathlib import Path
import subprocess
import time

ROOT=Path('D:/second-sun-astra')
OUT=ROOT/'data/astra/040c'
PY='D:/second-sun/.venv/Scripts/python.exe'


def main():
    now=datetime.now(timezone(timedelta(hours=3)))
    state=dict(status='waiting',started=now.isoformat(),expected_finish=(now+timedelta(hours=6)).isoformat(),
               estimate='Unmeasured six-hour replay estimate; one worker',workers=1)
    def save():
        (OUT/'d2-progress.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    save()
    try:
        # Dependency wait lives in the supervisor, not in model progress turns.
        while True:
            prior=json.loads((OUT/'background-progress.json').read_text(encoding='utf-8'))
            if prior['status']=='failed':
                raise RuntimeError('Background identity prerequisite failed')
            if prior['status']=='complete':
                break
            time.sleep(60)
        for campaign in ('g2','g3'):
            for identity in (True,False):
                stage=f'generate-{campaign}-'+('identity' if identity else 'choosing')
                state.update(status='running',stage=stage)
                save()
                args=[PY,'-I','-B',str(ROOT/'research/astra/scripts/040c_generate.py'),campaign]+(['--identity'] if identity else [])
                with (OUT/f'{stage}.log').open('w',encoding='utf-8') as log:
                    result=subprocess.run(args,cwd=ROOT,env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'),stdout=log,stderr=subprocess.STDOUT)
                if result.returncode:
                    raise RuntimeError('Replay failed: '+stage)
            state['stage']=f'score-{campaign}-D2'
            save()
            with (OUT/f'score-{campaign}-D2.log').open('w',encoding='utf-8') as log:
                result=subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/040c_d2_score.py'),campaign],cwd=ROOT,
                    env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'),stdout=log,stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError('D2 choosing scorer failed')
        state['status']='complete'
    except Exception as e:
        state.update(status='failed',error=str(e))
        raise
    finally:
        save()


if __name__=='__main__':
    main()
