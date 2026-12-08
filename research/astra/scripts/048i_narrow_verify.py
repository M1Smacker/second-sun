"""Separate catalogue/path recount; no pipeline imports or light-file opens."""
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048i'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    with (ROOT/'targets/r1_targets.csv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith('#')))
    cohort = {int(r['tic']): ('G1' if r['list']=='g1' else 'FenceB') for r in rows
              if r['list']=='g1' or (r['list'] in ('g2','g3') and r['design_seen']=='0')}
    erratum = (ROOT/'research/stage3/FIX108-ERRATUM-2026-12-03.md').read_text(encoding='utf-8')
    for n in re.findall(r'\bTIC (\d+)\b', erratum):
        cohort[int(n)] = 'FenceB'
    with (ROOT/'research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(line for line in f if not line.startswith('#')):
            cohort[int(r['design_tic'])] = 'scene'
    old = read(ROOT/'data/astra/048h/execution-seal.json')['sha256']
    new = read(OUT/'execution-seal.json')['sha256']
    def fenced(p):
        if not p.startswith('data/'):
            return set()
        # Different parser from preparation: components split at punctuation.
        return {cohort[int(t)] for t in re.split(r'[^0-9]+',p) if t and int(t) in cohort}
    expected = {p for p in old if fenced(p)}
    actual = set(old)-set(new)
    assert actual == expected
    assert not any(fenced(p) for p in new)
    assert all(new[p] == old[p] for p in set(old)&set(new))
    assert all(not fenced(v['path']) for v in read(ROOT/'data/astra/045/visits.json'))
    counts = {label:sum(label in fenced(p) for p in actual) for label in ('G1','FenceB','scene')}
    result = dict(status='passed', original_entries=len(old), removed=len(actual),
        retained_original_entries=len(set(old)&set(new)), new_helper_entries=len(set(new)-set(old)),
        removed_per_fence=counts, retained_fenced_entries=0,
        retained_original_pins_unchanged=True, allowed_visits_fenced=0,
        light_files_opened=0, seed_accessed=False, independent_review=False)
    (OUT/'narrowing-verified.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
