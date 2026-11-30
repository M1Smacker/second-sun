"""Independent least-squares recount on G2; post-freeze file-integrity check.

Does not import the score or pipeline. Never opens a G3 item or answer key.
"""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/037'

def main(post=False):
    rows=json.loads((OUT/'g2-results.json').read_text(encoding='utf-8'))
    summary=json.loads((OUT/'g2-summary.json').read_text(encoding='utf-8'))
    names=['gaussian_08','gaussian_12','empirical']
    counts={}; max_error=0.; checked=0
    # Recount thresholds, holdout cuts and all four denominators without driver code.
    for j,name in enumerate(names):
        ps=sorted(r['scores'][j] for r in rows if r['label']=='P' and r['scores'][j] is not None)
        index=(len(ps)-1)*.1; lo=math.floor(index); hi=math.ceil(index)
        threshold=ps[lo]+(index-lo)*(ps[hi]-ps[lo])
        assert abs(threshold-summary['thresholds'][name])<1e-14
        counts[name]={}
        for label in 'PKOB':
            group=[r for r in rows if r['label']==label]
            judged=[r for r in group if r['scores'][j] is not None]
            passed=sum(r['scores'][j]>=threshold for r in judged)
            a=summary['in_sample'][name][label]
            assert (len(group),len(judged),passed)==(a['total'],a['judged'],a['passes'])
            cvpass=0
            for r in judged:
                train=sorted(v['scores'][j] for v in rows if v['label']=='P' and v['fold']!=r['fold'] and v['scores'][j] is not None)
                u=(len(train)-1)/10; k=math.floor(u)
                c=train[k]+(u-k)*(train[math.ceil(u)]-train[k])
                cvpass+=r['scores'][j]>=c
            assert cvpass==summary['cv'][name][label]['passes']
            counts[name][label]=[passed,len(judged),int(cvpass)]
    groups={}
    for r in rows:
        groups.setdefault(r['group'],set()).add(r['fold'])
    assert len(groups)==summary['groups'] and all(len(v)==1 for v in groups.values())
    # Use normal equations through full design-matrix lstsq, not QR projections.
    for r in rows:
        if r['scores'][0] is None: continue
        with np.load(ROOT/'data/t167/items/g2'/f"{r['id']}.npz",allow_pickle=False) as z:
            t=np.asarray(z['time'],float); flux=np.asarray(z['flux'],float)
            med=np.asarray(z['median_image'],float); xy=z['xy']; length=float(z['length_d'])
            rel=(t-float(z['centre']))/length
            good=(z['quality']==0)&np.isfinite(flux).all(axis=(1,2))
            ev=np.flatnonzero(good&(abs(rel)<=.5))
            left=np.flatnonzero(good&(rel>=-2)&(rel<=-.75)); right=np.flatnonzero(good&(rel>=.75)&(rel<=2))
            a=(t[ev].mean()-t[left].mean())/(t[right].mean()-t[left].mean())
            d=flux[ev].mean(axis=0)-(1-a)*flux[left].mean(axis=0)-a*flux[right].mean(axis=0)
            inc=np.concatenate([np.diff(flux[left],axis=0),np.diff(flux[right],axis=0)])
            sigma=np.median(abs(inc-np.median(inc,axis=0)),axis=0)*1.4826/np.sqrt(2)
            var=np.maximum(np.maximum(sigma*sigma,np.maximum(med,0)/(np.median(np.diff(t))*86400)),(1/64)**2/12)
            var*=1/len(ev)+(1-a)**2/len(left)+a*a/len(right)
            yy,xx=np.indices((11,11),dtype=float); xx-=xy[0]; yy-=xy[1]; rr=xx*xx+yy*yy
            mask=(rr<=16)&np.isfinite(med); ring=(rr>=9)&np.isfinite(med)
            plane=np.stack([np.ones_like(xx),xx,yy],axis=-1)
            bg=plane@np.linalg.lstsq(plane[ring],med[ring],rcond=None)[0]
            templates=[np.exp(-rr/(2*.8**2)),np.exp(-rr/(2*1.2**2)),np.maximum(med-bg,0)*(rr<=2.5**2)]
            weight=1/np.sqrt(var[mask]); base=plane[mask]*weight[:,None]; y=d[mask]*weight
            def residual(matrix,values):
                v=values-matrix@np.linalg.lstsq(matrix,values,rcond=None)[0]
                return float(v@v)
            none=residual(base,y)
            for j,template in enumerate(templates):
                if r['scores'][j] is None: continue
                augmented=np.column_stack([base,template[mask]*weight])
                value=1-residual(augmented,y)/none
                reverse=1-residual(augmented,-y)/residual(base,-y)
                assert abs(value-reverse)<1e-12
                err=abs(value-r['scores'][j]); max_error=max(max_error,err)
                assert err<1e-9
            checked+=1
    result=dict(g2_counts=counts,groups=len(groups),group_overlap_folds=0,
                independent_image_fits=checked,max_score_error=max_error)
    if post:
        frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf-8'))
        for name,digest in frozen['script_sha256'].items():
            assert hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest()==digest
        with (OUT/'g3-scores.csv').open(encoding='utf-8',newline='') as f: output=list(csv.DictReader(f))
        assert len(set(r['id'] for r in output))==len(output)==150
        for r in output:
            assert r['judged'] in ('0','1') and r['passes'] in ('0','1')
            if r['judged']=='0': assert r['score']=='' and r['passes']=='0'
            else:
                v=float(r['score']); assert math.isfinite(v) and 0<=v<=1
                assert int(r['passes'])==int(v>=frozen['cut'])
        complete=json.loads((OUT/'g3-complete.json').read_text(encoding='utf-8'))
        assert complete['output_sha256']==hashlib.sha256((OUT/'g3-scores.csv').read_bytes()).hexdigest()
        assert complete['frozen_sha256']==hashlib.sha256((OUT/'frozen.json').read_bytes()).hexdigest()
        result['blind_output_integrity']='150 unique rows, valid schema/cut, frozen hashes intact; no G3 inputs reopened'
    (OUT/('verification-post.json' if post else 'verification-pre.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--post',action='store_true')
    main(parser.parse_args().post)
