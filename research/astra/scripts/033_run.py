"""Checkpointed D2 core bench; never draws planets before the background decision."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(r'D:\second-sun-astra')
S = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/033'
PY = r'D:\second-sun\.venv\Scripts\python.exe'
sys.path.insert(0,str(S))
P = importlib.import_module('033_policy')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    pending = path.with_suffix('.pending.json')
    pending.write_text(json.dumps(value, indent=2), encoding='utf-8')
    pending.replace(path)


def fingerprints():
    sources = list(S.glob('033*.py')) + list((OUT/'source').glob('*.py'))
    sources += [S/'003_design.py', ROOT/'data/fable/x1/fresh_draws.py',
                ROOT/'research/stage3/t109/t109_toi1338_bench.py',
                ROOT/'research/stage3/006-check/p_recount.py',
                ROOT/'research/stage3/rs024/rs024_options.py',
                ROOT/'research/stage3/rs028/known_events.csv',
                ROOT/'targets/host_radii_g2_g3.csv', ROOT/'targets/r1_targets.csv']
    sources += [ROOT/'pipeline'/name for name in read(OUT/'source/provenance.json')]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}


def run(name,args=()):
    assert fingerprints() == read(OUT/'run-source-hashes.json'), 'Locked source changed'
    args = list(map(str,args))
    tag = name.removesuffix('.py')+'-'+'-'.join(args)
    marker = OUT/(tag+'.complete.json')
    if marker.exists():
        assert read(marker)['status'] == 'complete'
        return
    with (OUT/(tag+'.log')).open('w',encoding='utf-8') as stream:
        process = subprocess.run([PY,'-I','-B',str(S/name),*args],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,
                                 env=dict(os.environ,NUMBA_NUM_THREADS='2'))
    if process.returncode:
        raise RuntimeError(tag+' failed; inspect its private log')
    save(marker,dict(status='complete'))


def tasks(name, jobs):
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(run,name,args) for args in jobs]
        for f in futures:
            f.result()


def layout():
    for campaign in ('g2','g3'):
        for version in ('B','D2'):
            root = OUT/f'generated-{version}-{campaign}'
            root.mkdir(exist_ok=True)
            for phase in ('fresh_new','T156_new'):
                for r in read(OUT/'records'/f'{phase}-{campaign}.json'):
                    if not phase.startswith('T156') and not r['observed']:
                        continue
                    for sign in ('1','-1'):
                        for kind in ('groups','groups_sap'):
                            (root/phase/f'trial-{r["trial"]}'/sign/kind).mkdir(parents=True,exist_ok=True)


def main():
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/033'
    progress = OUT/'progress.json'
    if progress.exists():
        prior = read(progress)
        assert prior['status'] not in ('running','complete','core_complete'), 'Refuse overlapping or completed run'
    lock = OUT/'run-source-hashes.json'
    if lock.exists():
        assert read(lock) == fingerprints(), 'Source lock mismatch'
    else:
        save(lock,fingerprints())
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='running', stage='mandatory B identity',pid=os.getpid(),started=now.isoformat(),
                 expected_finish=(now+timedelta(hours=36)).isoformat(),workers=3,
                 estimate='Unmeasured conservative 36-hour allowance; five separate background passes plus paired new benches',
                 remaining_after_core='A14 nn1 exploratory extension and human review; no final qualification claim')
    def stage(label):
        state['stage'] = label
        save(progress,state)
    stage('mandatory B identity')
    try:
        run('033_checks.py')
        tasks('033_score.py',[(c,b,'V0','--baseline') for c in ('g2','g3') for b in ('planets','T156')])
        run('033_identity.py')
        run('033_t109.py',['--baseline-only'])
        (OUT/'scored').mkdir(exist_ok=True)
        for threshold in P.LADDER:
            tag = f'{threshold:g}'
            stage('separate untouched background at '+tag)
            for c in ('g2','g3'):
                root = OUT/f'generated-{tag}-{c}'
                for kind in ('groups','groups_sap'):
                    (root/'background'/kind).mkdir(parents=True,exist_ok=True)
                tasks('033_generate.py',[(c,slot,3,'background',tag) for slot in range(3)])
            tasks('033_background.py',[(c,'choosing',tag,'--background-only') for c in ('g2','g3')])
            if threshold == 7.:
                # Replayed cap-off background must match at event level, not only totals.
                for c in ('g2','g3'):
                    old = read(OUT/f'baseline-planets-{c}-V0.json')['background']
                    new = read(OUT/'scored'/f'choosing-{c}-7-background.json')['background']
                    keys = ('tic','sector','kind','product','center','dur_h','depth_ppm','snr')
                    canon = lambda rows: sorted(tuple(e[k] for k in keys) for e in rows if e['options'][0])
                    assert canon(new) == canon(old), 'Raw threshold-7 cap-off background identity failed'
        ladder = []
        for threshold in P.LADDER:
            events = [e for c in ('g2','g3') for e in read(OUT/'scored'/f'choosing-{c}-{threshold:g}-background.json')['background']]
            ladder.append(dict(threshold=threshold,
                **{arm:sum(e['kind']==arm and e['options'][1] for e in events) for arm in ('real','flip')},
                cap_removed={arm:sum(e['kind']==arm and e['options'][0] and not e['options'][1] for e in events) for arm in ('real','flip')}))
        chosen = dict(threshold=P.choose(ladder),ladder=ladder,
                      chosen_at=datetime.now(timezone(timedelta(hours=3))).isoformat(),
                      rule='lowest threshold satisfying both real <=174 and flip <=79; otherwise 7',
                      input='untouched background only; no new planet draws or scores yet')
        if (OUT/'chosen.json').exists():
            prior = read(OUT/'chosen.json')
            assert prior['threshold'] == chosen['threshold'] and prior['ladder'] == ladder
        else:
            save(OUT/'chosen.json',chosen)
        stage('post-selection fresh draws and eligible records')
        run('033_draws.py')
        (OUT/'records').mkdir(exist_ok=True)
        tasks('033_records.py',[(c,) for c in ('g2','g3')])
        layout()
        run('033_t109.py')
        for phase in ('fresh_new','T156_new'):
            stage(phase+' paired raw-light replay and tier scoring')
            for version in ('B','D2'):
                for c in ('g2','g3'):
                    tasks('033_planet_generate.py',[(c,slot,3,phase,version) for slot in range(3)])
                tasks('033_planet_score.py',[(c,phase,version) for c in ('g2','g3')])
        stage('counts and seven-rule synthesis')
        run('033_summary.py')
        assert fingerprints() == read(lock)
        state.update(status='core_complete',stage='core scores saved; A14 exploration and independent recount pending')
    except Exception as error:
        state.update(status='failed',error=str(error))
        raise
    finally:
        state['finished'] = datetime.now(timezone(timedelta(hours=3))).isoformat()
        save(progress,state)


if __name__ == '__main__':
    main()
