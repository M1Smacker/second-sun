"""Independent paired recount of 040c choosing outcomes and context changes.

No pipeline/scorer imports. Original choosing journals and header radii define
the fixed eligible population. Output is aggregate counts only, with provenance.
"""
from collections import Counter
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import sys

os.environ['OPENBLAS_NUM_THREADS']='2'
import numpy as np

ROOT=Path('D:/second-sun-astra')
OUT=ROOT/'data/astra/040c'
HASHES={}


def content(path):
    raw=path.read_bytes()
    HASHES[str(path.relative_to(ROOT))]=hashlib.sha256(raw).hexdigest()
    return raw.decode('utf-8-sig')


def csv_rows(path):
    return list(csv.DictReader(l for l in content(path).splitlines() if not l.startswith('#')))


def saved(path):
    return json.loads(content(path))


def load():
    design={(r['list'],int(r['tic'])) for r in csv_rows(ROOT/'targets/r1_targets.csv')
            if r['list'] in ('g2','g3') and r['design_seen']=='1'}
    assert len(design)==704
    radii={}
    for r in csv_rows(ROOT/'targets/host_radii_g2_g3.csv'):
        key=r['set'],int(r['tic'])
        if key not in design:
            continue
        try:
            value=float(r['radius_rsun'])
        except ValueError:
            continue
        if math.isfinite(value) and value>0:
            radii[key]=value
    draws={}
    for campaign in ('g2','g3'):
        paths=sorted((ROOT/'data/astra/006').glob(f'planet-*-*-*-{campaign}/results.jsonl'))
        assert paths
        for path in paths:
            for line in content(path).splitlines():
                r=json.loads(line)
                assert r['campaign']==campaign and (campaign,r['star']) in design
                if r['observed']:
                    key=campaign,r['trial']
                    assert key not in draws
                    draws[key]=r
    eligible=sorted(k for k,r in draws.items() if (k[0],r['star']) not in radii
                    or r['depth_ppm']<=1e6*min(1.,(.2009/radii[k[0],r['star']])**2))
    assert len(draws)==1098 and len(eligible)==968
    return draws,eligible


def main(include_d2=False):
    assert saved(OUT/'score-progress.json')['status']=='complete'
    draws,keys=load()
    configurations=[]
    documents={}
    all_context_changes={}
    for mode in ('V0','V2')+(('D2',) if include_d2 else ()):
        if mode=='D2':
            assert saved(OUT/'d2-progress.json')['status']=='complete'
        rows={}
        names=None
        for campaign in ('g2','g3'):
            doc=saved(OUT/f'choosing-{campaign}-{mode}.json')
            assert names is None or names==doc['configs']
            names=doc['configs']
            assert doc['identity_mismatches']==0
            for r in doc['rows']:
                k=r['campaign'],r['trial']
                assert k not in rows and k in draws
                assert (r['star'],r['bin'])==(draws[k]['star'],draws[k]['bin'])
                rows[k]=r
        assert rows.keys()==draws.keys()
        documents[mode]=rows
        configurations.extend((mode,name,j) for j,name in enumerate(names))
        counts=np.zeros((len(names),5,2,2),int)
        for r in rows.values():
            for j in range(len(names)):
                for a,arm in enumerate(('real','flip')):
                    old,new=bool(r[arm][j]),bool(r[arm+'_full'][j])
                    counts[j,r['bin'],a,0]+=new and not old
                    counts[j,r['bin'],a,1]+=old and not new
        for j,name in enumerate(names):
            all_context_changes[mode+'/'+name]=counts[j].tolist()
        if mode=='D2':
            # Independently gate new scoring against the unchanged background
            # replay for every cap/release column, not just its total counts.
            fields=('tic','sector','kind','product','center','dur_h','depth_ppm','snr')
            canonical=lambda d,j: sorted(tuple(e[f] for f in fields) for e in d['background'] if e['options'][j])
            for campaign in ('g2','g3'):
                score=saved(OUT/f'choosing-{campaign}-D2.json')
                prior=saved(OUT/f'background-{campaign}-6.json')
                assert canonical(score,0)==canonical(prior,0), 'D2 uncapped background identity failed'
                for mask in range(8):
                    assert canonical(score,5+mask)==canonical(prior,1+mask), 'D2 stack background identity failed'
    # Exact saved outcome identity, not merely rounded agreement in P.
    historical={}
    for mode,template,column,newcol in [
        ('V0','data/astra/027/baseline-planets-{c}-V0.json',0,0),
        ('V0','data/opus-x11/out/x11-planets-{c}-V0.json','B+C96*C3',2),
        ('V2','data/astra/fable-f4/x10-planets-{c}-V2.json','B+C96*R2',3)]:
        for c in ('g2','g3'):
            doc=saved(ROOT/template.format(c=c))
            j=doc['configs'].index(column) if isinstance(column,str) else column
            for r in doc['rows']:
                actual=documents[mode][r['campaign'],r['trial']]
                assert all(actual[a][newcol]==r[a][j] for a in ('real','flip')), 'Historical outcome identity failed'
        historical[mode+'/'+str(column)]=True
    hosts=sorted({(k[0],draws[k]['star']) for k in keys})
    ix={h:i for i,h in enumerate(hosts)}
    denominator=np.zeros((len(hosts),5),int)
    # dimensions: host, period bin, arm, context, configuration
    hits=np.zeros((len(hosts),5,2,2,len(configurations)),int)
    changes=np.zeros((5,2,len(configurations),2),int) # changed 0->1, 1->0
    for k in keys:
        d=draws[k]
        h,b=ix[k[0],d['star']],d['bin']
        denominator[h,b]+=1
        for j,(mode,name,col) in enumerate(configurations):
            row=documents[mode][k]
            for a,arm in enumerate(('real','flip')):
                old,new=bool(row[arm][col]),bool(row[arm+'_full'][col])
                hits[h,b,a,:,j]+=[old,new]
                changes[b,a,j,0]+=new and not old
                changes[b,a,j,1]+=old and not new
    den=denominator.sum(0)
    point=100*(hits.sum(0)/den[:,None,None,None]).mean(0)
    rng=np.random.default_rng(40)
    weights=rng.multinomial(len(hosts),np.full(len(hosts),1/len(hosts)),size=5000)
    bd=weights@denominator
    assert (bd>0).all()
    # Chunk configurations to avoid a large intermediate resampling allocation.
    boot=np.empty((5000,2,2,len(configurations)))
    bin_boot=[]
    for j in range(len(configurations)):
        counts=(weights@hits[:,:,:,:,j].reshape(len(hosts),-1)).reshape(-1,5,2,2)
        boot[:,:,:,j]=100*(counts/bd[:,:,None,None]).mean(1)
        bin_boot.append(100*counts/bd[:,:,None,None])
    base=next(j for j,(m,n,c) in enumerate(configurations) if m=='V0' and n=='B')
    stack=next(j for j,(m,n,c) in enumerate(configurations) if m=='V0' and n=='cap4 +ramp +gap')
    rows={}
    interval=lambda a: np.quantile(a,[.025,.975],axis=0).tolist()
    for j,(mode,name,col) in enumerate(configurations):
        row=dict(P=point[:,:,j].tolist(),P95=interval(boot[:,:,:,j]),
                 gain=(point[:,:,j]-point[:,:,base]).tolist(),gain95=interval(boot[:,:,:,j]-boot[:,:,:,base]),
                 additional_to_C3=(point[:,:,j]-point[:,:,stack]).tolist(),
                 additional95=interval(boot[:,:,:,j]-boot[:,:,:,stack]),
                 context_changed_by_bin_arm=changes[:,:,j,:].tolist(),
                 hits_by_bin=hits[:,:,:,:,j].sum(0).tolist())
        differences=bin_boot[j]-bin_boot[base]
        gap=differences[:,:,0,:]-differences[:,:,1,:]
        row['fairness_gain_difference_by_bin']=(100*((hits[:,:,:,:,j].sum(0)-hits[:,:,:,:,base].sum(0))/den[:,None,None]))
        row['fairness_gain_difference_by_bin']=(row['fairness_gain_difference_by_bin'][:,0,:]-row['fairness_gain_difference_by_bin'][:,1,:]).tolist()
        row['fairness_gain_difference95']=interval(gap)
        row['all_observed_context_changed_by_bin_arm']=all_context_changes[mode+'/'+name]
        # Gains and losses relative to the stack as paired planet counts.
        gained=np.zeros((5,2,2),int)
        lost=gained.copy()
        overlap=gained.copy()
        for k in keys:
            b=draws[k]['bin']
            for a,arm in enumerate(('real','flip')):
                for ctx,suffix in enumerate(('','_full')):
                    value=bool(documents[mode][k][arm+suffix][col])
                    old=bool(documents['V0'][k][arm+suffix][configurations[stack][2]])
                    baseline=bool(documents['V0'][k][arm+suffix][0])
                    gained[b,a,ctx]+=value and not old
                    lost[b,a,ctx]+=old and not value
                    overlap[b,a,ctx]+=value and old and not baseline
        row.update(additional_counts_by_bin=gained.tolist(),lost_counts_by_bin=lost.tolist(),
                   overlap_with_C3_new_catches_by_bin=overlap.tolist())
        rows[mode+'/'+name]=row
    result=dict(eligible=len(keys),observed=len(draws),hosts=len(hosts),n_by_bin=den.tolist(),
                dimensions='P: arm(real,flip), context(official,full); 95%: endpoint,arm,context; context changes: bin,arm,direction(gained,lost)',
                historical_identity=historical,rows=rows,source_sha256=HASHES)
    suffix='all' if include_d2 else 'saved'
    (OUT/f'planets-{suffix}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    for label,r in rows.items():
        print(label,'gain',round(r['gain'][0][0],3),'95',
              [round(x[0][0],3) for x in r['gain95']],
              'full',round(r['gain'][0][1],3),'context changed',int(np.array(r['context_changed_by_bin_arm']).sum()))
    if include_d2:
        import importlib
        sys.path.insert(0,str(Path(__file__).parent))
        importlib.import_module('040c_alarm_summary').main(True,True,True)


if __name__=='__main__':
    main('--d2' in sys.argv)
