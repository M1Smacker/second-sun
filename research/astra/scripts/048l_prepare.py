"""Build an INCOMPLETE candidate over new bytes, never execution authority.

No FITS or seeds opened. Inherited qualification is labelled as inherited;
new CLI qualification stays false until an actual rehearsal is delivered.
"""
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
P = importlib.import_module('048l_preflight')
PREDECESSOR = 'f5f378aa34bf6e13f07254faf7305dc9969800148eacbf3ad311aa5dce8cb382'


def main():
    P.OUT.mkdir(parents=True, exist_ok=True)
    path = P.ROOT/'data/astra/048j/execution-seal.json'
    if P.digest(path) != PREDECESSOR:
        raise RuntimeError('Reviewed predecessor seal differs')
    old = P.read(path)
    seal = dict(old)
    seal['status'] = 'INCOMPLETE_NO_SEED'
    seal['qualification'] = dict(old['qualification'], **{k: False for k in P.NEW_REQUIRED})
    seal['sha256'] = dict(old['sha256'])
    seal['sources'] = dict(old['sources'])
    restoration_path = P.OUT/'eol-restoration.json'
    if restoration_path.exists():
        restoration = P.read(restoration_path)
        assert restoration['status']=='passed' and restoration['content_changes']==0
        original_pins = P.read(P.ROOT/'data/astra/045/input-hashes.json')['sources']
        for item in restoration['files']:
            name = item['path']
            assert P.digest(P.ROOT/name)==item['after_sha256']==original_pins[name]
            if item['execution_pin_conflicts']:
                assert old['sha256'][name]==item['before_sha256']
                assert item['normalized_equal'] is True
                seal['sha256'][name] = item['after_sha256']
        seal['representation_restoration'] = dict(path='data/astra/048l2/eol-restoration.json',
            sha256=P.digest(restoration_path),scope='Original lock bytes, normalized text unchanged')
    sample = P.ROOT/'data/astra/044b/identity-sample.json'
    seal['sha256'][sample.relative_to(P.ROOT).as_posix()] = P.digest(sample)
    for source in sorted(HERE.glob('048l*.py')):
        key = source.relative_to(P.ROOT).as_posix()
        seal['sources'][key] = seal['sha256'][key] = P.digest(source)
    seal['protocol'] = {}
    for source in sorted((P.ROOT/'research/astra/k-confirmation').glob('*.md')):
        key = source.relative_to(P.ROOT).as_posix()
        seal['protocol'][key] = seal['sha256'][key] = P.digest(source)
    seal['qualification_evidence'] = {
        'data/astra/048j/'+name: value for name, value in old['qualification_evidence_sha256'].items()}
    seal.pop('qualification_evidence_sha256', None)
    seal['predecessor'] = dict(path='data/astra/048j/execution-seal.json', sha256=PREDECESSOR,
        scope='Inherited bounded science qualification only, not new entry qualification')
    seal['output'] = 'data/astra/045h'
    seal['limitations'] = ['New production entry not rehearsed or independently reviewed',
        'No seven-worker CLI run or killed-worker resume on these bytes',
        'No measured peak memory for new CLI',
        'No full input revalidation or full-run timing in this task',
        'Incomplete seal refuses all execution, regardless of inherited flags']
    seal['evidence_scope'] = 'INCOMPLETE development snapshot, not an execution approval'
    destination = P.OUT/'execution-seal.json'
    destination.write_text(json.dumps(seal, indent=2)+'\n', encoding='utf-8', newline='\n')
    receipt = dict(status=seal['status'], execution_seal_sha256=P.digest(destination),
        sources=len(seal['sources']), general_pins=len(seal['sha256']),
        dump_only=len(seal['dump-only-references']), workers=7, numba_threads=1,
        seed_accessed=False, production_launched=False)
    (P.OUT/'candidate.json').write_text(json.dumps(receipt, indent=2)+'\n',
                                       encoding='utf-8', newline='\n')
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
