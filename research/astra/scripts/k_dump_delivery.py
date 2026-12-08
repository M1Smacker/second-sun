"""Terminal producer verification, no science imports or light reads."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/048j'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    print('ROOT:',ROOT,'OUTPUT:',OUT)
    controller=read(OUT/'controller.json')
    assert controller['children_ended'] and controller['status']!='running'
    manifest=read(OUT/'execution-seal.json')
    dump=manifest['dump-only-references']
    assert len(dump)==56 and not set(dump)&set(manifest['sha256'])
    assert read(OUT/'manifest-recount.json')['general_fenced']==0
    assert read(OUT/'dump-mutation.json')['status']=='passed'
    logs=[]
    for p in OUT.glob('dump-opens-*.jsonl'):
        for line in p.read_text(encoding='utf-8').splitlines():
            row=json.loads(line)
            assert row['path'] in dump and row['event']=='successful_open'
            frames={tuple(f) for f in row['caller']}
            assert ('stage2_search.py','dumps_for') in frames
            assert ('033_inputs.py','dumps_for') in frames
            logs.append(row)
    restored=read(OUT/'workcopy-restore-receipt.json')
    for row in restored['files']:
        path=ROOT/row['path']
        head=subprocess.check_output(['git','show','HEAD:'+row['path']],cwd=ROOT)
        assert path.read_bytes()==head and sha(path)==row['head_sha256']
    pins=read(ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen=('stage2_search','detect_v2','audit_all','audit_paths','common_time',
        'stage3_core','stage3','sap_twin','stage3_report','dataset','vopts','petrova_mask')
    assert all(sha(ROOT/f'pipeline/{n}.py')==pins[f'pipeline/{n}.py'] for n in frozen)
    helpers=0
    for p,h in manifest['sources'].items():
        if '/048j' in p:
            assert sha(ROOT/p)==h
            ast.parse((ROOT/p).read_text(encoding='utf-8'))
            helpers+=1
    sealed=controller['status']=='SEALED'
    if sealed:
        assert manifest['status']=='QUALIFIED_AWAITING_CLAUDE_MERGE'
        delivery=read(OUT/'delivery.json')
        assert sha(OUT/'execution-seal.json')==delivery['execution_seal_sha256']
        assert all(manifest['qualification'].values())
        # remaining-stages and dump-pin-verification may have terminal updates;
        # the seal pins their pre-finalizer states, preserved by the coordinator.
        for name,h in manifest['qualification_evidence_sha256'].items():
            p=OUT/name
            if name=='remaining-stages.json':
                p=OUT/'qualified-remaining-stages.json'
            assert sha(p)==h,name
        assert logs,'No successful runtime dump reference open recorded'
    result=dict(status='passed',terminal_status=controller['status'],qualified=sealed,
        successful_dump_open_records=len(logs),runtime_open_records=sum(not r['verification'] for r in logs),
        verification_open_records=sum(r['verification'] for r in logs),
        distinct_dump_paths=len({r['path'] for r in logs}),
        open_records_by_api=dict(Counter(r['api'] for r in logs)),
        every_logged_caller_valid=True,restored_head_files=len(restored['files']),
        frozen_original_hashes=12,task_helper_hashes=helpers,
        seed_accessed=False,independent_review=False,
        full_manifest_rehashed_after_cleanup=False)
    (OUT/'delivery-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':
    main()
