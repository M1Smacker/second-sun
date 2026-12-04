from collections import Counter,defaultdict
from pathlib import Path
import csv,json,math
from fractions import Fraction
import numpy as np
R=Path("D:/second-sun")
A=R/"data/astra"
K="cap4 +ramp +gap +eclipse"
ARMS=("real","flip")

def tab(p):
    return list(csv.DictReader(l for l in p.read_text(encoding="utf-8-sig").splitlines() if not l.startswith("#")))
def js(p): return json.loads(p.read_bytes())
def insist(b,reason):
    if not b: raise ValueError(reason)

cat=tab(R/"targets/r1_targets.csv")
design={(r["list"],int(r["tic"])):r for r in cat if r["list"] in ("g2","g3") and r["design_seen"]=="1"}
denied={int(r["tic"]) for r in cat if r["list"]=="g1" or r["design_seen"]=="0"}|{1883519478}
q={int(r["design_tic"]) for r in tab(R/"research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv")}
rad={}
for r in tab(R/"targets/host_radii_g2_g3.csv"):
    if r["radius_rsun"] and float(r["radius_rsun"])>0:
        k=(r["set"],int(r["tic"]))
        insist(k not in rad,"duplicate radius")
        rad[k]=float(r["radius_rsun"])
H=sorted(design)
ix={h:i for i,h in enumerate(H)}
counts=np.zeros((len(H),5,5),int)
products=defaultdict(lambda:np.zeros((len(H),5),int))
alts=np.zeros_like(counts)
strata=defaultdict(lambda: np.zeros((len(H),5),int))
primary={}
for c in ("g2","g3"):
    for r in tab(R/f"data/{c}/audit/best_per_star_sector.csv"):
        h=(c,int(r["tic"]))
        if h in ix and h[1] not in denied:
            k=(*h,int(r["sector"]))
            insist(k not in primary or primary[k]==r["product"],"contradictory product labels")
            primary[k]=r["product"]
clean=np.zeros_like(counts)
trials={}
eventsets={"B":[],"K":[],"floorB":[],"floorK":[]}
out={}
for c in ("g2","g3"):
    d=js(A/f"040c/choosing-{c}-V0.json")
    f=js(A/f"040c/background-{c}-7.json")
    legacy=js(A/f"027/baseline-planets-{c}-V0.json")
    ind=[d["configs"].index(x) for x in ("B",K)]
    rmap={}
    for p in sorted((A/"006").glob(f"planet-*-*-*-{c}/results.jsonl")):
        for line in p.read_text().splitlines():
            r=json.loads(line)
            k=r["trial"]
            insist(k not in rmap,"duplicate trial in injection sources")
            if r["observed"]: rmap[k]=r
    saved=js(A/f"040c/records/choosing-{c}.json")
    insist(len({r["trial"] for r in saved})==len(saved),"duplicate frozen record key")
    insist({r["trial"] for r in saved if r["observed"]}==rmap.keys(),"saved and source keys differ")
    for r in saved:
        if r["observed"]:
            s=rmap[r["trial"]]
            insist(all(r[x]==s[x] for x in ("star","bin","depth_ppm","observed","changed")),"saved trial payload differs")
    insist({r["trial"] for r in d["rows"]}==rmap.keys() and len(d["rows"])==len(rmap),"score key mismatch")
    for row in d["rows"]:
        r=rmap[row["trial"]]; h=(c,r["star"]); b=r["bin"]
        insist(row["star"]==h[1] and row["bin"]==b and row["campaign"]==c and h in ix and h[1] not in denied,"trial identity/fence mismatch")
        possible=r["depth_ppm"]<=1e6*min(1,(.2009/rad.get(h,.2009))**2)
        vals=[1]+[int(row[a][j]) for a in ARMS for j in ind]
        full=[1]+[int(row[a+"_full"][j]) for a in ARMS for j in ind]
        insist(vals==full,"K or B context disagreement")
        k=(c,row["trial"])
        trials[k]=(h,b,possible,vals,r)
        alts[ix[h],b]+=vals
        if possible:
            counts[ix[h],b]+=vals
            if h[1] not in q: clean[ix[h],b]+=vals
            ss=r["changed"]
            for label in ("product/"+"+".join(sorted({primary.get((*h,s),"unknown") for s in ss})),
                          "era/"+"+".join(sorted({"before56" if s<56 else "56to93" if s<94 else "94on" for s in ss}))):
                strata[label][ix[h]]+=vals
            t=float(design[h]["tmag"])
            products["Tmag "+str(0 if t<11 else 1 if t<12 else 2)][ix[h]]+=vals
    for name,doc,col in [("B",legacy,0),("K",d,ind[1]),("floorB",f,0),("floorK",f,f["configs"].index(K.replace("cap4","cap")))]:
        eventsets[name].extend(e for e in doc["background"] if e["options"][col])

gains=lambda s: np.stack((s[...,2]-s[...,1],s[...,4]-s[...,3]),axis=-1)
rng=np.random.default_rng(248110)
W=rng.multinomial(len(H),np.repeat(1/len(H),len(H)),size=10000)
def interval(z):
    return np.quantile(z,[.025,.975],axis=0).T.tolist()
def score(m):
    s=m.sum(0)
    point=(s[:,1:]/s[:,0,None]).mean(0)*100
    boot=(W@m.reshape(len(H),-1)).reshape(-1,5,5)
    p=(boot[...,1:]/boot[...,0,None]).mean(1)*100
    return dict(bins=s.tolist(), P=point.tolist(), P_CI=interval(p), gain=gains(np.r_[0,point]).tolist(),gain_CI=interval(gains(np.column_stack([np.zeros(len(p)),p]))))
out.update(possible=score(counts),observed=score(alts),quarantine_sensitivity=score(clean),hosts=int((counts.sum(axis=(1,2))>0).sum()))
out["trial_transitions"]={a:dict(Counter(str((v[3][1+2*i],v[3][2+2*i])) for v in trials.values() if v[2])) for i,a in enumerate(ARMS)}
out["quarantine"]={k:sum(v[0][1] in q and (k=="observed" or v[2]) for v in trials.values()) for k in ("observed","possible")}
def ek(e): return (e["campaign"],e["tic"],e["sector"],e["kind"])
def ei(e): return (*ek(e),e["center"],e["dur_h"],e["product"])
out["event_duplicate_exact"]={n:len(s)-len({ei(e) for e in s}) for n,s in eventsets.items()}
out["event_fence"]={n:[sum(e["tic"] in denied or (e["campaign"],e["tic"]) not in ix for e in s),sum(e["tic"] in q for e in s)] for n,s in eventsets.items()}
def alarms(es,bs):
    old=defaultdict(list); new=defaultdict(list)
    for e in bs: old[ek(e)].append(e)
    for e in es: new[ek(e)].append(e)
    ar=np.zeros((len(H),6),int)
    for k,events in new.items():
        i=ix[k[:2]]; a=ARMS.index(k[3])
        graph=[[j for j,b in enumerate(old[k]) if abs(e["center"]-b["center"])<=.1+max(e["dur_h"],b["dur_h"])/48] for e in events]
        def place(x,seen):
            for y in graph[x]:
                if y in seen: continue
                seen.add(y)
                if y not in match or place(match[y],seen):
                    match[y]=x; return True
            return False
        match={}
        for x in range(len(events)): place(x,set())
        ar[i,[a,a+2,a+4]]+=(len(events),sum(not x for x in graph),len(events)-len(match))
    s=ar.sum(0); boot=W@ar
    return dict(totals=s.tolist(),ci=interval(boot),excess=[float(s[i]-2.3*s[i+1]) for i in (2,4)],excess_CI=interval(np.column_stack([boot[:,i]-2.3*boot[:,i+1] for i in (2,4)])))
out["alarms"]={n:alarms(s,eventsets["B"]) for n,s in eventsets.items()}
insist({ei(e) for e in eventsets["K"]}=={ei(e) for e in eventsets["floorK"]},"K event identity differs across archives")
insist({ei(e) for e in eventsets["B"]}=={ei(e) for e in eventsets["floorB"]},"B event identity differs across archives")
out["strict_alarms"]={n:alarms([e for e in eventsets[n] if e["tic"] not in q],eventsets["B"])["totals"] for n in ("B","K")}
out["strata"]={k:v.sum(0).tolist() for k,v in {**products,**strata}.items()}
def ecat(e):
    h=ek(e)[:2]
    t=float(design[h]["tmag"]); a=ARMS.index(e["kind"]); s=e["sector"]
    return (a,("pbin/"+str(design[h]["pbin"]),"Tmag "+str(0 if t<11 else 1 if t<12 else 2),"product/"+e["product"],"era/"+("before56" if s<56 else "56to93" if s<94 else "94on")))
ab=defaultdict(lambda:[0]*4)
for j,label in enumerate(("B","K")):
    for e in eventsets[label]:
        a,labels=ecat(e)
        for label in labels: ab[label][a+2*j]+=1
out["alarm_strata"]=dict(ab)
print(json.dumps(out,indent=2))

