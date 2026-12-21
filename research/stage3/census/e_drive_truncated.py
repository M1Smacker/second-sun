import os
from concurrent.futures import ThreadPoolExecutor
F=[os.path.join(d,f) for d,_,fs in os.walk('E:/second-sun-data') for f in fs if f.endswith('.fits')]
from astropy.io import fits
def h(p):
    try:
        with open(p,'rb') as f: b=f.read(2880)
        if b[:6]!=b'SIMPLE': return p,'first bytes '+repr(b[:24]),os.path.getsize(p)
        with fits.open(p,memmap=True) as x: n=x[-1].fileinfo()['datLoc']+x[-1].fileinfo()['datSpan']
        if n>os.path.getsize(p): return p,'truncated, need %d'%n,os.path.getsize(p)
    except Exception as e: return p,type(e).__name__+' '+str(e)[:90],os.path.getsize(p)
with ThreadPoolExecutor(4) as ex: B=[r for r in ex.map(h,F) if r]
print(len(F),'bad',len(B))
for b in B: print(b)
