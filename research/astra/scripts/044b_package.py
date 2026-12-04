"""Build T192's metadata-only package. Run with the project Python, -I -B.

No FITS, event, result, score or pipeline module is opened or imported.
Existing private artifacts are immutable: changed input requires a new package.
"""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/044b'
FROZEN = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
          'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts',
          'petrova_mask')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(x for x in stream if x.strip() and not x.startswith('#')))


def save(name, value):
    path = OUT / name
    content = (json.dumps(value, indent=2, sort_keys=True) + '\n').encode('utf-8')
    if path.exists():
        if path.read_bytes() != content:
            raise RuntimeError('Existing package differs; preserve it for review')
    else:
        path.write_bytes(content)
    return sha(path)


def sector_author(name):
    if re.fullmatch(r'tess\d+-s\d{4}-.*_lc\.fits', name):
        return int(re.search(r'-s(\d{4})-', name)[1]), 'SPOC'
    match = re.search(r'[_-]s(\d{4})[-_]', name)
    if match and name.startswith('hlsp_qlp_'):
        return int(match[1]), 'QLP'
    if match and name.startswith('hlsp_tess-spoc_'):
        return int(match[1]), 'TESS-SPOC'
    raise ValueError('Unrecognized eligible FITS filename; no file opened')


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use -I -B'
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/044b'
    print('ROOT=' + str(ROOT))
    print('OUT=' + str(OUT))
    progress = json.loads((ROOT/'data/astra/042d/progress.json').read_text(encoding='utf-8'))
    assert progress['status'] == 'complete', '042d must finish first'
    OUT.mkdir(parents=True, exist_ok=True)
    catalogue = ROOT/'research/astra/tools/fence_catalog'
    sources = [ROOT/'targets/r1_targets.csv',
               catalogue/'r1_crossmatch_2026-12-03.csv',
               catalogue/'scene_quarantine_2026-12-03.csv',
               ROOT/'data/astra/044/pilot-roster.csv',
               ROOT/'data/astra/044/pilot-roster-provenance.json']
    targets = rows(sources[0])
    design = {r['tic'] for r in targets if r['list'] in ('g2', 'g3') and r['design_seen'] == '1'}
    fenced = {r['tic'] for r in targets if r['list'] == 'g1' or r['design_seen'] == '0'}
    cross = rows(sources[1])
    keys = {(k, r[k]) for r in cross if r['tic'] in fenced
            for k in ('gaia_dr2', 'gaia_dr3') if r[k].isdigit() and int(r[k]) > 0}
    alias = {r['tic'] for r in cross if any((k, r[k]) in keys for k in ('gaia_dr2', 'gaia_dr3'))} & design
    scene = {r['design_tic'] for r in rows(sources[2])} & design
    eligible = design - alias - scene
    assert (len(design), len(alias), len(scene), len(alias & scene), len(eligible)) == (704, 1, 8, 1, 696)
    assert not eligible & fenced
    roster = rows(sources[3])
    pilot = {r['tic'] for r in roster}
    provenance = json.loads(sources[4].read_text(encoding='utf-8'))
    assert len(roster) == len(pilot) == provenance['rows'] == provenance['stars'] == 114
    assert pilot <= eligible
    assert {Path(r['source_file'].replace('\\', '/')).name for r in roster} <= set(provenance['source_sha256'])
    assert set(provenance['source_sha256']) == {'short-results.jsonl', 'short-replication.jsonl'}
    assert all(re.fullmatch('[0-9a-f]{64}', h) for h in provenance['source_sha256'].values())
    fresh = eligible - pilot
    hosts = [dict(campaign=r['list'], tic=r['tic'], p_bin_d=r['p_bin_d'], tmag=r['tmag'],
                  history='pilot' if r['tic'] in pilot else 'fresh') for r in targets
             if r['list'] in ('g2', 'g3') and r['design_seen'] == '1' and r['tic'] in eligible]
    assert len(hosts) == len({r['tic'] for r in hosts}) == 696
    hosts.sort(key=lambda r: (r['campaign'], int(r['tic'])))
    artifacts = {'hosts.json': save('hosts.json', hosts)}
    history = {r['tic']: r['history'] for r in hosts}
    host_by_key = {(r['campaign'], r['tic']): r for r in hosts}
    files = {}
    duplicates = 0
    missing = 0
    unmanifested = 0
    # Manifest metadata is a permitted machine input. No fenced rows are emitted.
    for campaign in ('g2', 'g3'):
        manifest = ROOT/f'data/{campaign}/manifest.csv'
        sources += [manifest, ROOT/f'targets/{campaign}_chain_targets.csv']
        base = ROOT/'data'/campaign
        def add(tic, name, author, listed, declared_bytes=None):
            nonlocal duplicates, missing, unmanifested
            assert Path(name).name == name and re.fullmatch(r'[A-Za-z0-9_.-]+\.fits', name)
            sector, inferred = sector_author(name)
            assert author == inferred, 'Product label contradicts filename'
            path = base/tic/name
            assert path.resolve() == (ROOT/'data').resolve()/campaign/tic/name, 'Path escape'
            key = (campaign, tic, name)
            if key in files:
                duplicates += 1
                return
            exists = path.is_file()
            size = path.stat().st_size if exists else None
            if listed and exists and declared_bytes is not None:
                assert size == int(declared_bytes), 'Manifest file size changed'
            missing += int(not exists)
            unmanifested += int(not listed)
            files[key] = dict(campaign=campaign, tic=tic, file=name, sector=sector,
                              author=author, history=history[tic], manifest_listed=listed,
                              available=exists, bytes=size,
                              path=str(path.relative_to(ROOT)).replace('\\', '/'))
        for row in rows(manifest):
            tic = row['tic']
            if (campaign, tic) not in host_by_key:
                continue
            expected = base/tic/row['file']
            own = Path(row['path'])
            assert own.is_absolute() and own in (expected, expected.resolve()), 'Manifest path mismatch'
            add(tic, row['file'], row['author'], True, row['bytes'])
        # Names and stat only, including eligible files absent from the manifest.
        for c, tic in sorted(host_by_key):
            if c != campaign:
                continue
            for path in sorted((base/tic).glob('*.fits')):
                if (campaign, tic, path.name) not in files:
                    _, author = sector_author(path.name)
                    add(tic, path.name, author, False)
    visits = sorted(files.values(), key=lambda r: (r['campaign'], int(r['tic']), r['sector'], r['author'], r['file']))
    artifacts['visits.json'] = save('visits.json', visits)
    groups = sorted({(r['campaign'], r['tic'], r['sector']) for r in visits if r['available']})
    present = {r['tic'] for r in visits if r['available']}
    artifacts['short-trial-plan.json'] = save('short-trial-plan.json', dict(
        seed=192044, groups=[dict(campaign=c, tic=t, sector=s, history=history[t]) for c,t,s in groups],
        widths_h=[0.75, 1.5, 2.4, 4.5], depths_ppm=[1500,3500,6500],
        placements=['general', 'eclipse_adjacent'], arms=['real','flip'],
        stock_and_lane_paired=True, product_centres_shared=True,
        rng='random.Random(int.from_bytes(SHA256(UTF8 of compact JSON [192044,campaign,tic,sector,width_index,depth_index,placement]),big))',
        draw_order='General: one uniform baseline draw. Adjacent: choose usable primary/secondary equally, choose eclipse centre uniformly, then uniform offset. Missing geometry consumes no replacement draw.',
        baseline='Raw loaded visit time union across listed available products; shared centre; product support tested separately after seal. No flux inspection for placement.',
        planned_paired_geometries=len(groups)*24,
        note='Centres and exposure support are computed only by the later sealed runner. Missing support is retained, never redrawn.'))
    trial_counts = {}
    for label, relative, expected in [('T156', 'data/astra/003/design.json', 2000),
                                      ('planets', 'data/astra/006/planet-design.json', 1250)]:
        path = ROOT/relative
        sources.append(path)
        original = json.loads(path.read_text(encoding='utf-8'))
        assert len(original['trials']) == expected
        assert len({r['trial'] for r in original['trials']}) == expected
        selected = [dict(r, history=history[str(r['star'])]) for r in original['trials']
                    if (r['campaign'], str(r['star'])) in host_by_key]
        name = label+'-trials.json'
        artifacts[name] = save(name, dict(source=relative, source_sha256=sha(path),
            seed=original['seed'], trials=selected,
            exclusions='Only catalogue-ineligible hosts excluded; no availability, score or pilot-based exclusion'))
        trial_counts[label] = dict(original=expected, eligible=len(selected), excluded=expected-len(selected),
                                  history=dict(Counter(r['history'] for r in selected)),
                                  bins=dict(Counter(r['bin'] for r in selected)))
    identity = []
    cells = {}
    for r in visits:
        if not r['available']:
            continue
        era = 'pre56' if r['sector'] < 56 else ('56to93' if r['sector'] < 94 else '94plus')
        rank = hashlib.sha256(f"192044/{r['campaign']}/{r['tic']}/{r['sector']}".encode()).hexdigest()
        cells.setdefault((r['campaign'],r['author'],era), []).append((rank,r))
    empty_cells = []
    for c in ('g2','g3'):
        for product in ('SPOC','TESS-SPOC','QLP'):
            for era in ('pre56','56to93','94plus'):
                seen = set()
                for rank, r in sorted(cells.get((c,product,era), []), key=lambda x: (x[0],x[1]['file'])):
                    if r['tic'] in seen:
                        continue
                    seen.add(r['tic'])
                    identity.append(dict(campaign=c,tic=r['tic'],sector=r['sector'],author=product,era=era,rank=rank,arms=['real','flip']))
                    if len(seen) == 2:
                        break
                if not seen:
                    empty_cells.append([c,product,era])
    artifacts['identity-sample.json'] = save('identity-sample.json', dict(rows=identity, empty_cells=empty_cells))
    frozen = {n+'.py': sha(ROOT/'pipeline'/(n+'.py')) for n in FROZEN}
    previous = json.loads((ROOT/'data/astra/044/preparation-final.json').read_text(encoding='utf-8'))
    assert frozen == {n+'.py': h for n,h in previous['frozen_hashes'].items()}
    prior = ROOT/'data/astra/042b/source-manifest.json'
    source_manifest = json.loads(prior.read_text(encoding='utf-8'))
    assert frozen == source_manifest['frozen_sha256']
    sources += [prior, ROOT/'data/astra/044/preparation-final.json']
    baseline = ROOT/'research/astra/petrova-next/candidates/baseline'
    for name, digest in source_manifest['candidates']['baseline'].items():
        assert sha(baseline/name) == digest
        sources.append(baseline/name)
    sources += [ROOT/'pipeline'/(n+'.py') for n in FROZEN]
    sources += [ROOT/'research/astra/scripts'/n for n in
                ('003_design.py', '023_score.py', '023_inputs.py', '023_scoring_rules.py',
                 '023_outputs.py', '033_harness.py', '033_inputs.py', '042d_bench.py',
                 '044b_package.py', '044b_verify_package.py')]
    sources += [ROOT/'research/astra/t192'/n for n in ('lane_contract.py','check_contract.py')]
    sources += [ROOT/'data/xmatch/ebs.csv', ROOT/'data/g3/catalog_ttc/table3_new_ebs.txt',
                ROOT/'targets/host_radii_g2_g3.csv', ROOT/'research/stage3/rs028/known_events.csv']
    for c in ('g2','g3'):
        sources += [ROOT/f'data/{c}/audit/{n}' for n in
                    ('audit_all.csv','spoc_windows.pkl','best_per_star_sector.csv')]
    source_hashes = {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in sources}
    receipt = dict(status='INPUT_PACKAGE_COMPLETE_AWAITING_CLAUDE_MERGE', node='1.3',
        counts=dict(design=704,eligible=696,fresh=len(fresh),pilot=len(pilot),
                    file_records=len(visits),available_files=sum(r['available'] for r in visits),
                    missing_files=missing,unmanifested_files=unmanifested,duplicate_manifest_rows=duplicates,
                    available_star_sectors=len(groups),hosts_without_available_files=696-len(present),
                    history_hosts=dict(Counter(r['history'] for r in hosts)),
                    campaign_hosts=dict(Counter(r['campaign'] for r in hosts)),
                    product_files=dict(Counter(r['author'] for r in visits if r['available'])),
                    identity_rows=len(identity),identity_empty_cells=len(empty_cells)),
        baseline=dict(options='c6,p1', short_threshold=7, source='frozen pipeline plus path-adapted baseline copies',
                      scoring_recipe='023_score V0 index 0, adopted B; do not use 042 candidate patches',
                      frozen_sha256=frozen),
        pilot_provenance='Claude-staged roster and source SHA256 attestation; original score journals not accessed',
        trials=trial_counts, artifacts=artifacts, source_hashes=source_hashes,
        not_tested=['physical/FITS fence guard','FITS clocks/cadence/coordinates','full-tier short adapter',
                    'raw-light identity','baseline runtime reproduction','scores/recovery/P/alarms'],
        seal='Claude merge; 044c must invoke 044b_verify_package.py with the full merged commit before opening light')
    digest = save('package.json', receipt)
    print(json.dumps(dict(package_sha256=digest,counts=receipt['counts'],trials=trial_counts),sort_keys=True))


if __name__ == '__main__':
    main()
