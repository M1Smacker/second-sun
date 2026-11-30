"""Separate predictor ordering changes from actual membership changes."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[key]='2'
import json
from pathlib import Path
import runpy
import numpy as np

root=Path(__file__).resolve().parents[3]
scope=runpy.run_path(str(root/'research/astra/scripts/039_pixel_bias.py'))
def selections(cube):
    flat=cube.reshape(len(cube),-1)
    dark=np.argsort(np.median(flat,axis=0))[:100]
    med=np.median(flat-np.median(flat[:,dark],axis=1)[:,None],axis=0)
    yy,xx=np.indices((35,35))
    result=[]
    for y in range(16,19):
        for x in range(16,19):
            eligible=np.flatnonzero((med>0)&~((np.abs(yy.ravel()-y)<=5)&(np.abs(xx.ravel()-x)<=5)))
            result.append(eligible[np.argsort(np.abs(med[eligible]-med[y*35+x]),kind='stable')[:256]])
    return result
rows=[]
for seed in range(1,31):
    _,maker=scope['make_star'](seed)
    base=selections(maker(0))
    for sign in (1,-1):
        planted=selections(maker(sign))
        rows.append(dict(seed=seed,sign=sign,
                         ordered_changes=sum(int(np.sum(a!=b)) for a,b in zip(base,planted)),
                         membership_symmetric_difference=sum(len(set(a)^set(b)) for a,b in zip(base,planted))))
original=json.loads((root/'data/astra/039/baseline.json').read_text(encoding='utf-8'))['rows']
assert all(a['ordered_changes']==b['choices_changed'] for a,b in zip(rows,original))
(root/'data/astra/039/predictor_sets.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print('Original six membership differences:',sum(r['membership_symmetric_difference'] for r in rows if r['seed']<=6))
print('All 30 membership differences:',sum(r['membership_symmetric_difference'] for r in rows))
print('Rows with membership change:',[r for r in rows if r['membership_symmetric_difference']])
