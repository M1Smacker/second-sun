"""Counts-only summary of choosing background stacks, no planet gain inference."""
import importlib.util
import json
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('recount040b',Path(__file__).with_name('040b_recount.py'))
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
np = R.np


def main():
    root,out = R.H.ROOT,R.OUT
    progress = json.loads((out/'progress.json').read_text(encoding='utf-8'))
    assert progress['status']=='complete', 'Do not summarize a healthy or failed incomplete run'
    design = {(r['list'],int(r['tic'])) for r in R.H.csv_rows('targets/r1_targets.csv') if r['list'] in ('g2','g3') and r['design_seen']=='1'}
    position = {s:i for i,s in enumerate(sorted(design))}
    reference = [e for c in ('g2','g3') for e in R.H.saved(R.H.SOURCES['baseline'].format(c=c))['background'] if e['options'][0]]
    rng = np.random.default_rng(40)
    w = rng.multinomial(len(design),np.full(len(design),1/len(design)),size=5000)
    summary = []
    for floor in ('7','6'):
        events,configs = [],None
        for c in ('g2','g3'):
            marker = json.loads((out/f'background-{c}-{floor}-complete.json').read_text(encoding='utf-8'))
            assert marker['status']=='complete' and marker['identity_columns']==[0,1]
            d = json.loads(R.H.read_bytes(f'data/astra/040b/background-{c}-{floor}.json'))
            assert configs is None or configs==d['configs']
            configs = d['configs']
            for e in d['background']:
                assert e['campaign']==c and (c,e['tic']) in design
            events.extend(d['background'])
        for j,name in enumerate(configs):
            h = np.zeros((len(design),4),int)
            for e in events:
                if e['options'][j]:
                    a = 0 if e['kind']=='real' else 1
                    ix = position[e['campaign'],e['tic']]
                    h[ix,a] += 1
                    h[ix,a+2] += not any(R.matching(e,b) for b in reference)
            n,boot = h.sum(0),w@h
            excess = float(n[2]-2.3*n[3])
            summary.append(dict(floor=int(floor),configuration=name,counts=n.tolist(),range95=R.H.interval(boot),
                                excess=excess,excess95=R.H.interval(boot[:,2]-2.3*boot[:,3]),
                                alarm_pass=bool(n[0]<=174 and n[1]<=79),new_event_pass=bool(excess<=5),P_status='NOT TESTED'))
    assert summary[0]['counts'][:2]==[174,79]
    assert next(r for r in summary if r['floor']==6 and r['configuration']=='cap')['counts']==[140,76,45,27]
    result = dict(rows=summary,source_sha256=R.H.PROVENANCE,scope='Choosing-only background. No combined planet gain measured.')
    (out/'background-summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    for r in summary:
        print(r['floor'],r['configuration'],r['counts'],'excess',round(r['excess'],2),'alarms',r['alarm_pass'],'new events',r['new_event_pass'])


if __name__=='__main__':
    main()
