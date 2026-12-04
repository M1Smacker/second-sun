"""T194 relocated guarded frozen runtime. Private outputs only 046c."""
import importlib,sys,types,re
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
U=importlib.import_module('045c_common')
U.OUT=U.ROOT/'data/astra/046c'
# The signed decision is read before science/audit installation. Identifiers
# remain in this private metadata, never in tracked receipts or console output.
_decision=(U.ROOT/'research/astra/decisions/SKY-IDENTITY-EXCLUSION-2026-12-05.md').read_text(encoding='utf-8')
_star=int(re.search(r'both TIC (\d+)',_decision).group(1))
_excluded=[v for v in U.read(U.ROOT/'data/astra/045/visits.json')
    if int(v['tic'])==_star and v['sector'] in (1,2) and v['author']=='QLP' and v['available']]
if len(_excluded)!=2: raise RuntimeError('Authorized exclusion set changed')
EXCLUDED_VISITS={(int(v['tic']),v['sector']) for v in _excluded}

def allowed_event(group,event):
    return not ((int(group['tic']),int(group['sector'])) in EXCLUDED_VISITS
                and event['product'].split('_')[0]=='QLP')

def adapter():
    source=(HERE/'045c_runtime.py').read_text(encoding='utf-8')
    source=source.replace('045c','046c').replace("'046c_common'","'045c_common'")
    source=source.replace('second-sun-astra2','second-sun-astra4')
    module=types.ModuleType('runtime046c'); module.__file__=str(HERE/'045c_runtime.py')
    sys.modules[module.__name__]=module
    exec(compile(source,module.__file__,'exec'),module.__dict__)
    return module

def open_runtime(campaign):
    runtime=adapter().Runtime(campaign)
    for name in ('hosts.json','visits.json','input-hashes.json','package.json'):
        runtime.guard.reads.add((U.ROOT/'data/astra/045'/name).resolve())
    if campaign=='g3':
        refused=[]
        for visit in _excluded:
            try: runtime.check_file(U.ROOT/visit['path'])
            except PermissionError as exc:
                if str(exc)!='FITS sky identity mismatch': raise
                refused.append(dict(visit,reason=str(exc)))
            else: raise RuntimeError('Authorized mismatch no longer reproduces')
        U.save('sky-identity-exclusions.json',dict(rule='exclude exactly authorized two files; other failures stop',
            same_for_A_and_B=True,star_retained=True,files=refused,K_package_listed_files=len(refused)))
        excluded_paths={v['path'] for v in _excluded}
        for key,visits in runtime.by_visit.items():
            runtime.by_visit[key]=[v for v in visits if v['path'] not in excluded_paths]
        original=runtime.passes
        runtime.passes=lambda star,sector: original(star,sector) if runtime.by_visit[star,sector] else []
    return runtime
