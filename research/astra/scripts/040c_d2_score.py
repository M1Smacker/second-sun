"""D2 choosing replay scores, legacy/full-context diagnostics, all fixed stacks."""
import importlib
import json
from pathlib import Path
import sys

ROOT=Path('D:/second-sun-astra')
OUT=ROOT/'data/astra/040c'
SCRIPTS=ROOT/'research/astra/scripts'
sys.path.insert(0,str(SCRIPTS))
W=importlib.import_module('040c_score')
RULES=importlib.import_module('040c_rules')


def main(campaign):
    assert campaign in ('g2','g3')
    progress=json.loads((OUT/f'generated-D2-{campaign}/progress-choosing-0.json').read_text(encoding='utf-8'))
    assert progress['status']=='complete'
    print('ROOT:',ROOT,'WRITE:',OUT,'D2 CHOOSING ONLY',campaign,flush=True)
    W.prepare()
    text=(SCRIPTS/'033_planet_score.py').read_text(encoding='utf-8')
    change=W.replace_once
    text=change(text,"assert version in ('B','D2') and phase in ('fresh_new','T156_new')", "assert version == 'D2' and phase == 'choosing'")
    text=change(text,"chosen = json.loads((H.OUT/'chosen.json').read_text(encoding='utf-8'))", "chosen = {'threshold':6.}")
    text=change(text,"background_root = H.OUT/f'generated-{floor:g}-{campaign}'", "background_root = H.OUT.with_name('033')/f'generated-{floor:g}-{campaign}'")
    text=change(text,"json.loads((background_root/'counts.json').read_text(encoding='utf-8'))", "json.loads(D.read(guard,background_root/'counts.json','033'))")
    anchor="group = json.loads(path.read_text(encoding='utf-8'))"
    assert text.count(anchor)==2
    at=text.rindex(anchor)
    text=text[:at]+text[at:].replace(anchor,"group = json.loads(D.read(guard,path,'033'))",1)
    text=change(text,"    def retier(events):", """    import petrova_mask as PM
    RULES.CAT = {k:v for k,v in PM.load_catalogue(campaign,C.TARGETS).items() if k in periods}
    RULES.EPHEM = ephemeris
    RULES.CAP4 = radii
    header_caps = {}
    with (H.ROOT/'targets/host_radii_g2_g3.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['set']==campaign and r['tic'] in guard.seen[campaign] and r['radius_rsun']:
                value=float(r['radius_rsun'])
                if finite(value) and value>0:
                    header_caps[int(r['tic'])]=1e6*min(1.,(.2009/value)**2)

    def retier(events):""")
    text=change(text,"intervals, radii.get(row['tic']), C.tier_of)", "intervals, header_caps.get(row['tic']), C.tier_of)")
    text=change(text,"flags[index] = [four[1] if version == 'D2' else four[0], four[0], four[2], four[3]]", "flags[index] = four")
    text=change(text,"        before = tiers(context[(own & in_sector) | near]) if not strict else None", """        before = tiers(context[(own & in_sector) | near]) if not strict else None
        full_before = tiers(context[own | near]) if not strict else None""")
    text=change(text,"            result[arm] = [bool(hit - pre) for hit, pre in zip(hits, prior)]", """            result[arm] = [bool(hit - pre) for hit, pre in zip(hits, prior)]
            full_prior = passing(full_before,star,arm,observed)
            result[arm+'_full'] = [bool(hit-pre) for hit,pre in zip(hits,full_prior)]""")
    # The generated choosing paths are our own guarded output, not a 033 input.
    text=text.replace("group = json.loads(D.read(guard, path, brief))", "group = json.loads(path.read_text(encoding='utf-8'))")
    text=text.replace(" & events.primary", "")
    text=text.replace("ranked[ranked.primary & (ranked.snr >= floor)]", "ranked[ranked.snr >= floor]")
    text=change(text,"H.OUT / 'scored' / f'{phase}-{campaign}-{version}{\"-background\" if background_only else \"\"}.json'",
                       "H.OUT / f'choosing-{campaign}-D2.json'")
    ns={'__name__':'040c_d2_worker','__file__':__file__,'RULES':RULES}
    exec(compile(text,'<040c D2 choosing scorer>','exec'),ns)
    ns.update(decision=RULES.decision,CONFIGS=RULES.CONFIGS,INDICES={'V0':tuple(range(len(RULES.CONFIGS)))})
    ns['main'](campaign,'planets','V0',version='D2',phase='choosing')


if __name__=='__main__':
    main(sys.argv[1])
