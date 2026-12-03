"""Replay EXISTING choosing draws at box 6, behind the relocated 033 guard.

No fresh draw generator is imported. Zero-injection B identity runs first in
the supervisor; this wrapper never opens any unused draw or confirmation seed.
"""
import importlib
import json
from pathlib import Path
import sys

ROOT=Path('D:/second-sun-astra')
OUT=ROOT/'data/astra/040c'
SCRIPTS=ROOT/'research/astra/scripts'
sys.path.insert(0,str(SCRIPTS))
W=importlib.import_module('040c_score')


def main(campaign,identity=False):
    assert campaign in ('g2','g3')
    print('ROOT:',ROOT,'READ existing choosing records; WRITE:',OUT,flush=True)
    h=W.prepare()
    guard=h.Guard()
    path=ROOT/f'data/astra/033/records/choosing-{campaign}.json'
    assert path.resolve()==guard.data/'astra'/'033'/'records'/path.name
    records=json.loads(path.read_text(encoding='utf-8'))
    assert all(r['campaign']==campaign and str(r['star']) in guard.seen[campaign] for r in records)
    (OUT/'records').mkdir(exist_ok=True)
    (OUT/'records'/path.name).write_text(json.dumps(records),encoding='utf-8')
    version='B' if identity else 'D2'
    folder=OUT/f'generated-{version}-{campaign}'
    folder.mkdir(exist_ok=True)
    destinations=[folder/'identity'] if identity else [folder/'choosing'/f'trial-{r["trial"]}'/str(sign)
        for r in records if r['observed'] for sign in (1,-1)]
    for dest in destinations:
        for kind in ('groups','groups_sap'):
            (dest/kind).mkdir(parents=True,exist_ok=True)
    text=(SCRIPTS/'033_planet_generate.py').read_text(encoding='utf-8')
    text=W.replace_once(text,"assert version in ('B', 'D2') and phase in ('fresh_new', 'T156_new')",
                        "assert version in ('B', 'D2') and phase == 'choosing'")
    text=W.replace_once(text,"chosen = json.loads((H.OUT/'chosen.json').read_text(encoding='utf-8'))", "chosen = {'threshold':6.}")
    ns={'__name__':'040c_generation','__file__':__file__}
    exec(compile(text,'<040c fixed choosing replay>','exec'),ns)
    ns['main'](campaign,0,1,'choosing',version,identity=identity)


if __name__=='__main__':
    main(sys.argv[1], '--identity' in sys.argv)
