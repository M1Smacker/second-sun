"""Narrowed-manifest qualification coordinator. No seed or production entry point."""
import ast
import csv
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/048j'
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')


def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def prepare():
    suffixes = ('runtime', 'science', 'qualification', 'source_check', 'verify',
        'manifest_checks', 'checks', 'fixture_input_guard_checks',
        'fixture_amendment_checks', 'fixture_checks', 'fixture_integration_checks',
        'fixture_driver_checks', 'known_context', 'seal')
    relocation = []
    for suffix in suffixes:
        source = HERE/f'048g_{suffix}.py'
        dest = HERE/f'048j_{suffix}.py'
        original = source.read_bytes().replace(b'048g', b'048j')
        raw = original
        if suffix == 'qualification':
            anchor = b"HERE = Path(__file__).resolve().parent"
            raw = raw.replace(anchor, b"import importlib.util as _spec\n"
                b"_path = Path(__file__).with_name('048j_trace.py')\n"
                b"_s = _spec.spec_from_file_location('trace048j', _path)\n"
                b"_m = _spec.module_from_spec(_s)\n_s.loader.exec_module(_m)\n"+anchor)
            raw = raw.replace(b"    elif mode == 'sky':\n", b"    elif mode == 'sky':\n"
                b"        run = importlib.import_module('048jq_run')\n"
                b"        run.read_guard(U.read(U.OUT/'execution-seal.json'))\n")
        if suffix == 'seal':
            raw = raw.replace(b"len(stage['stages']) == 14", b"len(stage['stages']) == 18")
        if dest.exists() and dest.read_bytes() not in (raw, original):
            raise RuntimeError('Existing relocation differs')
        dest.write_bytes(raw)
        ast.parse(raw)
        relocation.append(dict(source=source.name, source_sha256=sha(source),
                               target=dest.name, sha256=sha(dest)))
    save('relocations.json', relocation)
    seal = read(OUT/'execution-seal.json')
    save('before-helper-refresh-manifest.json', seal)
    sources = {k:v for k,v in seal['sources'].items() if '/048g' not in k}
    for p in HERE.glob('048j*.py'):
        key = p.relative_to(ROOT).as_posix()
        seal['sha256'][key] = sources[key] = sha(p)
    seal['sources'] = sources
    save('execution-seal.json', seal)
    removed = read(OUT/'removed-private.json')
    refs = set()
    for campaign in ('g2', 'g3'):
        seen = set()
        with (ROOT/f'data/{campaign}/manifest.csv').open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r['author'] == 'SPOC':
                    sector = int(r['file'].split('-s')[1][:4])
                    if sector not in seen:
                        refs.add(f"data/{campaign}/{r['tic']}/{r['file']}")
                        seen.add(sector)
    old_pins = read(ROOT/'data/astra/045/input-hashes.json')
    selected = {r['path'] for r in removed}
    log_matches = []
    for folder in ('048f', '048g', '048h'):
        for p in (ROOT/'data/astra'/folder).glob('*.log'):
            text = p.read_text(encoding='utf-8', errors='replace').replace('\\','/')
            matches = sorted(n for n in selected if n in text)
            if matches:
                log_matches.append(dict(log=p.relative_to(ROOT).as_posix(), paths=matches))
    save('provenance-private.json', dict(removed=len(removed),
        first_spoc_reference_matches=len(selected & refs),
        inherited_045_files=sum(n in old_pins['files'] for n in selected),
        inherited_045_sources=sum(n in old_pins['sources'] for n in selected),
        log_matches=log_matches,
        historical_successful_open_audit_unavailable=True,
        scope='Metadata and text logs only; no removed file opened'))
    print(json.dumps(dict(relocated=len(relocation), pins=len(seal['sha256']),
        reference_matches=len(selected & refs), matching_logs=len(log_matches))), flush=True)


def refresh():
    """Recheck new local helpers after bootstrap scan, preserving every inherited pin."""
    before = read(OUT/'manifest-before.json')
    old = read(OUT/'before-helper-refresh-manifest.json')['sha256']
    new = read(OUT/'execution-seal.json')['sha256']
    helper = lambda n:n.startswith('research/astra/scripts/048j') and n.endswith('.py')
    changed = {n for n in set(old)|set(new) if old.get(n) != new.get(n)}
    assert all(helper(n) for n in changed)
    assert before['checked'] == len(old)
    assert all(r['newline_only'] or helper(r['path']) for r in before['mismatches'])
    checks = {n:sha(ROOT/n) for n in new if helper(n)}
    assert all(new[n] == actual for n,actual in checks.items())
    save('bootstrap-manifest-scan.json', before)
    before.update(checked=len(new), mismatches=[r for r in before['mismatches'] if not helper(r['path'])],
        task_helper_refresh=dict(checked=len(checks), new_or_changed=len(changed),
            inherited_pins_changed=0, sha256=checks))
    before['byte_mismatches'] = len(before['mismatches'])
    save('manifest-before.json', before)
    print(json.dumps(dict(checked=len(new), helper_rechecks=len(checks),
        newline_only_mismatches=before['byte_mismatches'])), flush=True)


def scan(name):
    seal = read(OUT/'execution-seal.json')
    removed = set(seal['dump-only-references'])
    assert not removed.intersection(seal['sha256'])
    mismatches = []
    for key, expected in seal['sha256'].items():
        if 'seed' in Path(key).name.lower() or '..' in Path(key).parts or Path(key).is_absolute():
            raise RuntimeError('Unsafe manifest entry')
        p = ROOT/key
        actual = sha(p)
        if actual != expected:
            raw = p.read_bytes()
            lf = raw.replace(b'\r\n', b'\n')
            newline_only = b'\0' not in raw and expected in (
                hashlib.sha256(lf).hexdigest(), hashlib.sha256(lf.replace(b'\n',b'\r\n')).hexdigest())
            if newline_only:
                raw.decode('utf-8')
            mismatches.append(dict(path=key, expected=expected, actual=actual, newline_only=newline_only))
    save(name, dict(checked=len(seal['sha256']), byte_mismatches=len(mismatches),
        mismatches=mismatches, dump_only_direct_reads=0, seed_accessed=False))
    print(json.dumps(dict(checked=len(seal['sha256']), byte_mismatches=len(mismatches))), flush=True)
    if any(not r['newline_only'] for r in mismatches):
        raise RuntimeError('Non-newline mismatch')
    return mismatches


def cleanup():
    pending = []
    for row in read(OUT/'eol-restore-receipt.json')['files']:
        p = ROOT/row['path']
        raw = p.read_bytes()
        head = subprocess.check_output(['git','show','HEAD:'+row['path']], cwd=ROOT)
        assert sha(p) == row['expected']
        assert raw.replace(b'\r\n',b'\n') == head.replace(b'\r\n',b'\n')
        pending.append((p, head, dict(path=row['path'], expected=row['expected'],
            head_sha256=hashlib.sha256(head).hexdigest(), text_equal=True)))
    for p, head, row in pending:
        p.write_bytes(head)
        assert p.read_bytes() == head
    save('workcopy-restore-receipt.json', dict(count=len(pending),
        files=[r for _,_,r in pending], content_changed=False, children_ended=True, git_writes=False))


def finish():
    print('ROOT:', ROOT, 'OUTPUT:', OUT, flush=True)
    stages = [('guard-mutation', '048j_guard_mutation.py'),
        ('saved-recount', '048j_verify.py'),
        ('manifest-checks', '048j_manifest_checks.py'),
        ('plants-g2', '048j_qualification.py', 'plants', 'g2'),
        ('plants-g3', '048j_qualification.py', 'plants', 'g3'),
        ('known', '048j_qualification.py', 'known'),
        ('known-context', '048j_known_context.py'),
        ('mutations', '048j_checks.py'),
        ('input-guard', '048j_fixture_input_guard_checks.py'),
        ('amendments', '048j_fixture_amendment_checks.py'),
        ('synthetic', '048j_fixture_checks.py'),
        ('integration', '048j_fixture_integration_checks.py'),
        ('driver', '048j_fixture_driver_checks.py'),
        ('raw', '048j_qualification.py', 'raw'),
        ('full-g2', '048j_qualification.py', 'full_identity', 'g2'),
        ('full-g3', '048j_qualification.py', 'full_identity', 'g3'),
        ('sky', '048j_qualification.py', 'sky'),
        ('metrics', '048j_qualification.py', 'metrics')]
    receipt = dict(status='running', stages=[], seed_accessed=False,
        started=datetime.datetime.now().astimezone().isoformat(),
        expected_finish='Unknown: stops on first refused input; inherited timing not a forecast')
    save('progress.json', receipt)
    env = dict(os.environ, NUMBA_NUM_THREADS='2', OPENBLAS_NUM_THREADS='1',
               OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    try:
        subprocess.run([PY,'-I','-B','research/astra/tools/restore_pinned_eol.py',
            'data/astra/048j/manifest-before.json','data/astra/048j/eol-restore-receipt.json'],
            cwd=ROOT, check=True)
        assert not scan('manifest-rechecked.json')
        for campaign in ('g2', 'g3'):
            with (OUT/f'dump-pin-{campaign}-before.stdout.log').open('wb') as stdout, (OUT/f'dump-pin-{campaign}-before.stderr.log').open('wb') as stderr:
                subprocess.run([PY,'-I','-B',str(HERE/'048j_qualification.py'),'dump-pins',campaign,'before'], cwd=ROOT,env=env,stdout=stdout,stderr=stderr,check=True)
        counts = [read(OUT/f'dump-pin-{c}-before.json')['checked'] for c in ('g2','g3')]
        assert sum(counts) == 56
        save('dump-pin-verification.json',dict(status='passed',checked=sum(counts),direct_hash_reads=0,actual_dump_caller=True))

        save('source-check.json', dict(byte_mismatches=0,
             scope='Full manifest byte recheck includes all sources'))
        for label, script, *args in stages:
            started = time.monotonic()
            with (OUT/f'{label}.stdout.log').open('wb') as stdout, (OUT/f'{label}.stderr.log').open('wb') as stderr:
                code = subprocess.run([PY,'-I','-B',str(HERE/script),*args], cwd=ROOT,
                    env=env, stdout=stdout, stderr=stderr).returncode
            receipt['stages'].append(dict(label=label, exit_code=code, seconds=time.monotonic()-started))
            save('progress.json', receipt)
            save('remaining-stages.json', receipt)
            if code:
                receipt.update(status='STOPPED', refused_stage=label)
                break
        else:
            receipt['status'] = 'complete'
            save('remaining-stages.json', receipt)
            save('qualified-remaining-stages.json', receipt)
            with (OUT/'seal.stdout.log').open('wb') as stdout, (OUT/'seal.stderr.log').open('wb') as stderr:
                code = subprocess.run([PY,'-I','-B',str(HERE/'048j_seal.py')],
                    cwd=ROOT, env=env, stdout=stdout, stderr=stderr).returncode
            receipt.update(status='SEALED' if not code else 'STOPPED', finalizer_exit_code=code)
    finally:
        cleanup()
        receipt['children_ended'] = True
        receipt['finished'] = datetime.datetime.now().astimezone().isoformat()
        save('progress.json', receipt)
        save('remaining-stages.json', receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    {'prepare':prepare, 'scan':lambda:scan('manifest-before.json'), 'refresh':refresh, 'finish':finish,
     'cleanup':cleanup}[sys.argv[1]]()
