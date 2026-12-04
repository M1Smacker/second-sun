"""Pre-seed replay components for the fixed B/K pair.

No seed access. Tasks and planted truths must be supplied by the caller.
Only the guarded 045d runtime may supply events or loaded cadences.
"""
import ast
from collections import defaultdict
import importlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045d_runtime')
U = D.U
S = importlib.import_module('045b_score')


def tag(runtime, group, kind):
    """Immutable raw index is assigned before SAP merge or retiering."""
    indices = defaultdict(int)
    result = []
    # Product ordering can differ when manifest files are traversed in a
    # different order. The raw index is local to product and arm, preserving
    # every event and duplicate without assigning a different identity merely
    # because two products were enumerated in reverse order.
    for e in group['events']:
        key = e['product'], e['kind']
        i = indices[key]
        indices[key] += 1
        result.append(dict(e, campaign=runtime.campaign,
            raw_id=json.dumps([runtime.campaign, group['tic'], group['sector'], kind, *key, i],
                              separators=(',', ':'))))
    return result


def saved_background(runtime):
    rows, cameras = [], defaultdict(set)
    source = U.ROOT/f'data/stage3_{runtime.campaign}/r1dev_{runtime.campaign}_seen_bcd29c7aabb0'
    clean = {int(h['tic']) for h in runtime.hosts}
    for kind in ('groups', 'groups_sap'):
        for path in sorted((source/kind).glob('*.json')):
            star, sector = map(int, path.stem.split('_'))
            if star not in clean:
                continue
            runtime.guard.allow_design_file(path)
            group = U.read(path)
            if (group['tic'], group['sector']) != (star, sector):
                raise PermissionError('Stored group identity differs')
            rows.extend(tag(runtime, group, kind))
            cameras[star, sector].update(e['camera'] for e in group['events'])
    return rows, cameras


class Scorer(S.EventScorer):
    def frame(self, raw):
        # The choosing scorer retiered each host/sector, not all sectors of a
        # host together. Repeated phases must not cross visit boundaries here.
        if not raw:
            return super().frame(raw)
        visits = defaultdict(list)
        for event in raw:
            visits[event['tic'], event['sector']].append(event)
        revised = [e for key in sorted(visits) for e in self.ns['retier'](sorted(
            visits[key], key=lambda e:(e['product'], e['kind'], e['center'], e['dur_h'])))]
        return self.ns['frame'](revised)

    def trial(self, baseline, injected, record, arm):
        # Reuse the sealed choosing definitions, but preserve source raw IDs.
        journal, identities = super().trial(baseline, injected, record, arm)
        if self.strict:
            # T156 excludes a pre-existing primary feature even when below
            # tier 1, exactly its saved dip/bump preexisting convention.
            prior = record['dip' if arm == 'real' else 'bump']['preexisting']
            after = [e for e in identities['after'] if e['sector'] == record['sector']]
            for recipe in ('B', 'K'):
                hits = S.crossings(after, record['observed'], record['star'], arm, recipe)
                value = sorted(hits if not prior else set())
                journal[recipe]['historical'] = value
                # Attribution remains conservative and cannot override a
                # historical pre-existing exclusion.
                journal[recipe]['attributed'] = [j for j in journal[recipe]['attributed'] if j in value]
        return journal, identities


def canonical(rows):
    """All event fields, including final flags, tiers and accepted B/K."""
    return sorted(json.dumps(row, sort_keys=True, allow_nan=True,
                             default=lambda x:x.item()) for row in rows)


def generated(runtime, destination, star, sector, truth=(), sign=0, depth_ppm=0.):
    groups = runtime.generate(destination, star, sector, truth, sign, depth_ppm*1e-6)
    return ([e for kind, group, _ in groups for e in tag(runtime, group, kind)],
            [relative for _, _, relative in groups])


def replay(runtime, baseline, record, destination):
    """Both injection signs, same products, immutable truth saved first."""
    U.save(destination+'/truth.json', record)
    scorer = Scorer(runtime, strict=record['population'] != 'possible')
    result = dict(record)
    result['journals'] = {}
    files = [destination+'/truth.json']
    for sign, arm in ((1, 'real'), (-1, 'flip')):
        events = []
        for sector in record['changed']:
            made, paths = generated(runtime, f'{destination}/{sign}/{sector}', record['star'],
                                    sector, record['observed'], sign, record['depth_ppm'])
            events.extend(made)
            files.extend(paths)
        if not record['changed']:
            journal = {r:dict(historical=[], attributed=[], full=[], unresolved=[], provenance=[])
                       for r in ('B', 'K')}
            identities = dict(before=[], full_before=[], after=[])
        else:
            journal, identities = scorer.trial(baseline, events, record, arm)
        result[arm] = {r:bool(journal[r]['historical']) for r in ('B', 'K')}
        result[arm+'_attributed'] = {r:bool(journal[r]['attributed']) for r in ('B', 'K')}
        result['journals'][arm] = journal
        identity_file = f'{destination}/identities-{arm}.json'
        U.save(identity_file, identities)
        files.append(identity_file)
    U.save(destination+'/outcome.json', result)
    files.append(destination+'/outcome.json')
    return result, files


def materialize(runtime, attempt, baseline, cameras):
    """Resolve fixed geometry against listed PRIMARY product raw time only."""
    import numpy as np
    star = attempt['star']
    strict = attempt['population'] != 'possible'
    selected = [attempt['sector']] if strict else attempt['sectors']
    record = dict(attempt, observed=[], changed=[], cameras={})
    spans = {}
    for sector in selected:
        times = []
        product = runtime.best.get((star, sector))
        if not product:
            raise RuntimeError('Missing unchanged primary product')
        for kind, paths in runtime.passes(star, sector):
            # A listed file's product is established by its metadata load,
            # not by interpreting its filename as a product or era.
            runtime.T.MODE['sap'] = kind == 'groups_sap'
            try:
                for path in paths:
                    loaded = runtime.raw_load(path, info=True)
                    t, info = loaded[0], loaded[-1]
                    if info.get('product') in (product, product+'-SAP') and len(t):
                        times.append(t)
            finally:
                runtime.T.MODE['sap'] = False
        record['cameras'][str(sector)] = sorted(cameras.get((star, sector), set()))
        if times:
            spans[sector] = times
    if strict:
        sector = attempt['sector']
        if sector not in spans:
            record.update(empty_cadence=True, observed=[])
            # No new attempt replaces an empty primary product.
            return record
        times = spans[sector]
        center = min(t.min() for t in times)+attempt['phase_fraction']*(
            max(t.max() for t in times)-min(t.min() for t in times))
        record.update(time=float(center), observed=[(float(center), attempt['duration_h']/24)],
                      changed=[sector], empty_cadence=False)
        frame = Scorer(runtime, strict=True).frame(baseline)
        for arm, label in (('real', 'dip'), ('flip', 'bump')):
            own = frame[(frame.tic == star) & (frame.sector == sector) & frame.primary
                        & (frame.kind == arm)]
            record[label] = dict(preexisting=bool((abs(own.center-center)<=attempt['duration_h']/48).any()))
    else:
        orbit = U.load('033_orbits').Orbit(**{k:attempt[k] for k in
                     ('binary_period', 'binary_epoch', 'planet_period', 'planet_epoch')})
        for sector, times in spans.items():
            crossings = [(c, d) for c, d in orbit.crossings(min(t.min() for t in times),
                          max(t.max() for t in times)) if any(np.any(abs(t-c)<=d/2) for t in times)]
            if crossings:
                record['observed'].extend(crossings)
                record['changed'].append(sector)
        record['observed'] = sorted(set(record['observed']))
    return record


def alarms(rows, manifests):
    """Actual event era/product counts; absence never invents coverage."""
    counts = {k:dict(B_flip=0, K_flip=0, n=0) for k in
              ('era_pre56', 'era_56_93', 'era_94plus', 'SPOC', 'TESS-SPOC', 'QLP')}
    unknown = set()
    for event in rows:
        era = 'era_pre56' if event['sector'] < 56 else 'era_56_93' if event['sector'] <= 93 else 'era_94plus'
        product = event['product']
        family = manifests.get((event['campaign'], event['tic'], event['sector'], product))
        if family is None:
            unknown.add(product)
            continue
        if product.endswith('-SAP'):
            family += '-SAP'
        for label in (era, family):
            row = counts.setdefault(label, dict(B_flip=0, K_flip=0, n=0))
            row['n'] += 1
            for recipe in ('B', 'K'):
                row[recipe+'_flip'] += int(event['kind'] == 'flip' and event['accepted'][recipe])
    return dict(slices=counts, unknown_products=sorted(unknown), coverage_complete=not unknown)


def known_windows(runtime, baseline):
    """Exact published-system window constants, both arms, both recipes."""
    path = U.ROOT/'research/stage3/t109/t109_toi1338_bench.py'
    constants = {}
    for node in ast.parse(path.read_text(encoding='utf-8')).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ('TIC', 'OBS', 'PRED'):
                constants[node.targets[0].id] = ast.literal_eval(node.value)
    star = constants['TIC']
    if str(star) not in runtime.guard.seen['g2']:
        raise PermissionError('Known host outside clean population')
    scorer = Scorer(runtime)
    rows = []
    for sector, (center, sigma) in sorted({**constants['OBS'], **constants['PRED']}.items()):
        raw = [e for e in baseline if e['tic'] == star and e['sector'] == sector]
        ranked = scorer.rank(scorer.frame(raw))
        row = dict(sector=sector, missing=not bool(raw), source='OBS' if sector in constants['OBS'] else 'PRED')
        for arm in ('real', 'flip'):
            row[arm] = {r:any(e['kind'] == arm and e['accepted'][r]
                             and abs(e['center']-center) <= 3*sigma+.1 for e in ranked)
                        for r in ('B', 'K')}
        rows.append(row)
    return dict(windows=rows, placebo='NOT ESTABLISHED: no placebo definition located in sealed T109 sources',
                context='sector-local, both recipes and signs', qualified=False)
