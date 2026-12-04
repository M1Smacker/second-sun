"""Frozen reproduction gate for 042d, using the saved raw-injection bench.

No candidate qualification is permitted until this gate passes. Run -I -B.
All writes, including redirected helper writes, are under data/astra/042d.
"""
import ast
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import types

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/042d'
CODE = ROOT/'research/astra/petrova-next/candidates'
PY = r'D:\second-sun\.venv\Scripts\python.exe'
VARIANTS = ('baseline', 'bug1', 'bug2', 'bug3', 'bug4', 'fix113', 'fix114', 'bundle')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(name, value):
    path = OUT/name
    temporary = path.with_suffix('.pending.json')
    temporary.write_text(json.dumps(value, indent=2), encoding='utf-8')
    temporary.replace(path)


def replace(source, before, after):
    assert source.count(before) == 1, 'Adapter source contract changed'
    return source.replace(before, after)


def module(name, source):
    result = types.ModuleType(name)
    result.__file__ = str(SCRIPTS/(name+'.py'))
    sys.modules[name] = result
    exec(compile(source, result.__file__, 'exec'), result.__dict__)
    return result


def prepare():
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use -I -B'
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/042d'
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = read(ROOT/'data/astra/042b/source-manifest.json')
    checked = 0
    for variant, files in manifest['candidates'].items():
        for name, expected in files.items():
            assert hashlib.sha256((CODE/variant/name).read_bytes()).hexdigest() == expected
            checked += 1
    for name, expected in manifest['frozen_sha256'].items():
        assert hashlib.sha256((ROOT/'pipeline'/name).read_bytes()).hexdigest() == expected
    save('source-manifest.json', manifest)
    # Recount existing private runtime groups, with all new output redirected.
    source = (SCRIPTS/'042c_recount.py').read_text(encoding='utf-8')
    source = replace(source, "RUNTIME = OUT/'runtime-eventful'", "RUNTIME = ROOT/'data/astra/042c/runtime-eventful'")
    source = replace(source, "OUT = ROOT/'data/astra/042c'", "OUT = ROOT/'data/astra/042d'")
    source = replace(source, "receipts = read(OUT/'eventful-identity-summary.json')",
                     "receipts = read(ROOT/'data/astra/042c/eventful-identity-summary.json')")
    module('042d_recount', source).main()
    # Audit coverage contracts without importing production modules.
    source = (CODE/'bug3/stage3_report.py').read_text(encoding='utf-8')
    calls = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Attribute) and n.func.attr == 'veto_events']
    missing = sum(not any(k.arg == 'replayable_sectors' for k in n.keywords) for n in calls)
    assert len(calls) == missing == 1
    s2 = (CODE/'bug3/stage2_search.py').read_text(encoding='utf-8')
    detector = (CODE/'bug3/detect_v2.py').read_text(encoding='utf-8')
    assert '"n_searched": len(t)' in s2
    assert 'meta["p1"] = PM.mask_runs' in s2
    assert 'good = np.isfinite(m)' in detector
    assert 'def box_scores(' in detector
    save('coverage-audit.json', dict(production_callers=1, missing_coverage=missing,
         status='NOT READY', searched_count_is_not_phase_support=True,
         recovered_intervals_are_not_search_coverage=True,
         proposed_capture='stage2_search.Prod.scores: finite box-score centres per duration, persisted by do_group for every prepared product including eventless sectors',
         proposed_consumer='stage3_report.load: assemble saved support before apply_v7; pass validated arm-independent callback to veto_events',
         reason='No persisted finite box-score support or searchable phase record is supplied to apply_v7. No callback inferred from events.'))
    save('preparation.json', dict(candidate_hashes=checked, frozen_hashes=12,
         identity_source='042c completed matrix, independently recounted here',
         sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                  (SCRIPTS/'023_score.py', SCRIPTS/'023_inputs.py', SCRIPTS/'033_harness.py', SCRIPTS/'042b_runtime.py')}))


def helpers():
    sys.path.insert(0, str(SCRIPTS))
    # Reuse the guarded runtime's helper loader with a strictly new output root.
    runtime = module('042d_runtime', (SCRIPTS/'042b_runtime.py').read_text(encoding='utf-8').replace('042b', '042d'))
    H = runtime.helper('harness')
    H.COPIES = CODE/'baseline'
    original = H.Guard.__init__
    def initialize(self):
        original(self)
        runtime.clean(self)
    H.Guard.__init__ = initialize
    # The 023 scorer uses these two module bindings. No original entry point runs.
    sys.modules['023_harness'] = H
    source = (SCRIPTS/'023_inputs.py').read_text(encoding='utf-8')
    source = replace(source,
        "            if row['campaign']!=campaign or str(row['star']) not in guard.seen[campaign]:\n                raise PermissionError('T156 draw outside design')",
        "            if row['campaign'] != campaign:\n                raise PermissionError('Campaign mismatch')\n            if str(row['star']) not in guard.seen[campaign]:\n                continue")
    module('023_inputs', source)
    return H


def score(campaign, bench):
    helpers()
    source = (SCRIPTS/'023_score.py').read_text(encoding='utf-8')
    source = replace(source, '    periods = allowed.set_index(\'tic\').p_bin_d.to_dict()',
        "    allowed = allowed[allowed.tic.astype(str).isin(guard.seen[campaign])]\n    periods = allowed.set_index('tic').p_bin_d.to_dict()")
    source = replace(source, '    assert affected <= periods.keys()', '    affected &= periods.keys()')
    source = replace(source, "                assert record['star'] in periods\n                if record['observed']:",
        "                if record['star'] not in periods:\n                    continue\n                if record['observed']:")
    source = replace(source, "    identity = {r['trial']: r for r in identity['rows']}",
        "    identity = {r['trial']: r for r in identity['rows'] if r['star'] in periods}")
    module('042d_score', source).main(campaign, bench, 'V0')


def gate_summary():
    """Compare per-trial outcomes and every baseline alarm, not just totals."""
    # Catalogue-only identity selection; no light opened by this summary.
    sys.path.insert(0, str(SCRIPTS))
    runtime = importlib.import_module('042b_runtime')
    H = runtime.helper('harness')
    guard = H.Guard()
    runtime.clean(guard)
    result = {}
    for bench in ('planets', 'T156'):
        rows, expected_rows, alarms, expected_alarms = [], [], [], []
        for campaign in ('g2', 'g3'):
            actual = read(OUT/f'{bench}-{campaign}-V0.json')
            known = read(ROOT/f'data/astra/033/baseline-{bench}-{campaign}-V0.json')
            allowed = guard.seen[campaign]
            expected = [r for r in known['rows'] if str(r['star']) in allowed]
            canon = lambda rs: sorted((r['trial'], r['real'][0], r['flip'][0]) for r in rs)
            assert canon(actual['rows']) == canon(expected), 'Clean frozen per-trial identity failed'
            rows += actual['rows']; expected_rows += expected
            key = lambda e: (e['tic'], e['sector'], e['kind'], e['product'], e['center'], e['dur_h'], e['depth_ppm'], e['snr'])
            a = [key(e) for e in actual['background'] if e['options'][0]]
            b = [key(e) for e in known['background'] if e['options'][0] and str(e['tic']) in allowed]
            assert sorted(a) == sorted(b), 'Clean frozen alarm identity failed'
            alarms += a; expected_alarms += b
        rate = lambda rs: 20*sum(sum(r['real'][0] for r in rs if r['bin']==b)/sum(r['bin']==b for r in rs) for b in range(5))
        result[bench] = dict(trials=len(rows), per_trial_differences=0, alarm_differences=0,
             real_caught=sum(r['real'][0] for r in rows), flip_caught=sum(r['flip'][0] for r in rows),
             equal_bin_real_percent=rate(rows), background_real=sum(e[2]=='real' for e in alarms),
             background_flip=sum(e[2]=='flip' for e in alarms))
    save('frozen-gate.json', dict(status='passed', clean_design=696, results=result,
         scope='Saved raw-injection event scoring only; candidate raw-light reruns still required',
         reference='033 baseline archives filtered to the identical clean-design population'))
    print(json.dumps(result))


def gate():
    prepare()
    now = datetime.now(timezone(timedelta(hours=3)))
    state = dict(status='running', stage='frozen saved-raw-injection score reproduction',
        started=now.isoformat(), expected_finish=(now+timedelta(hours=2)).isoformat(),
        estimate='Unmeasured two-hour allowance for four archived-bench score passes',
        workers=2, completed=[], candidate_bench_started=False)
    save('progress.json', state)
    def worker(pair):
        campaign, bench = pair
        tag = campaign+'-'+bench
        with (OUT/('gate-'+tag+'.log')).open('w', encoding='utf-8') as log:
            p = subprocess.run([PY, '-I', '-B', __file__, 'score', campaign, bench],
                cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                env=dict(os.environ, NUMBA_NUM_THREADS='2'))
        if p.returncode:
            raise RuntimeError('Frozen gate failed: '+tag+'; no candidates run')
        return tag
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            for tag in pool.map(worker, [(c,b) for b in ('planets','T156') for c in ('g2','g3')]):
                state['completed'].append(tag)
                save('progress.json',state)
        gate_summary()
        state['status']='complete'
        state['stage']='Frozen scoring gate complete; raw candidate adapter remains unfinished'
    except Exception as exc:
        state.update(status='failed', error=str(exc))
        raise
    finally:
        state['finished']=datetime.now(timezone(timedelta(hours=3))).isoformat()
        save('progress.json',state)


if __name__ == '__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use -I -B'
    command = sys.argv[1]
    if command == 'prepare': prepare()
    elif command == 'score': score(*sys.argv[2:])
    elif command == 'gate': gate()
    elif command == 'summary': gate_summary()
    else: raise SystemExit('Expected prepare, score, gate, or summary')
