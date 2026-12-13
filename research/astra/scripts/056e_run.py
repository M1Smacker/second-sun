"""One-shot scoped-stock/047 benchmark. Use -I -B; see 056-README.md.

This is NOT the official Tier-1/P pipeline. It vets the pinned scoped detector
with fixed support, shape, gap, dump, eclipse and repeat tests. All engine
forecasts are written before held flux is opened. No score-time orbit refit.
"""
import argparse
from collections import Counter, defaultdict
import ctypes
from datetime import datetime, timezone, timedelta
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
OUT=ROOT/'data/astra/056/e'
CODE=HERE/'056e_engine'
DON=Path('D:/second-sun-donnie/work/047')
SIGNS=('native','flipped')
sys.path.insert(0,str(HERE))
G=importlib.import_module('056_grader')


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    temp=p.with_suffix('.pending')
    temp.write_text(json.dumps(obj,sort_keys=True,allow_nan=False),encoding='utf-8')
    temp.replace(p)


def new(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        json.dump(obj,f,sort_keys=True,allow_nan=False)


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


class Memory(ctypes.Structure):
    _fields_=[('length',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(x,ctypes.c_uint64) for x in
        ('total','available','page','page_avail','addr','addr_avail','extended')]


def free_gib():
    m=Memory();m.length=ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise RuntimeError('RAM measurement failed')
    return m.available/1024**3


def guard(scope):
    assert sys.flags.isolated and sys.dont_write_bytecode
    assert OUT.resolve()==(ROOT/'data').resolve()/'astra/056/e'
    os.environ.update(NUMBA_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
          NUMBA_CACHE_DIR=str(OUT/'numba-cache'),MPLCONFIGDIR=str(OUT/'mpl'),
          TEMP=str(OUT/'tmp'),TMP=str(OUT/'tmp'))
    for n in ('tmp','mpl','numba-cache'):
        (OUT/n).mkdir(exist_ok=True)
    import tempfile
    tempfile.tempdir=str(OUT/'tmp')
    from ctypes import wintypes
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    kernel.SetPriorityClass.argtypes=(wintypes.HANDLE,wintypes.DWORD)
    kernel.SetPriorityClass.restype=wintypes.BOOL
    h=kernel.GetCurrentProcess()
    if not kernel.SetPriorityClass(h,0x00004000):
        raise RuntimeError('BELOW_NORMAL could not be set')
    allowed=set()
    allowed.add((ROOT/'data'/'clocks'/'clocks_all_v1.csv').resolve())
    data=(ROOT/'data').resolve()
    for t,v in scope.items():
        allowed.add((DON/'meta047'/f'{t}.npz').resolve())
        for r in v['plan']['early']+v['plan']['held']:
            allowed.add(Path(r['path']).resolve())
    def write_ok(p):
        p=Path(os.path.abspath(os.fsdecode(p)))
        if not p.resolve().is_relative_to(OUT.resolve()):
            raise PermissionError('056 write guard refused an output')
    def audit(event,args):
        if event=='open' and not isinstance(args[0],int):
            p,mode,flags=args
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
                write_ok(p)
            else:
                p=Path(os.path.abspath(os.fsdecode(p)))
                resolved=p.resolve()
                if resolved.is_relative_to(data) and resolved not in allowed and not resolved.is_relative_to(OUT.resolve()):
                    raise PermissionError('056 input outside exact declared roster')
                if (p.is_relative_to(Path('D:/second-sun')) and not resolved.is_relative_to(data)
                        and not p.is_relative_to(Path(sys.prefix))):
                    raise PermissionError('Claude checkout input forbidden')
        elif event in ('os.mkdir','os.remove','os.rmdir','os.chmod','os.utime'):
            write_ok(args[0])
        elif event=='os.rename':
            write_ok(args[0]);write_ok(args[1])
        elif event in ('subprocess.Popen','os.system','socket.connect','os.symlink','os.link'):
            raise PermissionError('056 external operation forbidden')
    sys.addaudithook(audit)
    for p,flags in ((ROOT/'RESUME.md',os.O_WRONLY),(ROOT/'data/g1/refused.fits',os.O_RDONLY)):
        try:
            sys.audit('open',str(p),None,flags)
        except PermissionError:
            pass
        else:
            raise AssertionError('Guard mutation escaped')


def load_engine():
    pins=read(OUT/'source-pins.json')
    for n,p in pins.items():
        if sha(CODE/n)!=p['copy_sha256']:
            raise RuntimeError('Engine copy changed')
    sys.path.insert(0,str(CODE))
    S=importlib.import_module('scoped_stock_047')
    S.load_pinned({n:pins[n+'.py']['copy_sha256'] for n in S.WRAPPERS})
    S.FROZEN['petrova_mask'].ROOT=ROOT
    T=importlib.import_module('two_dip_047')
    return S,T


def timing(t,plan):
    import numpy as np
    ans={}
    with np.load(DON/'meta047'/f'{t}.npz',allow_pickle=False) as z:
        for r in plan['early']+plan['held']:
            j=r['index'];tm=z[f't{j}'];q=z[f'q{j}'];good=z[f'k{j}']
            if hashlib.sha256(tm.tobytes()+q.tobytes()).hexdigest()!=r['selected_column_sha']:
                raise PermissionError('Timing receipt changed')
            ans[r['sector']]=(tm,good,q)
    return ans


def choose_truth(t,host,plan,meta):
    """Independent circular x-position roots, same period/q ranges as 047B.

    Selection is timing-only. No detector arrays or planet truths from 047.
    Noise moves the measured times; 047B has no added timestamp jitter.
    """
    import numpy as np
    from scipy.optimize import brentq
    seed=int(hashlib.sha256(('056-plants-v1:'+t).encode()).hexdigest()[:16],16)
    rng=np.random.default_rng(seed)
    pb=host['pb'];clock=host['clock']
    if not clock:
        return dict(events=[],reason='no clock',seed=seed)
    # Match 047B's binary phase convention, primary foreground geometry.
    b0=clock['T0']-pb/4
    first=min(float(x[0][0]) for x in meta.values())
    last=max(float(x[0][-1]) for x in meta.values())
    for draw in range(64):
        q=float(rng.uniform(.37,.97));ratio=float(rng.uniform(4.2,7.7));pp=pb*ratio
        epoch=first+pp*rng.uniform(0,1)
        def gap(x):
            return ratio**(2/3)*np.cos(2*np.pi*(x-epoch)/pp)+q/(1+q)*np.cos(2*np.pi*(x-b0)/pb)
        possible=[]
        for r in plan['early']+plan['held']:
            tm,good,_=meta[r['sector']]
            grid=np.arange(float(tm[0]),float(tm[-1])+pb/128,pb/128)
            gg=gap(grid)
            for i in np.flatnonzero(gg[:-1]*gg[1:]<0):
                center=float(brentq(gap,grid[i],grid[i+1]))
                zp=ratio**(2/3)*math.sin(2*math.pi*(center-epoch)/pp)
                zs=-q/(1+q)*math.sin(2*math.pi*(center-b0)/pb)
                if zp<=zs:
                    continue
                dur=float(rng.uniform(3,24));half=dur/48
                k=(tm>=center-half)&(tm<=center+half)&good
                if k.sum()*r['step'] < .8*dur/24:
                    continue
                possible.append(dict(sector=r['sector'],center=center,width_h=dur,target_snr=float(rng.uniform(3,7))))
        early=[e for e in possible if e['sector'] in {r['sector'] for r in plan['early']}]
        held=[e for e in possible if e['sector'] in {r['sector'] for r in plan['held']}]
        n=int(rng.integers(2,5))
        selected=early[:2]+held[:max(0,n-2)]
        if len(selected)<n:
            selected=(early+held)[:n]
        if len(selected)>=2:
            selected=sorted(selected,key=lambda e:e['center'])
            for j,e in enumerate(selected):
                e['key']=str(j)
            return dict(events=selected,period=pp,q=q,epoch=epoch,draw=draw,seed=seed,reason=None,
                        nominal_jitter='047B: geometry plus flux noise, no artificial timing offset')
    return dict(events=[],reason='no pair with raw timing support in 64 geometry draws',seed=seed)


def easy_truth(entry,meta):
    """Choose a single easy center by raw timing and catalogue alone."""
    import numpy as np
    host,plan=entry['host'],entry['plan'];clock=host['clock']
    for r in plan['early']:
        tm,good,q=meta[r['sector']]
        goodt=tm[good]
        if len(goodt)<2:
            continue
        edges=np.r_[goodt[0],goodt[-1],goodt[:-1][np.diff(goodt)>.25],goodt[1:][np.diff(goodt)>.25]]
        dumps=tm[(q.astype('int64')&32)>0]
        for center in np.linspace(float(goodt[0])+2,float(goodt[-1])-2,101):
            if goodt[-1]-goodt[0]<4 or np.min(abs(edges-center))<1.:
                continue
            if np.any(abs(dumps-center)<1.):
                continue
            if r['windows'] and not any(a+1.<center<b-1. for a,b in r['windows']):
                continue
            if clock:
                unsafe=False
                for phase,width in ((0.,clock.get('wp')),(clock.get('phase'),clock.get('ws'))):
                    if phase is not None and width:
                        delta=abs(((center-clock['T0'])/clock['P']-phase+.5)%1-.5)*clock['P']
                        unsafe |= delta<.3125+1.5*width/2
                if unsafe:
                    continue
            return dict(events=[dict(key='easy',sector=r['sector'],center=float(center),width_h=3.,target_snr=20.)],
                        reason=None,selection='raw timing and catalogue only, no injected scores')
    return dict(events=[],reason='no timing-safe easy center')


def vet(event,box,clock,meta):
    import numpy as np
    if box is None or event['depth']<=0 or event['depth']>300000:
        return False
    c=event['center'];d=event['dur_h']/24
    bt,bf=box['binned'],box['residual'];bd=box['cadence'];med=float(np.nanmedian(bf))
    half=d/2;w=max(d,.25)
    for lo,hi in ((c-half-w,c-half),(c+half,c+half+w)):
        k=(bt>=lo)&(bt<hi)&np.isfinite(bf)
        if k.sum()*bd/(hi-lo)<.5 or not k.any():
            return False
        if abs((float(np.mean(bf[k]))-med)/(event['depth']*1e-6))>.5:
            return False
    tm,good,q=meta
    goodt=tm[good]
    if not len(goodt):
        return False
    edges=np.r_[goodt[0],goodt[-1],goodt[:-1][np.diff(goodt)>.25],goodt[1:][np.diff(goodt)>.25]]
    if np.min(abs(edges-c))<.5:
        return False
    dumps=tm[(q.astype('int64')&32)>0]
    if np.any((dumps-c>-.25)&(dumps-c<.5)):
        return False
    if clock:
        for phase,width in ((0.,clock.get('wp')),(clock.get('phase'),clock.get('ws'))):
            if phase is None or not width:
                continue
            delta=abs(((c-clock['T0'])/clock['P']-phase+.5)%1-.5)*clock['P']
            if delta<d/2+1.5*width/2:
                return False
    return True


def normalized_clock_union(S,raw,clock,periods,sap_window,clock_v1):
    prepared=S.normalized(raw,clock,periods,sap_window)
    if prepared is None or clock_v1 is None: return prepared
    PM=S.FROZEN['petrova_mask']
    clock_v1={k:(float('nan') if v is None else v) for k,v in clock_v1.items()}
    times,flux=prepared
    inside,_=PM.windows(times,clock_v1)
    keep=~inside
    if int(keep.sum())<200: return None
    return times[keep],flux[keep]

def process(t,entry,variant,truth,S,T,control_scales=None):
    import numpy as np
    import pandas as pd
    from astropy.io import fits
    host,plan=entry['host'],entry['plan']
    meta=timing(t,plan)
    folder=OUT/'runs'/entry['panel']/t/variant
    folder.mkdir(parents=True,exist_ok=False)
    # Amplitudes derived once from unplanted control box scatter, never chosen
    # using injected scores. The raw flux is reloaded, then changed BEFORE prep.
    modifications=[]
    if variant!='control':
        for e in truth['events']:
            sigma=control_scales.get(str(e['sector']),{}).get(str(min(S.DURS,key=lambda d:abs(d-e['width_h']))))
            modifications.append({**e,'amplitude':e['target_snr']*sigma*1e-6 if sigma else 0.})
    new(folder/'truth.json',dict(events=modifications,geometry=truth))
    raw_hashes=[];scales={};early={s:[] for s in SIGNS};stock={s:[] for s in SIGNS}
    expected_raw={}
    if variant!='control':
        previous=read(folder.parent/'control/result.json')
        expected_raw={v['sector']:v['sha256'] for v in previous['raw_sha256']}
    realized=[]
    all_vets={s:{} for s in SIGNS};held_boxes={s:{} for s in SIGNS};forecasts=None
    held_meta={r['sector']:(meta[r['sector']][0],meta[r['sector']][1]) for r in plan['held']}
    def key(e):
        return f"{e['sector']}:{e['center']:.12f}:{e['dur_h']}"
    for phase in ('early','held'):
        if phase=='held':
            forecasts={s:T.propose(host,plan,list(early[s]),held_meta) for s in SIGNS}
            new(folder/'forecast.json',forecasts)
        for rec in plan[phase]:
            if free_gib()<3.:
                raise RuntimeError('RAM below 3 GiB at file boundary')
            path=Path(rec['path'])
            if path.stat().st_size != rec['bytes']:
                raise PermissionError('File size changed')
            # Header identity is checked before the stock brightness reader.
            with fits.open(path,memmap=True) as f:
                header=f[1].header;primary=f[0].header
                card=lambda n:header.get(n,primary.get(n))
                if int(card('TICID'))!=int(t) or int(card('SECTOR'))!=rec['sector']:
                    raise PermissionError('FITS identity changed')
                a1,a2=map(math.radians,(float(card('RA_OBJ')),host['ra']))
                d1,d2=map(math.radians,(float(card('DEC_OBJ')),host['dec']))
                if not all(math.isfinite(x) for x in (a1,a2,d1,d2)):
                    raise PermissionError('Nonfinite FITS scene position')
                sep=math.degrees(2*math.asin(min(1.,math.sqrt(math.sin((d1-d2)/2)**2+math.cos(d1)*math.cos(d2)*math.sin((a1-a2)/2)**2))))*3600
                if sep>3:
                    raise PermissionError('FITS scene position mismatch')
            raw_sha=sha(path)
            if expected_raw and expected_raw[rec['sector']]!=raw_sha:
                raise PermissionError('Raw file changed between control and plant')
            raw_hashes.append(dict(sector=rec['sector'],sha256=raw_sha))
            tt,ff,filled,info=S.FROZEN['detect_v2'].load(path,info=True)
            if info['sector']!=rec['sector'] or info['product']!=rec['author']:
                raise PermissionError('Product loader disagrees with timing scope')
            if rec['timepixr'] is not None and rec['timepixr']!=.5:
                tt=tt+(.5-rec['timepixr'])*rec['exposure']
            for e in modifications:
                if e['sector']==rec['sector']:
                    sign=-1 if variant in ('plant_native','easy_native') else 1
                    ff[abs(tt-e['center'])<=e['width_h']/48]+=sign*e['amplitude']
            prep=normalized_clock_union(S,(tt,ff),host['clock'],[host['pb']],rec['windows'],entry.get('clock_v1'))
            arms={s:S.measures(*prep,s) if prep is not None else None for s in SIGNS}
            scales[str(rec['sector'])]={str(d):v[3] for d,v in arms['native']['by_duration'].items()} if arms['native'] else {}
            for s,box in arms.items():
                for e in modifications:
                    if e['sector']==rec['sector']:
                        realized.append(dict(key=e['key'],sign=s,
                            measurement=S.fixed_measurement(box,e['center'],e['width_h'])))
                mono=S.anchors(box,rec['sector'],weak=False)
                weak=S.anchors(box,rec['sector'],weak=True)
                for e in mono+weak:
                    all_vets[s][key(e)]=vet(e,box,host['clock'],meta[rec['sector']])
                stock[s]+=mono
                if phase=='early':
                    early[s]+=[e for e in weak if not any(e['lo']<=m['hi'] and m['lo']<=e['hi'] for m in mono)]
                else:
                    held_boxes[s][rec['sector']]=box
    result={}
    for s in SIGNS:
        fc=forecasts[s]
        if fc['failure'] not in (None,'no independently specified binary ephemeris'):
            raise RuntimeError('Engine throughput/period failure, host is not a null')
        scored=T.score(fc['paths'],held_boxes[s])
        # Count orbital hypotheses before grading; do not use planted truth.
        alias=Counter(tuple(key(a) for a in p['anchors']) for p in scored)
        alerts=[]
        def ev(e):
            return G.Event(str(e['sector']),float(e['center']),float(e['dur_h']))
        # Same-sign cross-sector binary-phase veto is applied to the original
        # stock and weak candidates, never mixed with opposite-sign events.
        candidates=stock[s]+early[s]
        repeat=set()
        if candidates and host['clock']:
            df=pd.DataFrame([dict(tic=t,kind=s,sector=e['sector'],center=e['center'],dur_h=e['dur_h'],depth_ppm=e['depth'],
                    p1_P=host['pb'],p1_T0=host['clock']['T0'],p1_off=0.) for e in candidates])
            flags=S.FROZEN['petrova_mask'].veto_events(df)
            repeat={key(e) for e,flag in zip(candidates,flags) if flag}
        for e in stock[s]:
            alerts.append(G.Alert(t,s,'stock',key(e),e['z'],(ev(e),),all_vets[s].get(key(e),False) and key(e) not in repeat))
        # One review item per anchor pair, best scored alias. All admitted
        # hypotheses for that pair are retained in the separate forecast file.
        pairs={}
        for p in scored:
            kk=tuple(key(a) for a in p['anchors'])
            if kk not in pairs or p['score']>pairs[kk]['score']:
                pairs[kk]=p
        for kk,p in pairs.items():
            evidence=[ev(a) for a in p['anchors']]
            for w in p['witnesses']:
                if w['disposition']=='support' and w['witness']:
                    m={**w['witness'],'sector':w['contact']['sector']}
                    box=held_boxes[s].get(m['sector'])
                    if vet(m,box,host['clock'],meta[m['sector']]):
                        evidence.append(ev(m))
            valid=all(all_vets[s].get(key(a),False) and key(a) not in repeat for a in p['anchors'])
            alerts.append(G.Alert(t,s,'stack',p['id'],p['score'],tuple(dict.fromkeys(evidence)),valid,alias[kk]))
        result[s]=[dict(host=a.host,sign=a.sign,lane=a.lane,key=a.key,score=a.score,vetted=a.vetted,aliases=a.aliases,
                         evidence=[dict(visit=e.visit,center=e.center,width_h=e.width_h) for e in a.evidence]) for a in alerts]
    result.update(scales=scales,raw_sha256=raw_hashes,truth=modifications,geometry=truth,realized=realized)
    new(folder/'result.json',result)
    return result


def alerts(result,s):
    return [G.Alert(**{**a,'evidence':tuple(G.Event(**e) for e in a['evidence'])}) for a in result[s] if a['vetted']]


def calibrate(controls):
    n=len(controls);budget=math.floor(3*n/35);policy={}
    for s in SIGNS:
        by={lane:[a.score for r in controls for a in alerts(r,s) if a.lane==lane] for lane in ('stock','stack')}
        normalized=[]
        for r in controls:
            for a in alerts(r,s):
                if by[a.lane]:
                    normalized.append(-math.log(G.lane_tail(a.score,by[a.lane])))
        policy[s]=dict(stock_cut=G.strict_cut(by['stock'],budget) if by['stock'] else 7.,combined_cut=G.strict_cut(normalized,budget),
                       lanes=by,budget=budget,controls=n)
        # JSON cannot serialize infinities: explicit strings preserve no/all.
        for k in ('stock_cut','combined_cut'):
            if not math.isfinite(policy[s][k]):
                policy[s][k]='+inf' if policy[s][k]>0 else '-inf'
    return policy


def select(result,s,policy):
    p=policy[s];aa=alerts(result,s)
    stock=[a for a in aa if a.lane=='stock' and a.score>float(p['stock_cut'])]
    combined=[a for a in aa if p['lanes'][a.lane] and -math.log(G.lane_tail(a.score,p['lanes'][a.lane]))>float(p['combined_cut'])]
    return stock,combined


def main():
    scope_doc=read(OUT/'scope.json');scope=scope_doc['hosts']
    if sha(OUT/'split.json')!=scope_doc['split_sha256']:
        raise RuntimeError('Split changed')
    plan_path=OUT/'plan.json'
    plan=read(plan_path)
    for n,h in plan['sources'].items():
        if sha(HERE/n)!=h:
            raise RuntimeError('Pre-run source pin changed')
    resuming=(OUT/'started.json').exists()
    if resuming:
        previous=read(OUT/'progress.json')
        reason=previous.get('reason','')
        if previous.get('state')!='failed' or not (reason=='AssertionError: ' or reason.startswith('FileNotFoundError:')):
            raise RuntimeError('Existing run is not the authorized pre-light path-guard continuation')
        dev_controls=list((OUT/'runs'/'DEV').glob('*/control/result.json'))
        dev_easy=list((OUT/'runs'/'DEV').glob('*/easy_*/result.json'))
        check_results=list((OUT/'runs'/'CHECK').rglob('result.json'))
        if not ((not dev_controls and not dev_easy and not check_results) or
                (len(dev_controls)==378 and not dev_easy and not check_results)):
            raise RuntimeError('Saved run state is not an exact pre-easy continuation')
        resume_doc=dict(utc=datetime.now(timezone.utc).isoformat(),
                        original_started=read(OUT/'started.json'), previous_failure=previous,
                        prior_plan_sha256=read(OUT/'started.json')['plan_sha256'],
                        continuation_plan_sha256=sha(OUT/'plan.json'),
                        plan_sha256=sha(plan_path), reused_dev_controls=len(dev_controls),
                        saved_easy_results=len(dev_easy), saved_check_results=len(check_results))
        resume_doc['dev_control_manifest_sha256']=hashlib.sha256(''.join(sorted(sha(p) for p in dev_controls)).encode()).hexdigest()
        resume_path=OUT/'resume.json'
        index=2
        while resume_path.exists():
            resume_path=OUT/f'resume-{index}.json'; index+=1
        new(resume_path,resume_doc)
    else:
        new(OUT/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),plan_sha256=sha(plan_path)))
    guard(scope)
    S,T=load_engine()
    progress=dict(state='running',phase='DEV controls',started_utc=datetime.now(timezone.utc).isoformat(),
                  expected_finish_utc=(datetime.now(timezone.utc)+timedelta(hours=3)).isoformat(),
                  estimate='planning estimate from 047 runtime; not measured on this benchmark')
    save(OUT/'progress.json',progress)
    control={};geometry={};policy=None;rows=[]
    for panel in ('DEV','CHECK'):
        panel_hosts=sorted((t for t,v in scope.items() if v['panel']==panel),key=lambda t:hashlib.sha256(t.encode()).digest())
        # All unplanted controls close before plants on each panel. CHECK gets
        # frozen DEV thresholds and is searched once per declared variant.
        for ix,t in enumerate(panel_hosts):
            if free_gib()<3.:
                raise RuntimeError('RAM below 3 GiB before host')
            e=scope[t];meta=timing(t,e['plan'])
            truth_path=OUT/'truth-plans'/f'{t}.json'
            if resuming and truth_path.is_file():
                geometry[t]=read(truth_path)
            else:
                if truth_path.is_file(): geometry[t]=read(truth_path)
                else:
                    geometry[t]=choose_truth(t,e['host'],e['plan'],meta)
                    new(truth_path,geometry[t])
            if panel=='DEV' and ix<6:
                easy_path=OUT/'easy-plans'/f'{t}.json'
                if not easy_path.exists():
                    new(easy_path,easy_truth(e,meta))
            control_path=OUT/'runs'/panel/t/'control'/'result.json'
            if resuming and panel=='DEV' and control_path.is_file():
                control[t]=read(control_path)
            else:
                control[t]=process(t,e,'control',geometry[t],S,T)
            progress.update(phase=f'{panel} controls',completed=ix+1,planned=len(panel_hosts))
            save(OUT/'progress.json',progress)
        if panel=='DEV':
            policy=calibrate([control[t] for t in panel_hosts])
            if (OUT/'calibration.json').is_file():
                if read(OUT/'calibration.json')!=policy:
                    raise RuntimeError('Saved DEV calibration does not reproduce from pinned controls')
            else:
                new(OUT/'calibration.json',policy)
            # Six preselected DEV hosts get independent single, 3-hour easy
            # plants, nominal SNR 20, at the same fixed control-calibrated cuts.
            easy=[]
            for t in panel_hosts[:6]:
                tr=read(OUT/'easy-plans'/f'{t}.json')
                if not tr['events']:
                    easy.append(dict(host=t,error='no timing-supported easy fixture'))
                    continue
                one=tr
                for s in SIGNS:
                    easy_result=OUT/'runs'/'DEV'/t/f'easy_{s}'/'result.json'
                    if resuming and easy_result.is_file():
                        r=read(easy_result)
                    else:
                        r=process(t,scope[t],'easy_'+s,one,S,T,control[t]['scales'])
                    stock,_=select(r,s,policy)
                    truth=[G.Plant(v['key'],G.Event(str(v['sector']),v['center'],v['width_h']),v['amplitude']) for v in r['truth']]
                    credit=G.credit(stock,truth,t,s)
                    actual=max((a.score for a in stock if G.attribute(a,truth)),default=0.)
                    easy.append({**credit,'host':t,'sign':s,'matching_score':actual})
            new(OUT/'easy-checks.json',easy)
            if not easy or not all(r.get('events',0)>0 and r.get('matching_score',0)>=12 for r in easy):
                progress.update(state='unqualified',phase='easy plant sensitivity gate failed; CHECK not opened')
                save(OUT/'progress.json',progress)
                return
        for ix,t in enumerate(panel_hosts):
            e=scope[t]
            for s in SIGNS:
                r=process(t,e,'plant_'+s,geometry[t],S,T,control[t]['scales'])
                stock,combined=select(r,s,policy)
                truth=[G.Plant(v['key'],G.Event(str(v['sector']),v['center'],v['width_h']),v['amplitude']) for v in r['truth']]
                # Zero injection uses exactly the saved control events. It is
                # a bit-identical no-op, with zero-amplitude pseudo-truth.
                zs,zc=select(control[t],s,policy)
                zero=[G.Plant(v.key,v.event,0.) for v in truth]
                assert G.credit(zs,zero,t,s)['events']==G.credit(zc,zero,t,s)['events']==0
                rows.append(dict(host=t,panel=panel,sign=s,plants=len(truth),
                    period_bin=G.bin_label(e['host']['pb'],(5,10,14,20,27.4)),
                    tmag_bin=G.bin_label(e['host']['tmag'],(10,12,14)),
                    product_bin='+'.join(sorted({v['author'] for v in e['plan']['early']+e['plan']['held']})),
                    era_bin='+'.join(sorted({'pre56' if v['sector']<56 else '56to93' if v['sector']<94 else '94plus'
                                               for v in e['plan']['early']+e['plan']['held']})),
                    realized=[dict(key=v['key'],score=v['measurement']['z'] if v['measurement'] else None)
                              for v in r['realized'] if v['sign']==s],
                    stock=G.credit(stock,truth,t,s),combined=G.credit(combined,truth,t,s),zero_credit=0))
            progress.update(phase=f'{panel} plants',completed=ix+1,planned=len(panel_hosts))
            save(OUT/'progress.json',progress)
        new(OUT/f'{panel}-plants.json',rows if panel=='DEV' else [r for r in rows if r['panel']=='CHECK'])
        if panel=='DEV':
            progress.update(phase='CHECK controls, frozen calibration')
            save(OUT/'progress.json',progress)
    summary={}
    for panel in ('DEV','CHECK'):
        summary[panel]={}
        pp={t for t,e in scope.items() if e['panel']==panel}
        for s in SIGNS:
            stock_hosts=set();combined_hosts=set()
            for t in pp:
                ss,cc=select(control[t],s,policy)
                if ss:stock_hosts.add(t)
                if cc:combined_hosts.add(t)
            rr=[r for r in rows if r['panel']==panel and r['sign']==s]
            bins={}
            for col in ('period_bin','tmag_bin','product_bin','era_bin'):
                bins[col]={}
                for label in sorted({r[col] for r in rr}):
                    group=[r for r in rr if r[col]==label]
                    group_hosts={r['host'] for r in group}
                    bins[col][label]=dict(hosts=len(group),plants=sum(r['plants'] for r in group),
                      stock_events=sum(r['stock']['events'] for r in group),combined_events=sum(r['combined']['events'] for r in group),
                      stock_hosts=sum(r['stock']['host'] for r in group),combined_hosts=sum(r['combined']['host'] for r in group),
                      background_stock_hosts=len(stock_hosts&group_hosts),background_combined_hosts=len(combined_hosts&group_hosts),
                      alarm_gate=G.alarm_gate(stock_hosts&group_hosts,combined_hosts&group_hosts,group_hosts,group_hosts))
            summary[panel][s]=dict(gate=G.alarm_gate(stock_hosts,combined_hosts,pp,pp),
                stock_background_hosts=len(stock_hosts),combined_background_hosts=len(combined_hosts),
                hosts=len(rr),plants=sum(r['plants'] for r in rr),stock_events=sum(r['stock']['events'] for r in rr),
                combined_events=sum(r['combined']['events'] for r in rr),stock_hosts=sum(r['stock']['host'] for r in rr),
                combined_hosts=sum(r['combined']['host'] for r in rr),bins=bins)
    new(OUT/'summary.json',summary)
    progress.update(state='complete',phase='DEV and CHECK closed',finished_utc=datetime.now(timezone.utc).isoformat())
    save(OUT/'progress.json',progress)


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        save(OUT/'progress.json',dict(state='failed',reason=type(error).__name__+': '+str(error),
                                     utc=datetime.now(timezone.utc).isoformat()))
        raise
