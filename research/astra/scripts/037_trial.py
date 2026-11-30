"""G2 design, explicit freeze, and one-time blind G3 scoring. No network."""
import importlib.util
from pathlib import Path
import argparse
import csv
import hashlib
import json
import collections
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/037'
ITEMS=ROOT/'data/t167/items'
spec=importlib.util.spec_from_file_location('score037',Path(__file__).with_name('037_score.py'))
s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
import numpy as np

def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8')

def hashes():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('037_*.py'))}

def cut(values):
    return float(np.quantile(values,0.1,method='linear'))

def wilson(k,n):
    if not n: return [None,None]
    z=1.959963984540054; p=k/n; den=1+z*z/n
    mid=(p+z*z/(2*n))/den
    half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [float(mid-half),float(mid+half)]

def rate(rows,score,cv=False):
    judged=[r for r in rows if np.isfinite(r['scores'][score])]
    k=sum(r['cv'][score] if cv else r['passes'][score] for r in judged)
    return dict(total=len(rows),judged=len(judged),passes=int(k),
                rate=k/len(judged) if judged else None,ci95=wilson(k,len(judged)))

def cluster_interval(rows,score,cv=False):
    group=collections.defaultdict(list)
    for r in rows: group[r['group']].append(r)
    keys=list(group); rng=np.random.default_rng(3703)
    if not keys: return [None,None]
    # Resample group count pairs, mathematically identical to copying item rows.
    counts=[rate(group[k],score,cv) for k in keys]
    hits=np.array([r['passes'] for r in counts]); totals=np.array([r['judged'] for r in counts])
    draws=rng.integers(0,len(keys),(2000,len(keys)))
    den=totals[draws].sum(axis=1); num=hits[draws].sum(axis=1)
    vals=num[den>0]/den[den>0]
    return np.quantile(vals,[.025,.975]).tolist() if len(vals) else [None,None]

def design():
    if (OUT/'frozen.json').exists(): raise RuntimeError('Already frozen; design prohibited')
    labels=json.loads((ITEMS/'labels-g2.json').read_text(encoding='utf-8'))
    files=sorted((ITEMS/'g2').glob('*.npz'))
    if set(labels)!=set(p.stem for p in files): raise RuntimeError('G2 label/file mismatch')
    rows=[]; images=[]; input_hash=hashlib.sha256()
    for p in files:
        input_hash.update(p.name.encode()); input_hash.update(hashlib.sha256(p.read_bytes()).digest())
        with np.load(p,allow_pickle=False) as z:
            scores,reason=s.score_item(z)
            im=np.asarray(z['median_image'],float).ravel(); im=im-im.mean()
            images.append(im/np.linalg.norm(im))
            dt=float(np.median(np.diff(z['time'])))*1440
            rows.append(dict(id=p.stem,label=labels[p.stem],scores=scores,reason=reason,
                             tmag=float(z['tmag']),length_hours=float(z['length_d'])*24,
                             spacing=float(min([30,10,10/3],key=lambda v:abs(v-dt))),
                             frames=len(z['time'])))
    # Transitive closure of the exact grouping rule, without looking up stars.
    parent=list(range(len(rows)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]; i=parent[i]
        return i
    pairs=0
    for i in range(len(rows)):
        for j in range(i):
            if rows[i]['tmag']==rows[j]['tmag'] and float(images[i]@images[j])>.999:
                parent[find(i)]=find(j); pairs+=1
    roots=sorted(set(find(i) for i in range(len(rows))))
    shuffled=np.random.default_rng(s.SETTINGS['seed']).permutation(len(roots))
    fold={roots[int(v)]:i%5 for i,v in enumerate(shuffled)}
    thresholds=[]
    for j in range(3): thresholds.append(cut([r['scores'][j] for r in rows if r['label']=='P' and np.isfinite(r['scores'][j])]))
    for i,r in enumerate(rows):
        r['group']=roots.index(find(i)); r['fold']=fold[find(i)]
        r['passes']=[bool(np.isfinite(v) and v>=thresholds[j]) for j,v in enumerate(r['scores'])]
        r['cv']=[False]*3
    fold_cuts=[]
    for f in range(5):
        cuts=[cut([r['scores'][j] for r in rows if r['fold']!=f and r['label']=='P' and np.isfinite(r['scores'][j])]) for j in range(3)]
        fold_cuts.append(cuts)
        for r in rows:
            if r['fold']==f: r['cv']=[bool(np.isfinite(v) and v>=cuts[j]) for j,v in enumerate(r['scores'])]
    cv_summary={name:{label:rate([r for r in rows if r['label']==label],j,True) for label in 'PKOB'} for j,name in enumerate(s.NAMES)}
    def merit(j):
        stats=cv_summary[s.NAMES[j]]
        return (min(1-stats['O']['rate'],1-stats['B']['rate']),1-stats['K']['rate'],-j)
    chosen=max(range(3),key=merit)
    summary=dict(groups=len(roots),matching_pairs=pairs,group_sizes=sorted(collections.Counter(r['group'] for r in rows).values()),
                 fold_items=[sum(r['fold']==f for r in rows) for f in range(5)],
                 fold_groups=[len(set(r['group'] for r in rows if r['fold']==f)) for f in range(5)],
                 thresholds=dict(zip(s.NAMES,thresholds)),fold_cuts=fold_cuts,chosen=s.NAMES[chosen],
                 cv=cv_summary,exclusions=dict(collections.Counter(r['reason'] for r in rows)),
                 source_hashes=hashes(),g2_input_digest=input_hash.hexdigest())
    summary['in_sample']={name:{label:rate([r for r in rows if r['label']==label],j) for label in 'PKOB'} for j,name in enumerate(s.NAMES)}
    summary['cluster_ci95']={mode:{name:{label:cluster_interval([r for r in rows if r['label']==label],j,mode=='cv') for label in 'PKOB'} for j,name in enumerate(s.NAMES)} for mode in ('in_sample','cv')}
    selected=[r for r in rows if np.isfinite(r['scores'][chosen])]
    def corr(rs,key):
        if len(rs)<3 or np.std([r[key] for r in rs])==0: return None
        return float(np.corrcoef([r['scores'][chosen] for r in rs],[r[key] for r in rs])[0,1])
    summary['correlations']={label:{key:corr([r for r in selected if label=='all' or r['label']==label],key) for key in ('spacing','frames')} for label in ('all','P','K','O','B')}
    slices={'all':rows}
    for dt in (30,10,10/3): slices[f'spacing {dt:g} min']=[r for r in rows if r['spacing']==dt]
    slices['length <=6 h']=[r for r in rows if r['length_hours']<=6]
    slices['length 6 to 12 h']=[r for r in rows if 6<r['length_hours']<=12]
    slices['length >12 h']=[r for r in rows if r['length_hours']>12]
    slices['saturated tmag <6.8']=[r for r in rows if r['tmag']<6.8]
    slices['not saturated']=[r for r in rows if r['tmag']>=6.8]
    summary['slices']={name:{score:{label:{'in_sample':rate([r for r in rs if r['label']==label],j),'cv':rate([r for r in rs if r['label']==label],j,True)} for label in 'PKOB'} for j,score in enumerate(s.NAMES)} for name,rs in slices.items()}
    lines=['# 037 G2 rates, node 1.6','','Pass rates among judged items. Wilson 95% binomial intervals; cross-validation (CV) learns the cut on other whole-star groups. No bin-specific cuts.','']
    for name,stats in summary['slices'].items():
        lines += [f'## {name}','','| Score | Group | Judged / total | Pass / judged | Pass % [95% CI] | CV pass / judged | CV % [95% CI] |','|---|---|---:|---:|---|---:|---|']
        for score,labels_ in stats.items():
            for label,st in labels_.items():
                a,b=st['in_sample'],st['cv']
                def fmt(v):
                    return 'NA' if v['rate'] is None else f"{100*v['rate']:.1f} [{100*v['ci95'][0]:.1f}, {100*v['ci95'][1]:.1f}]"
                lines.append(f"| {score} | {label} | {a['judged']}/{a['total']} | {a['passes']}/{a['judged']} | {fmt(a)} | {b['passes']}/{b['judged']} | {fmt(b)} |")
        lines.append('')
    (OUT/'g2-tables.md').write_text('\n'.join(lines),encoding='utf-8')
    dump(OUT/'g2-summary.json',summary)
    # Private row-level file; JSON null for items that cannot be judged.
    for r in rows: r['scores']=[v if np.isfinite(v) else None for v in r['scores']]
    dump(OUT/'g2-results.json',rows)
    print(json.dumps({k:summary[k] for k in ('groups','fold_items','fold_groups','thresholds','chosen','exclusions','in_sample','cv','correlations')},indent=2))

def freeze(timestamp):
    if not timestamp: raise RuntimeError('Provide clock-read timestamp')
    summary=json.loads((OUT/'g2-summary.json').read_text(encoding='utf-8'))
    if summary['source_hashes']!=hashes(): raise RuntimeError('Sources changed since G2 design')
    tests=json.loads((OUT/'tests.json').read_text(encoding='utf-8'))
    assert tests['mutation_caught'] and tests['symmetry_max_error']<1e-10
    record=dict(score=summary['chosen'],settings=s.SETTINGS,cut=summary['thresholds'][summary['chosen']],
                script_sha256=hashes(),time=timestamp,g2_input_digest=summary['g2_input_digest'],
                g2_summary_sha256=hashlib.sha256((OUT/'g2-summary.json').read_bytes()).hexdigest(),
                tests_sha256=hashlib.sha256((OUT/'tests.json').read_bytes()).hexdigest())
    with (OUT/'frozen.json').open('x',encoding='utf-8') as f: json.dump(record,f,indent=2)
    print('Freeze written. No G3 items opened by this command.')

def g3(timestamp):
    frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf-8'))
    if hashes()!=frozen['script_sha256'] or s.SETTINGS!=frozen['settings']: raise RuntimeError('Freeze mismatch')
    if (OUT/'g3-scores.csv').exists(): raise RuntimeError('G3 output exists; rerun prohibited')
    # Exclusive marker survives failure, preventing silent retry or repeated scoring.
    with (OUT/'g3-started.json').open('x',encoding='utf-8') as f: json.dump(dict(time=timestamp),f)
    j=s.NAMES.index(frozen['score']); n=0; judged=0; digest=hashlib.sha256()
    with (OUT/'g3-scores.csv').open('x',encoding='utf-8',newline='') as f:
        writer=csv.writer(f); writer.writerow(['id','judged','score','passes'])
        for p in sorted((ITEMS/'g3').glob('*.npz')):
            digest.update(p.name.encode()); digest.update(hashlib.sha256(p.read_bytes()).digest())
            with np.load(p,allow_pickle=False) as z: scores,_=s.score_item(z,selected=j)
            value=scores[j]; valid=bool(np.isfinite(value))
            writer.writerow([p.stem,int(valid),repr(value) if valid else '',int(valid and value>=frozen['cut'])])
            n+=1; judged+=int(valid)
    dump(OUT/'g3-complete.json',dict(items=n,judged=judged,input_digest=digest.hexdigest(),
                                  output_sha256=hashlib.sha256((OUT/'g3-scores.csv').read_bytes()).hexdigest(),
                                  frozen_sha256=hashlib.sha256((OUT/'frozen.json').read_bytes()).hexdigest()))
    print('Blind G3 score file complete; no labels or verdict read.')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['design','freeze','g3']); p.add_argument('--time')
    args=p.parse_args(); OUT.mkdir(parents=True,exist_ok=True)
    print('ROOT:',ROOT); print('OUTPUT:',OUT)
    if args.mode=='design': design()
    elif args.mode=='freeze': freeze(args.time)
    else: g3(args.time)
