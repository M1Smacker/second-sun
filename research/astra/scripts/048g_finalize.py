"""Static delivery check and terminal refusal receipt, never final qualification."""
import ast
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
Q = importlib.import_module('048g_qualification')
U = Q.U


def main():
    raw = U.read(U.OUT/'qualification-runtime.json')
    assert raw['status'] == 'complete' and raw['exit_codes'] == [0]*7
    for c in ('g2', 'g3'):
        assert U.read(U.OUT/f'full-zero-{c}.json')['status'] == 'passed'
    sky = U.read(U.OUT/'sky-check.json')
    assert sky['status'] == 'passed_with_authorized_exclusions' and sky['excluded_files'] == 2
    for name in ('input-guard-checks', 'amendment-checks', 'integration-checks', 'driver-checks'):
        assert U.read(U.OUT/(name+'.json'))['status'] == 'passed'
    assert U.read(U.OUT/'synthetic-checks.json')['status'] == 'MADE_UP_CHECKS_PASS'
    replay = U.read(U.OUT/'verification.json')
    assert all(not n for c in replay['campaigns'].values()
               for recipe in c['mismatches'].values() for n in recipe.values())
    seal = U.read(U.OUT/'execution-seal.json')
    missing = [f'data/astra/033/records/choosing-{c}.json' for c in ('g2', 'g3')
               if f'data/astra/033/records/choosing-{c}.json' not in seal['sha256']]
    assert missing == [f'data/astra/033/records/choosing-{c}.json' for c in ('g2', 'g3')]
    assert seal['status'] == 'INCOMPLETE_NO_SEED'
    parsed = 0
    for path in HERE.glob('048g*.py'):
        ast.parse(path.read_text(encoding='utf-8'))
        parsed += 1
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    assert all(U.digest(U.ROOT/f'pipeline/{name}.py') == pins[f'pipeline/{name}.py'] for name in frozen)
    assert not (U.OUT/'seed.bin').exists() and not (U.OUT/'seed-journal.json').exists()
    result = dict(status='BLOCKED_UNSEALED_CHOOSING_INPUT', parsed_sources=parsed,
        frozen_byte_matches=12, raw_visits=raw['planned_visits'],
        raw_wall_seconds=raw['wall_seconds'], missing_manifest_inputs=missing,
        full_context_records={c:U.read(U.OUT/f'full-zero-{c}.json')['final_context_records']
                              for c in ('g2', 'g3')},
        execution_seal_status=seal['status'],
        sky_scan=dict(status=sky['status'], checked=sky['checked'],
                      excluded=sky['excluded_files'], retained=sky['retained_files']),
        seed_accessed=False, confirmation_launched=False, independent_review=False,
        scope='Static syntax, frozen hashes and completed evidence; paired plants refused before replay')
    U.save('delivery.json', result)
    U.save('progress.json', result)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
