"""Receipt-producing phase and strictly separate prospective scoring functions."""
import hashlib
import itertools
import math

import numpy as np

import aliases_047 as A
import scoped_stock_047 as S
from census_geometry_047 import geometry

MASS_RATIOS=(.35,.5,.7,1.)
MAX_BRANCHES=100000
TOL=2/24

def stellar_scale(host):
    P=host["pb"]
    wp=host["clock"]["wp"]
    r0=float(np.sin(min(np.pi*wp/P,1.2))) if wp else 1.7/(215.032*(1.5*(P/365.25)**2)**(1/3))
    return float(np.clip(r0,.002,.90))

def preflight_count(anchors,pb):
    cost=0
    for v,w in itertools.combinations(anchors,2):
        if v["hi"]>=w["lo"]:continue
        span=(w["center"]-v["center"])/pb
        cost+= 4*len(MASS_RATIOS)*max(1,1+math.ceil(span*(1/A.P_MIN-1/A.P_MAX)+.5))
    return cost

def contrasts(q):
    return (1/(1+q**4),q**2.4/(1+q**4))

def anchor_shape(a,b,PB,q,g,scale):
    # Estimated disk-crossing depth and durations are broad *model* diagnostics;
    # reject only inconsistent pairs under this explicit near-central scenario.
    ca,cb=contrasts(q)
    cs=(ca,cb)
    d1=a["depth"]/cs[g.primary_anchor]
    d2=b["depth"]/cs[g.second_anchor]
    if not .2<=d1/d2<=5.:return None
    mid=math.sqrt(d1*d2)
    if not 50<=mid<=80000:return None
    dev=math.log(d1/d2)
    return mid,.15*abs(dev)

def predicted_contacts(host,held,meta,alias,q,scale,depth):
    P=host["pb"]; t0=host["clock"]["T0"]; p=alias.period
    ap=p**(2/3)
    r1=scale/(1+q**.8); r2=r1*q**.8
    cs=contrasts(q)
    radii=(r1*(1+math.sqrt(depth*1e-6)),r2+r1*math.sqrt(depth*1e-6))
    out=[]
    model_in_span=0
    for h in held:
        times,qual=meta[h["sector"]]
        pd=p*P
        tc0=t0+P*(p*(.25-alias.phase)-.25)
        half=pd/(2*np.pi)*np.arcsin(min(.99,(1/(1+q)+max(radii))/ap))+P/128
        lo=math.ceil((float(times[0])-half-tc0)/pd)
        hi=math.floor((float(times[-1])+half-tc0)/pd)
        for n in range(lo,hi+1):
            tc=tc0+pd*n
            both=[]
            for i in (0,1):
                for l,r in geometry(P,t0,pd,tc,q,ap,0.,0.,0.,i,radii[i],half,128):
                    if r<times[0] or l>times[-1]:continue
                    both.append((l,r,i))
            # An overlapping contact is a blended shape, not independent third evidence.
            for l,r,i in sorted(both):
                if any((l,r,i)!=o and l<o[1] and r>o[0] for o in both):continue
                model_in_span+=1
                c=(l+r)/2
                lrow,rrow=np.searchsorted(times,[l,r],side="left")
                good=np.flatnonzero(qual[lrow:rrow])+lrow
                cadence=h["step"]
                usable=len(good)>0 and len(good)*cadence>=.8*(r-l)
                out.append(dict(sector=h["sector"],lo=float(l),hi=float(r),center=float(c),component=i,
                                depth=float(depth*cs[i]),rows=[int(j) for j in good],
                                uncertainty_d=TOL,quality_support=bool(usable)))
    return sorted(out,key=lambda e:(e["center"],e["sector"])),model_in_span

def propose(host,plan,early,held_meta):
    if not host.get("clock"):
        return {"paths":[],"failure":"no independently specified binary ephemeris","attempted":0}
    pb=host["pb"]; t0=host["clock"]["T0"]
    if abs(host["clock"]["P"]/pb-1)>.02:
        return {"paths":[],"failure":"inconsistent binary periods","attempted":0}
    pb=host["clock"]["P"]
    host={**host,"pb":pb}
    early.sort(key=lambda a:(a["center"],a["sector"]))
    budget=preflight_count(early,pb)
    if budget>MAX_BRANCHES:
        return {"paths":[],"failure":"preregistered branch compute limit; not scored, not a null","attempted":budget}
    src=stellar_scale(host)
    count=0
    paths=[]
    for a,b in itertools.combinations(early,2):
        if a["hi"]>=b["lo"]:continue
        ta=(a["center"]-t0)/pb+.25
        tb=(b["center"]-t0)/pb+.25
        for q in MASS_RATIOS:
            for alias in A.solve(ta,tb,q):
                count+=1
                model=anchor_shape(a,b,pb,q,alias,src)
                if model is None:continue
                depth,penalty=model
                cc,n=predicted_contacts(host,plan["held"],held_meta,alias,q,src,depth)
                # Restrict time-unaligned sources so changes in aliases can't
                # seek held brightness. All paths and no-witness dispositions retained.
                cc=[x for x in cc if x["center"]>b["hi"]]
                score=math.hypot(a["z"],b["z"])-penalty
                sid=f'{a["center"]:.9f}-{b["center"]:.9f}-{alias.period:.10f}-{q}-{alias.primary_anchor}-{alias.second_anchor}'
                paths.append(dict(id=hashlib.sha256(sid.encode()).hexdigest()[:24], anchors=[a,b], contacts=cc,
                                  period=alias.period*pb,q=q,phase=alias.phase,
                                  branches=[alias.primary_anchor,alias.second_anchor,alias.cycle],early_score=score))
    return {"paths":paths,"failure":None,"attempted":count,"branch_bound":budget}

def classify(contact,measure):
    if not contact["quality_support"]:
        return "unobserved",None
    if measure is None:
        return "not_sensitive",None
    predicted=contact["depth"]/measure["sigma"]
    z=measure["z"]
    if z>=4.0 and .20<=measure["depth"]/contact["depth"]<=5.:
        return "support",z
    if predicted>=4.0 and z<2.0:
        # The size of the loss is predeclared; poor data never cause a blank penalty.
        return "sensitive_blank",max(-8.,-predicted+max(z,0))
    return "not_sensitive",None

def score(paths,held):
    # No calls to early proposer, roots or adjustable time/duration scans.
    result=[]
    for p in paths:
        out=[]
        for c in p["contacts"]:
            w=S.fixed_measurement(held.get(c["sector"]),c["center"],(c["hi"]-c["lo"])*24) if c["quality_support"] else None
            d,z=classify(c,w)
            out.append({"contact":c,"disposition":d,"contribution":z,"witness":w})
        # Penalize every demonstrably sensitive blank. Limit aggregate benefit
        # to the squared strongest independently scheduled support in each sector.
        pos={}
        neg={}
        for o in out:
            s=o["contact"]["sector"]
            if o["disposition"]=="support":
                pos[s]=max(pos.get(s,0.),o["contribution"])
            elif o["disposition"]=="sensitive_blank":
                neg[s]=min(neg.get(s,0.),o["contribution"])
        total=p["early_score"]+(sum(pos.values())+sum(neg.values()))/max(1,len(set(pos)|set(neg)))**.5
        result.append({"id":p["id"],"anchors":p["anchors"],"period":p["period"],
                       "witnesses":out,"score":total,"early_score":p["early_score"],
                       "status":"no_crossing_expected" if not out else "scored"})
    return sorted(result,key=lambda p:(-p["score"],p["id"]))
