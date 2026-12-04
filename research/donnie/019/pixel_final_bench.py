from pixel_fetch import *
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.optimize import lsq_linear
DROOT=droot()
def stampwcs(h):
 z=fits.Header()
 for a,b in {'CTYPE1':'1CTYP5','CTYPE2':'2CTYP5','CRPIX1':'1CRPX5','CRPIX2':'2CRPX5','CRVAL1':'1CRVL5','CRVAL2':'2CRVL5','CDELT1':'1CDLT5','CDELT2':'2CDLT5','PC1_1':'11PC5','PC1_2':'12PC5','PC2_1':'21PC5','PC2_2':'22PC5'}.items():
  if b in h:z[a]=h[b]
 assert 'CTYPE2' in z
 return WCS(z)
def getmodel(a,b):
 cam=int(a['CAMERA']);ccd=int(a['CCD']);root=f'https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/cam{cam}_ccd{ccd}/'
 x=float(b['1CRV5P'])+float(b.get('1CRPX5',5))-1;y=float(b['2CRV5P'])+float(b.get('2CRPX5',5))-1
 def inputs(n,u,cap):
  if not (DROOT/n).exists():
   z=fetch(DROOT,n,u,cap)
   with (DROOT/'prf-receipt.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(z)+'\n')
  return DROOT/n
 idx=inputs(f'prf-{cam}-{ccd}.html',root,60000).read_text()
 opts={(int(y),int(x)):n for n,y,x in re.findall(r'href="(tess\d+-prf-\d-\d-row(\d+)-col(\d+)\.fits)"',idx)}
 def interp(v,k):
  arr=sorted(set(p[k] for p in opts))
  a,b=next(((a,b) for a,b in zip(arr,arr[1:]) if a<=v<=b),(arr[:2] if v<arr[0] else arr[-2:]))
  p=float(np.clip((v-a)/(b-a),0,1));return ((a,1-p),(b,p))
 m=np.zeros((117,117))
 for i,wi in interp(x,1):
  for j,wj in interp(y,0):
   n=opts[j,i];p=inputs(n,root+n,260000)
   with fits.open(p) as f:
    assert f[0].data.shape==(117,117)
    m+=np.asarray(f[0].data,float)*wi*wj
 return m,cam,ccd
def guardpix(a,b,y,w,shape,cut):
 i=y['tic'];x=sh.G[i]
 assert int(a.get('SECTOR',b.get('SECTOR',-1)))==y['sector']
 if not cut:assert int(a['TICID'])==i
 assert int(b.get('BJDREFI',a.get('BJDREFI',-1)))==2457000 and str(b.get('TIMESYS',a.get('TIMESYS',''))).upper()=='TDB'
 ny,nx=shape
 corners=w.all_pix2world([[0.,0.],[0.,ny-1.],[nx-1.,0.],[nx-1.,ny-1.]],0)
 d=np.rad2deg(np.arccos(np.clip(np.stack([sh.uvec(*p) for p in corners])@sh.uvec(x['ra'],x['dec']),-1,1)))*3600
 assert np.max(d)<400. and x['nearest']-np.max(d)>99.
 xy=w.all_world2pix([[float(x['ra']),float(x['dec'])]],0)[0]
 assert 0<=xy[0]<nx and 0<=xy[1]<ny
def cands(i,w,shape,epoch):
 z=sh.rows(DROOT/f'{i}-gaia.csv'); x=sh.G[i];tar=x['gaia_dr3'];ny,nx=shape;pts=[]
 assert any(v['source_id']==tar for v in z)
 assert len(z)<1200
 for a in z:
  g=float(a['phot_g_mean_mag']);ra,de=float(a['ra']),float(a['dec'])
  if a['pmra'] and a['pmdec']:
   ra+=(epoch-2016)*float(a['pmra'])/3600000/np.cos(np.deg2rad(de))
   de+=(epoch-2016)*float(a['pmdec'])/3600000
  xy=w.all_world2pix([[ra,de]],0)[0]
  if not (-1<=xy[0]<=nx and -1<=xy[1]<=ny):continue
  pts.append((a['source_id'],float(xy[0]),float(xy[1]),g))
 pts.sort(key=lambda a:(a[0]!=tar,a[3]))
 assert len(pts) and pts[0][0]==tar
 if len(pts)>20:pts=pts[:20]
 return pts
def run(y):
 i=y['tic'];s=y['sector'];z=Path(y['file']).name.replace('_lc.fits','_tp.fits'); p=DROOT/z
 cut=not p.is_file()
 if cut:p=DROOT/f'{i}-{s}-cut.fits'
 with fits.open(p,memmap=True) as v:
  a,b=v[0].header,v[1].header;w=stampwcs(b);q=v[1].data
  shape=q['FLUX'].shape[1:];guardpix(a,b,y,w,shape,cut)
  t=np.asarray(q['TIME'],float);good=np.isfinite(t)&(q['QUALITY']==0)
  dt=float(np.median(np.diff(t[np.isfinite(t)])))
  t=t[good];F=np.asarray(q['FLUX'][good],float)
 model,cam,ccd=getmodel(a,b)
 P=cands(i,w,shape,2000.+(np.median(t)+5455)/365.25)
 XY=np.array([v[1:3] for v in P]);g=np.array([v[3] for v in P]);Y,X=np.indices(shape,dtype=float)
 mask=~PM.windows(t,y['clock'])[0]
 if mask.sum()<400:raise RuntimeError('too few clean out-of-eclipse frames')
 rf=np.nanmedian(F[mask],axis=0)
 finite=np.isfinite(rf)&(np.isfinite(F[mask]).mean(0)>.95)
 xp,yp=X[finite],Y[finite];rv=rf[finite];ng=len(rv);assert ng>10
 nuisance=np.stack([np.ones(ng),(xp-xp.mean())/(xp.std()+.1),(yp-yp.mean())/(yp.std()+.1)],axis=1)
 def point(xy,dx=0.,dy=0.):
  return np.maximum(0,map_coordinates(model,np.stack([58+9*(yp-xy[1]-dy),58+9*(xp-xy[0]-dx)]),order=1,mode='constant',cval=0))
 weights=1/np.sqrt(np.maximum(np.abs(rv),max(1.,np.percentile(abs(rv),15))))
 best=None
 for dx in np.linspace(-.4,.4,9):
  for dy in np.linspace(-.4,.4,9):
   pp=np.array([point(x,dx,dy) for x in XY]).T;a0=np.column_stack([pp,nuisance])
   fit=lsq_linear(a0*weights[:,None],rv*weights,bounds=(np.r_[np.zeros(len(P)),[-np.inf]*3],np.full(len(P)+3,np.inf)),max_iter=35)
   if best is None or fit.cost<best[0]:best=(fit.cost,dx,dy,pp,fit.x[:len(P)])
 _,dx,dy,pp,flux=best
 s0=max(float(np.sum(pp[:,0]*flux[0])),.0)
 assert s0>0
 # Noise includes drift measured on the actual fixed core/flanks after selecting by timestamps only.
 durs=2.5/24.;cent=[]
 for z in sorted(t[mask][::max(1,int(.05/dt))],key=lambda tc:rank('pixel-window',i,round(tc,5))):
  if any(abs(z-h)<.40 for h in cent):continue
  core=abs(t-z)<=durs/2
  left=(t-z<-.075)&(t-z>=-.20);right=(t-z>.075)&(t-z<=.20)
  if core.sum()*dt/durs<.75 or min(left.sum(),right.sum())<max(4,.06/dt):continue
  if np.any(~mask[core|left|right]):continue
  cent.append(float(z))
  if len(cent)>=24:break
 if len(cent)<10:raise RuntimeError('few window trials')
 D=[]
 for z in cent:
  co=abs(t-z)<=durs/2;le=(t-z<-.075)&(t-z>=-.20);ri=(t-z>.075)&(t-z<=.20)
  Fsel=F[:,finite]
  frac=(t[co].mean()-t[le].mean())/(t[ri].mean()-t[le].mean())
  oo=(1-frac)*np.nanmean(Fsel[le],axis=0)+frac*np.nanmean(Fsel[ri],axis=0)
  inn=np.nanmean(Fsel[co],axis=0)
  D.append(dict(center=z,diff=oo-inn,base=oo,ncore=int(co.sum()),nleft=int(le.sum()),nright=int(ri.sum())))
 allD=np.stack([d['diff'] for d in D])
 # Separate noise estimation from injection/trial windows.
 q0=allD[:len(D)//2]; med=np.nanmedian(q0,axis=0);std=1.4826*np.nanmedian(abs(q0-med),axis=0)
 std=np.maximum(std,np.maximum(np.nanmedian(std)*.45,.01))
 yy,xx=np.gradient(rf); nuis=np.column_stack([nuisance,yy[finite],xx[finite]])/std[:,None]
 U,V,_=np.linalg.svd(nuis,full_matrices=False);U=U[:,V>1e-7*V[0]]
 ortho=lambda arr: arr-U@(U.T@arr)
 q=ortho(pp/std[:,None]);norms=np.linalg.norm(q,axis=0)
 Z=q/np.maximum(1e-12,norms)
 def decide(contrast,baseline):
  z=Z.T@ortho((contrast-med)/std)
  order=np.argsort(z)[::-1]; pick=int(order[0]);second=z[order[1]] if len(order)>1 else 0.
  margin=max(0.,float(z[pick]))**2-max(0.,float(second))**2
  label='UNRESOLVED' if z[pick]<5 or margin<9 else ('ON TARGET' if pick==0 else 'OFF TARGET')
  def cen(y):u=np.maximum(y-np.nanmedian(y),0.);ss=max(1e-9,np.nansum(u));return np.array([np.nansum(u*xp),np.nansum(u*yp)])/ss
  return dict(label=label,pick=P[pick][0],z=float(z[pick]),target_z=float(z[0]),margin=margin,centroid_shift=(cen(baseline-contrast)-cen(baseline)).tolist())
 trials=[]
 dd=D[len(D)//2:]
 for slot,h in enumerate(dd):
  dif=h['diff'];base=h['base']
  trial=dict(center=h['center'],width_h=2.5,support=[h['ncore'],h['nleft'],h['nright']])
  trials.append(dict(truth=dict(trial,case='null'),result=decide(dif,base)))
  for k in [0]+[j for j in range(1,len(P)) if np.linalg.norm(XY[j]-XY[0])<=3 and abs(g[j]-g[0])<=4 and flux[j]>0]:
   r=np.linalg.norm(XY[k]-XY[0]);dg=g[k]-g[0]
   shift=(.05 if slot%2 else -.05); pp2=.75*point(XY[k],dx+shift,dy-shift)+.25*point(XY[k],dx-shift,dy+shift)
   if pp2.sum()<=0:continue
   for depth in (500.,1500.,3000.):
    loss=s0*depth*1e-6
    if loss>flux[k]*pp2.sum()*.5:continue
    dip=loss*pp2/pp2.sum()
    truth=dict(trial,case='target' if k==0 else 'neighbor',source=P[k][0],target=P[0][0],sep_pix=float(r),delta_G=float(dg),depth_ppm=depth)
    trials.append(dict(truth=truth,result=decide(dif+dip,base)))

 # Controlled subpixel stress: add a hypothetical alternative to the actual Gaia scene.
 # In a difference fit only loss matters; this is not equivalent to re-simulating extra source photon noise.
 for h in dd:
  for sep in (.35,.70):
   xy=XY[0]+np.array([sep/np.sqrt(2),sep/np.sqrt(2)])
   pp3=point(xy,dx,dy);zq=ortho(pp3/std);zq/=max(1e-12,np.linalg.norm(zq))
   zT=np.column_stack([Z,zq]);d0=h['diff']
   for j in (0,1):
    p0=point(xy if j else XY[0],dx+.05,dy-.05)
    for depth in (1500.,3000.):
     ls=s0*depth*1e-6*p0/p0.sum()
     ls_coef=zT.T@ortho((d0+ls-med)/std)
     ov=np.argsort(ls_coef)[::-1];a1,b1=map(int,ov[:2])
     delta=max(0,float(ls_coef[a1]))**2-max(0,float(ls_coef[b1]))**2
     out='UNRESOLVED' if ls_coef[a1]<5 or delta<9 else ('ON TARGET' if a1==0 else 'OFF TARGET')
     trials.append(dict(truth=dict(case='stress',actual='OFF TARGET' if j else 'ON TARGET',center=h['center'],width_h=2.5,support=[h['ncore'],h['nleft'],h['nright']],sep_pix=sep,depth_ppm=depth,target=P[0][0],source='synthetic-nearby' if j else P[0][0]),result=dict(label=out,pick='synthetic-nearby' if a1==len(P) else P[a1][0],z=float(ls_coef[a1]),margin=delta)))
 return dict(tic=i,sector=s,product='cut' if cut else 'SPOC',camera=cam,ccd=ccd,gaia_sources=len(P),offset_pix=[dx,dy],nwindows=len(D),trials=trials)
if __name__=='__main__':
 rows=json.loads((W/'pixel-lock.json').read_text())['rows']
 with (W/'pixel-final-results.jsonl').open('x',encoding='utf8') as f:
  for v in rows:
   try:o=run(v)
   except Exception as e:
    import traceback;traceback.print_exc();o=dict(tic=v['tic'],sector=v['sector'],error=repr(e))
   print(now(),v['tic'],len(o.get('trials',[])),o.get('error',''),flush=True)
   f.write(json.dumps(o,default=sh.enc)+'\n');f.flush()



