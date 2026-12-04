"""Aggregate Task 021 without exposing identities, times, or light curves."""
import json, sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parent
def read(p): return json.loads((W/p).read_bytes())
R=read("roster-private.json")
P=read("portfolio-private.json")
rows=[json.loads(l) for l in (W/"depth-truth-private.jsonl").read_text(encoding="utf8").splitlines()]
assert len(rows)==len({r["tic"] for r in rows}) and all(str(r["tic"]) in P["accepted"] for r in rows)
assert len(rows)==len(P["accepted"]), "refusing incomplete results"
bad=Counter(r["error"] for r in rows if "error" in r)
good=[r for r in rows if "error" not in r]
assert good
depths=(1250,2250,4500)
T=np.zeros((len(good),3,2,2,2),int)
B=np.zeros((len(good),2,2),int)
sp=defaultdict(lambda: [0,0,0,0])
sc=defaultdict(lambda: [0,0,0,0])
ns=defaultdict(list)
ge=defaultdict(int)
def era(v): return "pre56" if v<56 else "56-93" if v<94 else "94+"
for i,r in enumerate(good):
    assert len(r["worlds"])==48
    m="bright" if r["tmag"]<11 else "mid" if r["tmag"]<12 else "faint"
    ge[m]+=1
    for j,key in enumerate(("chosen","recent")):
        assert len(set(r[key]))==2
        for s in r[key]:
            v=r["visits"][str(s)]
            B[i,j]+=v["background"]
            if v["noise_8h"] is not None:
                ns[(key,v["product"])].append(v["noise_8h"])
    for w in r["worlds"]:
        assert tuple(d["ppm"] for d in w["depths"])==depths
        for d,dd in enumerate(w["depths"]):
            z=np.asarray(dd["hits"]); assert z.shape==(2,2) and z.min()>=0 and z.max()<=2
            assert z.tolist()==[[sum(any(l["rec"][a] and l["sector"]==s for l in dd["links"]) for s in r[key]) for a in range(2)] for key in ("chosen","recent")]
            T[i,d,:,:,0]+=z>=1; T[i,d,:,:,1]+=z>=2
            if d<2:
                s0=sp[(m,)]
                for j,key in enumerate(("chosen","recent")):
                    for l in dd["links"]:
                        if l["sector"] not in r[key]:continue
                        v=r["visits"][str(l["sector"])]
                        for name in (v["product"],era(l["sector"]),v["product"]+"/"+era(l["sector"])):
                            k=sc[(key,name,dd["ppm"])]
                            k[0]+=1; k[1]+=int(l["cadence_cover"]>=.8); k[2]+=l["rec"][0]; k[3]+=l["rec"][1]
                for j in range(2):
                    for a in range(2): s0[2*j+a]+=int(z[j,a]>0)
N=len(good)
A=T[:,:2,:,:,0].sum(axis=1); D=A[:,0,:]-A[:,1,:]
rng=np.random.default_rng(23814)
pick=rng.integers(0,N,size=(10000,N))
lo,hi=np.quantile(D[pick].sum(axis=1)*100/(96*N),[.025,.975],axis=0)
a=A.sum(axis=0); b=B.sum(axis=0)
rat=[float(a[0,k]/a[1,k]) if a[1,k] else None for k in range(2)]
ready=N>=30 and a[1,0]>=25
passed=bool(ready and rat[0]>=1.15 and lo[0]>0 and a[0,1]>=a[1,1] and (b[0]<=b[1]).all())
out=dict(eligible=R["eligible"],prior=R["prior"],locked=len(R["roster"]),time_ok=len(P["accepted"]),time_errors=P["errors"],flux_ok=N,flux_errors=dict(bad),choices_differ=sum(set(r["chosen"])!=set(r["recent"]) for r in good),chance_trials_per_depth=48*N,
 trials_by_depth_order_policy_sign_1or2=T.sum(axis=0).tolist(),near=a.tolist(),abs_gain_pp=(D.sum(axis=0)*100/(96*N)).tolist(),
 gain_ci_95=np.asarray([lo,hi]).T.tolist(),ratios=rat,bg=b.tolist(),assessable=bool(ready),passed=passed,
 brightness_host_counts=dict(ge),brightness_near_counts={k[0]:v for k,v in sp.items()},
 near_event_trials_by_policy_product_or_era_depth={"|".join(map(str,k)):v for k,v in sorted(sc.items())},
 noise_8h_ppm={"|".join(k):[len(v),*np.quantile(v,[.25,.5,.75]).tolist()] for k,v in sorted(ns.items())},
 bytes_roster=sum(v["bytes"] for rr in R["roster"].values() for v in rr),
 bytes_science=sum(v["bytes"] for k,rr in P["accepted"].items() for v in rr["visits"] if int(k) in {r["tic"] for r in good}))
print(json.dumps(out,indent=2,allow_nan=False))

