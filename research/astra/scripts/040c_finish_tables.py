"""Automatic dependency-gated tables; leaves scientific selection to review."""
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
    state=dict(status='waiting',started=now.isoformat(),expected_finish=(now+timedelta(hours=7)).isoformat(),
               estimate='Unmeasured dependency estimate, includes six-hour D2 replay')
    def save():
        (OUT/'tables-progress.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    def ready(name):
        progress=json.loads((OUT/f'{name}-progress.json').read_text(encoding='utf-8'))
        if progress['status']=='failed':
            raise RuntimeError(name+' prerequisite failed')
        return progress['status']=='complete'
    def run(script,args=()):
        state.update(status='running',stage=script+' '+' '.join(args))
        save()
        suffix='all' if '--d2' in args else 'saved'
        with (OUT/f'{script}-{suffix}.log').open('w',encoding='utf-8') as log:
            result=subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts'/f'{script}.py'),*args],cwd=ROOT,
                env=dict(os.environ,NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'),stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError('Table failed: '+script)
    save()
    try:
        while not (ready('background') and ready('score')):
            time.sleep(60)
        run('040c_alarm_summary',('--stacks','--scores'))
        run('040c_planet_summary')
        run('040c_subgroups')
        state.update(status='waiting',stage='D2 replay',saved_tables_complete=True)
        save()
        while not ready('d2'):
            time.sleep(60)
        run('040c_planet_summary',('--d2',))
        run('040c_subgroups',('--d2',))
        state['status']='complete'
    except Exception as e:
        state.update(status='failed',error=str(e))
        raise
    finally:
        save()


if __name__=='__main__':
    main()
