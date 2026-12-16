"""Pixel check for TIC 418306523 S84 event (Claude, 16 Dec 2026): own aperture light, background light, and per-pixel depth maps
(event vs a real eclipse of the star) from an 11x11 TESScut cutout. Private PNG under data/."""
import glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from astropy.io import fits
fn=glob.glob("data/census/open5_px/*s0084*.fits")[0]
with fits.open(fn) as h: d=h[1].data; t=d["TIME"]; F=d["FLUX"].astype(float); q=d["QUALITY"]
ok=np.isfinite(t)&(q==0)&np.all(np.isfinite(F.reshape(len(t),-1)),1); t,F=t[ok],F[ok]
yy,xx=np.mgrid[:11,:11]; r=np.hypot(yy-5,xx-5); ap=r<=1.5; bg=r>=4
B=np.median(F[:,bg],1); S=(F-B[:,None,None])[:,ap].sum(1)
def depthmap(tc,half,win=(0.4,1.2)):
    i=np.abs(t-tc)<half; o=(np.abs(t-tc)>win[0])&(np.abs(t-tc)<win[1]); X=F-B[:,None,None]
    return np.median(X[o],0)-np.median(X[i],0)
ev=depthmap(3599.045,0.17); ecl=depthmap(3601.40,0.05,(0.3,0.8))
print("event / eclipse depth ratio in 3x3 aperture: %.4f; centre-pixel ratio %.4f; edge-ring ratio %.4f"%(ev[ap].sum()/ecl[ap].sum(),ev[5,5]/ecl[5,5],ev[(r>1.5)&(r<3)].sum()/ecl[(r>1.5)&(r<3)].sum()))
fig,ax=plt.subplots(2,2,figsize=(11,8))
z=(t>3596)&(t<3603); ax[0,0].plot(t[z],S[z]/np.median(S[z]),".",ms=2); ax[0,0].set_ylim(0.985,1.006); ax[0,0].axvline(3599.045,color="r"); ax[0,0].set_title("own 3x3 aperture, bg-subtracted")
ax[0,1].plot(t[z],B[z],".",ms=2); ax[0,1].axvline(3599.045,color="r"); ax[0,1].set_title("background per pixel")
im=ax[1,0].imshow(ev,origin="lower"); plt.colorbar(im,ax=ax[1,0]); ax[1,0].set_title("event depth map")
im=ax[1,1].imshow(ecl,origin="lower"); plt.colorbar(im,ax=ax[1,1]); ax[1,1].set_title("eclipse 3601.40 depth map")
plt.tight_layout(); plt.savefig("data/census/open5_418306523_pixels.png",dpi=80)
