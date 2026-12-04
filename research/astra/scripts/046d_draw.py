"""T194 random deck assembly. CLI selftest uses made-up items only.

Real assembly requires both complete qualified campaign pools. No scoring.
Claude's later merge, never this invocation, is the test seal.
"""
from collections import Counter,defaultdict
import hashlib,importlib,json,random,secrets,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
G=importlib.import_module('046d_sources')
ROOT,OUT=G.ROOT,G.OUT
STRATA=('period_bin','brightness','product','era')
def raw(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def choose(rows,seed):
    """Random permutations, fixed class quotas, no outcome-based selection."""
    rng=random.Random(seed); practice_stars=set(); result={}
    allocator=importlib.import_module('046c_allocator_proposal')
    for part,target in (('practice',50),('scored',300)):
        order=list(range(len(rows))); rng.shuffle(order)
        items=[(rows[i]['candidate']['star'], rows[i]['candidate']['truth'],
                sha(raw(rows[i]['candidate']))) for i in order]
        by_token={sha(raw(r['candidate'])):r for r in rows}
        selected=allocator.allocate(items,target,excluded=practice_stars)
        chosen=[by_token[token] for _,_,token in selected]
        if part=='practice': practice_stars.update(h for h,_,_ in selected)
        rng.shuffle(chosen); result[part]=chosen
    return result


def package(rows,seed,salt,bootstrap_seed):
    chosen=choose(rows,seed); decks={}; key={}; kept={}; strata={}; item_hashes={}
    fields={'id','p1','p2','ecl','tc','box_h','t_lo','t_hi','sigma','phase','wp','ws','binary_period'}
    for part,selected in chosen.items():
        pictures=[]; key[part]=[]; strata[part]={}
        for r in selected:
            c=r['candidate']; code=sha((salt+sha(raw(c))).encode())[:16]
            picture=dict(r['picture'],id=code)
            if set(picture)!=fields: raise ValueError('Unexpected public picture fields')
            if type(r['kept']) is not bool: raise ValueError('Invalid tier decision')
            pictures.append(picture); item_hashes[code]=sha(raw(picture))
            key[part].append(dict(id=code,star=str(c['star']),truth=c['truth'],candidate=c,
                                  **{k:r[k] for k in STRATA}))
            if part=='scored': kept[code]=r['kept']
        if len({x['id'] for x in pictures})!=len(pictures): raise ValueError('Duplicate item')
        decks[part]=dict(v=1,id='t194-'+part+'-1',kind=part,size=20,items=pictures)
        for field in STRATA:
            table=defaultdict(Counter)
            for r in selected: table[r[field]][r['candidate']['truth']]+=1
            strata[part][field]={k:dict(v) for k,v in sorted(table.items())}
        if set(strata[part]['period_bin'])!=set(map(str,range(5))):
            raise ValueError('Period coverage missing; no redraw or tuning')
    key.update(salt=salt,draw_seed=seed,bootstrap_seed=bootstrap_seed)
    practice=dict(v=1,deck=decks['practice']['id'],answers={r['id']:
        ('planet' if r['truth']=='A' else 'fake') for r in key['practice']})
    return decks,key,kept,practice,dict(seed=seed,bootstrap_seed=bootstrap_seed,
        bootstrap_resamples=10000,bootstrap_cut='recalibrated per whole-star resample',
        stratum_definitions=dict(period_edges_days=[5,10,14,20,27.4],
            brightness_boundary_tmag=12,era_sector_boundaries=[56,94],
            product='exact detector product including SAP suffix'),
        strata=strata,item_sha256=item_hashes)

def assemble():
    eligible,guard=G.guard()
    if (OUT/'key.json').exists() or (OUT/'draw-attempt.json').exists():
        raise RuntimeError('Draw already attempted; never retry with another seed')
    rows=[]
    for camp in ('g2','g3'):
        p=G.read(OUT/f'qualified-{camp}.json')
        if p['status']!='complete' or p['checked']!=p['source_count'] or not p['strict_B']:
            raise RuntimeError('Pool qualification incomplete')
        rows.extend(p['rows'])
    if any(r['candidate']['star'] not in eligible for r in rows): raise PermissionError('Excluded host')
    seed_text='T194 draw 2 2026-12-05 joint allocator'
    seed=int.from_bytes(hashlib.sha256(seed_text.encode('utf-8')).digest()[:8],'big')
    salt=secrets.token_hex(32); boot=secrets.randbits(63)
    # First invocation is durable before selection. Failure requires written
    # protocol review, never a silent new seed.
    (OUT/'draw-attempt.json').write_bytes(raw(dict(seed=seed,seed_text=seed_text,seed_rule='first 8 SHA256 bytes, unsigned big-endian integer',bootstrap_seed=boot)))
    decks,key,kept,answers,draw=package(rows,seed,salt,boot)
    files={'deck-practice.json':decks['practice'],'deck-scored.json':decks['scored'],
           'practice-answers.json':answers,'key.json':key,'petrova-kept.json':kept}
    for name,obj in files.items(): (OUT/name).write_bytes(raw(obj))
    exclusions=G.read(OUT/'sky-identity-exclusions.json')
    if len(exclusions['files'])!=2 or not exclusions['same_for_A_and_B']: raise RuntimeError('Missing exclusion receipt')
    draw.update(seed_text=seed_text,seed_rule='first 8 SHA256 bytes, unsigned big-endian integer',
        allocator='046c_allocator_proposal.allocate, joint integer flow; supplied shuffled order',
        bootstrap_interval='equal-tail percentiles 2.5 and 97.5',
        continuation_decision_sha256=sha((ROOT/'research/astra/decisions/T194-ALLOCATION-CONTINUATION-2026-12-05.md').read_bytes()))
    draw['sky_identity_exclusions']=dict(files=2,hosts=1,stars_removed=0,policy='exact authorized tolerance exclusions; any other failure stops',receipt_sha256=sha((OUT/'sky-identity-exclusions.json').read_bytes()))
    draw['preserved_g2_sha256']=sha((ROOT/'data/astra/046b/qualified-g2.json').read_bytes())
    draw.update(status='READY FOR MERGE SEAL',node='3.1',exclusion_check=guard,
        private_root='data/astra/046d',private_sha256={n:sha(raw(o)) for n,o in files.items()},
        source_sha256={p.name:sha(p.read_bytes()) for p in [*HERE.glob('046d_*.py'),HERE/'046c_allocator_proposal.py']},
        qualified_sha256={c:sha((OUT/f'qualified-{c}.json').read_bytes()) for c in ('g2','g3')})
    dest=ROOT/'research/astra/t194/DRAW-046d.json'; dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(raw(draw)); print('BUILT: 100 practice and 600 scored; NOT SEALED; NOT SCORED')

def selftest():
    rows=[]
    fields=dict(p1=[0],p2=[0],ecl=[],tc=1.,box_h=6.,t_lo=0.,t_hi=2.,sigma=1.,phase=.2,wp=.03,ws=.03,binary_period=15.)
    for star in range(700):
        for n in range(3):
            rows.append(dict(candidate=dict(star=star,truth='A' if star%2 else 'B',n=n),
                picture=dict(fields,id=''),kept=bool(star%3),period_bin=str(star%5),
                brightness='bright' if star%4 else 'faint',product='QLP',era='pre56'))
    a=package(rows,'made-up-seed','made-up-salt',123)
    decks,key,kept,answers,draw=a
    assert len(key['practice'])==100 and len(key['scored'])==600
    assert Counter(r['truth'] for r in key['scored'])==dict(A=300,B=300)
    assert not {r['star'] for r in key['practice']}&{r['star'] for r in key['scored']}
    assert max(Counter(r['star'] for p in ('practice','scored') for r in key[p]).values())<=3
    assert not set(answers['answers'])&set(kept)
    assert a==package(rows,'made-up-seed','made-up-salt',123)
    assert all(sha(raw(x))==draw['item_sha256'][x['id']] for d in decks.values() for x in d['items'])
    try: package(rows[:20],'same','same',1)
    except ValueError: pass
    else: raise AssertionError('Short pool accepted')
    corrupted=[dict(r) for r in rows]
    for r in corrupted: r['picture']=dict(r['picture'],truth='leak')
    try: package(corrupted,'same','same',1)
    except ValueError: pass
    else: raise AssertionError('Truth field accepted')
    print('PASS: 100/600 quotas; cap 3; disjoint stars; practice-only answers; deterministic draw; every item hash; short pool and leaked field refused')
if __name__=='__main__':
    if sys.argv[1:] == ['selftest']: selftest()
    elif sys.argv[1:]==['assemble']: assemble()
    else: raise SystemExit('Use selftest or assemble')
