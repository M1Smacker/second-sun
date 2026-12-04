"""Recipe K build utilities. Standard library only, no seed creation or science."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045c'
SCRIPTS = ROOT/'research/astra/scripts'
LOCK_REF = '6d2ed6ccdb45ff45cfa8fab48607355f1d311d34'


def load(name):
    path = SCRIPTS/(name+'.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def save(name, value):
    path = OUT/name
    if not path.resolve().is_relative_to(OUT.resolve()):
        raise PermissionError('Output escape')
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(path.suffix+'.pending')
    pending.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=True,
                                  default=lambda x:x.item())+'\n',
                       encoding='utf-8')
    pending.replace(path)


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def protocol_bytes(ref=LOCK_REF):
    git('merge-base', '--is-ancestor', ref, 'main')
    for name in ('LOCK.md', 'LOCK-AMENDMENT-1.md'):
        path = 'research/astra/k-confirmation/'+name
        if (ROOT/path).read_bytes() != git('show', ref+':'+path):
            raise RuntimeError('Exact amended protocol seal mismatch')


def marker(name, identity, files):
    """Resume only the same task and actual completed file bytes."""
    path = OUT/name
    if not path.exists():
        return False
    previous = read(path)
    if previous['identity'] != identity:
        raise RuntimeError('Interrupted task identity changed')
    if set(previous['sha256']) != set(files):
        raise RuntimeError('Completed file set changed')
    for relative, expected in previous['sha256'].items():
        if digest(OUT/relative) != expected:
            raise RuntimeError('Completed output changed')
    return True


def finish(name, identity, files):
    save(name, dict(identity=identity, sha256={p:digest(OUT/p) for p in files}))


def uniform(seed, coordinates):
    payload = json.dumps(coordinates, separators=(',', ':'), ensure_ascii=True,
                         allow_nan=False).encode('utf-8')
    integer = int.from_bytes(hashlib.sha256(seed+b'\0'+payload).digest(), 'big')
    # A float may round the top 53 bits to 1. Keep the defined [0,1) range.
    return min(integer/2**256, float.fromhex('0x1.fffffffffffffp-1'))
