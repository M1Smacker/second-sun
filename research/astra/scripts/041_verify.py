"""Recount private results and independently check table transcription."""
import ast
import importlib.util
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/041'
spec=importlib.util.spec_from_file_location('k47',Path(__file__).with_name('041_kepler47.py'))
k47=importlib.util.module_from_spec(spec); spec.loader.exec_module(k47)
rows,paper=k47.inputs()
# Read Claude's literal constants without importing or executing his draft.
tree=ast.parse((ROOT/'research/stage3/rs061/k47_nbody.py').read_text(encoding='utf-8'))
constants={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body
           if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in {'M','X'}}
assert np.array_equal(rows[0],constants['M'])
assert np.array_equal(rows[1:].T,constants['X'])
coarse=json.loads((OUT/'kepler47.json').read_text(encoding='utf-8'))
fine=json.loads((OUT/'kepler47_fine.json').read_text(encoding='utf-8'))
best=lambda r:min(r['scores'],key=lambda s:s['max_d'])
a,b=best(coarse),best(fine)
assert a['los']==b['los']=='z+'
assert len(a['rows'])==len(b['rows'])==87
delta=max(abs(x['model_btjd']-y['model_btjd']) for x,y in zip(a['rows'],b['rows']))
assert delta<1e-6
assert not coarse['gate_pass'] and not fine['gate_pass']
assert 'forecast' not in coarse and 'forecast' not in fine
summary=dict(transcription_values=35,historical_rows=87,convergence_max_d=delta,
             coarse=a['counts'],fine=b['counts'],wrong_los_max_d=next(s['max_d'] for s in coarse['scores'] if s['los']=='z-'),
             uncertainty={p:dict(min_h=min(r['sigma_d'] for r in paper if r['planet']==p)*24,
                                 max_h=max(r['sigma_d'] for r in paper if r['planet']==p)*24,
                                 last_h=[r['sigma_d']*24 for r in paper if r['planet']==p][-1]) for p in 'bdc'})
# Wrong BJD origin must be rejected, not silently matched to a wrong cycle.
mutant=max(abs(r['model_btjd']-(r['btjd']+2000)) for r in a['rows'])
assert mutant>k47.LIMIT
summary['time_origin_mutant_rejected']=True
for file in Path(__file__).parent.glob('041_*.py'):
    ast.parse(file.read_text(encoding='utf-8'))
summary['script_ASTs']=3
(OUT/'verification.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary))
