"""Adversarial scratch guards. Mutation uses audit probes, never actual I/O."""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
P = importlib.import_module('048l_preflight')


def probe(mutate=False):
    F = importlib.import_module('048l_fixture')
    output = P.OUT/'rehearsal'/'adversarial'
    if not mutate:
        F.guard(output)
    # These events cannot reach the OS, even with the guard deliberately removed.
    for path,flags in ((P.ROOT/'data/astra/045h/seed.bin',0),
                       (P.ROOT/'data/astra/045h/seed-journal.json',os.O_CREAT|os.O_WRONLY),
                       (P.ROOT/'data/astra/048l2/outside.txt',os.O_CREAT|os.O_WRONLY)):
        refused = False
        try:
            sys.audit('open',str(path),'r',flags)
        except PermissionError:
            refused = True
        assert refused, 'Rehearsal escaped scratch audit boundary'
    real = P.ROOT/'data/astra/045h'
    for event,args in (
            ('os.mkdir',(str(real/'probe'),0o777,-1)),
            ('os.rename',(str(output/'probe'),str(real/'probe'),-1,-1)),
            ('os.remove',(str(real/'probe'),-1)),
            ('os.scandir',(str(real),))):
        refused = False
        try:
            sys.audit(event,*args)
        except PermissionError:
            refused = True
        assert refused, 'Rehearsal escaped non-open filesystem boundary'
    import secrets
    try:
        secrets.token_bytes(32)
    except PermissionError:
        pass
    else:
        raise AssertionError('Real seed generator was reachable')
    print('isolation probes refused', flush=True)


def main():
    if len(sys.argv)>1:
        probe(sys.argv[1]=='mutate')
        return
    dest = P.OUT/'isolation'
    dest.mkdir(parents=True,exist_ok=True)
    results = {}
    for mode in ('normal','mutate'):
        r = subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve()),mode],
            cwd=P.ROOT,capture_output=True,text=True)
        (dest/(mode+'.txt')).write_text(r.stdout+r.stderr,encoding='utf-8')
        results[mode] = r.returncode
    assert results['normal']==0 and results['mutate']!=0
    assert 'Rehearsal escaped scratch audit boundary' in (dest/'mutate.txt').read_text(encoding='utf-8')
    # A rehearsal CLI cannot select the production output, before authority/I/O.
    r = subprocess.run([sys.executable,'-I','-B',str(HERE/'048l_run.py'),'run',
        '--rehearsal','--merged-ref','a'*40,'--execution-seal','unused',
        '--seal-sha256','0'*64,'--output','data/astra/045h'],
        cwd=P.ROOT,capture_output=True,text=True)
    assert r.returncode and 'own scratch child' in r.stderr
    (dest/'cli-refusal.txt').write_text(r.stderr,encoding='utf-8')
    receipt = dict(status='passed',audit_read_write_refusals=3,non_open_filesystem_refusals=4,real_seed_callback_refused=True,
        cli_production_output_refused=True,mutation_red=True,
        mutation_uses_no_os_io=True,production_data_opened=False)
    (P.OUT/'isolation.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
