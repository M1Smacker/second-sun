"""Per-lead look (Claude, 16 Dec 2026): event sector whole light, zoom, centroid shift, fold at catalogue/census periods. Private PNGs under data/."""
import glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from astropy.io import fits
EV={283950549:(3076.441,[3.931018,34.0724]),418306523:(3599.045,[5.959863,10.5178]),257620045:(2803.206,[13.7037]),415400513:(3240.251,[46.0106]),64705855:(1687.753,[21.3323])}
def load(fn):
    with fits.open(fn) as h:
        d=h[1].data; c=d.columns.names; t=np.asarray(d["TIME"],float)
        col=next(x for x in ("PDCSAP_FLUX","KSPSAP_FLUX","SAP_FLUX") if x in c); f=np.asarray(d[col],float)
        q=np.asarray(d["QUALITY"]) if "QUALITY" in c else np.zeros(len(t))
        cx=np.asarray(d["MOM_CENTR1"],float) if "MOM_CENTR1" in c else None; cy=np.asarray(d["MOM_CENTR2"],float) if "MOM_CENTR2" in c else None
    ok=np.isfinite(t)&np.isfinite(f)&(q==0)
    return t[ok],f[ok]/np.nanmedian(f[ok]),col,(cx[ok] if cx is not None else None),(cy[ok] if cy is not None else None)
for tic,(tc,pers) in EV.items():
    files=sorted(glob.glob(f"data/census/lc/{tic}/*.fits")); ev=[]
    allt=[];allf=[]
    for fn in files:
        t,f,col,cx,cy=load(fn)
        if "qlp" in fn: 
            # per-sector 1 d median detrend for folds
            import pandas as pd; cad=np.nanmedian(np.diff(t)); tr=pd.Series(f).rolling(max(5,int(1/cad)),center=True,min_periods=3).median().values
            allt.append(t); allf.append(f)
        if t.min()-0.5<tc<t.max()+0.5: ev.append((fn.split("\\")[-1].split("/")[-1][:40],t,f,col,cx,cy))
    n=len(ev); fig,ax=plt.subplots(3+len(pers),1,figsize=(11,3*(3+len(pers))))
    for k,(name,t,f,col,cx,cy) in enumerate(ev):
        off=-0.03*k; ax[0].plot(t,f+off,".",ms=1,label=f"{name} {col}"); 
        z=np.abs(t-tc)<2.5; ax[1].plot(t[z],f[z]+off,".",ms=2,label=name)
        if cx is not None:
            ax[2].plot(t[z],cx[z]-np.nanmedian(cx[z]),".",ms=2,label=f"{name} col"); ax[2].plot(t[z],cy[z]-np.nanmedian(cy[z]),".",ms=2,label=f"{name} row")
            i=np.abs(t-tc)<0.06; o=(np.abs(t-tc)>0.3)&(np.abs(t-tc)<1.5)
            print(tic,name,"centroid shift px col %.4f row %.4f (out scatter %.4f %.4f)"%(np.nanmedian(cx[i])-np.nanmedian(cx[o]),np.nanmedian(cy[i])-np.nanmedian(cy[o]),np.nanstd(cx[o]),np.nanstd(cy[o])))
    for a in ax[:3]: a.axvline(tc,color="r",lw=.6)
    ax[0].legend(fontsize=6); ax[1].legend(fontsize=6); ax[2].legend(fontsize=6); ax[0].set_title(f"TIC {tic} event {tc}")
    T=np.concatenate(allt); F=np.concatenate(allf)
    for j,P in enumerate(pers):
        ph=((T-tc)/P+0.5)%1-0.5; a=ax[3+j]; a.plot(ph,F,",",alpha=.4); a.axvline(0,color="r",lw=.6); a.set_title(f"QLP all sectors folded at {P} d, event at phase 0"); a.set_ylim(np.nanpercentile(F,0.3)-0.01,np.nanpercentile(F,99.9)+0.01)
    plt.tight_layout(); plt.savefig(f"data/census/open5_{tic}.png",dpi=80); plt.close()
