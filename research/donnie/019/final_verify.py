from pathlib import Path
from collections import Counter,defaultdict
import json,hashlib,math
W=Path.cwd();R=Path(r'D:\second-sun')
get=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
load=lambda p:[json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines() if s]
H=W/'t189-requalify-freeze.json';F=get(H);S=get(W/'t189-requalify-scores.json')
assert S['freeze_sha256']==hashlib.sha256(H.read_bytes()).hexdigest()
o=set(int(x['tic']) for x in get(W.parent/'016'/'t189-control-freeze.json')['cases'])
x={int(x['tic']) for x in F['cases']}; done={int(x['tic']) for x in S['cases']}
assert not x&o and len(x)==len(done)==20 and done==x
p=Counter()
for i in S['cases']:
 for e in i['events']:
  gate=e['fit']['ok'] and abs(e['residual_s'])<=e['tolerance_s'] and e['fit']['sigma_s']<=e['tolerance_s']/2
  assert gate==e['pass_gate']
 assert i['ok']==all(e['pass_gate'] for e in i['events'])
 p[i['product'],i['ok']]+=1
 if not i['ok']:
  for e in i['events']:
   if not e['pass_gate']:print('fail',i['product'],i['sector'],e['anchor']['which'],e['fit'].get('reason'),e['fit'].get('sigma_s'),e['tolerance_s'],e['residual_s'])
assert S['pass_n']==sum(z['ok'] for z in S['cases'])==18
ev=[e for i in S['cases'] for e in i['events']]
print('fresh breakdown',p,'measured',sum(x['fit']['ok'] for x in ev),'pass event',sum(x['pass_gate'] for x in ev),'max abs residual',max(abs(x['residual_s']) for x in ev if x['residual_s'] is not None))
M=load(W/'mask-results.jsonl');assert len(M)==60 and all('truth' in q for m in M for q in m['plates'])
Q=load(W/'pixel-final-results.jsonl');assert len(Q)==8 and all('truth' in q for y in Q for q in y['trials'])
T=load(W/'alias-design-results.jsonl');assert len(T)==9 and all({'period','epoch','held','depth_ppm','earlier','binary'}<=z['truth'].keys() for z in T)
print('verified stored truth for all results',sum(len(m['plates']) for m in M),sum(len(y['trials']) for y in Q),len(T))

