"""Narrow file permissions using catalogue identity only. Never open fenced light."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048i'
HERE = ROOT/'research/astra/scripts'

def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')

def main():
    OUT.mkdir(exist_ok=True, parents=True)
    print('ROOT:', ROOT, 'OUTPUT:', OUT, flush=True)
    seal = json.loads((ROOT/'data/astra/048h/execution-seal.json').read_text(encoding='utf-8'))
    extracted = []
    for name in seal['sha256']:
        p = ROOT/name
        if name.startswith('research/astra/scripts/') and not p.exists():
            raw = subprocess.check_output(['git', 'show', 'astra/048h-k-seal:'+name], cwd=ROOT)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(raw)
            extracted.append(dict(path=name, sha256=hashlib.sha256(raw).hexdigest()))
    save('extracted-sources.json', extracted)
    with (ROOT/'targets/r1_targets.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith('#')))
    print('Target columns:', list(rows[0]), flush=True)
    with (ROOT/'research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv').open(encoding='utf-8', newline='') as f:
        scene = list(csv.DictReader(line for line in f if not line.startswith('#')))
    print('Scene columns:', list(scene[0]), flush=True)
    groups = {
        'G1': {str(int(r['tic'])) for r in rows if r['list']=='g1'},
        'FenceB': {str(int(r['tic'])) for r in rows if r['list'] in ('g2','g3') and int(r['design_seen'])==0},
        'scene': {str(int(r['design_tic'])) for r in scene},
    }
    erratum = (ROOT/'research/stage3/FIX108-ERRATUM-2026-12-03.md').read_text(encoding='utf-8')
    # Include named identity aliases from the authoritative erratum, without publishing ids.
    groups['FenceB'].update(re.findall(r'\bTIC (\d+)\b', erratum))
    removed = []
    # Tables spanning stars stay; all other per-star data formats are conservative candidates.
    for name in list(seal['sha256']):
        if not name.startswith('data/'):
            continue
        tokens = set(re.findall(r'\d+', name))
        # Filenames can zero-pad TICs. Normalize digit tokens before membership.
        tokens = {str(int(t)) for t in tokens}
        hits = {label: sorted(tokens & ids) for label, ids in groups.items() if tokens & ids}
        if hits:
            removed.append(dict(path=name, sha256=seal['sha256'].pop(name), fences=hits))
    counts = {label: sum(label in r['fences'] for r in removed) for label in groups}
    hosts = {label: len({x for r in removed for x in r['fences'].get(label,[])}) for label in groups}
    save('removed-private.json', removed)
    seal.update(status='INCOMPLETE_NO_SEED', qualification={})
    seal.pop('qualification_evidence_sha256', None)
    save('execution-seal.json', seal)
    save('narrowing.json', dict(original=len(seal['sha256'])+len(removed), retained=len(seal['sha256']),
        removed=len(removed), files_per_fence=counts, hosts_per_fence=hosts,
        fenced_light_opened=False, seed_accessed=False))
    print(json.dumps(dict(removed=len(removed), retained=len(seal['sha256']), files_per_fence=counts, hosts_per_fence=hosts)))

if __name__ == '__main__':
    main()
