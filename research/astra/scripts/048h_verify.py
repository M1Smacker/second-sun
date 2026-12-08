"""Producer delivery consistency checks; never imports the science pipeline."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048h'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    original = read(ROOT/'data/astra/048g/execution-seal.json')
    seal = read(OUT/'execution-seal.json')
    before = read(OUT/'manifest-before.json')
    after = read(OUT/'manifest-rechecked.json')
    forward = read(OUT/'eol-restore-receipt.json')
    reverse = read(OUT/'workcopy-restore-receipt.json')
    assert seal['status'] == 'QUALIFIED_AWAITING_CLAUDE_MERGE'
    assert seal['sha256'] == original['sha256'] and seal['sources'] == original['sources']
    assert all(v is True for v in seal['qualification'].values())
    assert after['checked'] == before['checked'] == len(original['sha256'])
    assert after['byte_mismatches'] == 0 and not after['mismatches']
    expected = {r['path']:r['expected'] for r in before['mismatches']}
    assert all(r['newline_only'] for r in before['mismatches'])
    assert {r['path']:r['expected'] for r in forward['files']} == expected
    assert forward['failed'] == 0 and forward['restored'] == len(expected)
    assert {r['path']:r['pinned_sha256'] for r in reverse['files']} == expected
    for row in reverse['files']:
        path = ROOT/row['path']
        head = subprocess.run(['git', 'show', 'HEAD:'+row['path']], cwd=ROOT,
                              check=True, capture_output=True).stdout
        assert path.read_bytes() == head
        assert digest(path) == row['head_sha256'] and row['text_equal']
    inherited = read(OUT/'inherited-evidence.json')['sha256']
    for name, expected_hash in inherited.items():
        assert digest(ROOT/'data/astra/048g'/name) == expected_hash
        if name != 'execution-seal.json':
            assert digest(OUT/name) == expected_hash
    for name, expected_hash in seal['qualification_evidence_sha256'].items():
        assert digest(OUT/name) == expected_hash
    handoff = read(OUT/'handoff-check.json')
    assert digest(OUT/'execution-seal.json') == handoff['execution_seal_sha256']
    assert digest(ROOT/'research/astra/scripts/048h_seal.py') == handoff['coordinator_sha256']
    pins = read(ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    assert all(digest(ROOT/f'pipeline/{name}.py') == pins[f'pipeline/{name}.py'] for name in frozen)
    for name in ('048h_seal.py', '048h_verify.py'):
        ast.parse((ROOT/'research/astra/scripts'/name).read_text(encoding='utf-8'))
    assert read(OUT/'finish-stages.json')['children_ended']
    assert read(OUT/'progress.json')['status'] == 'complete'
    result = dict(status='passed', manifest_entries=after['checked'],
                  pre_restore_mismatches=len(before['mismatches']), restored_to_head=reverse['count'],
                  inherited_receipts=len(inherited), qualification_evidence=len(seal['qualification_evidence_sha256']),
                  frozen_byte_matches=len(frozen), original_pins_preserved=True,
                  seal_sha256=digest(OUT/'execution-seal.json'), seed_accessed=False,
                  confirmation_launched=False, independent_review=False,
                  full_manifest_rehashed_after_HEAD_cleanup=False)
    (OUT/'delivery-check.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
