from guard import *
rows=sh.rows
import math,hashlib
sys.path.insert(0,str(W.parent/'016'))
from t189_fitter import fit,mad,DAY,prep
from scipy.ndimage import gaussian_filter1d
from collections import Counter,defaultdict
import re
OLD=W.parent/'016'
B=W.parent/'014'/'coverage'/'windows.csv'
old=json.loads((OLD/'t189-control-freeze.json').read_text())
excluded={int(x['tic']) for x in old['cases']}
excluded|={int(x['tic']) for x in json.loads((W/'mask-lock.json').read_text())['rows']}
excluded|={int(x['tic']) for x in json.loads((W/'alias-design-lock.json').read_text())}
D0={str(i):sh.CR[i] for i in sh.G if i not in excluded}
def auth(tic):
 x=sh.G[int(tic)];assert tic in D0
 return dict(ra_deg=x['ra'],dec_deg=x['dec']),x['nearest']
def distance(ra,de,rb,db):
 return float(np.rad2deg(np.arccos(np.clip(sh.uvec(ra,de)@sh.uvec(rb,db),-1,1)))*3600)
def eligibility(times,cad,centers):
 from t189_fitter import geometry
 out=[]
 for e in centers:
  c,w=e['catalog'],e['width']
  z=np.sort(np.asarray(times,dtype=float)-c); z=z[np.isfinite(z)]
  if len(z):z=z[np.r_[True,np.diff(z)>=.47*cad]]
  n,co,gap=geometry(z,0.,w,cad)
  outer=min(sum((z>=1.75*w)&(z<=2.65*w)),sum((z<=-1.75*w)&(z>=-2.65*w)))
  accepted=bool(n[0]>=8 and co[0]>=.80 and min(co[1:])>=.65 and gap<=.35 and outer>=4)
  out.append(dict(name=e['which'],accepted=accepted,n=n.tolist(),cover=co.tolist(),outer=int(outer),gap=gap))
 return all(z['accepted'] for z in out),out
def fixture():
 from t189_fitter import fixture_bank
 fixture_bank()
 t=np.arange(-1.,1.,1./720.);w=.25
 x=[dict(which='primary',catalog=-.45,width=w),dict(which='secondary',catalog=.45,width=w)]
 o,_=eligibility(t,1./720.,x)
 assert o
 keep_secondary=abs(t-.45)>.34
 bad,det=eligibility(t[keep_secondary],1./720.,x)
 assert not bad and det[0]['accepted'] and not det[1]['accepted']
 # Adding duplicate primary timestamps cannot make the missing secondary measurable.
 bad,_=eligibility(np.repeat(t[keep_secondary],4),1./720.,x)
 assert not bad
 print('legacy metadata/SAP passes both; same planned visit with all-NaN evaluation secondary is RED; exact-column gate refuses',flush=True)
def archive_paths():
 keys=defaultdict(list)
 for g in ['g2','g3']:
  for row in rows(R/f'data/{g}/manifest.csv'):
   tic=row['tic'];m=re.search(r'[-_]s(\d{4})[-_]',row['file'])
   if tic not in D0 or D0[tic]['list']!=g or not m:continue
   s=int(m[1]);fn=row['file'];pr=row['author']
   p0=R/f'data/{g}/{tic}'/fn
   if not fn.endswith('.fits') or tic.zfill(16) not in fn or str(p0).lower()!=row['path'].lower() or not p0.is_file():continue
   if pr not in ['SPOC','TESS-SPOC','QLP']:continue
   keys[tic,s,pr].append((str(p0),int(row['bytes'])))
 return keys
def read(p,bytes,tic,s,family,mode):
 k=(tic,str(p)); x,ds=auth(tic)
 p=Path(p)
 assert p.parent.parent.parent==R/'data' and p.parent.name==tic and p.parent.parent.name==D0[tic]['list']
 assert sh.safe(p,int(bytes)) is None
 with fits.open(p,mode='readonly',memmap=True) as h:
  a,b=h[0].header,h[1].header
  assert int(a.get('TICID',a.get('TIC_ID',b.get('TICID',0))))==int(tic) and int(a.get('SECTOR',b.get('SECTOR',0)))==int(s)
  ts=b.get('TIMESYS',a.get('TIMESYS'));jd=b.get('BJDREFI',a.get('BJDREFI'));jf=b.get('BJDREFF',a.get('BJDREFF',0))
  assert ts.strip().upper()=='TDB' and jd==2457000 and abs(jf)<1e-7
  ra=a.get('RA_OBJ',a.get('RA',b.get('RA_OBJ',b.get('RA'))));dc=a.get('DEC_OBJ',a.get('DEC',b.get('DEC_OBJ',b.get('DEC'))))
  assert distance(ra,dc,x['ra_deg'],x['dec_deg'])<=3.
  z=h[1].data;names={c.upper():c for c in z.names}
  T=np.array(z[names['TIME']],float)+jf
  q0=np.array(z[names['QUALITY']],int)
  k0=['SAP_FLUX'] if mode=='reference' else (['SYS_RM_FLUX','SAP_FLUX'] if family=='QLP' else ['PDCSAP_FLUX'])
  key=next(j for j in k0 if j in names);Y=np.array(z[names[key]],float)
 good=np.isfinite(T)&np.isfinite(Y)&(q0==0)
 cad=np.median(np.diff(np.unique(T[np.isfinite(T)])))
 assert np.isfinite(cad) and 10/DAY<cad<.035 and good.sum()>=30
 return T[good],Y[good],float(cad),key
def reference(t,y,c,w,step):
 # Nonparametric, independent of the new trapezoid optimization: use both flanks,
 # smooth within independently sampled core, cross three relative depths and use
 # the mean of each pair of edge times. Augment with flux deficit centroid.
 z,v=prep(t,y,c,.90*w,w,step)
 if not len(z):return
 s=(abs(z)>.90*w)&(abs(z)<2.25*w)
 if min(np.sum(s&(z<0)),np.sum(s&(z>0)))<7:return
 pol=np.polyfit(z[s],v[s],1);base=np.polyval(pol,z)
 if min(base)<=0:return
 dip=(base-v)/base
 noise=max(1e-12,mad(dip[s]))
 core=(abs(z)<=.84*w)
 x=z[core];d=dip[core]
 if len(x)<12 or np.max(np.diff(x))>min(.15*w,3.4*step):return
 dv=gaussian_filter1d(d,max(1,w/(35*step)),mode='nearest')
 m=int(np.argmax(dv)); dep=float(dv[m])
 if not dep>=max(10*noise,.004) or m<2 or m>len(x)-3:return
 def edge(thr):
  def crossing(side):
   if side=='left':
    kk=np.flatnonzero(dv[:m]<=thr)
    if not len(kk):return np.nan
    j=kk[-1]
   else:
    kk=np.flatnonzero(dv[m+1:]<=thr)
    if not len(kk):return np.nan
    j=m+kk[0]
   y0,y1=dv[j:j+2];x0,x1=x[j:j+2]
   if y0==y1:return np.nan
   return float(x0+(x1-x0)*(thr-y0)/(y1-y0))
  a,b=crossing('left'),crossing('right')
  return (a+b)/2,b-a
 e=np.array([edge(dep*j) for j in (.30,.50,.70)])
 if not np.isfinite(e).all() or not .13*w<e[1,1]<1.5*w:return
 ct=float(np.median(e[:,0])); hw=e[0,1]/2
 mask=abs(x-ct)<hw
 if not mask.any():return
 positive=np.maximum(0,dv[mask]-.22*dep)
 if positive.sum()<=0:return
 centroid=float(np.average(x[mask],weights=positive))
 sig=max(step/2,float(np.ptp(e[:,0]))/2,abs(centroid-ct))
 if sig*DAY>max(2*step*DAY,260):return
 return dict(center=c+ct,deficit_center=c+centroid,sigma_ref_s=sig*DAY,depth=dep,noise=noise,half_depth_width_h=float(e[1,1]*24))
def code_sha():
 return {fn:hashlib.sha256(((OLD if fn=='t189_fitter.py' else W)/fn).read_bytes()).hexdigest() for fn in ('t189_fitter.py','timing_requalify.py')}
def freeze():
 paths=archive_paths()
 with B.open() as fp:
  data=list(csv.DictReader(fp))
 # Same catalogued event, adequate coverage in both products; reference chosen in an alternate family.
 groups=defaultdict(dict)
 for v in data:
  tic=v['tic']; s=int(v['sector']);prod=v['product']
  if tic not in D0 or not (7<float(D0[tic]['p_bin_d'])<85 and 0<float(D0[tic]['tmag'])<12.4):continue
  if v['which'] not in ('primary','secondary') or v['known_raw']!='True' or not v['depth_raw']: continue
  if not (.008<=float(v['depth_raw'])<=.6 and float(v['hard_cover'])>=.8 and min(float(v[c]) for c in ('ingress','egress','flank_left','flank_right'))>=.65):continue
  if len(paths[tic,s,prod])!=1:continue
  if float(v['width_h'])<8*float(v['cad_s'])/3600.:continue
  groups[tic,s,prod].setdefault(v['which'],[]).append(v)
 opts=defaultdict(list)
 for k, grp in groups.items():
  if set(grp)!=set(('primary','secondary')):continue
  tic,s,ev=k
  for ref in ('SPOC','TESS-SPOC','QLP'):
   if ev==ref:continue
   r=groups.get((tic,s,ref),{})
   if set(r)!=set(grp):continue
   overlap=[]
   for lbl in ('primary','secondary'):
    pairs=[x for x in grp[lbl] if any(z['cycle']==x['cycle'] and abs(float(z['btjd'])-float(x['btjd']))<1e-5 for z in r[lbl])]
    if not pairs:break
    overlap.append(max(pairs,key=lambda x:min(float(x[c]) for c in ('ingress','egress','flank_left','flank_right'))))
   if len(overlap)!=2:continue
   sep=abs(float(overlap[0]['btjd'])-float(overlap[1]['btjd']))
   if sep<4*max(float(x['width_h'])/24 for x in overlap):continue
   opts[tic].append((s,ev,ref,overlap))
 print('metadata shortlist',len(opts),flush=True)
 qualified=[];reas=Counter()
 # Certified positives only. Fixed quotas; record every failed reference attempt.
 quotas={'SPOC':10,'TESS-SPOC':5,'QLP':5}; chosen=Counter()
 for tic in sorted(opts,key=lambda i:hashlib.sha256(('T189-19-fresh:'+i).encode()).hexdigest()):
  if sum(chosen.values())>=20:break
  rejected_preflight=[]
  for s,ev,ref,ww in sorted(opts[tic],key=lambda v:(-v[0],('SPOC','TESS-SPOC','QLP').index(v[2]),('SPOC','TESS-SPOC','QLP').index(v[1]))):
   if chosen[ev]>=quotas[ev]:continue
   try:
    rp,rlen=paths[tic,s,ref][0]; ep,elen=paths[tic,s,ev][0]
    based=[dict(which=q['which'],catalog=float(q['btjd']),width=min(float(q['width_h'])/24,.16*float(D0[tic]['p_bin_d']))) for q in ww]
    et,ey,ec,actual_col=read(ep,elen,tic,s,ev,'evaluation')
    supported,pre=eligibility(et,ec,based)
    if not supported:
     reas[tic,s,ev,ref,'actual evaluation column lacks cadence support']=1
     rejected_preflight.append(dict(tic=tic,sector=s,ev=ev,ref=ref,col=actual_col,details=pre))
     with (W/'t189-requalify-preflight.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(rejected_preflight[-1],default=sh.enc)+'\n')
     continue
    t0,y0,cad,key=read(rp,rlen,tic,s,ref,'reference')
    truth=[]; rows0=[]
    for z in ww:
     w=float(z['width_h'])/24;c=float(z['btjd']);wact=min(w,.16*float(D0[tic]['p_bin_d']))
     oracle=reference(t0,y0,c,wact,cad)
     w_min=min(1800,wact*DAY/4)
     if not oracle or abs(oracle['center']-c)*DAY>max(2*w_min,wact*.55*DAY) or oracle['sigma_ref_s']>w_min*.46:break
     rows0.append(dict(which=z['which'],cycle=int(z['cycle']),catalog=c,width=wact,truth=oracle))
    if len(rows0)<2:reas[tic,s,ev,ref,'reference failed']=1;continue
    qualified.append(dict(tic=tic,sector=s,evaluation_product=ev,reference_product=ref,fit_path=ep,fit_bytes=elen,fit_col=actual_col,preflight=pre,ref_path=rp,ref_col=key,ref_beam_s=cad*DAY,ref_bytes=rlen,clock_period=float(D0[tic]['p_bin_d']),tmag=float(D0[tic]['tmag']),events=rows0))
    chosen[ev]+=1; print('frozen',tic,s,ev,ref,flush=True);break
   except Exception as e:reas[tic,s,ev,ref,repr(e)]=1
 book=dict(code=code_sha(),counts=chosen,eligible_metadata=len(opts),reference_refusals=[list(k) for k in reas],frozen_utc=datetime.now(timezone.utc).isoformat(),cases=qualified)
 z=(W/'t189-requalify-freeze.json');z.write_text(json.dumps(book,indent=2))
 print('HASH',hashlib.sha256(z.read_bytes()).hexdigest(),chosen,flush=True)
def score():
 p0=W/'t189-requalify-freeze.json'; frozen=p0.read_bytes(); z=json.loads(frozen); assert z['code']==code_sha()
 print('first fitter read of frozen cases',datetime.now(timezone.utc).isoformat(),hashlib.sha256(frozen).hexdigest(),flush=True)
 out=[]
 for r in z['cases']:
  tid=r['tic'];s=r['sector'];pr=r['evaluation_product'];events=[]
  tol=min(1800,float(r['events'][0]['width'])*DAY/4)
  try:t0,y0,step,col=read(r['fit_path'],r['fit_bytes'],tid,s,pr,'evaluation')
  except Exception as e:
   out.append(dict(tic=tid,sector=s,product=pr,ok=False,reason=repr(e)));continue
  assert col==r['fit_col']
  for e in r['events']:
   w=e['width'];c=e['catalog']; radius=min(.11*r['clock_period'],max(1.10*w,.09))
   u=fit(t0,y0,c,w,step,radius,f"{tid}|{s}|{e['which']}|{e['cycle']}")
   residual=(u['center']-e['truth']['center'])*DAY if u['ok'] else None
   passes=u['ok'] and abs(residual)<=tol and u['sigma_s']<=tol/2
   events.append(dict(anchor=e,fit=u,residual_s=residual,tolerance_s=tol,pass_gate=passes))
  rr=dict(tic=tid,sector=s,product=pr,col=col,ok=all(e['pass_gate'] for e in events),events=events,step_s=step*DAY)
  out.append(rr)
  print(tid,s,pr,rr['ok'],[(e['anchor']['which'],e['residual_s'],e['fit'].get('reason'),e['fit'].get('sigma_s')) for e in events],flush=True)
 a=dict(freeze_sha256=hashlib.sha256(frozen).hexdigest(),pass_n=sum(x['ok'] for x in out),n=len(out),cases=out)
 (W/'t189-requalify-scores.json').write_text(json.dumps(a,indent=2))
 print('SCORE',a['pass_n'],a['n'],flush=True)
if __name__=='__main__':
 {'fixture':fixture,'freeze':freeze,'score':score}[sys.argv[1]]()



