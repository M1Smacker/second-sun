"""Static delivery checks and aggregate producer receipts, not qualification."""
import ast
from collections import defaultdict
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045d_runtime')
U = D.U


def era(sector):
    return 'pre56' if sector < 56 else '56_93' if sector <= 93 else '94plus'


def main():
    clean, _, _, _ = D.adapter().physical_guard()
    paths = list(U.SCRIPTS.glob('045d_*.py'))
    for path in paths:
        text = path.read_text(encoding='utf-8')
        ast.parse(text)
        if any(c in text for c in ('\u2013', '\u2014', '\x00')):
            raise ValueError('Forbidden dash or NUL in new source')
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    for name in frozen:
        relative = 'pipeline/'+name+'.py'
        if U.digest(U.ROOT/relative) != pins['sources'][relative]:
            raise RuntimeError('Frozen original differs')
    available = defaultdict(set)
    for v in U.read(U.ROOT/'data/astra/045/visits.json'):
        if v['available']:
            available[v['campaign'], v['author'], era(v['sector'])].add(int(v['tic']))
    sample = U.read(U.ROOT/'data/astra/044b/identity-sample.json')
    observed = defaultdict(set)
    for r in sample['rows']:
        if int(r['tic']) in clean:
            observed[r['campaign'], r['author'], era(r['sector'])].add(int(r['tic']))
    insufficient = [key for key in available if len(observed[key]) < 2]
    coverage = dict(available_cells=len(available), sample_cells=len(observed),
                    cells_below_two_distinct_hosts=len(insufficient),
                    minimum_distinct_sample_hosts=min(map(len, observed.values())),
                    empty_cells_reported=len(sample['empty_cells']))
    S = importlib.import_module('045b_score')
    good = dict(n=10, change=1., interval=[.1, 2.])
    summary = dict(possible=good, background=dict(B=dict(real=174, flip=79), K=dict(real=174, flip=79)),
        new_alarms=dict(real=0, flip=0), t156_reference=good,
        protected_recovery={k:dict(good) for k in [*(f'bin{i}' for i in range(5)), 'faint']},
        protected_alarms={k:dict(B_flip=0, K_flip=0) for k in
            ('era_pre56', 'era_56_93', 'era_94plus', 'SPOC', 'TESS-SPOC', 'QLP', 'SPOC-SAP')},
        alarm_coverage_complete=True, identity_passed=True, attribution_agrees=True, context_agrees=True)
    assert all(S.decision(summary)['quantitative_gates'].values())
    summary['protected_recovery']['faint']['interval'] = [-3., 2.]
    assert not S.decision(summary)['quantitative_gates']['protected_recovery']
    summary['protected_recovery']['faint']['interval'] = [-2.99, 2.]
    assert S.decision(summary)['quantitative_gates']['protected_recovery']
    summary['protected_alarms']['SPOC-SAP']['K_flip'] = 1
    assert not S.decision(summary)['quantitative_gates']['protected_alarms']
    summary['protected_alarms']['SPOC-SAP']['K_flip'] = 0
    summary['alarm_coverage_complete'] = False
    assert not S.decision(summary)['quantitative_gates']['protected_alarms']
    assert S.decision(summary)['adoption'] == 'NOT ESTABLISHED'
    result = dict(status='STATIC_AND_BOUNDED_DELIVERY_CHECKS_PASS', parsed_new_sources=len(paths),
        frozen_originals_unchanged=12, identity_metadata_coverage=coverage,
        protected_threshold_boundary_red=True, sap_alarm_increase_red=True,
        unknown_alarm_coverage_red=True, source_sha256={p.name:U.digest(p) for p in paths},
        exclusions=['Not complete execution seal', 'Not independent review',
                    'Not successful complete choosing reproduction', 'Not full-driver qualification'])
    U.save('delivery.json', result)
    print({k:v for k,v in result.items() if k != 'source_sha256'})


if __name__ == '__main__':
    main()
