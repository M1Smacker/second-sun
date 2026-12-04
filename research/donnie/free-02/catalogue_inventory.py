import csv,collections,math,re
from pathlib import Path
R=Path(r'D:\second-sun')
def rows(p):
    with (R/p).open(encoding='utf-8-sig') as f: return list(csv.DictReader(x for x in f if x.strip() and not x.startswith('#')))
rr={int(x['tic']):x for x in rows('targets/r1_targets.csv')}
x={int(y['tic']):y for y in rows('research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv')}
assert set(rr)==set(x) and len(rr)==2056
A={i for i,y in rr.items() if y['list']=='g1'}
B={i for i,y in rr.items() if y['list'] in ('g2','g3') and y['design_seen']=='0'}
Q={int(y['design_tic']) for y in rows('research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv')}
print('fence catalogue counts',len(A),len(B),len(Q),flush=True); assert (len(A),len(B))==(549,803)
deny=A|B|Q|{1883519478}
allowed={i for i,y in rr.items() if y['list'] in ('g2','g3') and y['design_seen']=='1'}-deny
assert len(allowed)==696
def unit(y):
    a,d=map(math.radians,(float(y['ra_deg']),float(y['dec_deg'])))
    return math.cos(d)*math.cos(a),math.cos(d)*math.sin(a),math.sin(d)
blocked_xyz=[unit(x[i]) for i in deny]
blocked_id={x[i][k] for i in deny for k in ('gaia_dr2','gaia_dr3') if x[i][k].isdigit()}
guarded=set()
for i in allowed:
    p=unit(x[i])
    ids=[x[i][k] for k in ('gaia_dr2','gaia_dr3')]
    if all(k.isdigit() and k not in blocked_id for k in ids) and all(sum(a*b for a,b in zip(p,q))<=math.cos(math.radians(500/3600)) for q in blocked_xyz): guarded.add(i)
by=collections.defaultdict(set); prods=collections.Counter()
for g in ('g2','g3'):
    for row in rows(f'data/{g}/manifest.csv'):
        i=int(row['tic'])
        if i not in guarded or rr[i]['list']!=g or row['author'] not in ('SPOC','TESS-SPOC'):continue
        k=re.search(r'[-_]s(\d{4})(?:[-_])',row['file'])
        if k and f'{i:016d}' in row['file'] and str(R/'data'/g/str(i)/row['file'])==row['path']:
            by[i].add(int(k[1])); prods[row['author']]+=1
print('allowed',len(allowed),'guarded',len(guarded),'manifest hosts',len(by),'product rows',dict(prods),'unique host-sectors',sum(map(len,by.values())))
for lo,hi in [(0,13),(13,22),(22,35),(35,65),(65,10000)]:
    q=[len(by.get(i,())) for i in guarded if lo<=float(rr[i]['p_bin_d'])<hi]
    print(lo,hi,len(q),*[sum(n>=v for n in q) for v in (1,2,4,8,12,25)])

