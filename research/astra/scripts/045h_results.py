"""Unqualified drafts for parent/radius receipts, protected alarms and inference.

No seed handling. Private per-event receipts retain explained neighbours.
"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
import importlib
import math


def radius_provenance(runtime, scorer):
    U = importlib.import_module('045c_common')
    P = U.load('033_policy')
    clean = {int(h['tic']) for h in runtime.hosts}
    inputs = defaultdict(list)
    def number(value):
        try:
            x = float(value)
            return x if math.isfinite(x) and x > 0 else None
        except (ValueError, TypeError):
            return None
    def identifier(value):
        try:
            return str(int(Decimal(value)))
        except (InvalidOperation, ValueError, TypeError, OverflowError):
            return None
    def metric(v):
        try:
            x = float(v)
            return abs(x) if math.isfinite(x) else 99.
        except (ValueError, TypeError):
            return 99.
    def read(relative):
        path = U.ROOT/relative
        runtime.guard.reads.add(path.resolve())
        with path.open(encoding='utf-8-sig') as stream:
            return list(csv.DictReader(stream))
    for index, row in enumerate(read('targets/host_radii_g2_g3.csv')):
        if row['set'] == runtime.campaign and int(row['tic']) in clean:
            inputs[int(row['tic'])].append(dict(source='original', row=index,
                raw=row['radius_rsun'], radius=number(row['radius_rsun'])))
    base = 'data/fix96_radii_2026-11-15/'
    gaia = {}
    for index, row in sorted(enumerate(read(base+'gaia_dr3.csv')),
            key=lambda item: metric(item[1]['angular_distance'])+metric(item[1]['magnitude_difference'])):
        gaia.setdefault(identifier(row['dr2_source_id']), (index, row))
    for index, row in enumerate(read(base+'tic82.csv')):
        if int(row['ID']) not in clean:
            continue
        star = int(row['ID'])
        inputs[star].append(dict(source='tic82', row=index, raw=row['rad'], radius=number(row['rad'])))
        match = gaia.get(identifier(row['GAIA'])) if identifier(row['GAIA']) is not None else None
        if match:
            gindex, g = match
            for label in ('radius_gspphot', 'radius_flame'):
                inputs[star].append(dict(source=label, row=gindex, raw=g[label], radius=number(g[label])))
    cap4 = scorer.ns['decision'].__globals__['CAP4']
    result = {}
    for star in sorted(clean):
        values = inputs[star]
        cap = P.depth_cap([v['radius'] for v in values])
        if cap != cap4.get(star):
            raise RuntimeError('Independent radius provenance disagrees with actual K cap')
        usable = [v for v in values if v['radius'] is not None]
        result[star] = dict(inputs=values, selected_radius=min((v['radius'] for v in usable), default=None),
            cap_ppm=cap, pattern='+'.join(sorted({v['source'] for v in usable})) or 'none')
    return result


def annotate(runtime, record, radius):
    available = [v for v in runtime.visits if v['available'] and v['campaign'] == runtime.campaign
                 and int(v['tic']) == record['star'] and v['sector'] in record['changed']]
    eras = sorted({'era_pre56' if v['sector'] < 56 else 'era_56_93' if v['sector'] <= 93
                   else 'era_94plus' for v in available})
    products = sorted({v['author'] for v in available})
    cap = radius['cap_ppm']
    return dict(record, radius_provenance=radius, radius_pattern=radius['pattern'],
        cap_status='no_cap' if cap is None else 'binding' if record['depth_ppm'] > cap else 'nonbinding',
        eras=eras, products=products)


def family_map(runtime, events):
    """Map actual product labels through the sealed primary/SAP product map."""
    result = {}
    for (star, sector), items in runtime.by_visit.items():
        for kind, paths in runtime.passes(star, sector):
            for text in paths:
                path = runtime.check_file(__import__('pathlib').Path(text.removesuffix(runtime.T.SUFFIX)))
                # The loader supplies the exact product string, not filename heuristics.
                runtime.T.MODE['sap'] = kind == 'groups_sap'
                try:
                    loaded = runtime.raw_load(text, info=True)
                    product = loaded[-1]['product']
                finally:
                    runtime.T.MODE['sap'] = False
                key = runtime.campaign, star, sector, product
                author = path['author']
                if key in result and result[key] != author:
                    raise RuntimeError('Ambiguous actual product family')
                result[key] = author
    unknown = {e['product'] for e in events
               if (runtime.campaign, e['tic'], e['sector'], e['product']) not in result}
    if unknown:
        raise RuntimeError('Actual event product not mapped to sealed family')
    return result


def alarm_report(events, mapping, covered, retain_baseline=False):
    S = importlib.import_module('045b_score')
    labels = ('era_pre56', 'era_56_93', 'era_94plus', 'SPOC', 'TESS-SPOC', 'QLP', 'SPOC-SAP', 'TESS-SPOC-SAP', 'QLP-SAP')
    slices = {name:dict(B_flip=0, K_flip=0, covered_visits=covered.get(name, 0)) for name in labels}
    totals = {r:{a:0 for a in ('real', 'flip')} for r in ('B', 'K')}
    for e in events:
        family = mapping.get((e['campaign'], e['tic'], e['sector'], e['product']))
        if family is None:
            raise RuntimeError('Unresolved alarm product')
        if e['product'].endswith('-SAP'):
            family += '-SAP'
        era = 'era_pre56' if e['sector'] < 56 else 'era_56_93' if e['sector'] <= 93 else 'era_94plus'
        for recipe in ('B', 'K'):
            totals[recipe][e['kind']] += int(e['accepted'][recipe])
        for label in (era, family):
            out = slices.setdefault(label, dict(B_flip=0, K_flip=0, covered_visits=covered.get(label, 0)))
            for recipe in ('B', 'K'):
                out[recipe+'_flip'] += int(e['kind'] == 'flip' and e['accepted'][recipe])
    new, optimal, details = {}, {}, []
    for arm in ('real', 'flip'):
        b = [e for e in events if e['kind'] == arm and e['accepted']['B']]
        k = [e for e in events if e['kind'] == arm and e['accepted']['K']]
        indices = S.new_indices(k, b)
        new[arm] = len(indices)
        optimal[arm] = len(S.new_indices(k, b, one_to_one=True))
        details.extend(k[i] for i in sorted(indices))
    report = dict(background=totals, new_alarms=new, one_to_one_new=optimal,
                new_events=details, protected_alarms=slices,
                alarm_coverage_complete=all(covered.get(label, 0) > 0 for label in labels))
    if retain_baseline:
        report['baseline_events'] = events
        report['families'] = {e['raw_id']:mapping[e['campaign'], e['tic'], e['sector'], e['product']]
                              for e in events}
        report['coverage_records'] = [dict(campaign=c, star=t, sector=sector, product=product, family=family)
            for (c,t,sector,product),family in mapping.items()]
    return report


def collect(U, plan):
    rows = []
    for attempt in plan['attempts']:
        dest = f'trials/{attempt["population"]}/{attempt["campaign"]}/{attempt["trial"]}'
        receipt = U.read(U.OUT/dest/'complete.json')
        if receipt['identity']['attempt'] != attempt:
            raise RuntimeError('Attempt/marker identity mismatch')
        U.marker(dest+'/complete.json', receipt['identity'], list(receipt['sha256']))
        row = U.read(U.OUT/dest/'outcome.json')
        if row['population'] != attempt['population'] or row['trial'] != attempt['trial']:
            raise RuntimeError('Outcome identity mismatch')
        rows.append(row)
        if attempt['population'] == 'possible':
            parent = U.read(U.OUT/dest/'parent/outcome.json')
            if parent['depth_ppm'] != row['parent_depth_ppm']:
                raise RuntimeError('Parent depth provenance mismatch')
            rows.append(dict(parent, population='parent'))
    if Counter(r['population'] for r in rows) != dict(possible=2000, parent=2000, T156=2000, reference=400):
        raise RuntimeError('Missing or extra aggregate population')
    return rows


def inference(rows, hosts, weights, alarm):
    I = importlib.import_module('045h_inference')
    S = importlib.import_module('045b_score')
    result = I.report(rows, hosts, weights)
    attribution = all(r[a][k] == r[a+'_attributed'][k] and not r['journals'][a][k]['unresolved']
                      for r in rows for a in ('real', 'flip') for k in ('B', 'K'))
    context = all(j['historical'] == j['full'] for r in rows
                  for a in ('real', 'flip') for j in r['journals'][a].values())
    alternative = [dict(r, **{a:dict(r[a+'_attributed']) for a in ('real', 'flip')}) for r in rows]
    attributed_result = I.report(alternative, hosts, weights)
    summary = dict(possible=result['possible']['real'], t156_reference=result['t156_reference']['real'],
        protected_recovery=result['protected_recovery'], identity_passed=True,
        attribution_agrees=attribution, context_agrees=context,
        **{key:alarm[key] for key in ('background', 'new_alarms', 'protected_alarms', 'alarm_coverage_complete')})
    decision = S.decision(summary)
    trial_gates = []
    for row in rows:
        for arm in ('real', 'flip'):
            if not row['changed']:
                continue
            ledger = row.get('neighbour_alarms', {}).get(arm)
            if ledger is None or 'campaigns' not in alarm:
                trial_gates.append(dict(population=row['population'], campaign=row['campaign'],
                    trial=row['trial'], arm=arm, status='NOT ESTABLISHED', passed=False))
                continue
            actual = planted_alarm_inputs(row, ledger, alarm['campaigns'])
            checks = S.decision(dict(summary, **actual))['quantitative_gates']
            gates = {k:checks[k] for k in ('background','new_alarms','protected_alarms')}
            trial_gates.append(dict(population=row['population'], campaign=row['campaign'],
                trial=row['trial'], arm=arm, status='computed', gates=gates, passed=all(gates.values())))
    decision['quantitative_gates']['planted_untouched_alarms'] = all(t['passed'] for t in trial_gates)
    decision['prewritten_line'] = ('QUANTITATIVE GATES MET, adoption pending independent review'
        if all(decision['quantitative_gates'].values()) else 'NOT YET, quantitative gates not established')
    return dict(historical=result, attributed=attributed_result, gate_inputs=summary, decision=decision,
                trial_alarm_gates=trial_gates,
                attribution_disagreement_withholds_adoption=not attribution,
                context_disagreement_withholds_adoption=not context,
                independent_review=False)


def planted_alarm_inputs(row, ledger, campaigns):
    """Apply the original alarm gates to the actual untouched trial state."""
    own = campaigns[row['campaign']]
    old = {e['raw_id']:e for e in own['baseline_events'] if e['tic'] != row['star']}
    for change in ledger['changes']:
        before, after = change['before'], change['after']
        key = before['raw_id']
        # Equality includes NaNs, as in the identity gate.
        Science = importlib.import_module('045h_science')
        if key not in old or not Science.equal(old[key], before):
            raise RuntimeError('Trial alarm ledger baseline provenance mismatch')
        old[key] = after
    events = list(old.values())
    mapping = {(e['campaign'],e['tic'],e['sector'],e['product']):own['families'][e['raw_id']]
               for e in events}
    covered = Counter()
    for v in own['coverage_records']:
        if v['star'] == row['star']:
            continue
        family = v['family']+('-SAP' if v['product'].endswith('-SAP') else '')
        covered[family] += 1
        covered['era_pre56' if v['sector'] < 56 else 'era_56_93' if v['sector'] <= 93 else 'era_94plus'] += 1
    actual = alarm_report(events,mapping,covered)
    if actual['background'] != ledger['after']:
        raise RuntimeError('Trial alarm totals disagree with immutable ledger')
    for campaign, other in campaigns.items():
        if campaign == row['campaign']:
            continue
        for r in ('B','K'):
            for arm in ('real','flip'):
                actual['background'][r][arm] += other['background'][r][arm]
        for arm in ('real','flip'):
            actual['new_alarms'][arm] += other['new_alarms'][arm]
        for label,v in other['protected_alarms'].items():
            target = actual['protected_alarms'].setdefault(label, dict(B_flip=0,K_flip=0,covered_visits=0))
            for key in target:
                target[key] += v[key]
    actual['alarm_coverage_complete'] = all(v['covered_visits'] > 0 for v in actual['protected_alarms'].values())
    return {k:actual[k] for k in ('background','new_alarms','protected_alarms','alarm_coverage_complete')}
