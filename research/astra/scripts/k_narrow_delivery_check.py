"""Bounded terminal verification of the stopped narrow-manifest attempt."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048i'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    progress = read(OUT/'progress.json')
    assert progress['status']=='STOPPED' and progress['refused_stage']=='plants-g2'
    assert progress['children_ended'] and not progress['seed_accessed']
    assert [(r['label'],r['exit_code']) for r in progress['stages']]==[
        ('guard-mutation',0),('saved-recount',0),('manifest-checks',0),('plants-g2',1)]
    assert not (OUT/'bounded-plants-g2.json').exists()
    seal = read(OUT/'execution-seal.json')
    old = read(ROOT/'data/astra/048h/execution-seal.json')
    assert seal['status']=='INCOMPLETE_NO_SEED' and not seal['qualification']
    removed = {r['path']:r for r in read(OUT/'removed-private.json')}
    assert set(old['sha256'])-set(seal['sha256'])==set(removed)
    assert all(seal['sha256'][p]==h for p,h in old['sha256'].items() if p not in removed)
    full = read(OUT/'manifest-rechecked.json')
    assert full['checked']==len(seal['sha256'])==36919 and full['byte_mismatches']==0
    assert not full['mismatches'] and not full['seed_accessed']
    assert read(OUT/'guard-mutation.json')['status']=='passed'
    assert read(OUT/'choosing-manifest-checks.json')['status']=='passed'
    replay = read(OUT/'verification.json')
    assert all(c['clean_observed']==c['completed'] for c in replay['campaigns'].values())
    assert all(not n for c in replay['campaigns'].values() for recipe in c['mismatches'].values() for n in recipe.values())
    forward = read(OUT/'eol-restore-receipt.json')
    reverse = read(OUT/'workcopy-restore-receipt.json')
    assert forward['restored']==reverse['count']==14 and forward['failed']==0
    assert reverse['children_ended'] and not reverse['content_changed']
    expected = {r['path']:r['expected'] for r in forward['files']}
    assert expected=={r['path']:r['expected'] for r in reverse['files']}
    for row in reverse['files']:
        p = ROOT/row['path']
        head = subprocess.check_output(['git','show','HEAD:'+row['path']],cwd=ROOT)
        assert p.read_bytes()==head and digest(p)==row['head_sha256'] and row['text_equal']
    pins = read(ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen = ('stage2_search','detect_v2','audit_all','audit_paths','common_time',
              'stage3_core','stage3','sap_twin','stage3_report','dataset','vopts','petrova_mask')
    assert all(digest(ROOT/f'pipeline/{n}.py')==pins[f'pipeline/{n}.py'] for n in frozen)
    attempts = []
    for p in OUT.glob('removed-attempts-*.jsonl'):
        attempts += [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines()]
    assert attempts and all(a['path'] in removed for a in attempts)
    assert all(a['path'] not in seal['sha256'] for a in attempts)
    paths = sorted({a['path'] for a in attempts})
    assert all('FenceB' in removed[p]['fences'] for p in paths)
    assert any('dumps_for' in ''.join(a['stack']) for a in attempts)
    (OUT/'blocked-request-private.json').write_text(json.dumps(dict(stage='plants-g2',
        paths=paths, open_attempts=len(attempts), distinct_paths=len(paths),
        permission_absent=True, logged_before_OS_open=True),indent=2)+'\n',encoding='utf-8')
    helpers = [ROOT/p for p in seal['sha256'] if p.startswith('research/astra/scripts/048i')]
    for p in helpers:
        assert digest(p)==seal['sha256'][p.relative_to(ROOT).as_posix()]
        ast.parse(p.read_text(encoding='utf-8'))
    assert not (OUT/'seed.bin').exists() and not (OUT/'seed-journal.json').exists()
    value = dict(status='passed', terminal_verdict='STOPPED', refused_stage='plants-g2',
        removed_files=len(removed), full_pinned_byte_checks=full['checked'],
        refused_open_attempts=len(attempts), distinct_refused_files=len(paths),
        clean_observed_trials={c:r['completed'] for c,r in replay['campaigns'].items()},
        completed_stages=3, failed_stages=1, unrun_planned_stages=14,
        restored_HEAD_files=reverse['count'], frozen_original_byte_matches=len(frozen),
        task_helper_byte_matches=len(helpers), seed_accessed=False, confirmation_launched=False,
        qualified_seal_produced=False, candidate_sha256=digest(OUT/'execution-seal.json'),
        independent_review=False, post_cleanup_full_manifest_rehash=False)
    (OUT/'delivery-check.json').write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(value))


if __name__=='__main__':
    main()
