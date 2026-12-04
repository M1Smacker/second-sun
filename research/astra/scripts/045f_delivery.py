"""Deliver a blocked readiness receipt, never an executable science seal."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045f'
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def read(name):
    return json.loads((OUT/name).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    blocker = read('blocker-recount.json')
    assert blocker['status'] == 'BLOCKED'
    assert read('amendment-checks.json')['status'] == 'passed'
    assert read('synthetic-checks.json')['status'] == 'MADE_UP_CHECKS_PASS'
    sources = sorted((ROOT/'research/astra/scripts').glob('045f_*.py'))
    for path in sources:
        text = path.read_text(encoding='utf-8')
        ast.parse(text)
        assert not any(c in text for c in ('\u2013', '\u2014', '\x00'))
        assert all(line.rstrip() == line for line in text.splitlines())
    pins = json.loads((ROOT/'data/astra/045/input-hashes.json').read_text(encoding='utf-8'))['sources']
    names = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
             'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    assert all(sha(ROOT/f'pipeline/{n}.py') == pins[f'pipeline/{n}.py'] for n in names)
    # Exercise the actual CLI. The built-in refusal runs before source seal,
    # merge or seed processing, and cannot be waived by a private receipt.
    probe = subprocess.run([PY, '-I', '-B', str(ROOT/'research/astra/scripts/045f_run.py'), 'run'],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (OUT/'refused-launch.stdout.log').write_bytes(probe.stdout)
    (OUT/'refused-launch.stderr.log').write_bytes(probe.stderr)
    assert probe.returncode != 0 and b'No seed permitted' in probe.stderr
    assert not (OUT/'seed.bin').exists() and not (OUT/'seed-journal.json').exists()
    result = dict(status='BLOCKED_NOT_AN_EXECUTION_SEAL', node='1.6',
        blocker='G2 untouched sap_burst_n is outside the permitted common/common_n exception',
        parsed_sources=len(sources), frozen_originals_byte_identical=12,
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sources},
        qualification_sha256={n:sha(OUT/n) for n in
            ('amendment-checks.json', 'synthetic-checks.json', 'blocker-recount.json')},
        campaigns=blocker['campaigns'], placebo='NOT AVAILABLE, amendment 2',
        science_cli_refusal_verified=True, seed_accessed=False, confirmation_launched=False,
        execution_seal_ready=False, qualified_detached_command_available=False,
        source_drafts_not_runtime_qualified=['045f_run.py', '045f_results.py'],
        unfinished=['Successful complete G2 choosing qualification',
            'Explained-neighbour integration into all alarm gates',
            'Full-driver interruption/resume and aggregation qualification',
            'Radius/product/era provenance qualification', 'Read-set closure qualification',
            'Final-build seven-worker timing and complete-run wall-time range', 'Execution seal'],
        producer_verification_only=True, independent_review=False)
    for name in ('delivery.json', 'execution-readiness.json', 'progress.json'):
        (OUT/name).write_text(json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('source_sha256', 'qualification_sha256')}, sort_keys=True))


if __name__ == '__main__':
    main()
