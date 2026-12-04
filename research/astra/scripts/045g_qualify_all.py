"""Detached pre-seed qualification coordinator. Never runs confirmation."""
import argparse
from datetime import datetime, timedelta, timezone
import importlib
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
D=importlib.import_module('045g_runtime')
U=D.U
PY=r'D:\second-sun\.venv\Scripts\python.exe'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wait-pids',type=int,nargs='*',default=[])
    args=parser.parse_args()
    now=datetime.now(timezone(timedelta(hours=3)))
    state=dict(status='waiting_reproduction',started=now.isoformat(),
               expected_finish=(now+timedelta(minutes=45)).isoformat(),seed_accessed=False,completed=[])
    U.save('qualification-progress.json',state)
    def command(script,*args):
        subprocess.run([PY,'-I','-B',str(U.SCRIPTS/script),*args],cwd=U.ROOT,check=True)
        state['completed'].append([script,*args])
        U.save('qualification-progress.json',state)
    try:
        if args.wait_pids:
            # One blocking OS wait, with no polling or live log reads.
            subprocess.run(['powershell.exe','-NoProfile','-Command',
                'Wait-Process -Id '+','.join(map(str,args.wait_pids))+' -ErrorAction SilentlyContinue'],
                cwd=U.ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for campaign in ('g2','g3'):
            if U.read(U.OUT/f'choosing-reproduction-{campaign}.json')['status']!='passed':
                raise RuntimeError('Choosing reproduction did not pass: '+campaign)
        state['status']='bounded_qualification'
        command('045g_guarded_check.py','manifest')
        command('045g_qualify.py','job')
        for campaign in ('g2','g3'):
            command('045g_guarded_check.py','full_identity',campaign)
            command('045g_guarded_check.py','plants',campaign)
        command('045g_guarded_check.py','known')
        command('045g_guarded_check.py','negative')
        command('045g_metrics.py')
        state['status']='complete'
    except BaseException as error:
        state.update(status='failed',failure=str(error))
        raise
    finally:
        U.save('qualification-progress.json',state)

if __name__=='__main__': main()
