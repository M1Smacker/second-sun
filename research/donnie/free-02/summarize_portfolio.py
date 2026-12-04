import json,random,statistics
from pathlib import Path
p=Path(r'D:\second-sun-donnie\work\free-02\visit-portfolio-runner-fix')
lock=json.loads((p/'LOCK-private.json').read_text())
r=[json.loads(x) for x in (p/'rows-private.jsonl').read_text().splitlines()]
assert len(r)==lock['n_hosts'] and len({a['tic'] for a in r})==len(r)
q=[a for a in r if 'error' not in a]
out=dict(attempted=len(r),assessed=len(q),different=sum(set(a['latest'])!=set(a['chosen']) for a in q),phase_trials_per_host=3072)
for mode in ('periodic','moving'):
    s=out[mode]={key:[sum(a['scores'][mode][key][j] for a in q) for j in range(3)] for key in ('base','geometry','recency')}
    pairs=[(a['scores'][mode]['geometry'][0],a['scores'][mode]['recency'][0]) for a in q]
    s['wins_ties_losses']=[sum((a>b)-(a<b)==i for a,b in pairs) for i in (1,0,-1)]
    s['zero_gain_geometry']=sum(a==0 for a,b in pairs)
    s['zero_gain_recency']=sum(b==0 for a,b in pairs)
    rng=random.Random(42821); v=[]
    for _ in range(5000):
        a,b=map(sum,zip(*rng.choices(pairs,k=len(pairs))))
        if b:v.append(a/b-1)
    v.sort()
    s['relative_W2_gain']=s['geometry'][0]/s['recency'][0]-1
    s['descriptive_paired_host_bootstrap_95']=[v[int(.025*len(v))],v[int(.975*len(v))]]
with (p/'aggregate-reconstructed.json').open('x',encoding='utf-8') as f:json.dump(out,f,indent=2)
print(json.dumps(out))

