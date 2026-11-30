"""Analytic, synthetic-only coverage check for the proposed reference rule."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[key]='2'
import json
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[3]
t=1500+np.arange(0,25,1/48)
t=t[(t<1511.5)|(t>1513)]
days=np.floor(t-t.min()).astype(int)
rows=[]
for hours in (5,8,13,20):
    for phase in (0.,.25,.5,.75):
        center=1518+phase
        distance=np.abs(t-center)-hours/48
        inside=distance<=0
        near=(distance>.5)&(distance<=2)
        profile=np.clip(-distance/(.1*hours/24),0,1)
        response=profile.copy()
        safe=np.ones(len(t),bool)
        for d in np.unique(days):
            test=days==d
            train=(t<t[test].min()-1)|(t>t[test].max()+1)
            safe[test]=not np.any(train&inside)
            response[test]-=profile[train].mean()
        ref=near&safe
        measure=lambda a,mask:float(a[inside].mean()-a[mask].mean())
        before=measure(response,near)/measure(profile,near)
        after=measure(response,ref)/measure(profile,ref) if ref.sum()>=20 else None
        if after is not None:
            assert abs(after-1)<1e-12
        rows.append(dict(hours=hours,phase=phase,reference_frames=int(ref.sum()),
                         original=before,protected=after))
assert all(r['protected'] is not None for r in rows if r['hours']<=13)
assert any(r['protected'] is None for r in rows if r['hours']==20)
(root/'data/astra/039/geometry.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
