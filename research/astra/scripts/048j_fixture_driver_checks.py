import sys
from pathlib import Path
import importlib
sys.path.insert(0, str(Path(__file__).resolve().parent))
importlib.import_module('048j_qualification').install()
"""Execute actual orchestration and filesystem aggregation with made-up science.

Only authorization, seed/coordinate callbacks and costly science producers are
replaced. No confirmation seed, draw, light or result is created by this fixture.
"""
from collections import Counter
import importlib
from pathlib import Path
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
D=importlib.import_module('048jq_runtime')
U=D.U
PY=r'D:\second-sun\.venv\Scripts\python.exe'
BASE=U.OUT


def scenario(name,interrupt=False):
    D.adapter().physical_guard()
    import numpy as np
    Run=importlib.import_module('048jq_run')
    I=importlib.import_module('045c_inference')
    U.OUT=BASE/'driver-qualification'/name
    hosts=[dict(campaign='g2' if i<348 else 'g3',tic=str(-i-1)) for i in range(696)]
    sorted_hosts=sorted((h['campaign'],int(h['tic'])) for h in hosts)
    attempts=[]
    for population,n in (('possible',2000),('T156',2000),('reference',400)):
        for trial in range(n):
            campaign,star=sorted_hosts[trial%696]
            attempts.append(dict(population=population,campaign=campaign,star=star,
                trial=trial,bin=trial%5,depth_ppm=4000.,parent_depth_ppm=4000.,duration_h=8.,
                original_possible=True,observed=[0],changed=[],tmag=13.,original_radius=None,
                eras=['era_pre56'],products=['SPOC'],radius_pattern='none',cap_status='no_cap'))
    plan=dict(attempts=attempts)
    original_read=U.read
    def read(path):
        if Path(path)==U.ROOT/'data/astra/045/hosts.json': return hosts
        return original_read(path)
    U.read=read
    Run.authorize=lambda ref: {}
    Run.read_guard=lambda seal: set()
    Run.seed_and_plan=lambda ref,seal:(plan,None)
    I.host_weights=lambda hosts,uniform: np.ones((10000,696),dtype=np.int16)
    original_load=U.load
    U.load=lambda name:I if name=='045c_inference' else original_load(name)
    def stage(mode,campaign):
        if mode=='background':
            U.save('fixture-background-'+campaign+'.json',dict(status='complete'))
        elif mode=='trials':
            for a in (a for a in attempts if a['campaign']==campaign):
                dest=f'trials/{a["population"]}/{campaign}/{a["trial"]}'
                def produce(a=a,dest=dest):
                    scores={r:False for r in ('B','K')}
                    journals={arm:{r:dict(historical=[],full=[],unresolved=[]) for r in ('B','K')}
                              for arm in ('real','flip')}
                    row=dict(a,real=scores,flip=scores,real_attributed=scores,flip_attributed=scores,journals=journals)
                    U.save(dest+'/outcome.json',row)
                    if interrupt and a['population']=='possible' and a['trial']==100:
                        U.save('interrupt-ready.json',dict(ready=True))
                        time.sleep(60)
                    files=[dest+'/outcome.json']
                    if a['population']=='possible':
                        U.save(dest+'/parent/outcome.json',dict(row,reused=True))
                        files.append(dest+'/parent/outcome.json')
                    return files
                Run.completed_task(dest,dict(attempt=a,fixture='madeup_driver'),produce)
        else:
            U.save(f'background-summary-{campaign}.json',dict(
                background={r:{a:0 for a in ('real','flip')} for r in ('B','K')},
                new_alarms={a:0 for a in ('real','flip')},protected_alarms={}))
        return 0.
    Run.launch_stage=stage
    Run.run('madeup_backend_no_seed')
    assert U.read(U.OUT/'progress.json')['status']=='complete'
    assert U.read(U.OUT/'inference.json')['decision']['adoption']=='NOT ESTABLISHED'
    assert not (U.OUT/'seed.bin').exists()


def main():
    index=len(list((BASE/'driver-qualification').glob('run*')))+1
    name=f'run{index}'
    folder=BASE/'driver-qualification'/name
    stdout=(BASE/f'driver-qualification-{name}.stdout.log').open('wb')
    stderr=(BASE/f'driver-qualification-{name}.stderr.log').open('wb')
    command=[PY,'-I','-B',__file__,'child',name]
    child=subprocess.Popen(command+['interrupt'],cwd=U.ROOT,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+60
    while not (folder/'interrupt-ready.json').exists() and child.poll() is None and time.monotonic()<deadline:
        time.sleep(.05)
    assert (folder/'interrupt-ready.json').exists() and child.poll() is None
    markers=list((folder/'trials').glob('*/*/*/complete.json'))
    assert markers
    first={p:U.digest(p) for p in markers}
    child.terminate(); child.wait(timeout=10)
    subprocess.run(command,cwd=U.ROOT,check=True,stdout=stdout,stderr=stderr)
    assert all(U.digest(p)==digest for p,digest in first.items())
    done=list((folder/'trials').glob('*/*/*/complete.json'))
    assert len(done)==4400
    before={p:U.digest(p) for p in done}
    subprocess.run(command,cwd=U.ROOT,check=True,stdout=stdout,stderr=stderr)
    assert all(U.digest(p)==digest for p,digest in before.items())
    victim=done[0].parent/'outcome.json'
    victim.write_text('{}',encoding='utf-8')
    corrupt=subprocess.run(command,cwd=U.ROOT,stdout=stdout,stderr=stderr)
    assert corrupt.returncode!=0
    stdout.close(); stderr.close()
    U.save('driver-checks.json',dict(status='passed',attempt_markers=4400,parent_rows=2000,
        actual_orchestration_executed=True,actual_filesystem_collector=True,
        interrupted=True,retained_markers=len(first),resumed=True,second_resume_unchanged=True,
        corrupted_completed_output_refused=True,seed_accessed=False,
        exclusions=['Made-up science producers, authorization and seed callbacks replaced',
                    'Seven-worker science dispatcher and input read guard tested separately']))
    print(dict(driver_checks='passed',attempt_markers=4400,seed_accessed=False))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child': scenario(sys.argv[2],len(sys.argv)>3)
    else: main()
