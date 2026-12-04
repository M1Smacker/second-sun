"""Diagnostic only: replay frozen v1 geometry against saved truth, not a signal rerun."""
import ast,json,collections,itertools
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parent
o=W/'synthetic-v1'
lock=json.loads((o/'LOCK.json').read_text())
src=(W/'synthetic_v1.py').read_text(encoding='utf-8-sig')
# Reuse only the static geometry slice. No module init, noise routines or output code.
a=src.index("dt=cfg['dt'];"); b=src.index("def noise(")
s=src[a:b]
assert all(k not in s for k in ('open(', 'write', 'import', 'exec'))
g={'np':np,'cfg':lock}
exec(compile(s,'v1_geometry_frozen','exec'),g)
ix=g['ix']; assert ix.shape[0]==6573
t=g['t']; pb=g['pb']; ok=g['ok']
answer={}
for case in ('correlated','residual'):
    counts=collections.Counter()
    cells=json.loads((o/f'{case}-plants-and-matches.json').read_text())
    for a in cells:
        j=np.array(a['true_bins'],int)
        r=abs(ix[:,:,None]-j[None,None,:])
        cover=np.sum(np.any(r<=2,axis=2),axis=1)
        best=int(np.max(cover)); chosen=int(cover[a['trial_chosen']])
        assert 0<=chosen<=best<=len(j)
        group='lost' if a['single_recovered'] and not a['team_recovered'] else 'other'
        counts[group+'|all']+=1
        counts[group+'|no_matching_pair']+=best<2
        counts[group+'|full_coverable']+=best==len(j)
        counts[group+'|chosen_pair']+=chosen>=2
        counts[group+'|chosen_pair_given_possible']+=(chosen>=2 and best>=2)
    answer[case]=dict(counts)
out=W/'synthetic-v1-grid-diagnostic.json'
with out.open('x',encoding='utf-8') as f:json.dump(answer,f,indent=2)
print(json.dumps(answer))

