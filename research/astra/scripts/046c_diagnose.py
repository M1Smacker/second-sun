"""Diagnose the refused fixed-seed allocation, without drawing or scoring."""
from pathlib import Path
from collections import Counter,defaultdict,deque
import hashlib,json,random
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'data/astra/046c'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def raw(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def max_items(rows,excluded):
    # Independent integer max-flow: host budget three, then arm quotas 300.
    counts=defaultdict(Counter)
    for row in rows:
        c=row['candidate']
        if c['star'] not in excluded:counts[c['star']][c['truth']]+=1
    edge=defaultdict(dict)
    def add(a,b,n):edge[a][b]=n;edge[b][a]=0
    for i,c in enumerate(counts.values()):
        node='host'+str(i);add('source',node,3)
        for arm,n in c.items():add(node,arm,min(3,n))
    for arm in ('A','B'):add(arm,'sink',300)
    total=0
    while True:
        parent={'source':None};queue=deque(['source'])
        while queue and 'sink' not in parent:
            a=queue.popleft()
            for b,n in edge[a].items():
                if n>0 and b not in parent:parent[b]=a;queue.append(b)
        if 'sink' not in parent:return total
        b='sink';amount=600
        while parent[b] is not None:amount=min(amount,edge[parent[b]][b]);b=parent[b]
        b='sink'
        while parent[b] is not None:
            a=parent[b];edge[a][b]-=amount;edge[b][a]+=amount;b=a
        total+=amount

def main():
    rows=sum([read(OUT/f'qualified-{c}.json')['rows'] for c in ('g2','g3')],[])
    assert len({hashlib.sha256(raw(r['candidate'])).hexdigest() for r in rows})==len(rows)
    # Synthetic capacities could contradict the flow implementation.
    assert max_items([dict(candidate=dict(star=0,truth=a)) for a in ['A']*3+['B']*3],set())==3
    assert max_items([dict(candidate=dict(star=i,truth=a)) for i,a in enumerate(['A','B']) for _ in range(3)],set())==6
    assert max_items([dict(candidate=dict(star=0,truth='A'))],{0})==0
    attempt=read(OUT/'draw-attempt.json');rng=random.Random(attempt['seed'])
    caps=defaultdict(Counter)
    for row in rows:c=row['candidate'];caps[c['truth']][c['star']]+=1
    result=dict(status='DRAW REFUSED; NO RETRY',pool_rows=len(rows),pool_arms=dict(Counter(x['candidate']['truth'] for x in rows)),
        hosts_by_arm={a:len(v) for a,v in caps.items()},cap3_upper_bound={a:sum(min(3,n) for n in v.values()) for a,v in caps.items()},parts={})
    counts=Counter();practice=set();used=set()
    for part,target in (('practice',50),('scored',300)):
        order=list(range(len(rows)));rng.shuffle(order);quota=Counter();chosen=[]
        for i in order:
            row=rows[i];c=row['candidate'];star=c['star'];truth=c['truth'];token=hashlib.sha256(raw(c)).hexdigest()
            if quota[truth]>=target or counts[star]>=3 or token in used:continue
            if part=='scored' and star in practice:continue
            chosen.append(row);used.add(token);counts[star]+=1;quota[truth]+=1
            if part=='practice':practice.add(star)
            if quota==dict(A=target,B=target):break
        result['parts'][part]=dict(achieved=dict(quota),required_per_arm=target,hosts=len({x['candidate']['star'] for x in chosen}))
        if quota!=dict(A=target,B=target):break
        rng.shuffle(chosen)
    result['same_practice_split_max_flow_scored_items']=max_items(rows,practice)
    result['draw_attempt_sha256']=hashlib.sha256((OUT/'draw-attempt.json').read_bytes()).hexdigest()
    (OUT/'draw-refusal-summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    # A refusal receipt, not the requested final draw or an execution seal.
    tracked=dict(result,**attempt,final_items_written=0,scoring_performed=False)
    dest=ROOT/'research/astra/t194/DRAW-046c-REFUSED.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(tracked,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
