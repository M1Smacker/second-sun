"""Static delivery and terminal evidence inventory. Never authorizes execution."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/045h'
PY=r'D:\second-sun\.venv\Scripts\python.exe'


def read(name):
    path=OUT/name
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else None


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sources=sorted((ROOT/'research/astra/scripts').glob('045h_*.py'))
    for path in sources:
        source=path.read_text(encoding='utf-8-sig')
        ast.parse(source)
        assert not any(c in source for c in ('\u2013','\u2014','\x00'))
        assert all(line.rstrip()==line for line in source.splitlines())
    pins=json.loads((ROOT/'data/astra/045/input-hashes.json').read_text(encoding='utf-8'))['sources']
    frozen=('stage2_search','detect_v2','audit_all','audit_paths','common_time','stage3_core',
            'stage3','sap_twin','stage3_report','dataset','vopts','petrova_mask')
    assert all(sha(ROOT/f'pipeline/{n}.py')==pins[f'pipeline/{n}.py'] for n in frozen)
    campaigns={}
    for campaign in ('g2','g3'):
        reproduction=read(f'choosing-reproduction-{campaign}.json')
        explained=read(f'explained-differences-{campaign}.json') or []
        counts=Counter()
        for event in explained:
            for field in event['fields']:
                for recipe in ('B','K'):
                    if field != 'accepted' or event['acceptance'][recipe]['before'] != event['acceptance'][recipe]['after']:
                        counts[(field,event['plant_arm'],recipe)]+=1
        campaigns[campaign]=dict(
            reproduction={k:v for k,v in (reproduction or {}).items() if k!='rows'},
            explained_events=len(explained),
            explained_by_field_sign_recipe=[dict(field=f,sign=s,recipe=r,n=n) for (f,s,r),n in sorted(counts.items())],
            unexplained=(read(f'unexplained-identity-{campaign}.json') or {}).get('reason'))
    probe=subprocess.run([PY,'-I','-B',str(ROOT/'research/astra/scripts/045h_run.py'),'run'],
                         cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    (OUT/'refused-launch.stdout.log').write_bytes(probe.stdout)
    (OUT/'refused-launch.stderr.log').write_bytes(probe.stderr)
    assert probe.returncode!=0 and b'no seed permitted' in probe.stderr
    assert not (OUT/'seed.bin').exists() and not (OUT/'seed-journal.json').exists()
    artifacts=('amendment-checks.json','synthetic-checks.json','integration-checks.json',
               'driver-checks.json','qualification-progress.json','qualification-runtime.json',
               'full-zero-g2.json','full-zero-g3.json','bounded-plants-g2.json','bounded-plants-g3.json',
               'known-windows.json','throughput.json','sky-check.json','sky-progress.json',
               'launch.json','explained-summary-g2.json','explained-summary-g3.json')
    evidence={name:read(name) for name in artifacts}
    result=dict(status='PARTIAL_NOT_AN_EXECUTION_SEAL',parsed_sources=len(sources),
        frozen_originals_byte_identical=12,source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sources},
        qualification_sha256={n:sha(OUT/n) for n in artifacts if (OUT/n).exists()},
        campaigns=campaigns,evidence=evidence,placebo='NOT AVAILABLE, amendment 2',
        seed_accessed=False,confirmation_launched=False,science_cli_refusal_verified=True,
        qualified_detached_command_available=False,producer_verification_only=True,independent_review=False)
    (OUT/'delivery.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(dict(status=result['status'],parsed_sources=len(sources),campaigns=campaigns),indent=2))

if __name__=='__main__': main()
