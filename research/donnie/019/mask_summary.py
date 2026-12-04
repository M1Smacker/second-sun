from pathlib import Path
import json,csv
from collections import Counter,defaultdict
W=Path(__file__).parent
R=[json.loads(s) for s in (W/'mask-results.jsonl').read_text(encoding='utf8').splitlines() if s]
d=defaultdict(lambda:[0]*10); alarm=defaultdict(lambda:[0,0,0])
print('visits',len(R),Counter((r['stratum'][0],r['status']) for r in R))
for r in R:
 if r['status']!='ok': continue
 pr,per=r['stratum']
 for z in r['alarms']:
  for a in ('all',pr):
   o=alarm[a,z['sign']]
   for i,k in enumerate(('old','new','added')):o[i]+=z[k]
 for z in r['plates']:
  q=z['truth'];p=q['position'];h=q['hour'];e=q['eclipse']
  for k in [('all',p),('hour',h,p),('side',e,p),('product',pr,p),('period',per,p),('cell',pr,per,h,e,p)]:
   a=d[k];a[0]+=1
   if z['assessment']!='assessable':continue
   a[1]+=1
   for i,v in enumerate(z['variants']):
    o=2+4*i
    a[o]+=v['kept']>0
    a[o+1]+=v['kept']>=.8
    a[o+2]+=v['finite']
    a[o+3]+=v['passes']
for k,v in sorted(d.items(),key=lambda x:str(x[0])):
 if k[0]!='cell':print(k,v)
print('untouched alarms',dict(alarm))
with (W/'mask-strata.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow('group product period hour eclipse offset tried assessable stock_any stock_80 stock_finite stock_at7 candidate_any candidate_80 candidate_finite candidate_at7'.split())
 for k,v in d.items():
  if k[0]=='cell':w.writerow([*k,*v])

