"""Counts-only final integrity audit, independent of the assembler. No scores."""
from pathlib import Path
from collections import Counter
import hashlib,importlib,json,sys
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'data/astra/046c'
sys.path.insert(0,str(Path(__file__).resolve().parent))
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def encoded(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def audit():
    G=importlib.import_module('046c_sources'); eligible,receipt=G.guard()
    draw=read(ROOT/'research/astra/t194/DRAW-046c.json'); key=read(OUT/'key.json')
    kept=read(OUT/'petrova-kept.json'); answers=read(OUT/'practice-answers.json')['answers']
    counts={};stars={};codes=set();hosts=Counter()
    for part,n in (('practice',50),('scored',300)):
        rows=key[part]; deck=read(OUT/f'deck-{part}.json'); items=deck['items']
        assert len(items)==len(rows)==n*2
        assert Counter(x['truth'] for x in rows)==dict(A=n,B=n)
        stars[part]={int(x['star']) for x in rows}; assert stars[part]<=eligible
        assert {x['id'] for x in items}=={x['id'] for x in rows}
        assert not codes & {x['id'] for x in rows};codes.update(x['id'] for x in rows)
        hosts.update(x['star'] for x in rows)
        for item in items:
            assert set(item)=={'id','p1','p2','ecl','tc','box_h','t_lo','t_hi','sigma','phase','wp','ws','binary_period'}
            assert hashlib.sha256(encoded(item)).hexdigest()==draw['item_sha256'][item['id']]
            assert 0<=item['tc']<=28 and item['binary_period']>0
            assert len(item['p1'])==672 and len(item['p2'])>=480
            assert all(v is None or type(v) is int for v in item['p1']+item['p2'])
        strata={field:{v:dict(Counter(x['truth'] for x in rows if x[field]==v))
            for v in sorted({x[field] for x in rows})} for field in ('period_bin','brightness','product','era')}
        assert strata==draw['strata'][part]
        assert set(strata['period_bin'])==set(map(str,range(5)))
        counts[part]=dict(items=len(items),hosts=len(stars[part]),strata=strata)
    assert not stars['practice']&stars['scored'];assert max(hosts.values())<=3
    assert set(kept)=={x['id'] for x in key['scored']}
    assert all(type(v) is bool for v in kept.values())
    assert set(answers)=={x['id'] for x in key['practice']}
    assert all(answers[x['id']]==('planet' if x['truth']=='A' else 'fake') for x in key['practice'])
    for name,h in draw['private_sha256'].items():assert sha(OUT/name)==h
    for camp,h in draw['qualified_sha256'].items():assert sha(OUT/f'qualified-{camp}.json')==h
    for name,h in draw['source_sha256'].items():assert sha(ROOT/'research/astra/scripts'/name)==h
    assert sha(OUT/'qualified-g2.json')==sha(ROOT/'data/astra/046b/qualified-g2.json')
    exclusion=read(OUT/'sky-identity-exclusions.json'); assert len(exclusion['files'])==2
    assert sha(OUT/'sky-identity-exclusions.json')==draw['sky_identity_exclusions']['receipt_sha256']
    assert sha(OUT/'qualified-g2.json')==draw['preserved_g2_sha256']
    excluded_visits={(int(v['tic']),v['sector']) for v in exclusion['files']}
    for part in ('practice','scored'):
        for row in key[part]:
            c=row['candidate']
            assert not ((c['star'],c['sector']) in excluded_visits and row['product'].split('_')[0]=='QLP')
    result=dict(status='PASS',producer_audit=True,independent_review=False,
        counts=counts,forbidden_hosts=0,overlap_hosts=0,max_items_per_host=max(hosts.values()),
        excluded_files=2,K_package_listed_files=2,draw_sha256=sha(ROOT/'research/astra/t194/DRAW-046c.json'),
        g2_preserved=True,scoring_performed=False)
    (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':audit()
