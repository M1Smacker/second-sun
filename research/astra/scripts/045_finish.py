"""Finalize the input-only capacity correction and inspect delivered artifacts.

Run project Python -I -B research/astra/scripts/045_finish.py.
Never draws or imports science. Does not repeat the raw-byte scan.
"""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/045'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p,v):
    p.write_bytes((json.dumps(v,sort_keys=True,indent=2)+'\n').encode())


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    assert OUT.resolve()==(ROOT/'data').resolve()/'astra/045'
    p=OUT/'package.json'
    package=json.loads(p.read_text(encoding='utf-8'))
    assert package['context_inputs_complete']
    hashes=json.loads((OUT/'input-hashes.json').read_text(encoding='utf-8'))
    if not package.get('input_only_host_cap'):
        for name in ('package.json','input-hashes.json'):
            backup=OUT/(name+'.cap8')
            assert not backup.exists()
            backup.write_bytes((OUT/name).read_bytes())
        for source in (Path(__file__),Path(__file__).with_name('045_package.py')):
            hashes['sources'][str(source.relative_to(ROOT)).replace('\\','/')]=sha(source)
        hosts=json.loads((OUT/'hosts.json').read_text(encoding='utf-8'))
        edges=(5,10,14,20,27.4,float('inf'))
        counts=Counter(next(i for i in range(5) if edges[i]<=float(h['period'])<edges[i+1])
                       for h in hosts if h['possible_input_eligible'])
        assert counts=={0:240,1:161,2:140,3:57,4:46}
        capacity={i:min(400,9*counts[i]) for i in range(5)}
        assert sum(capacity.values())==2000
        package['counts']['possible_slot_capacity_per_bin']=capacity
        package['counts']['source_files']=len(hashes['sources'])
        package['input_only_host_cap']=9
        package['capacity_correction']='Before any seed: 46 longest-bin eligible hosts, cap 8 supplies 368, cap 9 supplies 400'
        save(OUT/'input-hashes.json',hashes)
        package['artifacts']['input-hashes.json']=sha(OUT/'input-hashes.json')
        save(p,package)
    for name,expected in package['artifacts'].items():
        assert sha(OUT/name)==expected
    for relative,expected in hashes['sources'].items():
        assert sha(ROOT/relative)==expected, 'Source hash differs'
    # Independent comparison with the earlier frozen-input receipt. This is
    # byte identity only, not an independent semantic audit.
    prior=json.loads((ROOT/'data/astra/044b/package.json').read_text(encoding='utf-8'))
    for name,expected in prior['baseline']['frozen_sha256'].items():
        assert hashes['sources']['pipeline/'+name]==expected
        assert sha(ROOT/'pipeline'/name)==expected
    lock=ROOT/'research/astra/k-confirmation/LOCK.md'
    text=lock.read_text(encoding='utf-8')
    if 'PENDING_PACKAGE' in text:
        lock.write_bytes(text.replace('PENDING_PACKAGE',sha(p)).encode())
    else:
        assert sha(p) in text
    parsed=0
    for source in Path(__file__).parent.glob('045*.py'):
        ast.parse(source.read_text(encoding='utf-8'))
        parsed+=1
    for path in [lock,*Path(__file__).parent.glob('045*.py')]:
        value=path.read_text(encoding='utf-8')
        assert '\u2013' not in value and '\u2014' not in value and '\x00' not in value
        assert not any(line.rstrip()!=line for line in value.splitlines())
    # Only manifests and journals, no confirmation seed/score may exist here.
    assert not list(OUT.glob('*seed*')) and not list(OUT.glob('*score*'))
    b=lock.read_bytes()
    receipt=dict(package_sha256=sha(p),lock_sha256=sha(lock),
        lock_git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),
        counts=package['counts'],frozen_byte_identities=12,parsed_scripts=parsed,
        raw_bytes_rehashed_at_finalization=False,
        raw_hash_scope='Initial full byte scan, mandatory verifier repeats it before part 2',
        independent_review=False)
    save(OUT/'delivery.json',receipt)
    print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__':
    main()
