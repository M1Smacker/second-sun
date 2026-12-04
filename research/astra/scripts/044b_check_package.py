"""Independent metadata recount and failure tests. No photometry or scores.

Run project Python -I -B research/astra/scripts/044b_check_package.py.
Writes only data/astra/044b/checks.json.
"""
import ast
from collections import Counter
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/044b'


def load(name):
    return json.loads((OUT/name).read_text(encoding='utf-8'))


def rejected(call):
    try:
        call()
    except (AssertionError, RuntimeError):
        return True
    raise AssertionError('Faulty input was accepted')


def main():
    script = Path(__file__).with_name('044b_verify_package.py')
    spec = importlib.util.spec_from_file_location('verify044b', script)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    prereg = (ROOT/'research/astra/t192/PREREG.md').read_bytes()
    receipt = verifier.verify_files(prereg)
    hosts = load('hosts.json')
    with (ROOT/'targets/r1_targets.csv').open(encoding='utf-8-sig') as f:
        target_rows = list(csv.DictReader(x for x in f if x.strip() and not x.startswith('#')))
    design = {r['tic'] for r in target_rows if r['list'] in ('g2','g3') and r['design_seen']=='1'}
    fenced = {r['tic'] for r in target_rows if r['list']=='g1' or r['design_seen']=='0'}
    cat = ROOT/'research/astra/tools/fence_catalog'
    def csv_rows(path):
        with path.open(encoding='utf-8-sig') as f:
            return list(csv.DictReader(x for x in f if x.strip() and not x.startswith('#')))
    cross = csv_rows(cat/'r1_crossmatch_2026-12-03.csv')
    denied = {r['design_tic'] for r in csv_rows(cat/'scene_quarantine_2026-12-03.csv')}
    # Independent direct joins, rather than the builder's union of identity keys.
    for field in ('gaia_dr2','gaia_dr3'):
        protected = {r[field] for r in cross if r['tic'] in fenced and r[field].isdigit() and int(r[field])>0}
        denied.update(r['tic'] for r in cross if r[field] in protected)
    expected = design-denied-fenced
    assert {h['tic'] for h in hosts} == expected and len(hosts)==696
    pilot = {r['tic'] for r in csv_rows(ROOT/'data/astra/044/pilot-roster.csv')}
    assert {h['tic'] for h in hosts if h['history']=='pilot'} == pilot
    assert {h['tic'] for h in hosts if h['history']=='fresh'} == expected-pilot
    visits = load('visits.json')
    assert len(visits)==len({(r['campaign'],r['tic'],r['file']) for r in visits})
    manifest_keys = set()
    for c in ('g2','g3'):
        manifest_keys.update((c,r['tic'],r['file']) for r in csv_rows(ROOT/f'data/{c}/manifest.csv') if r['tic'] in expected)
    assert manifest_keys == {(r['campaign'],r['tic'],r['file']) for r in visits if r['manifest_listed']}
    groups = {(r['campaign'],r['tic'],r['sector']) for r in visits if r['available']}
    plan = load('short-trial-plan.json')
    assert groups == {(r['campaign'],r['tic'],r['sector']) for r in plan['groups']}
    assert plan['planned_paired_geometries']==len(groups)*24
    for label,path in [('T156','data/astra/003/design.json'),('planets','data/astra/006/planet-design.json')]:
        original = json.loads((ROOT/path).read_text(encoding='utf-8'))['trials']
        kept = [r for r in original if str(r['star']) in expected]
        actual = load(label+'-trials.json')['trials']
        assert [{k:v for k,v in r.items() if k!='history'} for r in actual]==kept
        assert Counter(r['bin'] for r in actual)==Counter(r['bin'] for r in kept)
    original_read = Path.read_bytes
    source_path = ROOT / next(iter(receipt['source_hashes']))
    artifact_path = OUT / next(iter(receipt['artifacts']))
    def corrupt_one(path, target):
        content = original_read(path)
        return content + b'fault' if path == target else content
    with patch.object(Path, 'read_bytes', lambda path:corrupt_one(path,source_path)):
        source_rejected = rejected(lambda:verifier.verify_files(prereg))
    with patch.object(Path, 'read_bytes', lambda path:corrupt_one(path,artifact_path)):
        artifact_rejected = rejected(lambda:verifier.verify_files(prereg))
    mutations = dict(
        changed_protocol=rejected(lambda:verifier.require_equal(prereg+b'\n',prereg)),
        changed_source=source_rejected,
        changed_artifact=artifact_rejected,
        missing_package_hash=rejected(lambda:verifier.verify_files(b'PREPARATION ONLY')),
        changed_package_hash=rejected(lambda:verifier.verify_files(b'Package SHA256: `'+b'0'*64+b'`')))
    missing_ref = subprocess.run([sys.executable,'-I','-B',str(script)],cwd=ROOT,capture_output=True)
    assert missing_ref.returncode!=0
    mutations['missing_merge_ref']=True
    paths = [Path(__file__),script,Path(__file__).with_name('044b_package.py')]
    for p in paths:
        ast.parse(p.read_text(encoding='utf-8'))
    public_paths = paths+[ROOT/'research/astra/t192/PREREG.md',ROOT/'research/astra/reports/044b-report.md']
    import re
    ids = {r['tic'] for r in target_rows}
    for p in public_paths:
        text = p.read_text(encoding='utf-8')
        assert not (set(re.findall(r'(?<![0-9A-Za-z])[0-9]+(?![0-9A-Za-z])',text)) & ids)
        assert not any(chr(n) in text for n in (8211,8212))
    result = dict(status='passed',independent_membership_recount=True,manifest_recount=True,
                  original_trial_subset_identity=True,package_and_source_hashes=True,
                  mutations_caught=mutations,python_asts=3,public_files_scanned=len(public_paths),
                  counts=receipt['counts'],scope='Producer checks only; no runtime science or independent review')
    (OUT/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
