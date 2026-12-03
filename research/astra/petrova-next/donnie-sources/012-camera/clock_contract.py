"""Task 012 shadow-only branch geometry. No FITS or filesystem calls here."""
from dataclasses import dataclass
from math import isfinite,sqrt,floor

SCALE='BTJD_TDB_2457000'
def finite(*v):
 return all(isinstance(x,(int,float)) and not isinstance(x,bool) and isfinite(x) for x in v)
def require(cond,message):
 if not cond:raise ValueError(message)
def uint(x):
 return isinstance(x,int) and not isinstance(x,bool) and x>0
def hash_ok(v):
 return isinstance(v,str) and len(v)==64 and all(c in '0123456789abcdef' for c in v)

@dataclass(frozen=True)
class Branch:
 name:str
 epoch:float
 period:float
 width:float
 var0:float
 varP:float
 cov:float
 floor_var:float=0.
 def __post_init__(self):
  require(self.name in ('primary','secondary'),'unrecognized branch')
  require(finite(self.epoch,self.period,self.width,self.var0,self.varP,self.cov,self.floor_var),'nonfinite clock')
  require(0<self.width<self.period and 0<self.epoch<10000,'impossible BTJD width/epoch')
  require(self.floor_var>=0 and 0<=self.var0 and 0<=self.varP and self.cov**2<=self.var0*self.varP,'indefinite covariance')
 def locate(self,t):
  require(finite(t) and 0<t<10000,'time not finite BTJD')
  n=floor((t-self.epoch)/self.period+.5)
  s=self.var0+2*n*self.cov+n*n*self.varP+self.floor_var
  require(s>=-1e-12,'negative propagated variance')
  return self.epoch+n*self.period,sqrt(max(0.,s))
 def distance(self,t):
  c,_=self.locate(t)
  return abs(c-t)
 def mask(self,t):
  c,s=self.locate(t)
  return abs(c-t)<=.75*self.width+3*s
 def overlap(self,c,h):
  require(finite(h) and h>0,'bad duration hours')
  return self.distance(c)<=self.width*.5+h/48

@dataclass(frozen=True)
class Certificate:
 tic:int
 gaia_dr2:str
 gaia_dr3:str
 branch:Branch
 train_sectors:tuple
 test_sectors:tuple
 n_assessed:int
 n_pass:int
 overhang:int
 lock_sha:str
 model_sha:str
 time_system:str=SCALE
 def __post_init__(self):
  require(uint(self.tic) and all(isinstance(q,str) and q.isdigit() and int(q)>0 for q in (self.gaia_dr2,self.gaia_dr3)),'identity bad')
  require(all(isinstance(x,tuple) and x and all(uint(n) for n in x) and len(set(x))==len(x) for x in (self.train_sectors,self.test_sectors)),'sector set invalid')
  require(max(self.train_sectors)<min(self.test_sectors),'test is not chronological or data leakage')
  require(uint(self.n_assessed) and self.n_assessed>=2 and not isinstance(self.n_pass,bool) and self.n_pass==self.n_assessed and not isinstance(self.overhang,bool) and self.overhang==0,'not a passed eclipse certificate')
  require(self.time_system==SCALE and hash_ok(self.lock_sha) and hash_ok(self.model_sha),'bad time scale or lock hash')
 def covers_shadow(self,tic,gaia_dr2,gaia_dr3,sector,guard_passed):
  # Caller verifier must be independent of this receipt; sector not already on receipt is never extrapolated.
  return guard_passed is True and (tic,gaia_dr2,gaia_dr3)==(self.tic,self.gaia_dr2,self.gaia_dr3) and sector in self.test_sectors

class ShadowEphem:
 def __init__(self,tic,gaia_dr2,gaia_dr3,sector,guard_passed,old_pair,certificates):
  require(tuple(b.name for b in old_pair)==('primary','secondary'),'must retain both original branches')
  active={}
  for cert in certificates:
   if cert.covers_shadow(tic,gaia_dr2,gaia_dr3,sector,guard_passed):
    require(cert.branch.name not in active,'ambiguous overriding branch')
    active[cert.branch.name]=cert.branch
  self.tic=tic
  self.pair=tuple(active.get(b.name,b) for b in old_pair)
  self.active=frozenset(active)
 def masked(self,t):
  return any(b.mask(t) for b in self.pair)
 def dist(self,tic,t):
  require(tic==self.tic,'TIC mismatch')
  return min(b.distance(t) for b in self.pair)
 def overlap(self,tic,c,h):
  require(tic==self.tic,'TIC mismatch')
  return any(b.overlap(c,h) for b in self.pair)