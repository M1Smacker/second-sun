"""045b mandatory pre-seed preflight, read-only Git and input hashing only.

Does not draw or open any seed, import science, or launch a run.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045'
LOCK = 'research/astra/k-confirmation/LOCK.md'


def equal(a,b):
    if a != b:
        raise RuntimeError('Seal mismatch; no seed or science permitted')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(4*1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def verify(ref):
    if not re.fullmatch('[0-9a-f]{40}',ref):
        raise RuntimeError('A full Claude merge commit is required')
    def git(*args):
        return subprocess.run(['git',*args],cwd=ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
    git('merge-base','--is-ancestor',ref,'main')
    merged = git('show',ref+':'+LOCK)
    current = (ROOT/LOCK).read_bytes()
    equal(current,merged)  # Exact bytes, including line endings.
    match = re.search(rb'Package SHA256: `([0-9a-f]{64})`',merged)
    if not match:
        raise RuntimeError('Package digest missing')
    equal(sha(OUT/'package.json'),match[1].decode())
    package = json.loads((OUT/'package.json').read_text(encoding='utf-8'))
    equal(package['status'],'LOCK_INPUTS_ONLY_NO_SEED')
    for name,digest in package['artifacts'].items():
        if Path(name).name != name:
            raise RuntimeError('Artifact path escape')
        equal(sha(OUT/name),digest)
    hashes = json.loads((OUT/'input-hashes.json').read_text(encoding='utf-8'))
    for kind in ('sources','files'):
        for relative,record in hashes[kind].items():
            p = ROOT/relative
            if '..' in Path(relative).parts or not p.is_relative_to(ROOT):
                raise RuntimeError('Input path escape')
            equal(sha(p),record['sha256'] if isinstance(record,dict) else record)
            if relative.startswith(('research/','pipeline/','targets/')):
                # Preserve actual-byte input digest, compare committed text in its
                # LF form to handle Git's Windows checkout representation.
                equal(p.read_bytes().replace(b'\r\n',b'\n'),git('show',ref+':'+relative).replace(b'\r\n',b'\n'))
    equal((ROOT/'research/astra/scripts/045_verify.py').read_bytes().replace(b'\r\n',b'\n'),
          git('show',ref+':research/astra/scripts/045_verify.py').replace(b'\r\n',b'\n'))
    return package


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--merged-ref',required=True)
    args = parser.parse_args()
    p = verify(args.merged_ref)
    print(json.dumps(dict(seal_matches=True,counts=p['counts'],
        scope='Preflight only. 045b runtime qualification and separate execution source seal required before drawing.')))


if __name__=='__main__':
    main()
