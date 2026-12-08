"""Independent metadata/path recount, no science or fenced-light read."""
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/048j'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    with (ROOT/'targets/r1_targets.csv').open(encoding='utf-8') as f:
        rows=list(csv.DictReader(line for line in f if not line.startswith('#')))
    deny={int(r['tic']) for r in rows if r['list']=='g1' or
          (r['list'] in ('g2','g3') and r['design_seen']=='0')}
    erratum=(ROOT/'research/stage3/FIX108-ERRATUM-2026-12-03.md').read_text(encoding='utf-8')
    deny.update(map(int,re.findall(r'\bTIC (\d+)\b',erratum)))
    with (ROOT/'research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv').open(encoding='utf-8') as f:
        deny.update(int(r['design_tic']) for r in csv.DictReader(line for line in f if not line.startswith('#')))
    def fenced(p):
        return p.startswith('data/') and any(int(t) in deny for t in re.split(r'[^0-9]+',p) if t)
    old=read(ROOT/'data/astra/048i/execution-seal.json')
    new=read(OUT/'execution-seal.json')
    original=read(ROOT/'data/astra/048h/execution-seal.json')['sha256']
    dump=new['dump-only-references']
    assert len(dump)==56 and all(fenced(p) for p in dump)
    assert all(original[p]==h for p,h in dump.items())
    assert not any(fenced(p) for p in new['sha256'])
    changed=[p for p,h in old['sha256'].items() if new['sha256'].get(p)!=h]
    assert changed==['research/astra/k-confirmation/APPROVALS.md']
    assert not any(fenced(v['path']) for v in read(ROOT/'data/astra/045/visits.json'))
    receipt=dict(status='passed',general_entries=len(new['sha256']),general_fenced=0,
        dump_only_entries=56,dump_pins_unchanged=True,unchanged_old_general_pins=len(old['sha256'])-1,
        changed_approval_document_only=True,listed_fenced_visits=0,light_files_opened=0)
    (OUT/'manifest-recount.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
