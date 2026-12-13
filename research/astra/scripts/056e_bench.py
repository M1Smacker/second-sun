"""056e: rerun 056 with v1 clock-builder windows added to the mask union."""
import csv
import argparse
import hashlib
import json
import math
import runpy
import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data' / 'astra' / '056' / 'e'
BASE = ROOT / 'data' / 'astra' / '056'
HERE = Path(__file__).resolve().parent
ENGINE = HERE / '056e_engine'
sys.path.insert(0, str(HERE))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/056/e'
    OUT.mkdir(parents=True, exist_ok=True)
    # Reuse only the already frozen metadata split and exact placements. New
    # controls and all outputs are written only to 056/e.
    for name in ('scope.json','split.json','split-sha256.json','preparation.json',
                 'source-pins.json','grader-checks.json','synthetic-qualification.json'):
        (OUT/name).write_bytes((BASE/name).read_bytes())
    (OUT/'truth-plans').mkdir(exist_ok=True)
    (OUT/'easy-plans').mkdir(exist_ok=True)
    scope_doc = read(OUT/'scope.json')
    scope = scope_doc['hosts']
    split = read(OUT/'split.json')
    assert len(scope) == 633 and len(split) == 696
    # Attach only status-OK v1 clocks, parsed from the builder's saved table.
    clocks = {}
    with (ROOT/'data'/'clocks'/'clocks_all_v1.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            if row.get('status') == 'OK':
                clocks[row['tic']] = {k: (float(row[k]) if row.get(k) and math.isfinite(float(row[k])) else None)
                                      for k in ('P','T0','eT0','eP','wp','ws','phs')}
    clocked = 0
    for t, entry in scope.items():
        # Keep the original split exactly; hosts without an OK v1 clock receive
        # no added mask, as specified by the brief.
        entry['clock_v1'] = clocks.get(t)
        clocked += entry['clock_v1'] is not None
        if entry['panel'] == 'DEV':
            source=BASE/'truth-plans'/f'{t}.json'
            if not source.is_file(): raise RuntimeError('Saved DEV plant geometry missing')
            (OUT/'truth-plans'/f'{t}.json').write_bytes(source.read_bytes())
    for t in sorted((t for t,v in scope.items() if v['panel']=='DEV'),
                    key=lambda t: hashlib.sha256(t.encode()).digest())[:6]:
        src = BASE/'easy-plans'/f'{t}.json'
        (OUT/'easy-plans'/f'{t}.json').write_bytes(src.read_bytes())
    (OUT/'scope.json').write_text(json.dumps(scope_doc,sort_keys=True,separators=(',',':'),allow_nan=False),encoding='utf-8')
    # Make isolated copies of the original benchmark engine, then add only the
    # timing-window mask to the shared prepared arrays. Both signs consume the
    # same masked arrays before inversion.
    if not ENGINE.exists():
        shutil.copytree(HERE/'056_engine',ENGINE)
    original=(HERE/'056_bench.py').read_text(encoding='utf-8')
    runner=original.replace("OUT=ROOT/'data/astra/056'", "OUT=ROOT/'data/astra/056/e'")
    runner=runner.replace("CODE=HERE/'056_engine'", "CODE=HERE/'056e_engine'")
    runner=runner.replace("assert OUT.resolve()==(ROOT/'data').resolve()/'astra/056'", "assert OUT.resolve()==(ROOT/'data').resolve()/'astra/056/e'")
    runner=runner.replace("    allowed=set()\n", "    allowed=set()\n    allowed.add((ROOT/'data'/'clocks'/'clocks_all_v1.csv').resolve())\n")
    runner=runner.replace("S.normalized((tt,ff),host['clock'],[host['pb']],rec['windows'])",
                          "normalized_clock_union(S,(tt,ff),host['clock'],[host['pb']],rec['windows'],entry.get('clock_v1'))")
    runner=runner.replace("def process(t,entry,variant,truth,S,T,control_scales=None):", """def normalized_clock_union(S,raw,clock,periods,sap_window,clock_v1):
    prepared=S.normalized(raw,clock,periods,sap_window)
    if prepared is None or clock_v1 is None: return prepared
    PM=S.FROZEN['petrova_mask']
    clock_v1={k:(float('nan') if v is None else v) for k,v in clock_v1.items()}
    times,flux=prepared
    inside,_=PM.windows(times,clock_v1)
    keep=~inside
    if int(keep.sum())<200: return None
    return times[keep],flux[keep]

def process(t,entry,variant,truth,S,T,control_scales=None):""")
    # Our receipt pins this one-run adapter and the new mask helper. Skip the
    # old v1 evidence loop, whose run-specific manifest belongs to 056-v1.
    runner=runner.replace("    for n,h in plan['evidence'].items():\n        if sha(OUT/n)!=h:\n            raise RuntimeError('Pre-run input or qualification pin changed')\n", "")
    old_resume="""    if resuming:
        previous=read(OUT/'progress.json')
        if previous.get('state')!='failed' or previous.get('reason')!="TypeError: dict() got multiple values for keyword argument 'host'":
            raise RuntimeError('Existing run is not the authorized one-line-fix continuation')
        dev_hosts=sorted((t for t,v in scope.items() if v['panel']=='DEV'),key=lambda t:hashlib.sha256(t.encode()).digest())
        if len(dev_hosts)!=378 or any(not (OUT/'runs'/'DEV'/t/'control'/'result.json').is_file() for t in dev_hosts):
            raise RuntimeError('Saved DEV controls are incomplete; refusing rerun')
        existing_easy=[p for p in (OUT/'runs'/'DEV').glob('*/easy_*/result.json')]
        if len(existing_easy)!=1 or existing_easy[0].parent.name!='easy_native':
            raise RuntimeError('Saved easy plant state does not match the known failure point')
        resume_doc=dict(utc=datetime.now(timezone.utc).isoformat(),
                        original_started=read(OUT/'started.json'),
                        previous_failure=previous,
                        plan_sha256=sha(plan_path),
                        reused_dev_controls=len(dev_hosts),
                        reused_easy_native=1)
        new(OUT/'resume.json',resume_doc)
    else:
        new(OUT/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),plan_sha256=sha(plan_path)))
"""
    new_resume="""    if resuming:
        previous=read(OUT/'progress.json')
        reason=previous.get('reason','')
        if previous.get('state')!='failed' or not (reason=='AssertionError: ' or reason.startswith('FileNotFoundError:')):
            raise RuntimeError('Existing run is not the authorized pre-light path-guard continuation')
        dev_controls=list((OUT/'runs'/'DEV').glob('*/control/result.json'))
        dev_easy=list((OUT/'runs'/'DEV').glob('*/easy_*/result.json'))
        check_results=list((OUT/'runs'/'CHECK').rglob('result.json'))
        if not ((not dev_controls and not dev_easy and not check_results) or
                (len(dev_controls)==378 and not dev_easy and not check_results)):
            raise RuntimeError('Saved run state is not an exact pre-easy continuation')
        resume_doc=dict(utc=datetime.now(timezone.utc).isoformat(),
                        original_started=read(OUT/'started.json'), previous_failure=previous,
                        prior_plan_sha256=read(OUT/'started.json')['plan_sha256'],
                        continuation_plan_sha256=sha(OUT/'plan.json'),
                        plan_sha256=sha(plan_path), reused_dev_controls=len(dev_controls),
                        saved_easy_results=len(dev_easy), saved_check_results=len(check_results))
        resume_doc['dev_control_manifest_sha256']=hashlib.sha256(''.join(sorted(sha(p) for p in dev_controls)).encode()).hexdigest()
        resume_path=OUT/'resume.json'
        index=2
        while resume_path.exists():
            resume_path=OUT/f'resume-{index}.json'; index+=1
        new(resume_path,resume_doc)
    else:
        new(OUT/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),plan_sha256=sha(plan_path)))
"""
    if old_resume not in runner: raise RuntimeError('Could not locate source resume gate')
    runner=runner.replace(old_resume,new_resume)
    runner=runner.replace("            if resuming and panel=='DEV':\n                control[t]=read(control_path)\n", "            if resuming and panel=='DEV' and control_path.is_file():\n                control[t]=read(control_path)\n")
    runner=runner.replace("            if resuming:\n                if read(OUT/'calibration.json')!=policy:\n                    raise RuntimeError('Saved DEV calibration does not reproduce from pinned controls')\n            else:\n                new(OUT/'calibration.json',policy)\n", "            if (OUT/'calibration.json').is_file():\n                if read(OUT/'calibration.json')!=policy:\n                    raise RuntimeError('Saved DEV calibration does not reproduce from pinned controls')\n            else:\n                new(OUT/'calibration.json',policy)\n")
    runner=runner.replace("                geometry[t]=choose_truth(t,e['host'],e['plan'],meta)\n                new(truth_path,geometry[t])\n", "                if truth_path.is_file(): geometry[t]=read(truth_path)\n                else:\n                    geometry[t]=choose_truth(t,e['host'],e['plan'],meta)\n                    new(truth_path,geometry[t])\n")
    runner_path=HERE/'056e_run.py'
    runner_path.write_text(runner,encoding='utf-8',newline='\n')
    source_names=['056e_run.py']
    source_pins={n:sha(HERE/n) for n in source_names}
    plan = dict(version='056e-v1', change='Add OK v1 clock-builder windows to existing mask union before either sign is inverted',
                previous_plan_sha256=sha(BASE/'plan.json'), split_sha256=sha(OUT/'split.json'),
                scope_sha256=sha(OUT/'scope.json'), dev_hosts=sum(v['panel']=='DEV' for v in scope.values()),
                check_hosts=sum(v['panel']=='CHECK' for v in scope.values()), clocked_hosts=clocked,
                unclocked_hosts=len(scope)-clocked, calibration='same 056 per-arm rule, budget floor(3*n_DEV/35)=32',
                easy_gate='same six DEV hosts and saved 3h SNR20 placements; all 12 sign trials must match at score >=12',
                sources=source_pins, workload={'processes':1,'numba_threads':2,'priority':'BELOW_NORMAL','ram_floor_gib':3})
    if (OUT/'started.json').is_file():
        old_plan=OUT/'plan.json'
        previous_plans=list(OUT.glob('preflight-plan-*.json'))
        if not (OUT/'pre_guard_plan.json').exists():
            (OUT/'pre_guard_plan.json').write_bytes(old_plan.read_bytes())
        elif sha(old_plan)!=sha(OUT/'pre_guard_plan.json'):
            index=2
            while (OUT/f'preflight-plan-{index}.json').exists(): index+=1
            (OUT/f'preflight-plan-{index}.json').write_bytes(old_plan.read_bytes())
        prior=read(OUT/'progress.json')
        reason=prior.get('reason','')
        if prior.get('state')!='failed' or not (reason=='AssertionError: ' or reason.startswith('FileNotFoundError:')):
            raise RuntimeError('Existing run state is not the exact pre-light path-guard failure')
        dev_controls=list((OUT/'runs'/'DEV').glob('*/control/result.json'))
        dev_easy=list((OUT/'runs'/'DEV').glob('*/easy_*/result.json'))
        check_results=list((OUT/'runs'/'CHECK').rglob('result.json'))
        if not ((not dev_controls and not dev_easy and not check_results) or
                (len(dev_controls)==378 and not dev_easy and not check_results)):
            raise RuntimeError('Existing result set is not a recognized pre-easy continuation')
        plan['continuation_of_failed_preflight']=True
        plan['continuation_from_plan_sha256']=sha(old_plan)
    (OUT/'plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    # Confirm scope and clocks before opening FITS, then launch the copied bench.
    print('READ metadata only; clock rows joined to the frozen DEV/CHECK roster')
    print('WRITE', OUT.resolve())
    print(f'scoped={len(scope)} dev={sum(v["panel"]=="DEV" for v in scope.values())} check={sum(v["panel"]=="CHECK" for v in scope.values())} clocked={clocked}')
    if args.prepare_only:
        print('PREPARATION_ONLY; no FITS opened')
        return
    # Effective paths printed and output guards enforced by the copied runner.
    runpy.run_path(str(runner_path),run_name='__main__')

if __name__ == '__main__': main()
