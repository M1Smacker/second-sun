import json, numpy as np
from pathlib import Path
from orbit_alias import solve_request,Clock,fit
from collections import Counter
W=Path(__file__).parent
saved=json.loads((W/'kepler-alias-predictions.json').read_text());result=[]
for q in saved:
 req=dict(q['request'],period=[45.,350.])
 o=solve_request(req)
 test=[977.36103,1163.84405,1350.36851]
 covers=[any(a<=t<=b for a,b in v['windows']) for t,v in zip(test,o['visits'])]
 result.append(dict(n=q['n'],branch=q['branch'],request=req,pred=o,held_truth=test,covered=covers))
 print('Kepler broad',q['n'],q['branch'],len(o['families']),[(len(v['windows']),round(sum(b-a for a,b in v['windows']),3),v['splits']) for v in o['visits']],covers,flush=True)
with (W/'kepler-alias-broad.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=1)
d=[json.loads(l) for l in (W/'alias-design-results.jsonl').read_text(encoding='utf8').splitlines()]
for key in ('exact2','exact3','flux2','flux3'):
 x=[z['results'][key] for z in d if key in z['results']]
 if not x:continue
 print(key,'n',len(x),'period kept',sum(z['true_period'] for z in x),'held time kept',sum(z['true_window'] for z in x),'median families',np.median([len(z['families']) for z in x]),'median held windows',np.median([len(z['visits'][-1]['windows']) for z in x]),'median window days',np.median([sum(b-a for a,b in z['visits'][-1]['windows']) for z in x]),'fewer than 2',sum(len(z['visits'][-1]['windows'])<2 for z in x))
def test():
 # Validate interval containment with a separate dense brute-period grid and exact simulated timings.
 C=Clock(7.,-2.,.35,.11,.8); rng=np.random.default_rng(1123)
 pts=np.linspace(39.2,56,10001)
 for z in range(60):
  pc=rng.uniform(39.2,56); ep=rng.uniform(100,160); k=[0,4,17];t=[C.transit(ep+i*pc,pc) for i in k]; u=[.03,.05,.04]
  f=fit(C,t,u,39.2,56.)
  assert any(list(q['cycles'])==k and q['period'][0]<=pc<=q['period'][1] for q in f)
  if z<5:
   for p in pts[::8]:
    ends=np.array([(C.g(a-b,p),C.g(a+b,p)) for a,b in zip(t,u)])
    for k in {(0,int(round((ends[1,0]-ends[0,1])/p)),int(round((ends[2,0]-ends[0,1])/p)))}:
     if max(ends[:,0]-np.array(k)*p)<=min(ends[:,1]-np.array(k)*p):
      assert any(tuple(q['cycles'])==k and q['period'][0]-1e-8<=p<=q['period'][1]+1e-8 for q in f)
 print('60 generated eccentric-binary families found, plus 5 dense grids matched')
test()

