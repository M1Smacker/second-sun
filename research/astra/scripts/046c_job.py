"""Resume only G3, with terminal progress and private logs. No draw or score."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
import json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'data/astra/046c'
def save(state):
    (OUT/'progress.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
def main():
    if (OUT/'progress.json').exists(): raise RuntimeError('Already launched')
    now=datetime.now(timezone(timedelta(hours=3)))
    state=dict(status='running',stage='prepare-g3',pid=os.getpid(),workers=1,numba_threads=2,
        started=now.isoformat(),expected_finish=(now+timedelta(minutes=15)).isoformat(),
        estimate='UNCERTAIN 15 minute allowance from partial G3 throughput',draw_performed=False,scoring_performed=False)
    save(state)
    try:
        with (OUT/'prepare-g3.out.log').open('w',encoding='utf-8') as out,(OUT/'prepare-g3.err.log').open('w',encoding='utf-8') as err:
            code=subprocess.run([sys.executable,'-I','-B',str(ROOT/'research/astra/scripts/046c_prepare.py'),'g3'],
                cwd=ROOT,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW).returncode
        if code: raise RuntimeError('G3 failed; inspect private log')
        state.update(status='complete',stage='pools complete; draw pending')
    except Exception as exc:
        state.update(status='failed',error=str(exc));raise
    finally:
        state['updated']=datetime.now(timezone(timedelta(hours=3))).isoformat();save(state)
if __name__=='__main__': main()
