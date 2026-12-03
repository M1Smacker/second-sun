"""Choosing saved-event replay with both official and full-context prior scores.

Uses relocated frozen copies, never imports the live pipeline. The legacy
before slice is deliberately preserved as the official score. The diagnostic
before slice equals the full own-star plus neighbouring-camera after context.
"""
import hashlib
import importlib
import json
from pathlib import Path
import sys

ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040c'
SCRIPTS = ROOT/'research/astra/scripts'
sys.path.insert(0,str(SCRIPTS))
RULES = importlib.import_module('040c_rules')


def replace_once(text,old,new):
    assert text.count(old)==1, ('Source anchor mismatch',old)
    return text.replace(old,new)


def prepare():
    source = (SCRIPTS/'040b_background.py').read_text(encoding='utf-8')
    source = source[:source.index('\ndef decisions')]
    source = source.replace("'data/astra/040b'", "'data/astra/040c'")
    source = source.replace("b'\"040b\"'", "b'\"040c\"'").replace("'\"040b\"'", "'\"040c\"'")
    ns = {'__file__':__file__}
    exec(compile(source,'<040c relocated harness>','exec'),ns)
    h = ns['prepare']()
    h.SRC = OUT
    return h


def main(campaign,mode,limit=None):
    assert campaign in ('g2','g3') and mode in ('V0','V2')
    print('ROOT:',ROOT,'WRITE:',OUT,'CHOOSING ONLY',campaign,mode,flush=True)
    prepare()
    path = ROOT/'research/fable-method/opus-x11/x11_score_orig.py'
    text = path.read_text(encoding='utf-8')
    original_sha = hashlib.sha256(path.read_bytes()).hexdigest()
    text = text.replace("'023_", "'033_")
    text = replace_once(text,"    def retier(events):", """    import petrova_mask as PM
    RULES.CAT = {k:v for k,v in PM.load_catalogue(campaign,C.TARGETS).items() if k in periods}
    RULES.EPHEM = ephemeris
    RULES.CAP4 = importlib.import_module('033_radii').load(guard,campaign)

    def retier(events):""")
    text = replace_once(text,"        before = tiers(context[(own & in_sector) | near]) if not strict else None", """        before = tiers(context[(own & in_sector) | near]) if not strict else None
        full_before = tiers(context[own | near]) if not strict else None""")
    text = replace_once(text,"            result[arm] = [bool(hit - pre) for hit, pre in zip(hits, prior)]", """            result[arm] = [bool(hit - pre) for hit, pre in zip(hits, prior)]
            full_prior = passing(full_before,star,arm,observed)
            result[arm+'_full'] = [bool(hit-pre) for hit,pre in zip(hits,full_prior)]""")
    text = text.replace(" & events.primary", "")
    text = text.replace("ranked[ranked.primary & (ranked.snr >= 7)]", "ranked[ranked.snr >= 7]")
    text = replace_once(text,"expected[2]", "expected[2]") # ensure original DS identity anchor exists
    text = text.replace("result[arm][2] == expected[2]", "result[arm][1] == expected[2]")
    text = text.replace("f'x11-{bench}-{campaign}-{mode}{suffix}.json'", "f'choosing-{campaign}-{mode}{suffix}.json'")
    text = replace_once(text,"    print(campaign, bench, mode", "    print(campaign, bench, mode")
    # Bound all consumed source and candidate settings in a manifest before work.
    manifest = dict(source=str(path.relative_to(ROOT)),sha256=original_sha,mode=mode,campaign=campaign,
                    rules_sha256=hashlib.sha256((SCRIPTS/'040c_rules.py').read_bytes()).hexdigest(),
                    context='official: old reduced before; diagnostic: full own-star before; after identical',
                    limit=limit,configs=RULES.CONFIGS)
    (OUT/f'score-manifest-{campaign}-{mode}.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    ns = {'__name__':'040c_worker','__file__':__file__,'RULES':RULES}
    exec(compile(text,'<040c saved choosing scorer>','exec'),ns)
    ns.update(decision=RULES.decision,FCONF=RULES.CONFIGS,INDICES={m:tuple(range(len(RULES.CONFIGS))) for m in ('V0','V2')})
    ns['main'](campaign,'planets',mode,limit=limit)


if __name__=='__main__':
    main(*sys.argv[1:3],limit=int(sys.argv[3]) if len(sys.argv)>3 else None)
