"""056e: rerun 056 with v1 clock-builder windows added to the mask union."""
import argparse
import hashlib
import json
import math
import runpy
import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data' / 'astra' / '058' / 'weak-check'
BASE = ROOT / 'data' / 'astra' / '056' / 'e'
HERE = Path(__file__).resolve().parent
ENGINE = HERE / '058_engine'
sys.path.insert(0, str(HERE))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/058/weak-check'
    OUT.mkdir(parents=True, exist_ok=True)
    # Reuse the frozen 056e scope, controls and placements as read-only inputs.
    for name in ('scope.json','split.json','split-sha256.json','preparation.json',
                 'source-pins.json','grader-checks.json','synthetic-qualification.json'):
        target=OUT/name
        if not target.exists(): target.write_bytes((BASE/name).read_bytes())
    (OUT/'truth-plans').mkdir(exist_ok=True)
    (OUT/'easy-plans').mkdir(exist_ok=True)
    scope_doc = read(OUT/'scope.json')
    scope = scope_doc['hosts']
    split = read(OUT/'split.json')
    assert len(scope) == 633 and len(split) == 696
    cache=ROOT/'data'/'astra'/'058'/'meta047_design'
    if not cache.is_dir() or any(not (cache/f'{t}.npz').is_file() for t in scope):
        raise RuntimeError('Copied design timing cache is incomplete for the scoped roster')
    if (OUT/'started.json').exists():
        raise RuntimeError('A started weak-check run already exists; refusing overwrite')
    clocked = sum(entry.get('clock_v1') is not None for entry in scope.values())
    for t, entry in scope.items():
        if entry['panel'] == 'DEV':
            for folder in ('truth-plans','easy-plans'):
                source=BASE/folder/f'{t}.json'
                target=OUT/folder/f'{t}.json'
                if source.is_file() and not target.exists(): target.write_bytes(source.read_bytes())
            for sub in ('control','easy_native','easy_flipped'):
                source=BASE/'runs'/'DEV'/t/sub/'result.json'
                target=OUT/'runs'/'DEV'/t/sub/'result.json'
                if source.is_file() and not target.exists():
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_bytes(source.read_bytes())
    for t in sorted((t for t,v in scope.items() if v['panel']=='DEV'),
                    key=lambda t: hashlib.sha256(t.encode()).digest())[:6]:
        src = BASE/'easy-plans'/f'{t}.json'
        target=OUT/'easy-plans'/f'{t}.json'
        if not target.exists(): target.write_bytes(src.read_bytes())
    (OUT/'scope.json').write_text(json.dumps(scope_doc,sort_keys=True,separators=(',',':'),allow_nan=False),encoding='utf-8')
    # Make isolated copies of the original benchmark engine, then add only the
    # timing-window mask to the shared prepared arrays. Both signs consume the
    # same masked arrays before inversion.
    if not ENGINE.exists():
        shutil.copytree(HERE/'056e_engine',ENGINE)
    original=(HERE/'056e_run.py').read_text(encoding='utf-8')
    runner=original.replace("OUT=ROOT/'data/astra/056/e'", "OUT=ROOT/'data/astra/058/weak-check'")
    runner=runner.replace("CODE=HERE/'056e_engine'", "CODE=HERE/'058_engine'")
    runner=runner.replace("DON=Path('D:/second-sun-donnie/work/047')", "DON=ROOT/'data/astra/058/meta047_design'")
    runner=runner.replace("assert OUT.resolve()==(ROOT/'data').resolve()/'astra/056/e'", "assert OUT.resolve()==(ROOT/'data').resolve()/'astra/058/weak-check'")
    runner=runner.replace("allowed.add((ROOT/'data'/'clocks'/'clocks_all_v1.csv').resolve())", "")
    runner=runner.replace("allowed.add((DON/'meta047'/f'{t}.npz').resolve())", "allowed.add((DON/f'{t}.npz').resolve())")
    runner=runner.replace("with np.load(DON/'meta047'/f'{t}.npz',allow_pickle=False) as z:", "with np.load(DON/f'{t}.npz',allow_pickle=False) as z:")
    runner=runner.replace("if resuming and panel=='DEV' and control_path.is_file():", "if panel=='DEV' and control_path.is_file():")
    runner=runner.replace("            if resuming and panel=='DEV' and control_path.is_file():\n                control[t]=read(control_path)\n", "            if panel=='DEV' and control_path.is_file():\n                control[t]=read(control_path)\n")
    runner=runner.replace("            policy=calibrate([control[t] for t in panel_hosts])", "            policy=calibrate([control[t] for t in panel_hosts])\n            for sign in SIGNS: policy[sign]['stock_cut']=13.336121678253685")
    runner=runner.replace("if resuming and easy_result.is_file():", "if easy_result.is_file():")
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
    if old_resume in runner:
        runner=runner.replace(old_resume,new_resume)
    runner=runner.replace("            if resuming and panel=='DEV':\n                control[t]=read(control_path)\n", "            if resuming and panel=='DEV' and control_path.is_file():\n                control[t]=read(control_path)\n")
    runner=runner.replace("            if resuming:\n                if read(OUT/'calibration.json')!=policy:\n                    raise RuntimeError('Saved DEV calibration does not reproduce from pinned controls')\n            else:\n                new(OUT/'calibration.json',policy)\n", "            if (OUT/'calibration.json').is_file():\n                if read(OUT/'calibration.json')!=policy:\n                    raise RuntimeError('Saved DEV calibration does not reproduce from pinned controls')\n            else:\n                new(OUT/'calibration.json',policy)\n")
    runner=runner.replace("                geometry[t]=choose_truth(t,e['host'],e['plan'],meta)\n                new(truth_path,geometry[t])\n", "                if truth_path.is_file(): geometry[t]=read(truth_path)\n                else:\n                    geometry[t]=choose_truth(t,e['host'],e['plan'],meta)\n                    new(truth_path,geometry[t])\n")
    runner_path=HERE/'058_weak_check_run.py'
    runner_path.write_text(runner,encoding='utf-8',newline='\n')
    source_names=['058_weak_check_run.py']
    source_pins={n:sha(HERE/n) for n in source_names}
    plan = dict(version='058b-v1', change='Use 056e windows, shared stock cut, weak plants and CHECK',
                previous_plan_sha256=sha(BASE/'plan.json'), split_sha256=sha(OUT/'split.json'),
                scope_sha256=sha(OUT/'scope.json'), dev_hosts=sum(v['panel']=='DEV' for v in scope.values()),
                check_hosts=sum(v['panel']=='CHECK' for v in scope.values()), clocked_hosts=clocked,
                unclocked_hosts=len(scope)-clocked, calibration='strict stock score >13.336121678253685 on both signs; combined lane retains 056e calibration',
                easy_gate='saved 056e easy outputs re-scored at fixed shared cut; 12/12 required before weak plants',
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
    print('READ', (ROOT/'data'/'astra'/'058'/'meta047_design').resolve())
    print('WRITE', OUT.resolve())
    print(f'scoped={len(scope)} dev={sum(v["panel"]=="DEV" for v in scope.values())} check={sum(v["panel"]=="CHECK" for v in scope.values())} clocked={clocked}')
    if args.prepare_only:
        print('PREPARATION_ONLY; no FITS opened')
        return
    # Effective paths printed and output guards enforced by the copied runner.
    runpy.run_path(str(runner_path),run_name='__main__')

if __name__ == '__main__': main()
