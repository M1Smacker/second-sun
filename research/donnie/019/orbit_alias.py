"""Alias intervals for an edge-on eccentric binary and a circular prograde primary transit.
The model, hard timing bounds and caller's period search bounds define completeness.
"""
import math,json,itertools,sys
from scipy.optimize import brentq
import numpy as np
TPI=2*math.pi
class Clock:
 def __init__(self,pb,epoch,mass_ratio,ecc=0.,omega=0.):
  assert pb>0 and 0<mass_ratio<=1 and 0<=ecc<1
  self.pb=pb;self.e=epoch;self.mu=mass_ratio/(1+mass_ratio)
  self.ecc=ecc;self.om=omega
  f=1.5*math.pi-omega
  E=math.atan2(math.sqrt(1-ecc**2)*math.sin(f),ecc+math.cos(f))
  self.M0=E-ecc*math.sin(E)
 def x(self,t):
  if self.ecc==0:return -math.sin(TPI*(t-self.e)/self.pb)
  e=self.ecc; M=math.remainder(self.M0+TPI*(t-self.e)/self.pb,TPI)
  E=brentq(lambda u:u-e*math.sin(u)-M,M-e-1e-10,M+e+1e-10)
  return -((math.cos(E)-e)*math.cos(self.om)-math.sqrt(1-e*e)*math.sin(E)*math.sin(self.om))
 def g(self,t,p,x=None):
  return t-p*math.asin(self.mu*(self.pb/p)**(2/3)*(self.x(t) if x is None else x))/TPI
 def bounds(self,l,h):
  q=self.mu*(self.pb/l)**(2/3)*(1+self.ecc)
  if q>=.5:raise ValueError('arc projection outside certified interval')
  deriv=self.mu*(h/self.pb)**(1/3)*math.sqrt((1+self.ecc)/(1-self.ecc))/math.sqrt(1-q*q)
  slope=(math.asin(q)+(2/3)*q/math.sqrt(1-q*q))/TPI
  if deriv>=.999 or 2*slope>=1:raise ValueError('monotonicity not certified; no exhaustive intervals')
  return h*math.asin(q)/TPI
 def transit(self,u,p):
  w=p*math.asin(self.mu*(self.pb/p)**(2/3)*(1+self.ecc))/TPI
  return brentq(lambda t:self.g(t,p)-u,u-w-1e-8,u+w+1e-8,xtol=1e-9)
def fit(clk,times,errors,pmin,pmax):
 assert 2<=len(times)<=3 and len(times)==len(errors) and 0<pmin<pmax and min(errors)>0
 if not all(np.isfinite([*times,*errors,pmin,pmax])):raise ValueError('nonfinite input')
 assert all(a+x<b-y for a,b,x,y in zip(times,times[1:],errors,errors[1:]))
 lim=clk.bounds(pmin,pmax)
 ends=[(t-e,t+e,clk.x(t-e),clk.x(t+e)) for t,e in zip(times,errors)]
 r=[range(max(1,math.ceil((t-times[0]-e-errors[0]-2*lim)/pmax)),
                 math.floor((t-times[0]+e+errors[0]+2*lim)/pmin)+1) for t,e in zip(times[1:],errors[1:])]
 out=[]
 def span(e,k,p):
  a,b,x,y=e
  return (clk.g(a,p,x)-k*p,clk.g(b,p,y)-k*p)
 for n in itertools.product(*r):
  N=(0,)+n
  if not all(a<b for a,b in zip(N,N[1:])):continue
  lo,hi=pmin,pmax
  for i,j in itertools.permutations(range(len(N)),2):
   F=lambda p:span(ends[i],N[i],p)[0]-span(ends[j],N[j],p)[1]
   a,b=F(lo),F(hi)
   if a>1e-10 and b>1e-10:lo=hi+1;break
   if a>0 and b<=0:lo=brentq(F,lo,hi,xtol=1e-10)
   elif b>0 and a<=0:hi=brentq(F,lo,hi,xtol=1e-10)
  if lo>hi:continue
  mid=(lo+hi)*.5; xs=[span(e,k,mid) for e,k in zip(ends,N)]
  epochs=[max(z[0] for z in xs),min(z[1] for z in xs)]
  out.append(dict(cycles=N,period=[lo,hi],epoch_at_mid=epochs))
 return out
def predict(clk,times,err,families,visits):
 def merge(z):
  out=[]
  for a,b in sorted(z):
   if out and a<=out[-1][1]:out[-1][1]=max(b,out[-1][1])
   else:out.append([a,b])
  return out
 if not families:return [dict(visit=name,windows=[],aliases_visible=0,splits=0) for name,a,b in visits]
 ends=[(t-e,t+e,clk.x(t-e),clk.x(t+e)) for t,e in zip(times,err)]
 out=[]
 for name,vlo,vhi in visits:
  by=[]
  for f in families:
   l,h=f['period']; nn=f['cycles']; lim=clk.bounds(l,h)
   ee=np.linspace(l,h,17)
   ws=[]
   for p,q in zip(ee,ee[1:]):
    z=[[(clk.g(a,k,x)-k*n,clk.g(b,k,y)-k*n) for k in (p,q)] for (a,b,x,y),n in zip(ends,nn)]
    l0=max(min(c[0] for c in x) for x in z); h0=min(max(c[1] for c in x) for x in z)
    if h0<l0:continue
    ks=[(v-e+l*sg)/t for v in (vlo,vhi) for e in (l0,h0) for t in (p,q) for l in (lim,) for sg in (-1,1)]
    for k in range(math.floor(min(ks)),math.ceil(max(ks))+1):
     C0=l0+min(k*p,k*q);C1=h0+max(k*p,k*q)
     if C1<vlo-lim or C0>vhi+lim:continue
     a=min(clk.transit(C0,v) for v in (p,q));b=max(clk.transit(C1,v) for v in (p,q))
     if a<=vhi and b>=vlo:ws.append((max(a,vlo),min(b,vhi)))
   by.append(merge(ws))
  ww=merge([w for alias in by for w in alias])
  # No probability: partition by which merged time windows each family can hit.
  sig=[tuple(j for j,(a,b) in enumerate(ww) if any(x<=b and y>=a for x,y in v)) for v in by]
  groups={k:sig.count(k) for k in set(sig)}
  splits=sum(v*(len(by)-v) for v in groups.values())//2
  out.append(dict(visit=name,windows=ww,by_alias=by,aliases_visible=sum(bool(v) for v in by),splits=splits))
 return out
def solve_request(req):
 clk=Clock(**req['binary']);t=req['times'];e=req['errors']; a,b=req['period']
 fam=fit(clk,t,e,a,b);V=predict(clk,t,e,fam,req['visits'])
 return dict(families=fam,visits=V,best_visit=max(V,key=lambda v:(v['splits'],-sum(b-a for a,b in v['windows'])))['visit'] if V else None)
if __name__=='__main__':
 with open(sys.argv[1],encoding='utf8') as x:req=json.load(x)
 if 'tic' in req:raise ValueError('pilot is for sandbox timing trials only, not real leads')
 print(json.dumps(solve_request(req),indent=2))

