"""Serial detached T194 pool qualification. No draw, scoring, Git writes or seal.

All private files remain in 046b. Run once with project Python -I -B.
Read progress only after expected finish or an explicit continuation request.
"""
from datetime import datetime,timedelta,timezone
import hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/046b'
SCRIPTS=ROOT/'research/astra/scripts'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(x):
    p=OUT/'progress.json'; temp=OUT/'progress.pending.json'
    temp.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8'); temp.replace(p)
def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    assert ROOT==Path('D:/second-sun-astra4')
    assert OUT.resolve()==(ROOT/'data').resolve()/'astra/046b'
    if (OUT/'progress.json').exists(): raise RuntimeError('Job already registered, review before restart')
    now=datetime.now(timezone(timedelta(hours=3)))
    state=dict(status='running',stage='starting',started=now.isoformat(),
        expected_finish=(now+timedelta(hours=24)).isoformat(),
        estimate='UNCERTAIN scheduling allowance, not measured full-pool throughput',
        workers=1,numba_threads=2,draw_performed=False,scoring_performed=False,
        pid=os.getpid(),source_sha256={p.name:sha(p) for p in SCRIPTS.glob('046*.py')},
        inventory_sha256=sha(OUT/'unqualified-candidates.json'))
    save(state)
    try:
        for camp in ('g2','g3'):
            state['stage']='prepare-'+camp; save(state)
            for name,h in state['source_sha256'].items():
                if sha(SCRIPTS/name)!=h: raise RuntimeError('Source changed during qualification')
            with (OUT/f'prepare-{camp}.out.log').open('w',encoding='utf-8') as out, (OUT/f'prepare-{camp}.err.log').open('w',encoding='utf-8') as err:
                code=subprocess.run([sys.executable,'-I','-B',str(SCRIPTS/'046b_prepare.py'),camp],
                    cwd=ROOT,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW).returncode
            if code: raise RuntimeError('Campaign preparation failed, inspect private log')
            state.setdefault('qualified_sha256',{})[camp]=sha(OUT/f'qualified-{camp}.json'); save(state)
        state.update(status='complete',stage='POOLS READY, DRAW STILL REQUIRED')
    except Exception as exc:
        state.update(status='failed',error=type(exc).__name__+': '+str(exc)); raise
    finally:
        state['updated']=datetime.now(timezone(timedelta(hours=3))).isoformat(); save(state)
if __name__=='__main__': main()
