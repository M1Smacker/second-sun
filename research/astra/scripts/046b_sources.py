"""T194 metadata-only guard and source inventory. No science imports or draw."""
import csv, hashlib, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/046b'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def guard():
    p=ROOT/'research/astra/tools/fence_catalog_check.py'
    spec=importlib.util.spec_from_file_location('fence046b',p)
    import sys
    f=importlib.util.module_from_spec(spec); sys.modules[spec.name]=f; spec.loader.exec_module(f)
    base=p.parent/'fence_catalog'
    def rows(name):
        with (base/name).open(encoding='utf-8-sig') as s:
            return list(csv.DictReader(l for l in s if l.strip() and not l.startswith('#')))
    cohorts=f.load_cohorts((ROOT/'targets/r1_targets.csv').read_bytes())
    metadata=f.load_metadata((base/'r1_crossmatch_2026-12-03.csv').read_bytes())
    a=f.assess(cohorts,metadata,frozenset(int(r['tic']) for r in rows('position_only_2026-12-03.csv')))
    if a.unresolved: raise PermissionError('Unresolved identities')
    q={int(r['design_tic']) for r in rows('scene_quarantine_2026-12-03.csv')}
    clean={i for i,c in cohorts.items() if c=='design'}-a.unsafe_design-q
    assert len(clean)==696
    keypath=ROOT/'data/t174/key.json'
    key=read(keypath)
    excluded={int(r['star']) for part in ('practice','scored') for r in key[part]}
    # Key is used only for exclusion, never copied or printed.
    # Training item codes were deterministically derived from private candidate
    # metadata. Resolve them ONLY to enlarge exclusions, without exposing truth.
    training=read(ROOT/'book/docs/assets/train/train-deck.json')
    wanted={x['id'] for x in training['items']}
    matches={}
    for candidate in read(ROOT/'data/t174/reproduced-2.json'):
        payload='T174-train|2026-12-03|id|'+json.dumps(candidate,sort_keys=True)
        code=hashlib.sha256(payload.encode()).hexdigest()[:16]
        if code in wanted: matches[code]=int(candidate['star'])
    if set(matches)!=wanted:
        raise PermissionError('Training exclusion cannot be established')
    excluded.update(matches.values())
    eligible=clean-excluded
    hosts=read(ROOT/'data/astra/045/hosts.json')
    assert clean=={int(h['tic']) for h in hosts}
    return eligible,dict(clean_hosts=len(clean),t174_deck_and_training_hosts=len(excluded),
        eligible_hosts=len(eligible),unsafe_design=len(a.unsafe_design),
        quarantine_hosts=len(q),t174_key_sha256=digest(keypath))
def main():
    assert ROOT==Path('D:/second-sun-astra4')
    assert OUT.resolve()==(ROOT/'data').resolve()/'astra/046b'
    eligible,result=guard()
    result['source_records']={}
    for c in ('g2','g3'):
        rows=read(ROOT/f'data/astra/033/records/choosing-{c}.json')
        keep=[r for r in rows if r['star'] in eligible and r['observed']]
        result['source_records'][c]=dict(eligible_trials=len(keep),
            eligible_trial_hosts=len({r['star'] for r in keep}),
            record_fields=sorted(keep[0]) if keep else [])
    result['training_deck_exists']=(ROOT/'book/docs/assets/train/train-deck.json').is_file()
    result['draw_performed']=False
    (OUT/'source-inventory.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
