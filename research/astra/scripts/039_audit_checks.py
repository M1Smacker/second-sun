"""Independent toy counterexamples for the read-only T169 source review.

No T169 functions, data, pipeline, network or real PRF files are executed/read.
"""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[name]='2'
import json
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[3]
out=root/'data/astra/039'
out.mkdir(parents=True,exist_ok=True)
results={}

# Intercept-only regression: subtract the average of the training data per day.
t=1500+np.arange(0,25,1/48)
t=t[(t<1511.5)|(t>1513)]
box=np.clip(((13/24)/2-np.abs(t-1518))/(.1*13/24),0,1)
days=np.floor(t-t.min()).astype(int)
response=box.copy()
safe=np.ones(len(t),bool)
for day in np.unique(days):
    test=days==day
    train=(t<t[test].min()-1)|(t>t[test].max()+1)
    response[test]-=box[train].mean()
    safe[test]=not np.any(box[train]>0)
inside=np.abs(t-1518)<=13/48
near=(np.abs(t-1518)-13/48>.5)&(np.abs(t-1518)-13/48<=2)
def depth(x,reference):
    return x[inside].mean()-x[reference].mean()
raw=depth(response,near)/depth(box,near)
corrected=depth(response,near&safe)/depth(box,near&safe)
assert raw>1.01 and abs(corrected-1)<1e-12
results['intercept_only']={'original_share':raw,'protected_share':corrected,
                           'original_reference_frames':int(near.sum()),'protected_reference_frames':int((near&safe).sum())}

# A ratio against post-background plain flux cannot detect a loss in background.
injected=np.array([1.,0.,0.])
after_background=.8*injected
reported=after_background[0]/after_background[0]
assert reported==1 and after_background[0]/injected[0]==.8
results['background_denominator']={'reported_kept':reported,'true_input_kept':.8}

# Preflight total does not impose a streaming or final-byte cap.
prior,download,cap=2.99e9,.09e9,3e9
assert prior<cap and prior+download>cap
results['download_cap']={'preflight_allows':True,'after_bytes':prior+download,'cap':cap}

# Pair keys cannot enforce disjoint unique physical stars across campaigns.
# Synthetic symbolic identities only.
tune={('g2','synthetic-A')}
test={('g3','synthetic-A')}
assert not tune&test and {s for _,s in tune}&{s for _,s in test}
results['star_disjointness']={'pair_check_passes':True,'star_check_passes':False}

# Winning on three boxes does not imply winning on the two finally judged.
geo=lambda v:float(np.exp(np.mean(np.log(v))))
a,b=np.array([100.,1.,100.]),np.array([20.,20.,20.])
assert geo(a)>geo(b) and geo(a[:2])<geo(b[:2])
results['product_subset']={'chosen_full':geo(a),'other_full':geo(b),
                         'chosen_final':geo(a[:2]),'other_final':geo(b[:2])}

# An injected fraction of total blended flux differs from a fraction of star flux.
star,contaminant,fraction=100.,100.,.04
pixel_relative=fraction*star/(star+contaminant)
current_relative=fraction
assert current_relative==2*pixel_relative
results['injection_units']={'pixel_fraction':pixel_relative,'current_fraction':current_relative,
                          'ratio_with_identical_noise':pixel_relative/current_relative}

# Coverage gate applies to the largest count, not necessarily to the winner.
options={.001:(2.,1),10.:(1.5,4)}
chosen=max(options,key=lambda k:(round(options[k][0],3),k))
assert max(n for _,n in options.values())>=4 and options[chosen][1]<4
results['tuning_coverage']={'winner_count':options[chosen][1],'maximum_count':4}
options={.001:1.2004,10.:1.1996}
chosen=max(options,key=lambda k:(round(options[k],3),k))
assert options[chosen]<max(options.values())
results['rounded_tie']={'selected':options[chosen],'maximum':max(options.values())}

# Half a bin of unmasked high cadence data is sufficient in the source rule.
cad,native,remaining=30.,2.,8
need=max(1,.5*cad/native)
assert remaining>=need and remaining<cad/native
results['partial_frame']={'required':need,'present':remaining,'full_bin':cad/native}

(out/'audit_checks.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
print('PASS: 9 independent synthetic counterexamples; original source not executed')
