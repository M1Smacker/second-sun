"""Free 02 frozen timestamp-only screening, not a planet recovery test."""
import hashlib, json, os, runpy, sys, re
from pathlib import Path
import numpy as np
from astropy.io import fits
from lightkurve.utils import TessQualityFlags
W=Path(__file__).resolve().parent
z=runpy.run_path(str(W/'catalogue_inventory.py'))
R=z['R']; rows=z['rows']; allowed=z['guarded']; rr=z['rr']; x=z['x']; unit=z['unit']; by=z['by']
sys.path.insert(0,str(R/'pipeline'))
import petrova_mask as pm
bins=[(0,13),(13,22),(22,35),(35,65),(65,1e4)]
ratios=[4,5.6,7,8,10]
selections={}; candidates={}
for lo,hi in bins:
    q=[i for i,s in by.items() if len(s)>=4 and lo<=float(rr[i]['p_bin_d'])<hi]
    q.sort(key=lambda i:hashlib.sha256(f'free02-time-v1|{i}'.encode()).digest())
    selections[str(lo)]=q[:16]; candidates[str(lo)]=len(q)
sel={i for q in selections.values() for i in q}
table={}
for g in ('g2','g3'):
    for m in rows(f'data/{g}/manifest.csv'):
        i=int(m['tic'])
        if i not in sel or rr[i]['list']!=g or m['author'] not in ('SPOC','TESS-SPOC'):continue
        f=m['file']; re_m=re.search(r'[-_]s(\d{4})(?:[-_])',f)
        if not re_m or f'{i:016d}' not in f or f!=''+Path(f).name:continue
        s=int(re_m[1]); p=R/'data'/g/str(i)/f
        if str(p)!=m['path']:continue
        a=(m['author']!='SPOC',f,p,int(m['bytes']))
        if (i,s) not in table or a[:2]<table[i,s][:2]:table[i,s]=a
lock={'selections':selections,'candidates_at_least_4_manifest_sectors':candidates,'ratios':ratios,'phase_points':256,'duration_h':8,'coverage_fraction':.8,'min_fraction_in_each_half':.7,'quality_mask':int(TessQualityFlags.HARD_BITMASK),'time_shifts_h':[0,-12,12], 'files':[{ 'tic':i,'sector':s,'path':str(v[2]),'bytes':v[3]} for (i,s),v in sorted(table.items())], 'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with (W/'time-geometry-lock-private.json').open('x',encoding='utf8') as fo:json.dump(lock,fo)
cat={g:pm.load_catalogue(g,R/'targets'/f'{g}_chain_targets.csv') for g in ('g2','g3')}
def read(i,s,p,nb):
    assert i in allowed and p.parent==R/'data'/rr[i]['list']/str(i)
    for q in [p,*p.parents]:
        if q==Path(q.anchor):continue
        assert q.exists() and not getattr(q.lstat(),'st_file_attributes',0)&0x400
    assert p.stat().st_nlink==1 and p.stat().st_size==nb
    with fits.open(p,mode='readonly',memmap=True) as h:
        a,b=h[0].header,h[1].header
        get=lambda k,d=None:a.get(k,b.get(k,d))
        assert int(get('TICID',-1))==i and int(get('SECTOR',-1))==s
        assert int(b.get('BJDREFI',a.get('BJDREFI',-1)))==2457000 and str(b.get('TIMESYS',a.get('TIMESYS',''))).upper()=='TDB'
        pt=unit({'ra_deg':get('RA_OBJ'),'dec_deg':get('DEC_OBJ')})
        dot=sum(t*u for t,u in zip(unit(x[i]),pt))
        assert dot>=np.cos(np.deg2rad(2/3600))
        data=h[1].data
        t=np.asarray(data['TIME'],float); quality=np.asarray(data['QUALITY']).astype(np.int64)
        f=np.isfinite(t); t=t[f]; quality=quality[f]
        assert len(t)>15 and np.all(np.diff(t)>0)
        cad=np.median(np.diff(t))
        assert 0<cad<1/36
        clean=(quality&TessQualityFlags.HARD_BITMASK)==0
        c=cat[rr[i]['list']].get(i)
        valid=c is not None and np.isfinite([c['P'],c['T0'],c['wp']]).all() and c['wp']>0
        return (t,t[clean],t[clean&~pm.windows(t,c)[0]] if valid else None),cad
def count(cent,t,cad):
    h=4/24
    a,b,c=np.searchsorted(t,cent-h),np.searchsorted(t,cent),np.searchsorted(t,cent+h)
    return (c-a>=.8*2*h/cad)&(b-a>=.7*h/cad)&(c-b>=.7*h/cad)
def score(i,data):
    start=min(a[0][0][0] for a in data); end=max(a[0][0][-1] for a in data); P=float(rr[i]['p_bin_d'])
    output={}
    for ratio in ratios:
        pp=P*ratio; times=start+pp*((np.arange(256)[:,None]+.5)/256+np.arange(-1,int((end-start)/pp)+2)[None,:])
        body={}
        for shift in (0,-.5,.5):
            cen=times+shift
            k=np.zeros((3,*cen.shape),dtype=bool)
            for ts,cad in data:
                for j,t in enumerate(ts):
                    if t is not None:k[j]|=count(cen,t,cad)
            body[str(shift)]=[[int((j.sum(axis=1)>=u).sum()) for u in (1,2,3)] for j in k]
        output[str(ratio)]=body
    return output
fail=0; total=0; result=[]
with (W/'time-geometry-private.jsonl').open('x',encoding='utf8') as fo:
    for b,ids in selections.items():
        for i in ids:
            visits=[]; unmasked=True; missing=0
            for (k,s),v in table.items():
                if i!=k:continue
                total+=1
                try:
                    a=read(i,s,v[2],v[3]); visits.append(a); unmasked &= a[0][2] is not None
                except (OSError,ValueError,TypeError,AssertionError,KeyError):
                    fail+=1; missing+=1
            d={'tic':i,'bin':b,'valid_visits':len(visits),'invalid_visits':missing,'catalogue_mask_assessed':bool(unmasked and visits),'scores':score(i,visits) if len(visits)>=2 else {}}
            result.append(d); fo.write(json.dumps(d)+'\n'); fo.flush()
summary={'selected':len(sel),'file_attempts':total,'file_failures':fail,'hosts_assessed':sum(bool(a['scores']) for a in result),'by_bin':{}}
for b in selections:
    q=[a for a in result if a['bin']==b and a['scores']]
    summary['by_bin'][b]={'eligible':candidates[b],'assessed':len(q),'masked_assessed':sum(a['catalogue_mask_assessed'] for a in q),'ratios':{}}
    for ratio in map(str,ratios):
        summary['by_bin'][b]['ratios'][ratio]={}
        for arm,name in enumerate(('raw','quality','catalogue_mask')):
            y=[a['scores'][ratio]['0'][arm] for a in q if arm!=2 or a['catalogue_mask_assessed']]
            summary['by_bin'][b]['ratios'][ratio][name]={'hosts':len(y),'host_phase_counts_ge_1_2_3':np.sum(y,axis=0).tolist() if y else [],'phase_denominator':256*len(y),'hosts_ge_two_in_at_least_10_percent_phases':sum(a[1]>=26 for a in y)}
(W/'time-geometry-aggregate.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in summary.items() if k!='by_bin'}))

