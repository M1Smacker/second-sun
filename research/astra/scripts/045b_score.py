"""Recipe K recovery comparator and conservative decision gates.

No pipeline imports, file reads, seed generation or adoption authorization.
The scorer consumes fully tiered event records with explicit B/K acceptance.
Missing evidence never passes a gate. Full runtime integration is separate.
"""
from collections import Counter
import math

TIERS = {'1A', '1B', '1L'}


def recovery_matches(event, truth, star, arm):
    """Amendment 1: the unchanged 040c passing selection and comparator."""
    return (event['tic'] == star and event['primary']
            and event['kind'] == arm and event['snr'] >= 7
            and abs(event['center']-truth[0]) <= truth[1]/2)


def crossings(events, observed, star, arm, recipe):
    return {j for j, truth in enumerate(observed)
            if any(recovery_matches(e, truth, star, arm) and e['accepted'][recipe]
                   for e in events)}


def historical(before, after, observed, star, arm, recipe):
    return crossings(after, observed, star, arm, recipe)-crossings(
        before, observed, star, arm, recipe)


def compatible(a, b):
    return (all(a[k] == b[k] for k in ('campaign', 'tic', 'sector', 'kind'))
            and abs(a['center']-b['center']) <= .1+max(a['dur_h'], b['dur_h'])/48)


def new_indices(events, reference, one_to_one=False):
    """Product-independent official match and optimal assignment diagnostic."""
    if not one_to_one:
        return {i for i, e in enumerate(events)
                if not any(compatible(e, r) for r in reference)}
    # Import only on demand, after the caller's physical identity guard.
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    unmatched = set(range(len(events)))
    groups = {tuple(e[k] for k in ('campaign', 'tic', 'sector', 'kind'))
              for e in events}
    for key in sorted(groups):
        indices = [i for i, e in enumerate(events)
                   if tuple(e[k] for k in ('campaign', 'tic', 'sector', 'kind')) == key]
        old = [e for e in reference
               if tuple(e[k] for k in ('campaign', 'tic', 'sector', 'kind')) == key]
        if not old:
            continue
        valid = np.array([[compatible(events[i], r) for r in old] for i in indices])
        distances = np.array([[abs(events[i]['center']-r['center']) for r in old]
                              for i in indices])
        n, m = valid.shape
        penalty = (n+1)*(float(distances[valid].max())+1) if valid.any() else 1.
        costs = np.full((n, m+n), penalty)
        costs[:, :m] = np.where(valid, distances, penalty*(n+2))
        rows, cols = linear_sum_assignment(costs)
        unmatched.difference_update(indices[i] for i, j in zip(rows, cols)
                                    if j < m and valid[i, j])
    return unmatched


def attributed(before, after, observed, star, arm, recipe):
    """Conservative credit only for an injection-induced event change.

    A matched raw feature with identical measured values is unresolved when
    promoted by tier/context alone. Return provenance for EVERY gained catch.
    """
    gains = historical(before, after, observed, star, arm, recipe)
    credit, unresolved, journal = set(), set(), []
    fields = ('center', 'dur_h', 'depth_ppm', 'snr', 'flags')
    accepted_prior = [e for e in before if e['accepted'][recipe]]
    for j in sorted(gains):
        candidates = [e for e in after if recovery_matches(e, observed[j], star, arm)
                      and e['accepted'][recipe]]
        reasons = []
        for event in candidates:
            if any(compatible(event, e) for e in accepted_prior):
                reasons.append('nearby_accepted_before')
            elif any(compatible(event, e) and all(event.get(k) == e.get(k) for k in fields)
                     for e in before):
                reasons.append('unchanged_subtier_feature')
            else:
                reasons.append('injection_induced_event_change')
        if 'injection_induced_event_change' in reasons:
            credit.add(j)
        else:
            unresolved.add(j)
        journal.append(dict(crossing=j, reasons=reasons, attributed=j in credit))
    return credit, unresolved, journal


def estimate(rows, arm='real', subset=lambda r:True):
    selected = [r for r in rows if subset(r)]
    bins = []
    for b in range(5):
        group = [r for r in selected if r['bin'] == b]
        if not group:
            return None
        bins.append(100*sum(int(r[arm]['K'])-int(r[arm]['B']) for r in group)/len(group))
    return sum(bins)/5


def decision(summary):
    """Evaluate only supplied evidence. Independent approval always remains."""
    def interval_pass(record, lower):
        return finite_interval(record) and record['interval'][0] > lower
    def finite_interval(record):
        return (record is not None and record.get('n', 0) > 0
                and isinstance(record.get('interval'), (list, tuple))
                and len(record['interval']) == 2
                and all(isinstance(x, (int, float)) and math.isfinite(x)
                        for x in record['interval'])
                and record['interval'][0] <= record['interval'][1])
    gain = summary.get('possible')
    background = summary.get('background')
    t156 = summary.get('t156_reference')
    protected = summary.get('protected_recovery', {})
    alarms = summary.get('protected_alarms', {})
    expected = {*(f'bin{i}' for i in range(5)), 'faint'}
    expected_alarms = {'era_pre56', 'era_56_93', 'era_94plus', 'SPOC', 'TESS-SPOC', 'QLP'}
    rules = dict(
        possible_gain=interval_pass(gain, 0),
        background=bool(background and background['K']['real'] <= 174
                        and background['K']['flip'] <= 79
                        and background['K']['flip'] <= background['B']['flip']),
        new_alarms=bool(summary.get('new_alarms') is not None
                        and summary['new_alarms']['real']-2.3*summary['new_alarms']['flip'] <= 5),
        t156=bool(finite_interval(t156)
                  and (t156['change'] >= 0 or t156['interval'][1] >= 0)),
        protected_recovery=bool(expected <= protected.keys()
            and all(interval_pass(protected[k], -3) and protected[k]['change'] >= -3
                    for k in expected)),
        protected_alarms=bool(expected_alarms <= alarms.keys()
            and summary.get('alarm_coverage_complete') is True
            and all(v['K_flip'] <= v['B_flip'] for v in alarms.values())),
        identity=summary.get('identity_passed') is True,
        attribution=summary.get('attribution_agrees') is True,
        context=summary.get('context_agrees') is True,
    )
    # Human evidence is never synthesized from a non-significant test.
    pending = ['independent fairness review', 'eye adjudication',
               'independent recount', 'two keys and Ahmed approval']
    phrase = bool(background and t156 and t156.get('change', 0) > 0
                  and all(background['K'][a] <= background['B'][a] for a in ('real', 'flip')))
    return dict(quantitative_gates=rules, adoption='NOT ESTABLISHED',
                pending=pending, phrase_numerical_conditions=phrase)


class EventScorer:
    """Use extracted choosing functions with relocated frozen tier functions.

    The runtime must already have installed its physical and filesystem guard.
    Extraction executes only the five named function definitions, no original
    script entry point or hard-coded ROOT. Candidate logic stays at indices 0/12.
    """
    def __init__(self, runtime, strict=False):
        import ast
        import csv
        import importlib
        from collections import defaultdict
        import numpy as np
        import pandas as pd
        import petrova_mask as PM
        from detect_v2 import FLIP_D
        U = importlib.import_module('045c_common')
        contract = U.load('045b_match_contract_check')
        text, edits = contract.choosing_source()
        tree = ast.parse(text)
        names = {'retier', 'frame', 'tiers', 'options', 'passing'}
        nodes = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in names]
        if len(nodes) != len(names):
            raise RuntimeError('Choosing scoring source structure changed')
        periods = {int(h['tic']):float(h['period']) for h in runtime.hosts}
        intervals = defaultdict(list)
        with (U.ROOT/'research/stage3/rs028/known_events.csv').open(encoding='utf-8-sig') as stream:
            for row in csv.DictReader(stream):
                intervals[int(row['sector'])].append((float(row['start_tjd'])-.1,
                                                       float(row['end_tjd'])+.1))
        if sum(map(len, intervals.values())) != 19:
            raise RuntimeError('Known interval contract changed')
        rules = U.load('040c_rules')
        rules.CAT = {k:v for k, v in PM.load_catalogue(runtime.campaign, runtime.C.TARGETS).items()
                     if k in periods}
        target = pd.read_csv(runtime.C.TARGETS, comment='#')
        rules.EPHEM = runtime.C.Ephem(target, runtime.C.eb_widths())
        radius_module = U.load('033_radii')
        rules.CAP4 = radius_module.load(runtime.guard, runtime.campaign)
        radii = {int(h['tic']):h['original_cap_ppm'] for h in runtime.hosts
                 if h['original_cap_ppm'] is not None}
        best = pd.DataFrame([dict(tic=t, sector=s, best=p) for (t, s), p in runtime.best.items()])
        ns = dict(defaultdict=defaultdict, np=np, pd=pd, S=U.load('033_scoring_rules'),
                  C=runtime.C, R=runtime.R, strict=strict, periods=periods, FLIP_D=FLIP_D,
                  best=best, mode='V0', intervals=intervals, radii=radii,
                  decision=rules.decision, INDICES={'V0':tuple(range(len(rules.CONFIGS)))})
        exec(compile(ast.Module(body=nodes, type_ignores=[]), '<sealed choosing functions>', 'exec'), ns)
        self.ns, self.runtime, self.strict = ns, runtime, strict
        self.pd = pd

    def frame(self, raw):
        if not raw:
            return self.pd.DataFrame(columns=['tic', 'sector', 'camera', 'kind', 'product',
                'primary', 'snr', 'center', 'dur_h', 'accepted', 'raw_id'])
        own = {}
        for e in raw:
            own.setdefault(e['tic'], []).append(e)
        revised = [e for star in sorted(own) for e in self.ns['retier'](own[star])]
        return self.ns['frame'](revised)

    def rank(self, frame):
        if frame.empty:
            return []
        ranked = self.ns['tiers'](frame).reset_index(drop=True)
        flags = self.ns['options'](ranked, ranked)
        result = []
        for i, row in ranked.to_dict('index').items():
            row['accepted'] = {'B':bool(flags[i][0] and row['snr'] >= 7),
                               'K':bool(flags[i][12] and row['snr'] >= 7)}
            result.append(row)
        return result

    def trial(self, baseline, injected, record, arm):
        star, sectors = record['star'], set(record['changed'])
        context = self.frame(baseline)
        own = context.tic == star
        in_sector = context.sector.isin(sectors)
        camera = record['cameras']
        near = self.pd.Series(False, index=context.index)
        for sector in sectors:
            near |= ((context.sector == sector)
                     & context.camera.isin(camera.get(str(sector), [])))
        before = self.rank(context[(own & in_sector) | near])
        full = self.rank(context[own | near])
        keep = context[(own | near) & ~(own & in_sector)]
        replacement = self.frame(injected)
        after_frame = self.pd.concat([keep, replacement], ignore_index=True)
        after = self.rank(after_frame)
        # Common-moment flags can change untouched neighbours. This is a real
        # gate, not an assumption that changing one host cannot affect others.
        def untouched(rows):
            return sorted((e['raw_id'], e['accepted']['B'], e['accepted']['K'],
                           str(e.get('tier')), bool(e.get('primary'))) for e in rows if e['tic'] != star)
        if untouched(full) != untouched(after):
            raise RuntimeError('Untouched-star tier/identity changed')
        journal = {}
        for recipe in ('B', 'K'):
            official = historical(before, after, record['observed'], star, arm, recipe)
            diagnostic = historical(full, after, record['observed'], star, arm, recipe)
            credit, unresolved, provenance = attributed(before, after, record['observed'], star, arm, recipe)
            journal[recipe] = dict(historical=sorted(official), full=sorted(diagnostic),
                                   attributed=sorted(credit), unresolved=sorted(unresolved),
                                   provenance=provenance)
        return journal, dict(before=before, full_before=full, after=after)
