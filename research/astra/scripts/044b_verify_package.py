"""Read-only preflight for 044c. No light/score access, no Git writes.

Run project Python -I -B research/astra/scripts/044b_verify_package.py
--merged-ref <full commit SHA>. Ref must be reachable from local main.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/044b'
PROTOCOL = 'research/astra/t192/PREREG.md'


def require_equal(current, sealed):
    if current != sealed:
        raise RuntimeError('Current bytes differ from merged seal')


def verify_files(prereg):
    match = re.search(rb'Package SHA256: `([0-9a-f]{64})`', prereg)
    if not match:
        raise RuntimeError('Final package hash absent from protocol')
    package = (OUT/'package.json').read_bytes()
    require_equal(hashlib.sha256(package).hexdigest().encode(), match[1])
    data = json.loads(package)
    assert data['status'] == 'INPUT_PACKAGE_COMPLETE_AWAITING_CLAUDE_MERGE'
    for relative, expected in data['source_hashes'].items():
        path = ROOT/relative
        assert path.is_relative_to(ROOT) and '..' not in Path(relative).parts
        require_equal(hashlib.sha256(path.read_bytes()).hexdigest(), expected)
    for name, expected in data['artifacts'].items():
        assert Path(name).name == name
        require_equal(hashlib.sha256((OUT/name).read_bytes()).hexdigest(), expected)
    visits = json.loads((OUT/'visits.json').read_text(encoding='utf-8'))
    for row in visits:
        path = ROOT/row['path']
        assert path.resolve() == (ROOT/'data').resolve()/row['campaign']/row['tic']/row['file']
        require_equal(path.is_file(), row['available'])
        if row['available']:
            require_equal(path.stat().st_size, row['bytes'])
    listed = {row['path'] for row in visits if row['available']}
    discovered = set()
    for host in json.loads((OUT/'hosts.json').read_text(encoding='utf-8')):
        for path in (ROOT/'data'/host['campaign']/host['tic']).glob('*.fits'):
            discovered.add(str(path.relative_to(ROOT)).replace('\\','/'))
    require_equal(discovered, listed)
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--merged-ref', required=True)
    args = parser.parse_args()
    if not re.fullmatch('[0-9a-f]{40}', args.merged_ref):
        raise RuntimeError('Supply full Claude merge commit SHA')
    def git(*arguments):
        return subprocess.run(['git',*arguments],cwd=ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
    git('merge-base','--is-ancestor',args.merged_ref,'main')
    sealed = git('show',args.merged_ref+':'+PROTOCOL)
    require_equal((ROOT/PROTOCOL).read_bytes(), sealed)
    data = verify_files(sealed)
    for relative in data['source_hashes']:
        if relative.startswith('research/') or relative.startswith('pipeline/') or relative.startswith('targets/'):
            require_equal((ROOT/relative).read_bytes(), git('show',args.merged_ref+':'+relative))
    print(json.dumps(dict(seal_matches=True,source_hashes=len(data['source_hashes']),artifacts=len(data['artifacts']),
                         scope='Input seal only. Physical guard, full-tier adapter and runtime qualification remain mandatory.')))


if __name__ == '__main__':
    main()
