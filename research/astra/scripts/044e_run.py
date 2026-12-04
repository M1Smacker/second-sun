"""Resumable paired frozen/short-lane execution, private outputs only in 044e.

Run with project Python -I -B. Commands: prepare, qualify g2|g3,
background g2|g3, planets g2|g3, score g2|g3, reference, job.
The large short-plant matrix and its analysis are NOT implemented here.
No result from this runner alone can authorize adoption.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import types

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/044e'
SCRIPTS = ROOT/'research/astra/scripts'
CODE = ROOT/'research/astra/petrova-next/candidates/baseline'
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path = OUT/path
    assert path.resolve().is_relative_to(OUT.resolve())
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix('.pending.json')
    pending.write_text(json.dumps(value, indent=2, default=lambda x: x.item())+'\n', encoding='utf-8')
    pending.replace(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(SCRIPTS/(name+'.py'))
    sys.modules[name] = m
    exec(compile(text, m.__file__, 'exec'), m.__dict__)
    return m


def qualifier():
    # Reviewed 044d logic is rehomed in memory; it never writes in 044d.
    text = (SCRIPTS/'044d_qualify.py').read_text(encoding='utf-8').replace('044d', '044e')
    return module('qualifier044e', text)


def prepare():
    text = (SCRIPTS/'044d_verify_package.py').read_text(encoding='utf-8').replace('044d', '044e')
    module('verify044e', text).main()
    Q = qualifier()
    package = read(ROOT/'data/astra/044b/package.json')
    paths = list(package['source_hashes']) + [
        'research/astra/t192/PREREG.md', 'research/astra/t192/runtime_adapter.py',
        'research/astra/scripts/044d_qualify.py',
        'research/astra/scripts/044d_verify_package.py',
        'research/astra/scripts/044d_adapter_checks.py',
        'research/astra/scripts/033_orbits.py',
        'research/astra/tools/fence_catalog_check.py',
        'research/astra/tools/fence_catalog/position_only_2026-12-03.csv',
        'research/astra/scripts/044e_run.py']
    paths += ['data/astra/044b/'+p for p in package['artifacts']]
    receipt = dict(status='sealed_before_raw_light', baseline_options='c6,p1',
                   sha256={p:sha(ROOT/p) for p in paths},
                   scope='Producer source receipt, not independent review')
    dest = OUT/'adapter-seal.json'
    if dest.exists():
        assert read(dest) == receipt, 'Source receipt changed; do not overwrite'
    else:
        save('adapter-seal.json', receipt)
    Q.synthetic()
    text = (SCRIPTS/'044d_adapter_checks.py').read_text(encoding='utf-8').replace('044d', '044e')
    module('mutations044e', text).main()
    trials = read(ROOT/'data/astra/044b/planets-trials.json')['trials']
    assert len(trials) == 1237 and len({r['trial'] for r in trials}) == 1237
    save('attempt-ledger.json', dict(status='planned_not_scored', denominator=1237,
         trials=[dict(r, stock=None, lane=None, reason='not_run') for r in trials]))
    print(json.dumps(dict(planned=1237, fresh=sum(r['history']=='fresh' for r in trials),
                         source_locks=len(receipt['sha256']))))


def qualify(campaign):
    Q = qualifier()
    Q.seal_check()
    # Same required identity sample, plus an enabled pass. No science verdict.
    text = (SCRIPTS/'044d_qualify.py').read_text(encoding='utf-8').replace('044d', '044e')
    before = "for mode in ('reference','disabled'):"
    assert text.count(before) == 1
    text = text.replace(before, "for mode in ('reference','disabled','enabled'):")
    text = text.replace("if mode=='disabled': M.install(S2,enabled=False)",
                        "if mode!='reference': M.install(S2,enabled=mode=='enabled')")
    Q = module('qualifier_enabled044e', text)
    # Capture actual frozen C8 snr_near calls at short effective widths.
    original_load = Q.load
    c8 = []
    def load(name, path):
        m = original_load(name, path)
        if path.name == 'runtime_adapter.py':
            install = m.install
            def installing(S2, **kw):
                original = S2.Prod.snr_near
                class Probe(S2.Prod):
                    def snr_near(self, center, dur_h):
                        import sys
                        if kw['enabled'] and dur_h < 3 and sys._getframe(1).f_code.co_name == 'do_group':
                            c8.append(float(dur_h))
                        return original(self, center, dur_h)
                S2.Prod = Probe
                return install(S2, **kw)
            m.install = installing
        return m
    Q.load = load
    Q.identity(campaign)
    import stage3_report as R
    assert Path(R.__file__).parent == CODE
    frames = []
    enabled_events = 0
    for mode in ('reference', 'disabled', 'enabled'):
        folder = OUT/'identity'/campaign/mode
        (folder/'v7.json').write_text('{}\n', encoding='utf-8')
        ev, meta = R.load(folder/'groups')
        canonical = ev.sort_values(['tic','sector','product','kind','center','dur_h','snr']).sort_index(axis=1).reset_index(drop=True).to_json(orient='split', double_precision=15)
        frames.append(canonical)
        if mode == 'enabled':
            enabled_events = int((ev.dur_h < 3).sum())
            save('enabled-final-'+campaign+'.json', dict(status='complete_sample',
                 final_records=len(ev), short_records=enabled_events,
                 short_c8_lookups=len(c8), queried_widths_h=sorted(set(c8)),
                 record_sha256=hashlib.sha256(canonical.encode()).hexdigest(),
                 scope='Qualification sample only, not population alarms or recoveries'))
    assert frames[0] == frames[1], 'Lane-disabled final event identity failed'
    assert enabled_events > 0 and c8, 'Enabled full-tier/C8 path unexercised'
    save('final-identity-'+campaign+'.json', dict(status='passed',
         complete_final_records_equal=True,
         record_sha256=hashlib.sha256(frames[0].encode()).hexdigest(),
         enabled_short_records=enabled_events, short_c8_lookups=len(c8)))
    print(json.dumps(dict(campaign=campaign, disabled_final_equal=True,
                         enabled_short_records=enabled_events, c8_lookups=len(c8))))


def runtime(campaign):
    Q = qualifier()
    Q.seal_check()
    for c in ('g2','g3'):
        assert read(OUT/('final-identity-'+c+'.json'))['status'] == 'passed'
    clean, metadata, F = Q.cohort_guard()
    # Read sealed private metadata before installing the strict data-read guard.
    visits = read(ROOT/'data/astra/044b/visits.json')
    trials = read(ROOT/'data/astra/044b/planets-trials.json')['trials']
    os.environ.update(SS_SET=campaign, NUMBA_NUM_THREADS='2', VESPER_OPTS='c6,p1')
    H = Q.helper('harness'); H.COPIES = CODE
    guard = H.Guard()
    for c in guard.seen:
        guard.seen[c] &= set(map(str, clean))
    guard.start(); guard.allow_machine_inputs(campaign)
    import pandas as pd
    from astropy.io import fits
    import stage2_search as S2
    import stage3 as S3
    import stage3_core as C
    import sap_twin as T
    assert all(Path(m.__file__).parent == CODE for m in (S2,S3,C,T))
    S3._init3(OUT/'runtime'/campaign, campaign, C.GRID_V5)
    D = Q.helper('inputs')
    D.frozen_dump_references(guard, campaign, S2, pd.read_csv(C.MANIFEST))
    best = {(int(r.tic),int(r.sector)):r.product for r in pd.read_csv(C.BEST).itertuples()}
    by_visit = defaultdict(list)
    for item in visits:
        if item['campaign'] == campaign and item['available']:
            assert int(item['tic']) in clean
            by_visit[int(item['tic']), item['sector']].append(item)
    valid = set()
    def paths_for(star, sec):
        paths, families = [], {}
        for item in by_visit[star, sec]:
            path = ROOT/item['path']
            guard.allow_design_file(path)
            assert path.stat().st_size == item['bytes']
            if path not in valid:
                with fits.open(path, memmap=False, lazy_load_hdus=True) as hdus:
                    Q.validate_headers(item, hdus[0].header, hdus[1].header, metadata, F)
                valid.add(path)
            paths.append(str(path)); families[path.name] = item['author']
        twins = T.twin_groups([(star, sec, paths)], best, families)
        return [('groups', paths)] + ([('groups_sap',twins[0][2])] if twins else [])
    lane = Q.load('lane_runtime044e', Q.HERE/'runtime_adapter.py')
    stock = S2.Prod
    def generate(version, dest, star, sec, passes):
        S2.Prod = stock
        lane.install(S2, enabled=version=='lane')
        counts = Counter()
        for kind, paths in passes:
            folder = dest/kind
            folder.mkdir(parents=True, exist_ok=True)
            S2.GROUPS = folder
            p = Path(S3.do_group3((star, sec, paths)))
            if kind == 'groups_sap':
                S3.add_pdc((str(p), [q.removesuffix(T.SUFFIX) for q in paths], best.get((star,sec))))
            g = read(p)
            for m in g['meta']:
                counts[str(m.get('status','unknown'))] += 1
            if any(k.startswith('ERROR') for k in counts):
                raise RuntimeError('Product preparation error; explicit failure, no score assigned')
        return dict(counts)
    return Q, guard, S2, S3, C, T, best, by_visit, paths_for, generate, trials


def background(campaign):
    Q, guard, S2, S3, C, T, best, visits, paths_for, generate, trials = runtime(campaign)
    done = 0
    for (star, sec) in sorted(visits):
        marker = OUT/'background-markers'/campaign/f'{star}_{sec}.json'
        if marker.exists():
            assert read(marker)['status'] == 'complete'
            done += 1
            continue
        passes = paths_for(star,sec)
        statuses = {}
        for version in ('stock','lane'):
            dest = OUT/'generated'/version/campaign/'background'
            statuses[version] = generate(version,dest,star,sec,passes)
        save(marker.relative_to(OUT), dict(status='complete', products=statuses))
        done += 1
        save('background-progress-'+campaign+'.json', dict(status='running',done=done,total=len(visits)))
    save('background-progress-'+campaign+'.json', dict(status='complete',done=done,total=len(visits)))
    print(json.dumps(dict(campaign=campaign,background_paired_visits=done)))


def planets(campaign):
    Q, guard, S2, S3, C, T, best, visits, paths_for, generate, trials = runtime(campaign)
    assert read(OUT/('background-progress-'+campaign+'.json'))['status'] == 'complete'
    import numpy as np
    orbit_module = Q.load('orbits044e', SCRIPTS/'033_orbits.py')
    raw_load = S2.load
    active, sign, depth = [], 0, 0.
    cache = {}
    def load(path, info=False):
        key = str(path), T.MODE['sap'], T.MODE['pdc'], info
        if key not in cache:
            cache[key] = raw_load(path,info=info)
        result = cache[key]
        if not sign:
            return result
        t,f = result[:2]
        # Historical T156 P injection is unchanged: additive trapezoid.
        # Integrated multiplicative short plants are a separate unfinished phase.
        f = f.copy()
        for center,duration in active:
            f -= sign*depth*np.clip((duration/2-abs(t-center))/(.1*duration),0,1)
        return t,f,*result[2:]
    S2.load = load
    jobs = [r for r in trials if r['campaign']==campaign]
    done = 0
    for r in jobs:
        receipt = OUT/'planet-records'/campaign/f'{r["trial"]}.json'
        if receipt.exists():
            assert read(receipt)['status'] == 'complete'
            done += 1
            continue
        star = r['star']
        assert str(star) in guard.seen[campaign]
        orbit = orbit_module.Orbit(**{k:r[k] for k in ('binary_period','binary_epoch','planet_period','planet_epoch')})
        observed, changed = [], []
        statuses, reasons = {}, []
        active, sign = [], 0
        passes_by_sector = {}
        for sec in r['sectors']:
            passes = paths_for(star,sec)
            passes_by_sector[sec] = passes
            times = []
            for kind, paths in passes:
                for path in paths:
                    plain = path.removesuffix(T.SUFFIX)
                    family = next((v['author'] for v in visits[star,sec] if str(ROOT/v['path'])==plain),None)
                    if family != best.get((star,sec)):
                        continue
                    T.MODE['sap'] = kind=='groups_sap'
                    try:
                        t = load(plain,info=True)[0]
                    finally:
                        T.MODE['sap'] = False
                    if len(t): times.append(t)
            if not times:
                reasons.append(dict(sector=sec,reason='no_best_product_loaded_times'))
                continue
            crossings = [(c,d) for c,d in orbit.crossings(min(t.min() for t in times),max(t.max() for t in times))
                         if any(np.any(abs(t-c)<=d/2) for t in times)]
            observed.extend(crossings)
            if crossings: changed.append(sec)
        observed = sorted(set(observed))
        depth = r['depth_ppm']*1e-6
        active = observed
        if not observed:
            reasons.append(dict(reason='no_observed_crossing'))
        for version in ('stock','lane'):
            for sign in (1,-1):
                for sec in changed:
                    dest = OUT/'generated'/version/campaign/'planets'/f'trial-{r["trial"]}'/str(sign)
                    statuses[version+':'+str(sign)+':'+str(sec)] = generate(version,dest,star,sec,passes_by_sector[sec])
        sign, active = 0, []
        cache.clear()
        save(receipt.relative_to(OUT), dict(r,status='complete',observed=observed,changed=changed,
                                          products=statuses,unscorable_reasons=reasons))
        done += 1
        save('planets-progress-'+campaign+'.json', dict(status='running',done=done,total=len(jobs)))
    save('planets-progress-'+campaign+'.json', dict(status='complete',done=done,total=len(jobs)))
    print(json.dumps(dict(campaign=campaign,retained_paired_trials=done)))


def scoring_source(version):
    """Keep archived B decisions intact; replace only input/output routing and denominator."""
    source = (SCRIPTS/'023_score.py').read_text(encoding='utf-8')
    def change(before, after):
        nonlocal source
        assert source.count(before)==1, 'Archived scorer routing contract changed'
        source = source.replace(before,after)
    change("    periods = allowed.set_index('tic').p_bin_d.to_dict()",
           "    allowed = allowed[allowed.tic.astype(str).isin(guard.seen[campaign])]\n    periods = allowed.set_index('tic').p_bin_d.to_dict()")
    change("    source = H.DATA / f'stage3_{campaign}' / f'r1dev_{campaign}_seen_{H.DEVELOPMENT_HASH}'",
           "    source = H.OUT / 'generated' / '"+version+"' / campaign / 'background'")
    change('            guard.allow_design_file(path)', '            guard.reads.add(path.resolve())')
    change("    affected = set(map(int, json.loads(D.read(guard, H.OUT.with_name('010') / f'affected-{campaign}.json', '010'))))",
           '    affected = set()')
    start = source.index('        records = []\n')
    stop = source.index('\n    else:\n        records = list(D.t156_rows',start)
    source = source[:start]+'''        records = []
        for path in sorted((H.OUT/'planet-records'/campaign).glob('*.json')):
            record = json.loads(path.read_text(encoding='utf-8'))
            assert record['status']=='complete' and record['star'] in periods
            records.append((record, H.OUT/'generated'/'VERSION'/campaign/'planets'))
'''.replace('VERSION',version).rstrip()+source[stop:]
    start = source.index("    identity = json.loads(")
    stop = source.index('\n    for number, (record, folder)',start)
    source = source[:start]+source[stop:]
    change("        star, trial = record['star'], record['trial']",
           """        star, trial = record['star'], record['trial']
        if not record['observed']:
            output['rows'].append(dict(trial=trial,star=star,bin=record['bin'],campaign=campaign,
                real=[False]*4,flip=[False]*4,unscorable_reasons=record['unscorable_reasons']))
            continue""")
    change("                brief = '003' if strict else '006'", "                brief = '044e'")
    start = source.index("            if mode == 'V0':\n                expected = identity[trial][arm]")
    stop = source.index("        output['rows'].append(result)",start)
    source = source[:start]+source[stop:]
    change("H.OUT / f'{bench}-{campaign}-{mode}{suffix}.json'",
           "H.OUT / f'paired-"+version+"-{campaign}{suffix}.json'")
    change("'identity verified' if mode == 'V0' else 'scored'", "'paired arm scored; reference comparison separate'")
    change('rows=[], background=[], identity_mismatches=0)', 'rows=[], background=[], identity_not_asserted=True)')
    compile(source,'<044e-routed-023-score>','exec')
    return source


def score(campaign):
    Q = qualifier(); Q.seal_check()
    for c in ('g2','g3'):
        assert read(OUT/('planets-progress-'+c+'.json'))['status']=='complete'
        assert read(OUT/('background-progress-'+c+'.json'))['status']=='complete'
    clean,_,_ = Q.cohort_guard()
    H = Q.helper('harness'); H.COPIES = CODE
    original = H.Guard.__init__
    def initialize(self):
        original(self)
        for c in self.seen:
            self.seen[c] &= set(map(str,clean))
    H.Guard.__init__ = initialize
    D = Q.helper('inputs')
    sys.modules['023_inputs'] = D
    # One scorer process per version so audit hooks and input state cannot mix.
    version = os.environ.get('SS044E_VERSION','stock')
    assert version in ('stock','lane')
    scorer = module('score044e_'+version, scoring_source(version))
    scorer.main(campaign,'planets','V0')


def reference():
    """Independent recount of the full locked paired denominator and saved reference."""
    Q = qualifier(); Q.seal_check()
    import numpy as np
    trials = read(ROOT/'data/astra/044b/planets-trials.json')['trials']
    locked = {r['trial']:r for r in trials}
    tables = {}
    for version in ('stock','lane'):
        rows = [r for c in ('g2','g3') for r in read(OUT/f'paired-{version}-{c}.json')['rows']]
        table = {r['trial']:r for r in rows}
        assert len(rows)==len(table)==1237 and table.keys()==locked.keys()
        for key,r in table.items():
            assert all(r[k]==locked[key][k] for k in ('star','campaign','bin'))
        tables[version] = table
    archived = {r['trial']:r for c in ('g2','g3')
                for r in read(ROOT/f'data/astra/042d/planets-{c}-V0.json')['rows']}
    assert len(archived)==1086 and archived.keys()<=locked.keys()
    differences = []
    for key,r in archived.items():
        for arm in ('real','flip'):
            if bool(r[arm][0]) != bool(tables['stock'][key][arm][0]):
                differences.append(dict(trial=key,arm=arm,reference=bool(r[arm][0]),
                                        rerun=bool(tables['stock'][key][arm][0])))
    save('reference-differences.json',dict(overlap=1086,absent_reference=151,differences=differences))
    # Equal weight on the five original binary-period bins; paired whole-host draws.
    populations = {}
    rng = np.random.default_rng(192045)
    for history in ('all','fresh','pilot'):
        subset = [r for r in trials if history=='all' or r['history']==history]
        hosts = sorted({r['star'] for r in subset})
        host_index = {star:i for i,star in enumerate(hosts)}
        a = np.zeros((len(hosts),5,7),dtype=float)
        for r in subset:
            i,b = host_index[r['star']],r['bin']
            x,y = (tables[v][r['trial']]['real'][0] for v in ('stock','lane'))
            fx,fy = (tables[v][r['trial']]['flip'][0] for v in ('stock','lane'))
            a[i,b] += [1,x,y,fx,fy,bool(y and not x),bool(x and not y)]
        counts = a.sum(axis=0)
        point = 20*(counts[:,1:5]/counts[:,0,None]).sum(axis=0)
        boot = []
        for _ in range(10000):
            sample = a[rng.integers(0,len(hosts),size=len(hosts))].sum(axis=0)
            assert np.all(sample[:,0]>0), 'Empty bootstrap period bin; do not silently discard'
            rates = 20*(sample[:,1:5]/sample[:,0,None]).sum(axis=0)
            boot.append([*rates,rates[1]-rates[0],*sample[:,5:7].sum(axis=0)])
        intervals = np.percentile(boot,[2.5,97.5],axis=0).T.tolist()
        populations[history] = dict(trials=len(subset),hosts=len(hosts),period_bin_counts=counts.astype(int).tolist(),
              stock_P_percent=point[0],lane_P_percent=point[1],delta_points=point[1]-point[0],
              gains=int(counts[:,5].sum()),losses=int(counts[:,6].sum()),
              interval_columns=['stock_real','lane_real','stock_flip','lane_flip','delta_real','gains_count','losses_count'],
              host_bootstrap_95=intervals)
    save('paired-reference-summary.json',dict(status='benchmark_only',populations=populations,
         reference_overlap=1086,reference_differences=len(differences),bootstrap_resamples=10000,seed=192045,
         limitation='No final T192 verdict: short-plant matrix, its splits, population control analysis and phase clustering remain unfinished'))
    print(json.dumps(dict(benchmark_trials=1237,reference_overlap=1086,differences=len(differences))))


def job():
    """Two sequential campaigns, one worker, no parent polling or score peeking."""
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='running', stage='qualification', started=now.isoformat(),
                 expected_finish=(now+timedelta(hours=12)).isoformat(),
                 estimate='Unmeasured 12-hour allowance; full raw replay may exceed this',
                 workers=1, completed=[], science_scored=False)
    save('progress.json',state)
    try:
        for command in ('qualify','background','planets'):
            for campaign in ('g2','g3'):
                tag = command+'-'+campaign
                state['stage'] = tag
                save('progress.json',state)
                completion = OUT/(tag+'.complete.json')
                if completion.exists():
                    assert read(completion)['status']=='complete'
                    continue
                with (OUT/(tag+'.log')).open('a',encoding='utf-8') as log:
                    result = subprocess.run([PY,'-I','-B',__file__,command,campaign],cwd=ROOT,
                                            stdout=log,stderr=subprocess.STDOUT,
                                            env=dict(os.environ,NUMBA_NUM_THREADS='2'))
                if result.returncode:
                    raise RuntimeError('Stage failed: '+tag+'; inspect its private log')
                save(completion.relative_to(OUT),dict(status='complete'))
                state['completed'].append(tag)
        for version in ('stock','lane'):
            for campaign in ('g2','g3'):
                tag = 'score-'+version+'-'+campaign
                completion = OUT/(tag+'.complete.json')
                if completion.exists():
                    assert read(completion)['status']=='complete'
                    continue
                state['stage']=tag
                save('progress.json',state)
                with (OUT/(tag+'.log')).open('a',encoding='utf-8') as log:
                    result = subprocess.run([PY,'-I','-B',__file__,'score',campaign],cwd=ROOT,
                        stdout=log,stderr=subprocess.STDOUT,
                        env=dict(os.environ,NUMBA_NUM_THREADS='2',SS044E_VERSION=version))
                if result.returncode:
                    raise RuntimeError('Stage failed: '+tag+'; inspect its private log')
                save(completion.relative_to(OUT),dict(status='complete'))
                state['completed'].append(tag)
        reference()
        state.update(status='complete',stage='paired P benchmark complete; short matrix and complete verdict unfinished')
    except Exception as exc:
        state.update(status='failed',error=str(exc))
        raise
    finally:
        state['finished'] = datetime.now(timezone(timedelta(hours=3))).isoformat()
        save('progress.json',state)


if __name__ == '__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use project Python -I -B'
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/044e'
    print('ROOT='+str(ROOT),flush=True)
    print('OUTPUT='+str(OUT),flush=True)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=('prepare','qualify','background','planets','score','reference','job'))
    p.add_argument('campaign',nargs='?',choices=('g2','g3'))
    a = p.parse_args()
    globals()[a.command](*([a.campaign] if a.campaign else []))
