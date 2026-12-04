"""Prototype only: preserve explicit search opportunity without changing veto/tier."""
import base64,json,binascii,math,time,zlib
from dataclasses import dataclass
import numpy as np
EPS=1e-8
def width_key(h):
 if not np.isfinite(h) or h<=0:raise ValueError('width must be finite and positive')
 return round(h*3_600_000)
@dataclass
class Record:
 tic:int
 sector:int
 product:str
 nominal_h:float
 tick_d:float
 start:float
 n:int
 packed:str
 P:float
 T0:float
 off:float
 manifest_sha:str
 @classmethod
 def form(cls,*,tic,sector,product,nominal_h,tick_d,real_c,real_s,flip_c,flip_s,P,T0,off,manifest_sha):
  c,a,d,b=[np.asarray(z,float) for z in (real_c,real_s,flip_c,flip_s)]
  if any(z.ndim!=1 for z in (c,a,d,b)) or not (len(c)==len(a)==len(d)==len(b)):raise ValueError('grid shape mismatch')
  if not np.isfinite(tick_d) or tick_d<=0 or not np.isfinite((P,T0,off)).all() or P<=0 or len(c)>200_000:raise ValueError('bad metadata')
  if not (len(manifest_sha)==64 and all(z in '0123456789abcdef' for z in manifest_sha)):raise ValueError('bad manifest hash')
  width_key(nominal_h)
  start=float(c[0]) if len(c) else 0.
  lattice=start+tick_d*np.arange(len(c))
  if not (np.isfinite(c).all() and np.isfinite(d).all() and np.all(abs(c-lattice)<=EPS) and np.all(abs(d-lattice)<=EPS)):raise ValueError('unshared lattice')
  shared=np.isfinite(a)&np.isfinite(b)
  bits=np.packbits(shared,bitorder='little').tobytes()
  return cls(tic,sector,product,nominal_h,tick_d,start,len(c),base64.b64encode(bits).decode('ascii'),P,T0,off,manifest_sha)
 def decode(self):
  if not isinstance(self.n,int) or not 0<=self.n<=200_000 or not np.isfinite((self.start,self.tick_d,self.P,self.T0,self.off)).all() or min(self.tick_d,self.P)<=0:raise ValueError('damaged score-grid record')
  b=base64.b64decode(self.packed,validate=True)
  if len(b)!=(self.n+7)//8:raise ValueError('bad packed size')
  out=np.unpackbits(np.frombuffer(b,dtype='uint8'),bitorder='little')
  if out[self.n:].any():raise ValueError('nonzero padding bits')
  return out[:self.n].astype(bool)
 def view(self):
  return self.start+self.tick_d*np.flatnonzero(self.decode())
 def supports(self,phi):
  if not np.isfinite(phi) or not 0<=phi<1:raise ValueError('phase outside [0,1)')
  delta=(self.view()-(self.T0+self.off+phi*self.P)+self.P/2)%self.P-self.P/2
  return bool((np.abs(delta)<=self.tick_d/2+EPS).any())
class Opportunity:
 def __init__(self,expected,records,P,T0):
  self.exp={int(s):set(allowed) for s,allowed in expected.items()}
  self.ref=P,T0
  self.records={}
  for r in records:
   k=(r.tic,r.sector,r.product,width_key(r.nominal_h))
   if (k in self.records or r.sector not in self.exp or r.product not in self.exp[r.sector]
       or not (abs(r.P-P)<EPS and abs(r.T0-T0)<EPS)):raise ValueError('unexpected/duplicate record or clock mismatch')
   self.records[k]=r
 def query(self,tic,anchor_sector,phi,width_h):
  q=width_key(width_h); seen=set()
  for s,products in self.exp.items():
   if s==anchor_sector:continue
   check=[self.records.get((tic,s,p,q)) for p in products]
   if any(x is None for x in check):return None
   if any(x.supports(phi) for x in check):seen.add(s)
  return seen
def test():
 manifest='a'*64;P=20.;T0=0.
 def rec(s,cc,aa,bb,off=0.,prod='SPOC',dur=1.,tick=.1,flip=None):
  return Record.form(tic=7,sector=s,product=prod,nominal_h=dur,tick_d=tick,real_c=cc,real_s=aa,flip_c=cc if flip is None else flip,flip_s=bb,P=P,T0=T0,off=off,manifest_sha=manifest)
 expected={2:['SPOC','QLP'],3:['SPOC'],4:['SPOC'],5:['SPOC'],6:['SPOC'],7:['SPOC']}
 # Support sectors 2, 3, 4; arm-only sector 5, off-phase 6, covered grid with actual gap 7.
 empty=rec(2,[],[],[],prod='QLP')
 rst=[rec(2,[41.9,42,42.1],[1,1,1],[1,1,1]),empty,rec(3,[62.37],[1],[1],off=.37),
      rec(4,[82],[1],[1]),rec(5,[102],[1],[float('nan')]),rec(6,[124],[1],[1]),rec(7,[141.9,142,142.1],[1,float('nan'),1],[1,1,1])]
 m=Opportunity(expected,rst,P,T0)
 assert m.query(7,1,.1,1.)=={2,3,4}
 # A legacy event-bearing set contains only sector 2, so one partner triggers old nmin 1.
 legacy_event_sectors={2}
 assert len(legacy_event_sectors)<3 and len(m.query(7,1,.1,1.))>=3
 assert (1>=1) and not (1>=2)
 assert m.query(7,1,.45,1.)==set()
 assert m.query(7,1,.1,1.5) is None
 assert Opportunity(expected,rst[:-1],P,T0).query(7,1,.1,1.) is None
 assert rec(2,[59.99],[1],[1]).supports(.0)  # wrap phase around period boundary
 assert rec(2,[42.05],[1],[1]).supports(.1) and not rec(2,[42.0501],[1],[1]).supports(.1)
 assert rec(2,[42],[float('inf')],[2]).supports(.1)==False
 assert empty.decode().size==0
 bad=Record(**{**vars(rst[0]),'packed':'AAAA'})
 try:bad.decode()
 except ValueError:pass
 else:raise AssertionError('accepted damaged stream')
 try:rec(2,[42],[1],[1],flip=[42.002])
 except ValueError:pass
 else:raise AssertionError('accepted different grids')
 try:Opportunity(expected,rst+[rst[0]],P,T0)
 except ValueError:pass
 else:raise AssertionError('allowed duplicate clock/product record')
 try:Opportunity(expected,rst,P,T0+.2)
 except ValueError:pass
 else:raise AssertionError('allowed mismatched epoch')
 t=np.arange(3890)*(10/1440)+3000;s=np.ones(t.size);s[600:790]=np.nan;s[::97]=np.nan
 o=rec(2,t,s,s,tick=10/1440)
 assert np.array_equal(o.decode(),np.isfinite(s))
 small=json.dumps(vars(o),separators=(',',':')).encode()
 naive=json.dumps([float(x) for x in o.view()],separators=(',',':')).encode()
 start=time.perf_counter()
 for f in np.arange(1000)/1000:o.supports(f)
 print(json.dumps(dict(fixtures='passed',grid_centers=len(t),usable=len(o.view()),record_bytes=len(small),
  packed_payload_bytes=len(o.packed),naive_time_json_bytes=len(naive),checks_ms=(time.perf_counter()-start)*1e3,checks=1000)))
if __name__=='__main__':test()

