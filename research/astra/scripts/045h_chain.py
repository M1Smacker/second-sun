"""Detached pre-seed qualification, with terminal receipts and no seed path."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import importlib
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045h_runtime')
U = D.U
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def main():
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='running', completed=[], seed_accessed=False,
        started=now.isoformat(), expected_finish=(now+timedelta(hours=8)).isoformat(),
        estimate='UNCERTAIN, inherited G2 saved-event cost, not final confirmation timing')
    U.save('qualification-progress.json', state)
    U.save('progress.json', state)
    def command(script, *args):
        state['stage'] = [script, *args]
        U.save('qualification-progress.json', state)
        with (U.OUT/(script+'.'+'.'.join(args or ['all'])+'.stdout.log')).open('wb') as out, \
             (U.OUT/(script+'.'+'.'.join(args or ['all'])+'.stderr.log')).open('wb') as err:
            subprocess.run([PY, '-I', '-B', str(U.SCRIPTS/script), *args],
                cwd=U.ROOT, stdout=out, stderr=err, check=True)
        state['completed'].append([script, *args])
        U.save('qualification-progress.json', state)
    try:
        command('045h_sky_check.py')
        for campaign in ('g3', 'g2'):
            command('045h_reproduce.py', campaign)
            entries = U.read(U.OUT/f'explained-differences-{campaign}.json')
            fields = Counter(f for e in entries for f in e['fields'])
            details = Counter((e['trial'], r, e['plant_arm'], e['event_arm'], f)
                for e in entries for r in ('B', 'K') for f in e['fields']
                if f != 'accepted' or e['acceptance'][r]['before'] != e['acceptance'][r]['after'])
            U.save(f'explained-summary-{campaign}.json', dict(entries=len(entries),
                fields=dict(fields), per_trial_recipe_sign=[dict(trial=t, recipe=r,
                    plant_arm=a, event_arm=b, field=f, count=n)
                    for (t,r,a,b,f),n in sorted(details.items())]))
        command('045h_qualify_all.py')
        sky = U.read(U.OUT/'sky-check.json')
        state['status'] = 'blocked_input_identity' if sky['status'] != 'passed' else 'bounded_checks_complete'
        state['final_execution_authorized'] = False
        state['limitation'] = 'Full driver read closure and full-run timing require review; no seed or launch'
    except BaseException as error:
        state.update(status='failed', failure=str(error))
        raise
    finally:
        U.save('qualification-progress.json', state)
        U.save('progress.json', state)


if __name__ == '__main__':
    main()
