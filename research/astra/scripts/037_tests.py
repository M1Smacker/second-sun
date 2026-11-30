"""Synthetic and algebraic verification; output only under data/astra/037."""
import importlib.util
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('score037', Path(__file__).with_name('037_score.py'))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
import numpy as np

def main():
    rng = np.random.default_rng(3702)
    yy, xx = np.indices((11,11), dtype=float)
    target = np.exp(-((xx-5)**2+(yy-5)**2)/(2*0.8**2))
    neighbour = np.exp(-((xx-8)**2+(yy-5)**2)/(2*0.8**2))
    t = np.arange(-3,3.001,1/48)
    med = 100 + 3000*target + 500*neighbour
    baseline = med[None,:,:] + rng.normal(0,1,(len(t),11,11))
    inside = np.abs(t)<=0.5
    patterns = dict(target=-100*target, background=20+2*xx-yy,
                    neighbour=-100*neighbour, pointing=100*(xx-5)*target)
    results = {}
    items = {}
    for name, pattern in patterns.items():
        flux = baseline + inside[:,None,None]*pattern
        z = dict(time=t,flux=flux,quality=np.zeros(len(t),int),xy=np.array([5.,5.]),
                 tmag=10.,centre=0.,length_d=1.,median_image=med)
        items[name] = z
        results[name] = s.score_item(z)[0]
    assert min(results['target']) > 0.7, results
    for name in ('background','neighbour','pointing'):
        assert max(results[name]) < 0.3, (name,results[name])
    z = items['target']
    for j in range(3):
        single,_=s.score_item(z,selected=j)
        assert abs(single[j]-results['target'][j])<1e-12
        assert all(np.isnan(single[k]) for k in range(3) if k!=j)
    bump = dict(z, flux=2*med[None,:,:]-z['flux'])
    symmetry = np.max(np.abs(np.array(s.score_item(z)[0])-s.score_item(bump)[0]))
    assert symmetry < 1e-10
    missing = {}
    for name, keep in [('event',~inside),('left',~((t>=-2)&(t<=-.75))),('right',~((t>=.75)&(t<=2)))]:
        sparse = dict(z,time=t[keep],flux=z['flux'][keep],quality=z['quality'][keep])
        scores, reason = s.score_item(sparse)
        assert np.all(np.isnan(scores))
        missing[name] = reason
    # Independent direct least squares must reproduce the projection formula.
    n=81; x,y=np.meshgrid(np.arange(9)-4,np.arange(9)-4); x=x.ravel(); y=y.ravel()
    template=np.exp(-(x*x+y*y)/2); variance=rng.uniform(1,3,n)
    d=3*template+2+0.1*x+rng.normal(0,0.1,n)
    A=np.column_stack((np.ones(n),x,y)); w=1/np.sqrt(variance)
    def rss(M):
        M=M*w[:,None]; v=d*w
        r=v-M@np.linalg.lstsq(M,v,rcond=None)[0]
        return float(r@r)
    direct=1-rss(np.column_stack((A,template)))/rss(A)
    projected=s.shape_fit(d,variance,[template],x,y)[0]
    assert abs(direct-projected)<1e-12
    # Real mutation: omit target-template contribution in the fitted scorer.
    original=s.shape_fit
    s.shape_fit=lambda difference,variance,templates,x,y: original(difference,variance,[np.zeros_like(v) for v in templates],x,y)
    mutation_caught=False
    try:
        assert min(s.score_item(z)[0]) > 0.7
    except AssertionError:
        mutation_caught=True
    finally:
        s.shape_fit=original
    assert mutation_caught
    output=dict(synthetic_scores=results,symmetry_max_error=float(symmetry),missing=missing,
                independent_fit_error=abs(direct-projected),mutation_caught=mutation_caught)
    out=ROOT/'data/astra/037'; out.mkdir(parents=True,exist_ok=True)
    (out/'tests.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    print(json.dumps(output,indent=2))

if __name__=='__main__': main()
