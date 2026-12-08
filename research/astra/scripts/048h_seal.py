"""Resume only the completed 048g finalizer, with outputs confined to 048h."""
import hashlib
import datetime
import importlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048h'
PREVIOUS = ROOT/'data/astra/048g'
REF = 'astra/048g-k-seal'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True).stdout


def safe(name):
    path = ROOT/name
    if Path(name).is_absolute() or '..' in Path(name).parts or 'seed' in Path(name).name.lower():
        raise RuntimeError('Unsafe or seed manifest entry refused')
    return path


def scan(name):
    seal = read(PREVIOUS/'execution-seal.json')
    mismatches = []
    for relative, expected in seal['sha256'].items():
        path = safe(relative)
        raw = path.read_bytes()
        if digest(raw) != expected:
            lf = raw.replace(b'\r\n', b'\n')
            newline_only = (b'\0' not in raw and expected in
                            (digest(lf), digest(lf.replace(b'\n', b'\r\n'))))
            if newline_only:
                raw.decode('utf-8')
            mismatches.append(dict(path=relative, expected=expected, actual=digest(raw),
                                   newline_only=newline_only))
    result = dict(checked=len(seal['sha256']), byte_mismatches=len(mismatches),
                  mismatches=mismatches, seed_accessed=False)
    save(name, result)
    print(json.dumps({k:v for k,v in result.items() if k != 'mismatches'}), flush=True)
    if any(not m['newline_only'] for m in mismatches):
        raise RuntimeError('Non-newline byte mismatch; restoration refused')
    return result


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    seal = read(PREVIOUS/'execution-seal.json')
    # Materialize absent predecessor scripts using read-only Git, preserving all existing work.
    names = set(n for n in seal['sha256'] if n.startswith('research/astra/scripts/'))
    names.update(git('ls-tree', '-r', '--name-only', REF, 'research/astra/scripts').decode().splitlines())
    names = {n for n in names if n in seal['sha256'] or Path(n).name.startswith('048g')}
    restored = []
    for name in sorted(names):
        path = safe(name)
        if path.exists():
            continue
        raw = git('show', REF+':'+name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        restored.append(dict(path=name, sha256=digest(raw)))
    save('extracted-sources.json', dict(ref=REF, files=restored, git_writes=False))
    scan('manifest-before.json')


def seal():
    # The unchanged predecessor finalizer below performs the full byte recheck.
    # First ensure each authorized rewrite reached its original pin.
    for row in read(OUT/'manifest-before.json')['mismatches']:
        assert digest(safe(row['path']).read_bytes()) == row['expected']
    # Copy receipts only, not private light, seeds or fresh trial material.
    names = ['remaining-stages', 'source-check', 'choosing-manifest-checks',
             'qualification-runtime', 'full-zero-g2', 'full-zero-g3',
             'bounded-plants-g2', 'bounded-plants-g3', 'sky-check',
             'input-guard-checks', 'amendment-checks', 'integration-checks',
             'driver-checks', 'synthetic-checks', 'mutation-checks', 'verification',
             'known-context-qualification', 'known-windows-qualification', 'throughput',
             'execution-seal']
    inherited = {}
    for name in names:
        raw = (PREVIOUS/(name+'.json')).read_bytes()
        (OUT/(name+'.json')).write_bytes(raw)
        inherited[name+'.json'] = digest(raw)
    save('inherited-evidence.json', dict(source='data/astra/048g', sha256=inherited,
                                       qualification_repeated=False))
    sys.path.insert(0, str(Path(__file__).parent))
    finalizer = importlib.import_module('048g_seal')
    finalizer.U.OUT = OUT
    assert finalizer.U.ROOT == ROOT
    print(json.dumps(dict(root=str(ROOT), outputs=str(OUT), seed_accessed=False)), flush=True)
    finalizer.main()
    delivery = read(OUT/'delivery.json')
    save('manifest-rechecked.json', dict(checked=delivery['pinned_input_byte_matches'],
         byte_mismatches=0, mismatches=[], method='048g_seal.main full actual-byte loop',
         seed_accessed=False))
    result = read(OUT/'execution-seal.json')
    assert result['status'] == 'QUALIFIED_AWAITING_CLAUDE_MERGE'
    assert result['sha256'] == read(PREVIOUS/'execution-seal.json')['sha256']
    save('handoff-check.json', dict(status='passed', original_pins_preserved=True,
         inherited_evidence_sha256=inherited, execution_seal_sha256=digest((OUT/'execution-seal.json').read_bytes()),
         finalizer_sha256=digest((ROOT/'research/astra/scripts/048g_seal.py').read_bytes()),
         coordinator_sha256=digest(Path(__file__).read_bytes()), seed_accessed=False,
         confirmation_launched=False))


def cleanup():
    receipt = read(OUT/'eol-restore-receipt.json')
    pending = []
    for row in receipt['files']:
        name = row['path']
        path = safe(name)
        raw = path.read_bytes()
        assert digest(raw) == row['expected'], 'Pinned bytes changed before cleanup'
        head = git('show', 'HEAD:'+name)
        assert raw.replace(b'\r\n', b'\n') == head.replace(b'\r\n', b'\n'), 'HEAD text differs'
        pending.append((path, head, dict(path=name, pinned_sha256=digest(raw),
                        head_sha256=digest(head), text_equal=True)))
    # Prove every target's text equality before rewriting any target.
    rows = []
    for path, head, row in pending:
        path.write_bytes(head)
        assert path.read_bytes() == head
        rows.append(row)
    save('workcopy-restore-receipt.json', dict(status='WORKCOPY_NEWLINES_RESTORED',
         count=len(rows), files=rows, content_changed=False, git_writes=False,
         next_run_requires_pinned_eol_restoration=True, children_launched=0))
    print(json.dumps(dict(restored_to_head=len(rows), content_changed=False)), flush=True)


def finish():
    progress = dict(status='running', stage='restore_then_final_seal',
                    started=datetime.datetime.now().astimezone().isoformat(),
                    expected_finish='Unknown: full manifest disk-read time not established',
                    seed_accessed=False, confirmation_launched=False)
    save('progress.json', progress)
    commands = [
        ('eol-restore', [sys.executable, '-I', '-B', 'research/astra/tools/restore_pinned_eol.py',
                        'data/astra/048h/manifest-before.json', 'data/astra/048h/eol-restore-receipt.json']),
        ('seal', [sys.executable, '-I', '-B', str(Path(__file__)), 'seal'])]
    stages = []
    try:
        for name, command in commands:
            with (OUT/(name+'.stdout.log')).open('w', encoding='utf-8') as stdout, \
                 (OUT/(name+'.stderr.log')).open('w', encoding='utf-8') as stderr:
                result = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr)
            stages.append(dict(stage=name, exit_code=result.returncode))
            if result.returncode:
                raise RuntimeError('Stage refused: '+name)
    finally:
        # All synchronous children have ended before any HEAD restoration.
        if (OUT/'eol-restore-receipt.json').exists():
            cleanup()
        save('finish-stages.json', dict(stages=stages, children_ended=True))
    progress.update(status='complete', stage='sealed_and_workcopy_restored',
                    finished=datetime.datetime.now().astimezone().isoformat())
    save('progress.json', progress)
    print(json.dumps(progress), flush=True)


if __name__ == '__main__':
    {'prepare':prepare, 'scan':lambda:scan('manifest-rechecked.json'),
     'seal':seal, 'cleanup':cleanup, 'finish':finish}[sys.argv[1]]()
