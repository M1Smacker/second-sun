"""Final static payload checks; no scientific rerun or original code execution."""
import ast
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parents[3]
scripts=sorted((root/'research/astra/scripts').glob('039_*.py'))
report=root/'research/astra/reports/039-report.md'
for path in scripts:
    ast.parse(path.read_text(encoding='utf-8'))
for path in [report,*scripts]:
    text=path.read_text(encoding='utf-8')
    assert '\u2013' not in text and '\u2014' not in text
assert report.read_text(encoding='utf-8').splitlines()[0]=='CAUSE FOUND'
data=root/'data/astra/039'
assert json.loads((data/'progress.json').read_text(encoding='utf-8'))['status']=='complete'
checks=json.loads((data/'validation.json').read_text(encoding='utf-8'))
assert checks['all_30_seed_corrections_within_one_percent']
assert checks['both_original_mutants_rejected']
sets=json.loads((data/'predictor_sets.json').read_text(encoding='utf-8'))
assert sum(r['membership_symmetric_difference'] for r in sets if r['seed']<=6)==0
assert sum(r['membership_symmetric_difference'] for r in sets)==2
results={'parsed_scripts':[p.name for p in scripts],
         'files_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [report,*scripts]}}
(data/'final_checks.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('PASS: syntax for',len(scripts),'scripts; report/script dash scans; completed evidence and predictor membership assertions')
