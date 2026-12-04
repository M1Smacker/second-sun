from pathlib import Path
from collections import Counter,defaultdict
import json,csv,math
W=Path(__file__).parent
r=[json.loads(x) for x in (W/'pixel-final-results.jsonl').read_text(encoding='utf8').splitlines()]
for z in r:print(z['tic'],z.get('product'),z.get('nwindows'),len(z.get('trials',[])),z.get('error',''))
A=defaultdict(Counter)
for z in r:
 for v in z.get('trials',[]):
  p=v['truth']; x=v['result'];c=p['case'];q=x['label']
  keys=[('all',c)]
  if c=='stress':
   A['stress',p['sep_pix'],p['depth_ppm'],p['actual']][q]+=1
   continue
  if c!='null':
   d=p['depth_ppm'];keys += [(c,d)]
   if c=='neighbor':
    a='0-1' if p['sep_pix']<1 else '1-2' if p['sep_pix']<2 else '2-3'
    m='<=1' if abs(p['delta_G'])<=1 else '1-2.5' if abs(p['delta_G'])<=2.5 else '2.5-4'
    keys += [('sep',a),('deltaG',m),('joint',d,a,m)]
  for k in keys:
   A[k][q]+=1
   if c=='neighbor' and q=='OFF TARGET' and x['pick']==p['source']:A[k]['correct_named_neighbor']+=1
for k,a in sorted(A.items(),key=lambda a:str(a[0])):
 print(k,dict(a))



