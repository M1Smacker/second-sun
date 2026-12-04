"""Bounded pre-seed synthetic and saved choosing comparator qualification.

Saved choosing checks compare the amended comparator on actual B-arm event
coordinates. They do not claim full B-arm recovery reproduction or independent
review. No unused draw or confirmation seed is read.
"""
import ast
from collections import Counter
import hashlib
import importlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
U = importlib.import_module('045c_common')


def main():
    U.protocol_bytes()
    R = U.load('045c_runtime')
    clean, metadata, fence, hosts = R.physical_guard()
    S = U.load('045b_score')
    C = U.load('045b_match_contract_check')
    source, edits = C.choosing_source()
    expression = compile(ast.Expression(C.predicate(source)), '<040c comparator>', 'eval')
    def old(center, t, d):
        return bool(eval(expression, {'__builtins__':{}, 'abs':abs},
                         dict(candidates=SimpleNamespace(center=center), t=t, d=d)))
    toy = dict(campaign='toy', tic=0, sector=1, kind='real', center=0., dur_h=2.4,
               snr=8., primary=True, product='a', depth_ppm=1000., flags='',
               accepted={'B':True, 'K':True})
    synthetic = 0
    for delta in (0., .09, .1, .1000001, .16, .3):
        event = dict(toy, center=delta)
        assert S.recovery_matches(event, (0., .2), 0, 'real') == old(delta, 0., .2)
        synthetic += 1
    assert not S.recovery_matches(dict(toy, center=.16), (0., .2), 0, 'real')
    assert S.compatible(dict(toy, center=.16), dict(toy, dur_h=4.8))
    for change in (dict(tic=1), dict(kind='flip'), dict(primary=False), dict(snr=6.99)):
        assert not S.recovery_matches(dict(toy, **change), (0., .2), 0, 'real')
        synthetic += 1
    assert not S.new_indices([dict(toy, product='b')], [toy])
    assert S.new_indices([dict(toy, kind='flip')], [toy]) == {0}
    assert len(S.new_indices([dict(toy, center=.01), dict(toy, center=.03)], [toy], True)) == 1
    assert not S.new_indices([dict(toy, center=.04), dict(toy, center=-.09)],
                             [toy, dict(toy, center=.13)], True)
    # Provenance mutations: promotion without event change earns no new credit.
    prior = dict(toy, accepted={'B':False, 'K':False})
    credit, unresolved, journal = S.attributed([prior], [toy], [(0., .2)], 0, 'real', 'K')
    assert not credit and unresolved == {0}
    credit, unresolved, journal = S.attributed([prior], [dict(toy, depth_ppm=1100.)],
                                              [(0., .2)], 0, 'real', 'K')
    assert credit == {0} and not unresolved
    assert not S.historical([toy], [toy], [(0., .2)], 0, 'real', 'K')
    # Missing evidence and missing protected populations cannot pass.
    result = S.decision({})
    assert not any(result['quantitative_gates'].values())
    assert result['adoption'] == 'NOT ESTABLISHED'
    good = dict(n=10, change=1., interval=[.1, 2.])
    summary = dict(possible=good, background=dict(B=dict(real=174, flip=79), K=dict(real=174, flip=79)),
        new_alarms=dict(real=0, flip=0), t156_reference=good,
        protected_recovery={k:good for k in [*(f'bin{i}' for i in range(5)), 'faint']},
        protected_alarms={k:dict(B_flip=0, K_flip=0) for k in
            ('era_pre56', 'era_56_93', 'era_94plus', 'SPOC', 'TESS-SPOC', 'QLP')},
        alarm_coverage_complete=True, identity_passed=True, attribution_agrees=True, context_agrees=True)
    assert all(S.decision(summary)['quantitative_gates'].values())
    assert S.decision(summary)['adoption'] == 'NOT ESTABLISHED'
    mutants = 0
    for key, replacement in [('possible', dict(good, interval=[0., 2.])),
                             ('t156_reference', dict(good, change=-1., interval=[-2., -.1])),
                             ('protected_recovery', {})]:
        changed = dict(summary, **{key:replacement})
        assert not all(S.decision(changed)['quantitative_gates'].values())
        mutants += 1
    # Resume file corruption must be detected, rather than skipped.
    U.save('marker-test/result.json', dict(value=1))
    U.finish('marker-test/complete.json', {'task':'toy'}, ['marker-test/result.json'])
    assert U.marker('marker-test/complete.json', {'task':'toy'}, ['marker-test/result.json'])
    U.save('marker-test/result.json', dict(value=2))
    try:
        U.marker('marker-test/complete.json', {'task':'toy'}, ['marker-test/result.json'])
    except RuntimeError:
        mutants += 1
    else:
        raise AssertionError('Corrupted completed output accepted')
    # Read the choosing metadata, then only selected clean saved event groups.
    saved_trials, saved_comparisons = 0, 0
    for campaign in ('g2', 'g3'):
        records = U.read(U.ROOT/f'data/astra/033/records/choosing-{campaign}.json')
        selected = sorted((r for r in records if int(r['star']) in clean and r['observed']),
                          key=lambda r:r['trial'])[:3]
        for record in selected:
            saved_trials += 1
            star = record['star']
            for sector in record['changed']:
                base = U.ROOT/f'data/stage3_{campaign}/r1dev_{campaign}_seen_bcd29c7aabb0'
                for kind in ('groups', 'groups_sap'):
                    path = base/kind/f'{star}_{sector}.json'
                    if not path.exists():
                        continue
                    expected = (U.ROOT/'data').resolve()/path.relative_to(U.ROOT/'data')
                    if path.resolve() != expected or int(star) not in clean:
                        raise PermissionError('Saved choosing input escaped clean population')
                    group = U.read(path)
                    if (int(group['tic']), int(group['sector'])) != (int(star), int(sector)):
                        raise PermissionError('Saved group identity mismatch')
                    for e in group['events']:
                        if e['kind'] != 'real' or e['snr'] < 7:
                            continue
                        # Comparator equivalence only, not a tier/primary replay.
                        candidate = dict(e, tic=star, primary=True)
                        for truth in record['observed']:
                            assert S.recovery_matches(candidate, truth, star, 'real') == old(
                                e['center'], truth[0], truth[1])
                            saved_comparisons += 1
    assert saved_trials == 6 and saved_comparisons > 0
    # Deterministic synthetic callback fixtures, no confirmation randomness.
    planner = U.load('045c_driver')
    fake_hosts, fake_visits = [], []
    for i in range(696):
        fake_hosts.append(dict(tic=str(i), campaign='toy', period=[6, 11, 15, 22, 30][i % 5],
            possible_input_eligible=True, original_cap_ppm=None, original_radius=None,
            binary_epoch=0., tmag=12.))
        fake_visits.append(dict(tic=str(i), campaign='toy', sector=1, available=True))
    fixture_order = lambda coords:hashlib.sha256(json.dumps(coords).encode()).digest()
    planned = planner.plan(fake_hosts, fake_visits, fixture_order, lambda _: .5)
    counts = Counter(r['population'] for r in planned['attempts'])
    assert counts == dict(possible=2000, T156=2000, reference=400)
    for population, cap in [('possible', 9), ('T156', 9), ('reference', 2)]:
        uses = Counter(r['star'] for r in planned['attempts'] if r['population'] == population)
        assert max(uses.values()) <= cap
    try:
        planner.plan([dict(h, possible_input_eligible=False) for h in fake_hosts],
                     fake_visits, fixture_order, lambda _: .5)
    except RuntimeError:
        mutants += 1
    else:
        raise AssertionError('Insufficient host capacity accepted')
    # Host clustering, opposite gains on two hosts shared across every bin.
    import numpy as np
    inference = U.load('045c_inference')
    all_hosts = [('toy', i) for i in range(696)]
    weights = np.ones((10000, 696), dtype=np.int16)
    weights[:5000, 0] = 2; weights[:5000, 1] = 0
    weights[5000:, 0] = 0; weights[5000:, 1] = 2
    cases = [dict(population='toy', campaign='toy', trial=b*2+i, bin=b, star=i,
                  real=dict(B=bool(i), K=not bool(i))) for b in range(5) for i in (0, 1)]
    estimate = inference.paired(cases, all_hosts, weights)
    assert estimate['change'] == 0 and estimate['interval'] == [-100., 100.]
    assert estimate['max_host_contribution'] == 5 and estimate['distinct_hosts'] == 2
    assert inference.paired([], all_hosts, weights)['interval'] is None
    runner = U.load('045b_run')
    try:
        runner.qualification_gate()
    except RuntimeError:
        mutants += 1
    else:
        raise AssertionError('Incomplete qualification accepted')
    receipt = dict(status='PRE_SEED_BOUNDED_CHECKS_PASS', clean_hosts=len(clean),
        choosing_wrapper_edits=edits, synthetic_recovery_cases=synthetic,
        saved_choosing_trials=saved_trials, saved_B_coordinate_comparisons=saved_comparisons,
        deliberate_gate_or_resume_mutations=mutants, seed_accessed=False,
        synthetic_planned_attempts=dict(counts),
        synthetic_host_bootstrap_interval=estimate['interval'],
        limitations=['Saved comparator only, not full B recovery reproduction',
                    'No runtime identity, throughput, full inference or independent review'])
    U.save('checks.json', receipt)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()
