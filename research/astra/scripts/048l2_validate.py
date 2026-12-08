"""Revalidate the original lock and execution read set, counts only, no seed."""
import importlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
P = importlib.import_module('048l_preflight')


def main():
    print('ROOT='+str(P.ROOT),'OUTPUT='+str(P.OUT),flush=True)
    P.wait_memory()
    started = time.monotonic()
    old = P.read(P.ROOT/'data/astra/048j/execution-seal.json')
    for name,expected in old['sources'].items():
        assert P.digest(P.member(P.ROOT,name))==expected, 'Inherited source changed'
    candidate_path = P.OUT/'execution-seal.json'
    candidate = P.read(candidate_path)
    assert candidate['status']=='INCOMPLETE_NO_SEED'
    original = importlib.import_module('045_verify')
    original.verify('6d2ed6ccdb45ff45cfa8fab48607355f1d311d34')
    original_seconds = time.monotonic()-started
    assert not (set(candidate['sha256']) & set(candidate['dump-only-references']))
    for name,expected in candidate['sha256'].items():
        assert P.digest(P.member(P.ROOT,name))==expected, 'Execution input byte mismatch'
    for name,expected in candidate['qualification_evidence'].items():
        assert P.digest(P.member(P.ROOT,name))==expected, 'Inherited evidence changed'
    frozen = ('stage2_search','detect_v2','audit_all','audit_paths','common_time',
        'stage3_core','stage3','sap_twin','stage3_report','dataset','vopts','petrova_mask')
    pins = P.read(P.ROOT/'data/astra/045/input-hashes.json')['sources']
    assert all(P.digest(P.ROOT/f'pipeline/{n}.py')==pins[f'pipeline/{n}.py'] for n in frozen)
    assert all(not (P.ROOT/f'data/astra/{d}'/n).exists()
        for d in ('045','045h','048j','048l','048l2') for n in ('seed.bin','seed-journal.json'))
    # Preserve precisely the candidate which was actually byte validated.
    (P.OUT/'validated-candidate.json').write_bytes(candidate_path.read_bytes())
    result = dict(status='passed',original_lock_verifier_passed=True,
        original_lock_ref='6d2ed6ccdb45ff45cfa8fab48607355f1d311d34',
        inherited_source_matches=len(old['sources']),frozen_byte_matches=12,
        execution_general_pin_matches=len(candidate['sha256']),
        inherited_evidence_matches=len(candidate['qualification_evidence']),
        dump_only_general_overlap=0,dump_only_files_opened=0,
        original_verifier_seconds=original_seconds,total_seconds=time.monotonic()-started,
        candidate_sha256=P.digest(candidate_path),
        execution_source_hashes=candidate['sources'],
        production_merge_identity='NOT TESTED: new sources await runner commit and Claude merge',
        real_seed_or_journal_present=False)
    (P.OUT/'validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='execution_source_hashes'}),flush=True)


if __name__=='__main__':
    main()
