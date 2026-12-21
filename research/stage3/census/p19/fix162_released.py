"""The events FIX 162 stops flagging as binary repeats on Census 2 (Claude, 21 Dec 2026): old and new light period against the clock period, and tier. Prints no conclusions."""
import json, glob, os, sys, re, importlib.util, pathlib, numpy as np
sys.path.insert(0, 'research/stage3/census_runner/pinned_p18'); PIN='research/stage3/census_runner/'
def mod(d):
    s=importlib.util.spec_from_file_location('pc'+d, PIN+d+'/periodcheck_l18.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
P='data/census/p19cmp/'; p=lambda e:e['rep_f'] is not None and e['rep_s'] is not None and e['rep_f']>=.5 and e['rep_s']>=8
rows=[]
for f in sorted(glob.glob(P+'groups162_b*/*.json')):
    k=int(re.search(r'162_b(\d+)',f)[1])
    for m,b in zip(json.load(open(f.replace('groups162_b','groups_b')))['events'],json.load(open(f))['events']):
        if 'rep_f' in m and p(m) and not p(b): rows.append((k,m,b))
os.environ['SS_SET']=f'c_census{rows[0][0]}'; os.environ['VESPER_OPTS']='c6,p1'
import stage2_search as S
A,B=mod('pinned_p18'),mod('pinned_p19'); memo={}
def per(M,t,y):
    m=M.measure(t,y); q=float(m['P']) if m.get('ok',True) and 'P' in m else float('nan'); return M.refine(t,y,q) if q==q and q>0 else q
import pandas as pd
for k,m,b in rows:
    tic=int(m['tic'])
    if tic not in memo:
        d=f'data/census/b{k}/lc/{tic}'; d=d if os.path.isdir(d) else f'data/census/lc/{tic}'
        t,y=S.star_light([str(pathlib.Path(d).resolve()/'x.fits')]); memo[tic]=(per(A,t,y),per(B,t,y))
        g=[x for x in glob.glob(f'data/census/b{k}/**/*.csv',recursive=True) if 'target' in x.lower()] 
    o,n=memo[tic]
    print(k,tic,m['sector'],m['kind'],'snr',round(m['snr'],1),'P old %.4f new %.4f'%(o,n),'rep',round(m['rep_f'],2),round(m['rep_s'],1),'->',b['rep_f'] and round(b['rep_f'],2),b['rep_s'] and round(b['rep_s'],1),flush=True)
