"""044d authorized CRLF-normalized merge gate. No photometry is opened.

Protocol, package and private artifact locks remain byte exact. Source locks
are also checked byte exact, then tracked merge inputs are compared as LF text.
All receipts stay in data/astra/044d. Run project Python -I -B.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/044d'
REF = '4a33391f97389037e64006eac7ebf8dada080aff'
PROTOCOL = 'research/astra/t192/PREREG.md'


def sha(value):
    return hashlib.sha256(value).hexdigest()


def normalized_equal(left, right):
    if left.replace(b'\r\n', b'\n') != right.replace(b'\r\n', b'\n'):
        raise RuntimeError('Input differs beyond CRLF/LF')


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    print('ROOT=' + str(ROOT))
    print('OUTPUT=' + str(OUT))
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/044d'
    git('merge-base', '--is-ancestor', REF, 'main')
    protocol = (ROOT/PROTOCOL).read_bytes()
    assert protocol == git('show', REF + ':' + PROTOCOL)
    blob = git('hash-object', PROTOCOL).decode().strip()
    assert blob == 'c41e7606650ea846ee3ff14960d5ccf20d8963e7'
    spec = importlib.util.spec_from_file_location('verify044b',
        ROOT/'research/astra/scripts/044b_verify_package.py')
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    package = verifier.verify_files(protocol)
    rows = []
    for relative in package['source_hashes']:
        current = (ROOT/relative).read_bytes()
        row = dict(path=relative, checkout_sha256=sha(current),
                   normalized_sha256=sha(current.replace(b'\r\n', b'\n')))
        if relative.startswith(('research/', 'pipeline/', 'targets/')):
            sealed = git('show', REF + ':' + relative)
            normalized_equal(current, sealed)
            row.update(merged_normalized_sha256=sha(sealed.replace(b'\r\n', b'\n')),
                       byte_equal=current == sealed)
        rows.append(row)
    normalized_equal(b'a\r\nb\n', b'a\nb\n')
    rejected = 0
    for bad in (b'a\nc\n', b'a\nb', b'a\rb\n'):
        try:
            normalized_equal(b'a\nb\n', bad)
        except RuntimeError:
            rejected += 1
    assert rejected == 3
    result = dict(status='passed', merged_ref=REF, protocol_blob=blob,
                  protocol_byte_exact=True, package_byte_exact=True,
                  source_raw_locks=len(rows), artifact_raw_locks=len(package['artifacts']),
                  line_ending_only_differences=sum(r.get('byte_equal') is False for r in rows),
                  normalization_negative_tests=rejected, inputs=rows,
                  rule='044d: CRLF-to-LF comparison; PREREG git blob byte exact',
                  science_started=False)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'normalized-seal.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'inputs'}))


if __name__ == '__main__':
    main()
