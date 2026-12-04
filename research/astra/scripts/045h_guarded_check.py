"""Bounded guarded checks and a candidate manifest, never an execution seal."""
import importlib
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
Run=importlib.import_module('045h_run')
U=Run.U

def main():
    mode=sys.argv[1]
    if mode=='manifest':
        seal=Run.build_seal({})
        print(dict(status=seal['status'],pinned_files=len(seal['sha256']),seed_accessed=False),flush=True)
        return
    verified=Run.read_guard(U.read(U.OUT/'execution-seal.json'))
    if mode=='negative':
        try:
            (U.ROOT/'research/astra/README.md').read_bytes()
        except PermissionError:
            print('unsealed_read_refused',flush=True)
            return
        raise AssertionError('Unsealed project read accepted')
    if mode=='bad_hash':
        raise RuntimeError('Use separate mismatch-check mode before installing guard')
    campaign=sys.argv[2] if len(sys.argv)>2 else None
    module=importlib.import_module('045h_'+mode)
    module.main(campaign) if campaign else module.main()
    U.save(f'read-closure-{mode}-{campaign or "all"}.json',dict(status='passed',
        verified_files=len(verified),seed_accessed=False,
        scope='Bounded execution only; full driver read closure not yet established'))

if __name__=='__main__': main()
