"""Complete pre-seed context/config hashing after the raw-byte package finishes.

No raw light decoded, score loaded, pipeline imported or seed generated.
Preserves initial package bytes privately before adding context dependencies.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/045'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, value):
    p.write_bytes((json.dumps(value,indent=2,sort_keys=True)+'\n').encode())


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    assert OUT.resolve()==(ROOT/'data').resolve()/'astra/045'
    # One blocking completion wait, not repeated model-side progress checks.
    end=time.monotonic()+3600
    while not (OUT/'package.json').exists():
        if time.monotonic()>end:
            raise RuntimeError('Input preparation did not finish within one hour')
        time.sleep(10)
    package=json.loads((OUT/'package.json').read_text(encoding='utf-8'))
    if package.get('context_inputs_complete'):
        print(json.dumps(dict(already_complete=True,package_sha256=digest(OUT/'package.json'))))
        return
    for name,h in package['artifacts'].items():
        assert digest(OUT/name)==h
    hosts=json.loads((OUT/'hosts.json').read_text(encoding='utf-8'))
    allowed={(h['campaign'],h['tic']) for h in hosts}
    assert len(allowed)==696
    hashes=json.loads((OUT/'input-hashes.json').read_text(encoding='utf-8'))
    # Reuse raw byte digests from the just-completed scan; mandatory part-2
    # verification rehashes every raw file. This is no extra science access.
    for relative,h in hashes['sources'].items():
        assert digest(ROOT/relative)==h, 'Preparation source changed during hashing'
    count=0
    for c in ('g2','g3'):
        base=ROOT/f'data/stage3_{c}/r1dev_{c}_seen_bcd29c7aabb0'
        for kind in ('groups','groups_sap'):
            for p in sorted((base/kind).glob('*.json')):
                match=re.fullmatch(r'([0-9]+)_([0-9]+)',p.stem)
                if not match or (c,match[1]) not in allowed:
                    continue
                assert p.resolve()==(ROOT/'data').resolve()/p.relative_to(ROOT/'data')
                relative=str(p.relative_to(ROOT)).replace('\\','/')
                hashes['files'][relative]=dict(sha256=digest(p),bytes=p.stat().st_size)
                count+=1
    # Pin this finalizer and relevant frozen configuration in addition to the
    # conservative initial source superset. Hash code only, never execute it.
    additions=[Path(__file__)]
    additions.extend((ROOT/'research/stage3').glob('SETTINGS_FROZEN_*.json'))
    for p in additions:
        hashes['sources'][str(p.relative_to(ROOT)).replace('\\','/')]=digest(p)
    for name in ('package.json','input-hashes.json'):
        initial=OUT/(name+'.initial')
        assert not initial.exists(), 'Initial evidence already exists'
        initial.write_bytes((OUT/name).read_bytes())
    save(OUT/'input-hashes.json',hashes)
    package['artifacts']['input-hashes.json']=digest(OUT/'input-hashes.json')
    package['counts']['context_files']=count
    package['counts']['source_files']=len(hashes['sources'])
    package['context_inputs_complete']=True
    package['raw_digest_provenance']='Initial full raw byte scan; retained unchanged, rehashed by mandatory part-2 verifier'
    save(OUT/'package.json',package)
    print(json.dumps(dict(package_sha256=digest(OUT/'package.json'),counts=package['counts']),sort_keys=True))


if __name__=='__main__':
    main()
