import sys
from pathlib import Path
import importlib
sys.path.insert(0, str(Path(__file__).resolve().parent))
importlib.import_module('048j_qualification').install()
"""Actual project-input read guard, including a wrong-byte-hash witness."""
import importlib
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
Run=importlib.import_module('048jq_run')
U=Run.U
PY=r'D:\second-sun\.venv\Scripts\python.exe'


def child(mode):
    relative='research/astra/README.md'
    source=U.ROOT/relative
    expected=U.digest(source) if mode=='allowed' else '0'*64
    Run.read_guard(dict(sha256={relative:expected}, **{
        'dump-only-references': U.read(U.OUT/'execution-seal.json')['dump-only-references']}))
    try:
        source.read_bytes()
    except RuntimeError:
        if mode=='hashfault': return
        raise
    if mode=='hashfault': raise AssertionError('Wrong byte hash accepted')
    try:
        (U.ROOT/'research/astra/USAGE.md').read_bytes()
    except PermissionError:
        return
    raise AssertionError('Unsealed project read accepted')


def main():
    for mode in ('allowed','hashfault'):
        subprocess.run([PY,'-I','-B',__file__,'child',mode],cwd=U.ROOT,check=True)
    U.save('input-guard-checks.json',dict(status='passed',sealed_read_allowed=True,
        unsealed_read_refused=True,wrong_hash_red=True,seed_accessed=False,
        scope='Actual audit-hook enforcement, not complete scientific read-path coverage'))
    print(dict(input_guard_checks='passed',wrong_hash_red=True))

if __name__=='__main__':
    if len(sys.argv)>1: child(sys.argv[2])
    else: main()
