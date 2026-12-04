"""Task 021: frozen fresh-host depth test. All outputs local, all FITS guarded."""
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import ast, hashlib, json, re, runpy, sys
import numpy as np
from astropy.io import fits
from lightkurve.utils import TessQualityFlags
W=Path(__file__).resolve().parent
F=W.parent/"free-02"
g=runpy.run_path(str(F/"catalogue_inventory.py"))
R=g["R"]; rr=g["rr"]; allowed=g["guarded"]; x=g["x"]; unit=g["unit"]
sys.path.insert(0,str(R/"pipeline"))
import petrova_mask as pm
import detect_v2 as dv
def get_funcs(path,names,env):
    mod=ast.parse(path.read_text(encoding="utf-8-sig"))
    mod.body=[n for n in mod.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert len(mod.body)==len(names)
    exec(compile(mod,str(path),"exec"),env)
def dump(p,x):
    with p.open("x",encoding="utf8") as f: json.dump(x,f,indent=2,allow_nan=False)
def when(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
cat={n:pm.load_catalogue(n,R/"targets"/f"{n}_chain_targets.csv") for n in ("g2","g3")}
old=json.loads((F/"time-geometry-lock-private.json").read_bytes())
prior={int(i) for a in old["selections"].values() for i in a}
train=(5.6,7.,8.)
testing=(6.1,6.7,7.4,7.9)
durations=(6.,8.,12.)
env=dict(np=np,fits=fits,Path=Path,R=R,allowed=allowed,x=x,unit=unit,rr=rr,cat=cat,pm=pm,TessQualityFlags=TessQualityFlags)
get_funcs(F/"time_geometry.py",{"read"},env)
baseenv=dict(env,train=train,held=testing,durations=durations,env=env)
get_funcs(F/"visit_portfolio.py",{"split","hit","grid","or_all","add","quant","opportunity"},baseenv)
files=defaultdict(dict)
for n in ("g2","g3"):
    for m in g["rows"](f"data/{n}/manifest.csv"):
        i=int(m["tic"])
        if i not in allowed or i in prior or rr[i]["list"]!=n or m["author"] not in ("SPOC","TESS-SPOC"): continue
        c=cat[n].get(i)
        if not c or not np.isfinite([c["P"],c["T0"],c["wp"]]).all() or c["wp"]<=0: continue
        f=m["file"]; rs=re.search(r"[-_]s(\d{4})(?:[-_])",f)
        p=R/"data"/n/str(i)/f
        if not rs or f"{i:016d}" not in f or Path(f).name!=f or str(p)!=m["path"]: continue
        s=int(rs[1])
        key=(m["author"]!="SPOC",f)
        if s not in files[i] or key<files[i][s][0]:
            files[i][s]=(key,dict(tic=i,sector=s,path=str(p),bytes=int(m["bytes"]),product=m["author"]))
eligible=sorted((i for i,d in files.items() if len(d)>=10),key=lambda i:hashlib.sha256(f"donnie-021-roster-v1|{i}".encode()).digest())
roster={i:[files[i][s][1] for s in sorted(files[i])] for i in eligible[:40]}
stage=sys.argv[1]
if stage=="time":
    dump(W/"roster-private.json",dict(utc=when(),eligible=len(eligible),prior=len(prior),roster=roster,plan=sha(W/"PLAN.md"),script=sha(Path(__file__))))
    print("Roster locked",len(roster),"of",len(eligible),"prior excluded",len(prior),flush=True)
    portfolio={}; failures=defaultdict(int)
    with (W/"time-log.jsonl").open("x",encoding="utf8") as f:
        for j,(i,rows) in enumerate(roster.items(),1):
            try:
                b,l=baseenv["split"](rows)
                ts={v["sector"]:env["read"](i,v["sector"],Path(v["path"]),v["bytes"]) for v in b+l}
                s=min(z[0][0][0] for z in ts.values()); e=max(z[0][0][-1] for z in ts.values())
                gs=baseenv["grid"](i,s,e,train,False,.5)
                geom={k:[baseenv["hit"](z[0][2],q,z[1],h/48) for q in gs for h in durations] for k,z in ts.items()}
                B=baseenv["or_all"]([geom[v["sector"]] for v in b])
                B0=baseenv["quant"](B)
                pool=[v["sector"] for v in l]; chosen=[]
                for _ in range(2):
                    pick=max((k for k in pool if k not in chosen),key=lambda k:(*baseenv["quant"](baseenv["add"](B,geom[k]))[:2],-k))
                    chosen.append(pick); B=baseenv["add"](B,geom[pick])
                recent=pool[-2:]
                C=baseenv["or_all"]([geom[v["sector"]] for v in b]+[geom[k] for k in recent])
                look={z["sector"]:z for z in l}
                portfolio[i]=dict(t0=float(s),t1=float(e),chosen=chosen,recent=recent,p_geom=baseenv["quant"](B),p_recent=baseenv["quant"](C),base=B0,visits=[look[k] for k in sorted(set(chosen+recent))])
                rec={"index":j,"ok":True}
            except (ValueError,KeyError,AssertionError,OSError,TypeError,IndexError) as err:
                failures[type(err).__name__]+=1
                rec={"index":j,"ok":False,"error":type(err).__name__}
            f.write(json.dumps(rec)+"\n"); f.flush()
    dump(W/"portfolio-private.json",dict(utc=when(),script=sha(Path(__file__)),roster=sha(W/"roster-private.json"),accepted=portfolio,errors=dict(failures)))
    print("Timing portfolios locked",len(portfolio),"of",len(roster),dict(failures),flush=True)
    sys.exit()
assert stage=="flux"
doc=json.loads((W/"portfolio-private.json").read_bytes())
rc=json.loads((W/"roster-private.json").read_bytes())
assert doc["script"]==rc["script"]==sha(Path(__file__))
assert rc["plan"]==sha(W/"PLAN.md") and doc["roster"]==sha(W/"roster-private.json")
ports=doc["accepted"]
def scan(t,f,c,sign):
    keep=~pm.remove(t,f,[c["P"]],c)
    if keep.sum()<200: return []
    f=f[keep] if sign==1 else 2-f[keep]
    return [e for e in dv.find_events(t[keep],f,thr=7.0) if np.isfinite(e["snr"])]
def is_new(es,before,tc,h):
    return any(abs(e["center"]-tc)<=h/48 and not any(abs(e["center"]-b["center"])<=.1+max(e["dur_h"],b["dur_h"])/48 for b in before) for e in es)
def seed(i): return int.from_bytes(hashlib.sha256(f"donnie-021-world-v1|{i}".encode()).digest()[:8],"little")
def run(i,o):
    assert i in roster and i not in prior and i in allowed
    c=cat[rr[i]["list"]][i]; pb,T0=c["P"],c["T0"]
    rng=np.random.default_rng(seed(i))
    candidates={}
    for v in o["visits"]:
        s,p,nb=v["sector"],Path(v["path"]),v["bytes"]
        env["read"](i,s,p,nb)
        t,f,_,info=dv.load(str(p),info=True)
        assert len(t)>=200 and np.all(np.diff(t)>0) and not info["needs_windows"] and info["sector"]==s
        cad=np.median(np.diff(t))
        keep=~pm.remove(t,f,[pb],c)
        if keep.sum()>=200:
            tt,ff=dv.detrend(t[keep],f[keep]); bd=dv.bin_width(tt)
            bt,bf=dv.bin10(tt,ff,bd)
            _,_,m=dv.box_scores(bt,bf,8,bin_d=bd)
            sig=float(1.4826*np.nanmedian(np.abs(m-np.nanmedian(m)))*1e6)
        else: sig=float("nan")
        bg=[scan(t,f,c,sign) for sign in (1,-1)]
        candidates[s]=(v,info,t,f,cad,sig,bg)
    worlds=[]
    for r in testing:
        per=pb*r; vel=2*np.pi/per; a=(pb/per)**(2/3)/3
        for k in range(12):
            h=durations[k%3]
            frac=float(rng.random())
            q=o["t0"]+per*(frac+np.arange(-1,int((o["t1"]-o["t0"])/per)+2))
            lo=q-2*a/vel; hi=q+2*a/vel
            for _ in range(20):
                mid=(lo+hi)/2
                neg=np.sin(vel*(mid-q))-a*np.sin(2*np.pi*(mid-T0)/pb)<0
                lo=np.where(neg,mid,lo); hi=np.where(neg,hi,mid)
            ticks=(lo+hi)/2
            drows=[]
            for dep in (1250,2250,4500):
                links=[]
                for s,(v,m,t,f,cad,sig,bg) in candidates.items():
                    for tc in ticks[(ticks>=t[0])&(ticks<=t[-1])]:
                        half=h/48
                        ov=np.maximum(0,np.minimum(t+cad/2,tc+half)-np.maximum(t-cad/2,tc-half))/cad
                        catches=[]
                        for j,sign in enumerate((1,-1)):
                            ff=f*(1-sign*(dep/1e6)*ov)
                            catches.append(bool(is_new(scan(t,ff,c,sign),bg[j],tc,h)))
                        links.append(dict(sector=s,center=float(tc),cadence_cover=float(ov.sum()*cad/(2*half)),rec=catches))
                hits=[[sum(any(l["rec"][j] and l["sector"]==s for l in links) for s in o[key]) for j in range(2)] for key in ("chosen","recent")]
                drows.append(dict(ppm=dep,links=links,hits=hits))
            worlds.append(dict(ratio=r,phase=frac,width_h=h,depths=drows))
    visits={s:dict(product=m["product"],column=m["column"],noise_8h=sig if np.isfinite(sig) else None,background=[len(b) for b in bg],cadence_min=float(cad*1440)) for s,(v,m,t,f,cad,sig,bg) in candidates.items()}
    return dict(tic=i,tmag=float(rr[i]["tmag"]),chosen=o["chosen"],recent=o["recent"],visits=visits,worlds=worlds)
path=W/"depth-truth-private.jsonl"
finished=set()
if path.exists():
    with path.open(encoding="utf8") as fp:
        for line in fp:
            x0=json.loads(line)
            assert x0["tic"] not in finished
            finished.add(x0["tic"])
with path.open("a",encoding="utf8") as fo:
    for j,(i,o) in enumerate(ports.items(),1):
        i=int(i)
        if i in finished: continue
        try: d=run(i,o)
        except (AssertionError,KeyError,OSError,ValueError,TypeError,IndexError) as err:
            d=dict(tic=i,error=type(err).__name__)
        fo.write(json.dumps(d,allow_nan=False)+"\n"); fo.flush()
        print("Host",j,"of",len(ports),"error",d.get("error"),when(),flush=True)
print("Flux phase complete",when(),flush=True)

