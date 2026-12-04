"""Metadata and byte-hash preparation only. Never draws, imports science, or scores.

Run project Python -I -B research/astra/scripts/045_package.py.
All private output is confined to data/astra/045. No Git writes.
"""
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045'
CAT = ROOT/'research/astra/tools/fence_catalog'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(x for x in stream if x.strip() and not x.startswith('#')))


def save(name, value):
    p = OUT/name
    b = (json.dumps(value, indent=2, sort_keys=True)+'\n').encode()
    if p.exists() and p.read_bytes() != b:
        raise RuntimeError('Existing private lock differs; do not overwrite')
    if not p.exists():
        p.write_bytes(b)
    return sha(p)


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    assert ROOT == Path('D:/second-sun-astra2')
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/045'
    print('ROOT='+str(ROOT), 'OUT='+str(OUT), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    # Pure metadata guard only, no pipeline or historical runner imports.
    spec = importlib.util.spec_from_file_location('fence045', ROOT/'research/astra/tools/fence_catalog_check.py')
    guard = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = guard
    spec.loader.exec_module(guard)
    target = ROOT/'targets/r1_targets.csv'
    cross = CAT/'r1_crossmatch_2026-12-03.csv'
    position = CAT/'position_only_2026-12-03.csv'
    scene = CAT/'scene_quarantine_2026-12-03.csv'
    cohorts = guard.load_cohorts(target.read_bytes())
    metadata = guard.load_metadata(cross.read_bytes())
    po = frozenset(int(r['tic']) for r in rows(position) if r['reason'].strip())
    assessment = guard.assess(cohorts, metadata, po)
    assert not assessment.unresolved, 'Incomplete physical identities'
    quarantine = {int(r['design_tic']) for r in rows(scene)}
    allowed = {i for i,c in cohorts.items() if c=='design'} - assessment.unsafe_design - quarantine
    assert len(allowed)==696
    # Reuse only file-list metadata, never previous draws or outcomes.
    visits_path = ROOT/'data/astra/044b/visits.json'
    visits = json.loads(visits_path.read_text(encoding='utf-8'))
    assert all(int(v['tic']) in allowed for v in visits)
    seen = set()
    files = {}
    for v in visits:
        p = ROOT/v['path']
        assert p.resolve() == (ROOT/'data').resolve()/v['campaign']/v['tic']/v['file']
        assert p.is_file()==v['available']
        if not v['available']:
            continue
        assert p.stat().st_size==v['bytes']
        seen.add((v['campaign'], v['tic']))
        files[v['path']] = dict(sha256=sha(p), bytes=v['bytes'])
    catalogue_rows = rows(target)
    hosts = [dict(campaign=r['list'], tic=r['tic'], period=r['p_bin_d'], tmag=r['tmag'])
             for r in catalogue_rows if int(r['tic']) in allowed and r['list'] in ('g2','g3')]
    assert len(hosts)==len({r['tic'] for r in hosts})==696
    hosts.sort(key=lambda r:(r['campaign'],int(r['tic'])))
    radii = {}
    for r in rows(ROOT/'targets/host_radii_g2_g3.csv'):
        try:
            value = float(r['radius_rsun'])
        except ValueError:
            continue
        if math.isfinite(value) and value>0:
            radii[r['set'],r['tic']] = value
    epochs = {}
    for c in ('g2','g3'):
        for r in rows(ROOT/f'targets/{c}_chain_targets.csv'):
            try:
                value=float(r['bjd0'])-57000
            except ValueError:
                value=float('nan')
            epochs.setdefault((c,r['tic']),value)
    eligible_bins=Counter()
    edges = [5,10,14,20,27.4,float('inf')]
    for h in hosts:
        key = h['campaign'],h['tic']
        radius = radii.get(key)
        cap = 1e6*min(1.,(.2009/radius)**2) if radius is not None else None
        epoch = epochs.get(key,float('nan'))
        h.update(original_radius=radius,original_cap_ppm=cap,
                 binary_epoch=epoch if math.isfinite(epoch) else None,
                 possible_input_eligible=bool(key in seen and math.isfinite(epoch)
                    and math.isfinite(float(h['period'])) and float(h['period'])>=5
                    and (cap is None or cap>=3000)))
        if h['possible_input_eligible']:
            eligible_bins[next(i for i in range(5) if edges[i]<=float(h['period'])<edges[i+1])]+=1
    sources = {target, cross, position, scene, visits_path,
        ROOT/'targets/host_radii_g2_g3.csv', ROOT/'data/fix96_radii_2026-11-15/tic82.csv',
        ROOT/'data/fix96_radii_2026-11-15/gaia_dr3.csv', ROOT/'data/xmatch/ebs.csv',
        ROOT/'data/g3/catalog_ttc/table3_new_ebs.txt', ROOT/'research/stage3/rs028/known_events.csv',
        ROOT/'research/stage3/SMALL-STEP-RULE-2026-12-02.md'}
    # Conservative code superset. These are HASHED, not imported or executed.
    sources.update((ROOT/'research/astra/scripts').glob('*.py'))
    sources.update((ROOT/'pipeline').glob('*.py'))
    sources.update((ROOT/'research/astra/petrova-next/candidates/baseline').glob('*.py'))
    sources.update((ROOT/'research/stage3/rs024').glob('*.py'))
    sources.update((ROOT/'research/fable-method/opus-x11').glob('*.py'))
    sources.update((ROOT/'research/stage3/t109').glob('*.py'))
    sources.add(ROOT/'research/stage3/006-check/p_recount.py')
    for c in ('g2','g3'):
        sources.add(ROOT/f'targets/{c}_chain_targets.csv')
        sources.add(ROOT/f'data/{c}/manifest.csv')
        for n in ('audit_all.csv','spoc_windows.pkl','best_per_star_sector.csv'):
            sources.add(ROOT/f'data/{c}/audit/{n}')
    source_hashes = {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in sorted(sources)}
    artifacts = {'hosts.json':save('hosts.json',hosts), 'visits.json':save('visits.json',visits),
                 'input-hashes.json':save('input-hashes.json',dict(files=files,sources=source_hashes))}
    bins = Counter(next((i for i in range(5) if edges[i]<=float(h['period'])<edges[i+1]),-1) for h in hosts)
    receipt = dict(status='LOCK_INPUTS_ONLY_NO_SEED',node='1.6', artifacts=artifacts,
        counts=dict(hosts=696,hosts_per_bin=dict(bins),possible_eligible_hosts_per_bin=dict(eligible_bins),
                    possible_slot_capacity_per_bin={i:min(400,9*eligible_bins[i]) for i in range(5)},available_files=len(files),
                    input_bytes=sum(v['bytes'] for v in files.values()),source_files=len(source_hashes),
                    physical_unsafe_design=len(assessment.unsafe_design),metadata_gaps=0),
        source_policy='Byte SHA256; code has separate LF-normalized merge comparison. No source execution.',
        runtime_code='045b must be implemented and source-sealed before the seed. This package is not a science runner.')
    digest = save('package.json',receipt)
    print(json.dumps(dict(package_sha256=digest,**receipt['counts']),sort_keys=True),flush=True)


if __name__=='__main__':
    main()
