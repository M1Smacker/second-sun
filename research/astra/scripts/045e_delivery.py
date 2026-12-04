"""Static delivery and blocked readiness, never an execution authorization."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045e'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sources = sorted((ROOT/'research/astra/scripts').glob('045e_*.py'))
    for path in sources:
        text = path.read_text(encoding='utf-8')
        ast.parse(text)
        assert not any(c in text for c in ('\u2013', '\u2014', '\x00'))
    pins = read(ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    for name in frozen:
        path = 'pipeline/'+name+'.py'
        assert sha(ROOT/path) == pins[path]
    blocker = read(OUT/'blocker-recount.json')
    assert blocker['status'] == 'BLOCKED'
    assert read(OUT/'amendment-checks.json')['status'] == 'passed'
    assert read(OUT/'synthetic-checks.json')['status'] == 'MADE_UP_CHECKS_PASS'
    result = dict(status='BLOCKED_NOT_AN_EXECUTION_SEAL', node='1.6',
        reason='Both campaigns stop at amendment-2 missing after common-window witness',
        parsed_sources=len(sources), frozen_originals_byte_identical=12,
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sources},
        qualification_sha256={p.name:sha(p) for p in (
            OUT/'amendment-checks.json', OUT/'synthetic-checks.json', OUT/'blocker-recount.json')},
        placebo='NOT AVAILABLE, amendment 2', seed_accessed=False, confirmation_launched=False,
        execution_seal_ready=False, qualified_detached_command_available=False,
        uncompleted=['Complete choosing reproduction', 'Full orchestration', 'Parent aggregation',
                    'Radius provenance', 'Protected era/product reporting', 'Inference/verdict wiring',
                    'Read-set closure', 'Seven-worker final-build timing', 'Execution seal'],
        producer_verification_only=True, independent_review=False)
    for name in ('delivery.json', 'execution-readiness.json', 'progress.json'):
        (OUT/name).write_text(json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('source_sha256','qualification_sha256')}, sort_keys=True))


if __name__ == '__main__':
    main()
