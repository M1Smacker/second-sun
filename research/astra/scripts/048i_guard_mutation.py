"""Exercise the actual narrowed read guard with a nonexistent FITS path."""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'data/astra/048i'
sys.path.insert(0, str(HERE))


def child(mode):
    Q = importlib.import_module('048i_qualification')
    Q.install()
    run = importlib.import_module('048iq_run')
    seal = Q.U.read(OUT/'execution-seal.json')
    # Invented identity, never a real host or file. sys.audit performs no I/O.
    probe = 'data/g2/0000000000/madeup-s0001-0000000000000000-lc.fits'
    if mode == 'broad':
        seal['sha256'][probe] = '0'*64
        run.U.digest = lambda path:'0'*64
    run.read_guard(seal)
    try:
        sys.audit('open', str(ROOT/probe), None, os.O_RDONLY)
    except PermissionError as e:
        assert str(e) == 'Unsealed project read refused'
        if mode == 'narrow':
            return
        raise
    raise AssertionError('Guard admitted a removed-shaped path')


def main():
    for mode in ('broad', 'narrow'):
        result = subprocess.run([sys.executable,'-I','-B',__file__,mode], cwd=ROOT,
            capture_output=True)
        (OUT/f'guard-mutation-{mode}.stderr.log').write_bytes(result.stderr)
        if mode == 'broad':
            assert result.returncode != 0 and b'Guard admitted a removed-shaped path' in result.stderr
        else:
            assert result.returncode == 0
    value = dict(status='passed', red_overbroad_permission_admitted=True,
        green_narrow_permission_refused=True, actual_read_guard=True,
        fake_path_only=True, actual_fits_opened=False, seed_accessed=False,
        limitation='Broad witness substitutes digest because the fake file does not exist')
    (OUT/'guard-mutation.json').write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(value))


if __name__ == '__main__':
    child(sys.argv[1]) if len(sys.argv)>1 else main()
