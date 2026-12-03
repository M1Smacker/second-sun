"""Choosing-only brightness/product/era arm diagnostics, aggregate output.

These are ordinary within-stratum trial fractions, not equal-period-bin P.
Product/era labels describe all changed sectors of a trial, never a new choice
of product. Shared campaign tables are consumed as machine inputs only.
"""
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
P=importlib.import_module('040c_planet_summary')
np=P.np
ROOT,OUT=P.ROOT,P.OUT


def main(include_d2=False):
    assert P.saved(OUT/'score-progress.json')['status']=='complete'
    draws,keys=P.load()
    targets={(r['list'],int(r['tic'])):r for r in P.csv_rows(ROOT/'targets/r1_targets.csv')
             if r['list'] in ('g2','g3') and r['design_seen']=='1'}
    primary={}
    for campaign in ('g2','g3'):
        # Filter before aggregating. Never expose shared-table records.
        for r in P.csv_rows(ROOT/f'data/{campaign}/audit/best_per_star_sector.csv'):
            star=int(r['tic'])
            if (campaign,star) in targets:
                primary[campaign,star,int(r['sector'])]=r['product']
    strata={}
    for k in keys:
        r=draws[k]
        magnitude=float(targets[k[0],r['star']]['tmag'])
        brightness='unknown' if not np.isfinite(magnitude) else 'bright<11' if magnitude<11 else 'mid11-12' if magnitude<12 else 'faint12+'
        products={primary.get((k[0],r['star'],s),'unknown') for s in r['changed']}
        eras={'before56' if s<56 else '56to93' if s<94 else '94on' for s in r['changed']}
        for field,value in [('brightness',brightness),('product','+'.join(sorted(products))),('era','+'.join(sorted(eras)))]:
            strata.setdefault(field+'/'+value,[]).append(k)
    data={}
    names=None
    for mode in ('V0','V2')+(('D2',) if include_d2 else ()):
        if mode=='D2':
            assert P.saved(OUT/'d2-progress.json')['status']=='complete'
        rows={}
        for campaign in ('g2','g3'):
            d=P.saved(OUT/f'choosing-{campaign}-{mode}.json')
            assert names is None or names==d['configs']
            names=d['configs']
            for r in d['rows']:
                rows[r['campaign'],r['trial']]=r
        assert rows.keys()==draws.keys()
        data[mode]=rows
    result={}
    for label,selected in strata.items():
        hosts=sorted({(k[0],draws[k]['star']) for k in selected})
        positions={h:i for i,h in enumerate(hosts)}
        den=np.zeros(len(hosts),int)
        configs=[(mode,j,name) for mode in data for j,name in enumerate(names)]
        delta=np.zeros((len(hosts),2,2,len(configs)),int)
        for k in selected:
            h=positions[k[0],draws[k]['star']]
            den[h]+=1
            for c,(mode,j,name) in enumerate(configs):
                for a,arm in enumerate(('real','flip')):
                    for context,suffix in enumerate(('','_full')):
                        delta[h,a,context,c]+=int(data[mode][k][arm+suffix][j])-int(data['V0'][k][arm+suffix][0])
        rng=np.random.default_rng(40)
        w=rng.multinomial(len(hosts),np.full(len(hosts),1/len(hosts)),size=5000)
        bd=w@den
        boot=100*(w@delta.reshape(len(hosts),-1)).reshape(5000,2,2,len(configs))/bd[:,None,None,None]
        point=100*delta.sum(0)/len(selected)
        rows={}
        for c,(mode,j,name) in enumerate(configs):
            rows[mode+'/'+name]=dict(gain=point[:,:,c].tolist(),gain95=np.quantile(boot[:,:,:,c],[.025,.975],axis=0).tolist(),
                arm_gain_difference=(point[0,:,c]-point[1,:,c]).tolist(),
                arm_gain_difference95=np.quantile(boot[:,0,:,c]-boot[:,1,:,c],[.025,.975],axis=0).tolist())
        result[label]=dict(n=len(selected),hosts=len(hosts),rows=rows)
    suffix='all' if include_d2 else 'saved'
    (OUT/f'subgroups-{suffix}.json').write_text(json.dumps(dict(strata=result,source_sha256=P.HASHES,
        scope='Diagnostic trial fractions within fixed strata, not P; no equivalence margin specified'),indent=2),encoding='utf-8')
    print('Subgroup diagnostics:',len(result),'strata;',len(data),'families; choosing only')


if __name__=='__main__':
    main('--d2' in sys.argv)
