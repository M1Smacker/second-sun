"""Inventory raw archived detector crossings, before any random draw.

No tier decisions or deck construction. All identity exclusions precede event
reads. Counts are an upper bound until causal and picture checks qualify them.
"""
from collections import Counter,defaultdict
import importlib,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
G=importlib.import_module('046b_sources')
ROOT,OUT=G.ROOT,G.OUT

def main():
    eligible,receipt=G.guard()
    hosts={int(h['tic']):h for h in G.read(ROOT/'data/astra/045/hosts.json')}
    counts=Counter(); bybin=defaultdict(Counter); star_caps=defaultdict(Counter)
    candidates=[]
    for camp in ('g2','g3'):
        source=ROOT/f'data/stage3_{camp}/r1dev_{camp}_seen_bcd29c7aabb0'
        background=defaultdict(list)
        for kind in ('groups','groups_sap'):
            for p in sorted((source/kind).glob('*.json')):
                star,sector=map(int,p.stem.split('_'))
                if star not in eligible: continue
                group=G.read(p)
                if (int(group['tic']),int(group['sector']))!=(star,sector):
                    raise PermissionError('Background identity mismatch')
                background[star,sector].extend(group['events'])
                for i,e in enumerate(group['events']):
                    if e['kind']=='flip' and e['snr']>=7:
                        candidates.append(dict(truth='B',campaign=camp,star=star,
                            sector=sector,group=kind,event_index=i,source=p.relative_to(ROOT).as_posix()))
                        counts['B']+=1; bybin[sum(float(hosts[star]['period']) >= edge for edge in (10,14,20,27.4))]['B']+=1; star_caps['B'][star]+=1
        records=G.read(ROOT/f'data/astra/033/records/choosing-{camp}.json')
        for r in records:
            star=r['star']
            if star not in eligible or not r['observed']: continue
            folder=Path(r['_archive_folder']).name
            if not re.fullmatch('[A-Za-z0-9_-]+',folder): raise PermissionError('Archive escape')
            for sector in r['changed']:
                for kind in ('groups','groups_sap'):
                    p=ROOT/f'data/astra/006/{folder}/trial-{r["trial"]}/-1/{kind}/{star}_{sector}.json'
                    if not p.is_file(): continue
                    group=G.read(p)
                    if (int(group['tic']),int(group['sector']))!=(star,sector):
                        raise PermissionError('Injection identity mismatch')
                    for i,e in enumerate(group['events']):
                        if e['kind']!='flip' or e['snr']<7: continue
                        matches=[j for j,(c,d) in enumerate(r['observed']) if abs(e['center']-c)<=d/2]
                        if not matches: continue
                        # A pre-existing detector crossing is never credited to a plant.
                        if any(old['kind']=='flip' and old['product']==e['product'] and old['snr']>=7
                            and abs(old['center']-e['center'])<=.1+max(old['dur_h'],e['dur_h'])/48
                            for old in background[star,sector]):
                            counts['preexisting_refused']+=1; continue
                        candidates.append(dict(truth='A',campaign=camp,star=star,
                            sector=sector,group=kind,event_index=i,source=p.relative_to(ROOT).as_posix(),
                            trial=r['trial'],truth_crossings=matches,plant=r))
                        counts['A']+=1; bybin[sum(float(hosts[star]['period']) >= edge for edge in (10,14,20,27.4))]['A']+=1; star_caps['A'][star]+=1
    receipt.update(status='UNQUALIFIED SOURCE INVENTORY, NOT A DRAW',counts=dict(counts),
        period_bins={str(k):dict(v) for k,v in sorted(bybin.items())},
        cap3_upper_bound={k:sum(min(3,v) for v in by.values()) for k,by in star_caps.items()},
        distinct_hosts={k:len(v) for k,v in star_caps.items()},
        excludes_t174_training=True,all_tiers=True)
    (OUT/'candidate-inventory.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    (OUT/'unqualified-candidates.json').write_text(json.dumps(candidates)+'\n',encoding='utf-8')
    print(json.dumps(receipt,indent=2))
if __name__=='__main__': main()
