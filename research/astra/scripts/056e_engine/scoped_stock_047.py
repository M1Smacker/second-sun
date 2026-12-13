"""Pinned stock primitives and shared scope-restricted preparation for Task 047."""
import hashlib
import importlib.util
from pathlib import Path
import sys
import numpy as np

PIPE=Path(__file__).resolve().parent
# Dependency loaders resolve named absolute files only; never import dataset, audit_all
# or stage2_search (their defaults and donor reads can include protected inputs).
WRAPPERS={"detect_v2","petrova_mask"}
FROZEN     = None
DURS=(3,4,5,6.5,8,10,12,15,20)

def load_pinned(want):
    global FROZEN
    if FROZEN is not None: raise RuntimeError("pin modules only once per worker")
    if set(want)!=WRAPPERS: raise ValueError("wrong stock primitive names")
    mods={}
    for name in sorted(want):
        path=(PIPE/(name+".py")).resolve(strict=True)
        if path.parent!=PIPE or hashlib.sha256(path.read_bytes()).hexdigest()!=want[name]:
            raise ValueError("frozen stock module changed")
        spec=importlib.util.spec_from_file_location(name,path)
        mod=importlib.util.module_from_spec(spec)
        sys.modules[name]=mod
        spec.loader.exec_module(mod)
        mods[name]=mod
    FROZEN=mods
    return mods

def normalized(raw,clock,periods,sap_window=None):
    # Detrend in each sign separately, but fix the same catalogue/repeat mask
    # before inversion, as stock does. Optional windows are timing-only snapshots.
    if FROZEN is None: raise RuntimeError("must load pinned primitives")
    t=np.asarray(raw[0],float); f=np.asarray(raw[1],float)
    if len(t)!=len(f) or (np.diff(t)<=0).any() or not np.isfinite(t).all() or not np.isfinite(f).all():
        raise ValueError("nonfinite/unordered prepared light")
    D,PM=FROZEN["detect_v2"],FROZEN["petrova_mask"]
    if sap_window is not None:
        use=D.in_windows(t,sap_window);t,f=t[use],f[use]
    if len(t)<200:return None
    c=None if clock is None else {**clock,"phs":clock["phase"] if clock["phase"] is not None else np.nan,
                 **{k:clock[k] if clock[k] is not None else np.nan for k in ("eP","eT0","wp","ws")}}
    mask=PM.remove(t,f,periods,c)
    if int((~mask).sum())<200:return None
    return t[~mask],f[~mask]

def measures(t,f,sign):
    D=FROZEN["detect_v2"]
    y=f if sign=="native" else 2-f
    tt,ff=D.detrend(t,y)
    if len(tt)<2:return None
    bd=D.bin_width(tt);bt,bf=D.bin10(tt,ff,bd)
    med=float(np.nanmedian(bf))
    outputs={}
    if len(bt)<2 or not np.isfinite(med):return None
    for d in DURS:
        if len(bt)<round(d/(24*bd)):continue
        c,z,m=D.box_scores(bt,bf,d,bin_d=bd)
        ok=np.isfinite(c)&np.isfinite(z)&np.isfinite(m)
        # Each duration type has a robust local detection-scale estimate from
        # exact box statistic. This is not propagated physical uncertainty.
        depths=(med-m)*1e6
        ratio=depths[ok&(np.abs(z)>0.3)]/z[ok&(np.abs(z)>0.3)]
        good=ratio[np.isfinite(ratio)&(ratio>0)]
        sigma=float(np.median(good)) if len(good)>20 else None
        outputs[d]=(c,z,depths,sigma)
    return {"by_duration":outputs,"cadence":float(bd),"time":t,"binned":bt,"residual":bf}

def anchors(x,sector,weak=True):
    if x is None:return []
    med=[]
    for dur,(t,z,d,sigma) in x["by_duration"].items():
        if weak:
            peak=np.isfinite(z)&(z>=4)&(z<7)
            zz=np.where(np.isfinite(z),z,-np.inf)
            peak&=(zz>=np.r_[-np.inf,zz[:-1]])&(zz>np.r_[zz[1:],-np.inf])
            ii=np.flatnonzero(peak)
        else:
            ii=np.flatnonzero(np.isfinite(z)&(z>=7))
        med.extend((float(z[i]),float(t[i]),dur,float(d[i]),sigma) for i in ii)
    med.sort(key=lambda v:(v[0],v[1],v[2],v[3]),reverse=True)
    out=[]
    for z,t,d,a,s in med:
        if not all(abs(t-k["center"])>.5*max(d,k["dur_h"])/24+(.0 if weak else .1) for k in out):
            continue
        if not s or a<=0:continue
        lo,hi=t-.5*d/24,t+.5*d/24
        if weak and not all(hi<k["lo"] or lo>k["hi"] for k in out):
            continue
        out.append(dict(center=t,z=z,dur_h=d,depth=a,sigma=s,lo=lo,hi=hi,sector=sector))
    return sorted(out,key=lambda w:w["center"])

def fixed_measurement(box,center,duration):
    if box is None or not box["by_duration"]:return None
    dur=min(box["by_duration"],key=lambda d:(abs(d-duration),d))
    t,z,depth,sigma=box["by_duration"][dur]
    if not len(t) or not sigma:return None
    j=int(np.searchsorted(t,center))
    idx=min((int(np.clip(k,0,len(t)-1)) for k in (j-1,j)),key=lambda k:(abs(t[k]-center),k))
    if abs(t[idx]-center)>0.5001*box["cadence"] or not np.isfinite(z[idx]):return None
    lo,hi=center-dur/48,center+dur/48
    times=box["time"]
    left=int(np.searchsorted(times,lo))-int(np.searchsorted(times,lo-dur/24))
    right=int(np.searchsorted(times,hi+dur/24))-int(np.searchsorted(times,hi))
    med=float(np.median(np.diff(times)))
    if med<=0 or min(left,right)*med/(dur/24)<.5:return None
    return {"depth":float(depth[idx]),"z":float(z[idx]),"sigma":sigma,"center":float(t[idx]),"dur_h":dur}
