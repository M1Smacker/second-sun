"""Made-up paths exercise the actual audit hook, without FITS I/O."""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'data/astra/048j'
sys.path.insert(0,str(HERE))


def child(mode):
    guard=importlib.import_module('048j_dump_guard')
    # Invented paths only, no real identity and no files opened by sys.audit.
    probes=[f'data/g2/0000000000/madeup-s{i:04d}-0000000000000000-lc.fits' for i in range(56)]
    probe=probes[0]
    missing='data/g2/0000000000/not-listed-s9999-0000000000000000-lc.fits'
    U=types.SimpleNamespace(ROOT=ROOT,OUT=OUT,digest=lambda p:'0'*64)
    seal={'sha256':{},'dump-only-references':dict.fromkeys(probes,'0'*64)}
    if mode=='red-broad':
        # Deliberately disable the caller check. The denial assertion must fail.
        guard.dump_stack=lambda:(True,[])
    guard.install(U,seal)
    def request():
        sys.audit('open',str(ROOT/(missing if mode=='unlisted' else probe)),None,os.O_RDONLY)
    ns={'request':request}
    exec(compile('def dumps_for():\n    return request()\n','stage2_search.py','exec'),ns)
    via={'stage':ns['dumps_for']}
    exec(compile('def dumps_for():\n    return stage()\n','033_inputs.py','exec'),via)
    try:
        (via['dumps_for'] if mode in ('allowed','unlisted') else request)()
    except PermissionError:
        if mode=='allowed':
            raise
        return
    if mode!='allowed':
        raise AssertionError('Forbidden dump-only request admitted')


def main():
    codes={}
    for mode in ('red-broad','allowed','wrong-caller','unlisted'):
        p=subprocess.run([sys.executable,'-I','-B',__file__,mode],capture_output=True,cwd=ROOT)
        (OUT/f'dump-mutation-{mode}.stderr.log').write_bytes(p.stderr)
        codes[mode]=p.returncode
        if mode=='red-broad':
            assert p.returncode and b'Forbidden dump-only request admitted' in p.stderr
        else:
            assert p.returncode==0,mode
    receipt=dict(status='passed',exit_codes=codes,synthetic_paths_only=True,
        allowed_both_dump_frames=True,wrong_caller_refused=True,
        unlisted_refused_even_from_dump=True,red_caller_bypass_detected=True,
        actual_fits_opened=False,digest_substituted_for_nonexistent_paths=True)
    (OUT/'dump-mutation.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    child(sys.argv[1]) if len(sys.argv)>1 else main()
