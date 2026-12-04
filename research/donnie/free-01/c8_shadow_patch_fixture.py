"""Proposed evidence-only patch: verify today's absence and patched copied method."""
from pathlib import Path
import ast,json,difflib,hashlib
import numpy as np
W=Path(__file__).resolve().parent
R=Path(r'D:\second-sun')
P=R/'pipeline/stage2_search.py'
METHOD='''
    def snr_timed_evidence(self, center, dur_h, anchor_effective_d):
        """Shadow C8 evidence, not used by tiers: keep same-window and nearby scores separate."""
        if not np.isfinite(anchor_effective_d) or anchor_effective_d <= 0:
            raise ValueError("anchor_effective_d must be a finite positive day width")
        if not np.isfinite(center) or not np.isfinite(dur_h) or dur_h <= 0:
            raise ValueError("invalid anchor time or comparison duration")
        c, snr, _ = self.scores(dur_h)
        comparison_d = max(1, int(round(dur_h / (24 * self.bd)))) * self.bd
        valid = np.isfinite(snr) & np.isfinite(c)
        nearby = valid & (np.abs(c - center) < dur_h / 48 + .1)
        overlap_d = np.minimum(c + comparison_d / 2, center + anchor_effective_d / 2) - np.maximum(
            c - comparison_d / 2, center - anchor_effective_d / 2)
        aligned = valid & (overlap_d + 1e-10 >= .5 * max(anchor_effective_d, comparison_d))
        def peak(mask):
            ix = np.flatnonzero(mask)
            if not len(ix):
                return None
            i = ix[np.argmax(snr[ix])]
            return {"snr": float(snr[i]), "offset_h": float((c[i] - center) * 24)}
        return {"anchor_width_h": anchor_effective_d * 24, "comparison_width_h": comparison_d * 24,
                "aligned": peak(aligned), "nearby": peak(nearby)}
'''
def method(src):
 root=ast.parse(src)
 c=next(n for n in root.body if isinstance(n,ast.ClassDef) and n.name=='Prod')
 found=[n for n in c.body if isinstance(n,ast.FunctionDef) and n.name=='snr_timed_evidence']
 assert len(found)==1,'missing evidence API, so same-time and nearby cannot be separated'
 ns={'np':np};exec(compile(ast.Module(body=found,type_ignores=[]),'stage2_search.py','exec'),ns)
 return ns['snr_timed_evidence']
def test(src):
 f=method(src)
 class Prod:
  bd=.25/24
  def __init__(self,cs,vals):self.cs=np.asarray(cs)/24;self.ss=np.asarray(vals,float)
  def scores(self,d):return self.cs,self.ss,None
 z=f(Prod([0,2],[.5,5]),0,.75,.75/24)
 assert z['nearby']['offset_h']==2 and z['nearby']['snr']==5 and z['aligned']['snr']==.5
 z=f(Prod([2],[.5]),0,.75,.75/24)
 assert z['nearby']['snr']==.5 and z['aligned'] is None
 z=f(Prod([0,2],[5,5]),0,.75,.75/24)
 assert z['nearby']['snr']==5 and z['aligned']['snr']==5
 z=f(Prod([0],[5]),0,.75,.05/24)
 assert z['aligned'] is None and z['nearby']['snr']==5 # resolution mismatch: 'unresolved', not disagreement
 assert f(Prod([0],[np.inf]),0,.75,.75/24)['aligned'] is None
 try:f(Prod([0],[5]),0,.75,0)
 except ValueError:pass
 else:raise AssertionError('invalid anchor width accepted')
def main():
 s=P.read_text(encoding='utf-8-sig')
 needle='    def snr_near_any(self, center):'
 assert s.count(needle)==1
 t=s.replace(needle,METHOD+'\n'+needle)
 try:test(s)
 except AssertionError as e:
  assert 'missing evidence API' in str(e);print('Expected test failure on frozen baseline:',str(e))
 else:raise AssertionError('baseline unexpectedly passed')
 test(t);print('Patched in-memory source passes six checks; frozen files unchanged')
 p='pipeline/stage2_search.py'
 patch=''.join(difflib.unified_diff(s.splitlines(keepends=True),t.splitlines(keepends=True),'a/'+p,'b/'+p))
 if not patch:raise RuntimeError('empty patch')
 with (W/'c8-timed-evidence-shadow.patch').open('x',encoding='utf8') as f:f.write(patch)
if __name__=='__main__':main()

