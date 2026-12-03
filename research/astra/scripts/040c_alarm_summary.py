"""Counts/ranges for official and one-to-one new-event rules, no pipeline import."""
import csv
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys

os.environ['OPENBLAS_NUM_THREADS']='2'
sys.path.insert(0,str(Path(__file__).parent))
M = importlib.import_module('040c_matching')
np = M.np
ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040c'
PROVENANCE = {}


def read(path):
    b = path.read_bytes()
    PROVENANCE[str(path.relative_to(ROOT))] = hashlib.sha256(b).hexdigest()
    return json.loads(b)


def design():
    with (ROOT/'targets/r1_targets.csv').open(encoding='utf-8-sig') as f:
        return sorted({(r['list'],int(r['tic'])) for r in csv.DictReader(l for l in f if not l.startswith('#'))
                       if r['list'] in ('g2','g3') and r['design_seen']=='1'})


def summarize(events, reference, hosts, weights):
    ix = {s:i for i,s in enumerate(hosts)}
    assert all((e['campaign'],e['tic']) in ix for e in events+reference)
    official = M.new_indices(events,reference)
    diagnostic = M.new_indices(events,reference,True)
    h = np.zeros((len(hosts),6),int)
    for i,e in enumerate(events):
        j,a = ix[e['campaign'],e['tic']],0 if e['kind']=='real' else 1
        h[j,a] += 1
        h[j,a+2] += i in official
        h[j,a+4] += i in diagnostic
    n,boot = h.sum(0),weights@h
    excess = [float(n[k]-2.3*n[k+1]) for k in (2,4)]
    ranges = [np.quantile(boot[:,k]-2.3*boot[:,k+1],[.025,.975]).tolist() for k in (2,4)]
    return dict(counts=n.tolist(),range95=np.quantile(boot,[.025,.975],axis=0).tolist(),
                excess=excess,excess95=ranges,rule3_pass=[v<=5 for v in excess],
                alarm_pass=bool(n[0]<=174 and n[1]<=79),disagrees=(excess[0]<=5)!=(excess[1]<=5))


def main(include_stacks=False,include_scores=False,include_d2=False):
    tests = M.checks()
    hosts = design()
    assert len(hosts)==704
    rng = np.random.default_rng(40)
    weights = rng.multinomial(len(hosts),np.full(len(hosts),1/len(hosts)),size=5000)
    templates = dict(B=('data/astra/027/baseline-planets-{c}-V0.json',0),
        C3=('data/opus-x11/out/x11-planets-{c}-V0.json','B+C96*C3'),
        X1=('data/astra/fable-f4/x10-planets-{c}-V2.json','B+C96*R2'),
        D2=('data/astra/033/scored/choosing-{c}-6-background.json',1))
    configurations = {}
    for label,(template,column) in templates.items():
        events=[]
        for c in ('g2','g3'):
            d=read(ROOT/template.format(c=c))
            j=d['configs'].index(column) if isinstance(column,str) else column
            events.extend(e for e in d['background'] if e['options'][j])
        configurations[label]=events
    if include_stacks:
        assert read(OUT/'background-progress.json')['status']=='complete'
        for floor in ('7','6'):
            docs=[]
            for c in ('g2','g3'):
                assert read(OUT/f'background-{c}-{floor}-complete.json')['status']=='complete'
                docs.append(read(OUT/f'background-{c}-{floor}.json'))
            assert docs[0]['configs']==docs[1]['configs']
            for j,label in enumerate(docs[0]['configs']):
                configurations[f'floor{floor}/{label}']=[e for d in docs for e in d['background'] if e['options'][j]]
    if include_scores:
        if include_d2:
            assert read(OUT/'d2-progress.json')['status']=='complete'
        for mode in ('V0','V2')+(('D2',) if include_d2 else ()):
            docs=[read(OUT/f'choosing-{c}-{mode}.json') for c in ('g2','g3')]
            assert docs[0]['configs']==docs[1]['configs']
            for j,label in enumerate(docs[0]['configs']):
                configurations[f'{mode}/{label}']=[e for d in docs for e in d['background'] if e['options'][j]]
    result = {k:summarize(v,configurations['B'],hosts,weights) for k,v in configurations.items()}
    assert result['B']['counts']==[174,79,0,0,0,0]
    assert result['C3']['counts'][:4]==[173,73,49,20]
    assert result['D2']['counts'][:4]==[140,76,45,27]
    suffix = 'all' if include_d2 else 'scores' if include_scores else 'stacks' if include_stacks else 'historical'
    (OUT/f'alarms-{suffix}.json').write_text(json.dumps(dict(rows=result,tests=tests,source_sha256=PROVENANCE),indent=2),encoding='utf-8')
    for label,r in result.items():
        print(label,r['counts'],'excess',r['excess'],'rule3',r['rule3_pass'],'alarm',r['alarm_pass'])


if __name__=='__main__':
    main('--stacks' in sys.argv,'--scores' in sys.argv,'--d2' in sys.argv)
