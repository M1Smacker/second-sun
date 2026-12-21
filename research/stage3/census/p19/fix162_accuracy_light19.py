"""ON THE 1.9 LIGHT (FIX 160), main period only. Is FIX 162 more accurate? (Claude, 21 Dec 2026). For every Census 2 star with events: light period and second period from the 1.8 and 1.9
checkers on the same 1.8 light, beside the eclipse clock's period. Usage: fix162_accuracy.py <batch>; one CSV line per star:
batch, tic, clock P, P 1.8, P 1.9, second P 1.8, second P 1.9. The clock is an independent measure but can itself be wrong."""
import os, sys, glob, json, pathlib, importlib.util
k=int(sys.argv[1]); os.environ['SS_SET']=f'c_census{k}'; os.environ['VESPER_OPTS']='c6,p1'
ROOT=pathlib.Path(r'D:\second-sun'); PIN=ROOT/'research/stage3/census_runner'; sys.path.insert(0,str(PIN/'pinned_p18'))
def mod(d):
    s=importlib.util.spec_from_file_location('pc_'+d,str(PIN/d/'periodcheck_l18.py')); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
M={'18':mod('pinned_p18'),'19':mod('pinned_p19')}; assert hasattr(M['19'],'_alias_pick') and not hasattr(M['18'],'_alias_pick')
import stage2_search as S
s19=importlib.util.spec_from_file_location('s2p19',str(PIN/'pinned_p19/stage2_search.py')); S19=importlib.util.module_from_spec(s19); s19.loader.exec_module(S19)
tics=sorted({int(e['tic']) for f in glob.glob(str(ROOT/f'data/census/p19cmp/groups18_b{k}/*.json')) for e in json.load(open(f))['events']})
for tic in tics:
    d=ROOT/f'data/census/b{k}/lc/{tic}'; d=d if d.exists() else ROOT/f'data/census/lc/{tic}'
    L=S19.star_light([str(d/'x.fits')])
    if L is None: continue
    t,y=L; r={}
    for v in ('18','19'):
        sys.modules['periodcheck_l18']=M[v]; S._LP.clear(); S._SP.clear()
        a=S.light_periods(tic,t,y); b=[]; r[v]=(a[0] if a else float('nan'), b[0] if b else float('nan'))
    c=list(S.clock_periods(tic)); print(f"{k},{tic},{c[0] if c else float('nan')},{r['18'][0]},{r['19'][0]},{r['18'][1]},{r['19'][1]}",flush=True)
