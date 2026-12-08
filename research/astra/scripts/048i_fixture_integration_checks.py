import sys
from pathlib import Path
import importlib
sys.path.insert(0, str(Path(__file__).resolve().parent))
importlib.import_module('048i_qualification').install()
"""No-seed integration checks: aggregation, alarm ledger and driver transaction."""
import argparse
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
D=importlib.import_module('048iq_runtime')
U=D.U
PY=r'D:\second-sun\.venv\Scripts\python.exe'


FIXTURE = 'driver-fixture/'+(sys.argv[3] if len(sys.argv)>3 and sys.argv[1]=='child' else 'unused')


def fixture_child():
    Run=importlib.import_module('048iq_run')
    def produce():
        U.save(FIXTURE+'/started.json',dict(started=True))
        if '--interrupt' in sys.argv:
            time.sleep(60)
        U.save(FIXTURE+'/value.json',dict(result='complete'))
        return [FIXTURE+'/value.json']
    Run.completed_task(FIXTURE,dict(task='driver_transaction',version=1),produce)


def main():
    D.adapter().physical_guard()
    import numpy as np
    R=importlib.import_module('048iq_results')
    Run=importlib.import_module('048iq_run')
    # Exercise the actual collector with a full-sized in-memory result store.
    attempts=[]; store={}
    for population,n in (('possible',2000),('T156',2000),('reference',400)):
        for trial in range(n):
            a=dict(population=population,campaign='madeup',trial=trial)
            attempts.append(a)
            dest=f'trials/{population}/madeup/{trial}'
            row=dict(a,depth_ppm=3000.,parent_depth_ppm=3000.)
            store[dest+'/complete.json']=dict(identity=dict(attempt=a),sha256={})
            store[dest+'/outcome.json']=row
            if population=='possible':
                store[dest+'/parent/outcome.json']=dict(row,reused=True)
    class Memory:
        OUT=Path('.')
        @staticmethod
        def read(path): return store[path.as_posix()]
        @staticmethod
        def marker(*args): return True
    rows=R.collect(Memory,dict(attempts=attempts))
    assert len(rows)==6400 and sum(r['population']=='parent' for r in rows)==2000
    parent=store['trials/possible/madeup/0/parent/outcome.json']
    parent['depth_ppm']=3500.
    try: R.collect(Memory,dict(attempts=attempts))
    except RuntimeError: pass
    else: raise AssertionError('Incorrect parent depth accepted')
    parent['depth_ppm']=3000.
    # Alarm gate sees a newly accepted untouched neighbour after planting.
    def event(raw,star,kind='flip',accepted=False):
        return dict(raw_id=raw,campaign='madeup',tic=star,sector=1,product='SPOC',
            kind=kind,center=0.,dur_h=3.,accepted=dict(B=False,K=accepted))
    before=[event('neighbour',-2),event('host',-1)]
    mapping={('madeup',e['tic'],1,'SPOC'):'SPOC' for e in before}
    base=R.alarm_report(before,mapping,dict(SPOC=2,era_pre56=2),retain_baseline=True)
    after=dict(before[0],accepted=dict(B=False,K=True))
    ledger=dict(changes=[dict(before=before[0],after=after)],
                after=dict(B=dict(real=0,flip=0),K=dict(real=0,flip=1)))
    observed=R.planted_alarm_inputs(dict(campaign='madeup',star=-1),ledger,{'madeup':base})
    assert observed['background']['K']['flip']==1
    assert observed['protected_alarms']['SPOC']['K_flip']==1
    assert observed['new_alarms']['flip']==1
    assert observed['protected_alarms']['SPOC']['covered_visits']==1
    # Exercise result-to-inference-to-verdict wiring on an exact made-up gain.
    infer_rows=[]
    for population in ('possible','parent','T156','reference'):
        for b in range(5):
            outcomes=dict(real=dict(B=False,K=True),flip=dict(B=False,K=False))
            journals={a:{k:dict(historical=[0] if outcomes[a][k] else [],
                full=[0] if outcomes[a][k] else [],unresolved=[]) for k in ('B','K')}
                for a in ('real','flip')}
            infer_rows.append(dict(population=population,campaign='madeup',star=b,trial=b,bin=b,
                observed=[0],changed=[],depth_ppm=4000.,duration_h=8.,original_possible=True,
                tmag=13.,eras=['era_pre56'],products=['SPOC'],radius_pattern='none',cap_status='no_cap',
                journals=journals,real_attributed=outcomes['real'],flip_attributed=outcomes['flip'],**outcomes))
    hosts=[('madeup',i) for i in range(696)]
    weights=np.ones((10000,696),dtype=np.int16)
    alarm=dict(background=dict(B=dict(real=0,flip=0),K=dict(real=0,flip=0)),
               new_alarms=dict(real=0,flip=0),protected_alarms={},alarm_coverage_complete=False)
    inferred=R.inference(infer_rows,hosts,weights,alarm)
    assert inferred['historical']['possible']['real']['change']==100.
    assert inferred['historical']['possible']['real']['interval']==[100.,100.]
    assert inferred['decision']['adoption']=='NOT ESTABLISHED'
    assert not inferred['decision']['quantitative_gates']['protected_alarms']
    # Actual production completion helper, killed before marker and restarted.
    global FIXTURE
    index=len(list((U.OUT/'driver-fixture').glob('run*')))+1
    FIXTURE=f'driver-fixture/run{index}'
    command=[PY,'-I','-B',__file__,'child','--fixture',f'run{index}']
    proc=subprocess.Popen(command+['--interrupt'],cwd=U.ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ready=U.OUT/(FIXTURE+'/started.json')
    deadline=time.monotonic()+15
    while not ready.exists() and proc.poll() is None and time.monotonic()<deadline:
        time.sleep(.05)
    assert ready.exists() and proc.poll() is None
    proc.terminate(); proc.wait(timeout=10)
    assert not (U.OUT/(FIXTURE+'/complete.json')).exists()
    subprocess.run(command,cwd=U.ROOT,check=True)
    digest=U.digest(U.OUT/(FIXTURE+'/complete.json'))
    subprocess.run(command,cwd=U.ROOT,check=True)
    assert U.digest(U.OUT/(FIXTURE+'/complete.json'))==digest
    U.save(FIXTURE+'/value.json',dict(result='corrupt'))
    corrupt=subprocess.run(command,cwd=U.ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    assert corrupt.returncode!=0
    # The actual source-level launch refusal still runs before seed handling.
    launch=subprocess.run([PY,'-I','-B',__file__,'launch-refusal'],cwd=U.ROOT,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    assert launch.returncode!=0 and Run.PRESEED_BLOCKER.encode() in launch.stderr
    assert not (U.OUT/'seed.bin').exists() and not (U.OUT/'seed-journal.json').exists()
    U.save('integration-checks.json',dict(status='passed',aggregate_rows=6400,parent_rows=2000,
        parent_depth_mutation_red=True,changed_neighbour_alarm_counted=True,
        inference_exact_gain=100.,inference_interval=[100.,100.],missing_coverage_refuses_adoption=True,
        protected_alarm_counted=True,actual_driver_transaction_interrupted=True,
        resumed=True,second_resume_unchanged=True,corrupted_output_refused=True,
        source_level_launch_refused=True,seed_accessed=False,
        exclusions=['Collector memory store does not test filesystem markers',
                    'Driver transaction is tested, not full raw multi-stage restart']))
    print(dict(integration_checks='passed',aggregate_rows=6400,seed_accessed=False))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='launch-refusal':
        importlib.import_module('048iq_run').authorize('unreviewed')
    elif len(sys.argv)>1 and sys.argv[1]=='child': fixture_child()
    else: main()
