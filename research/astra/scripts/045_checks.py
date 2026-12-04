"""Bounded pre-seed producer checks and deliberate seal/rule mutations.

No photometry, seeds, score archives or pipeline imports.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045'


def load(name):
    spec = importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    verify = load('045_verify')
    rules = load('040c_rules')  # Pure math definitions only; no pipeline import.
    assert rules.CONFIGS[12]=='cap4 +ramp +gap +eclipse'
    event = dict(tic=0,sector=1,center=10.,dur_h=3.,snr=8.,depth_ppm=1000.,
        gap_dump=True,ramp=True,ecl_overlap=True,c5=False,orbit_lock=False,
        p1_veto=False,repeater=False,primary=True,flags='gap edge',step=False)
    holds = ('gap_dump','ramp','ecl_overlap','c5','orbit_lock','p1_veto','repeater','step')
    tier = lambda e:'2' if any(e.get(h,False) for h in holds) else '1A'
    result = rules.decision(event,0,{}, {},None,tier)
    assert not result[0] and result[12]
    protections = []
    for h in ('c5','orbit_lock','p1_veto','repeater','step'):
        assert not rules.decision(dict(event,**{h:True}),0,{}, {},None,tier)[12]
        protections.append(h)
    assert not rules.decision(dict(event,flags='momentum dump'),0,{}, {},None,tier)[12]
    assert not rules.decision(event,0,{}, {1:[(9.,11.)]},None,tier)[12]
    assert not rules.decision(dict(event,primary=False),0,{}, {},None,tier)[12]
    rules.CAP4={0:999.}
    assert not rules.decision(event,0,{}, {},None,tier)[12]
    rules.CAP4={0:1000.}
    assert rules.decision(event,0,{}, {},None,tier)[12]
    rules.CAP4={}
    # Mutation: clearing a protected step would wrongly accept this fixture.
    protected = dict(event,step=True)
    assert not rules.decision(protected,0,{}, {},None,tier)[12]
    assert rules.decision(dict(protected,step=False),0,{}, {},None,tier)[12]
    caught=0
    for a,b in ((b'lock\n',b'lock\r\n'),(b'K',b'M2'),('0'*64,'1'*64)):
        try:
            verify.equal(a,b)
        except RuntimeError:
            caught+=1
        else:
            raise AssertionError('Corrupted seal accepted')
    for ref in ('main','0'*39,'../main'):
        try:
            verify.verify(ref)
        except RuntimeError:
            caught+=1
        else:
            raise AssertionError('Invalid merge reference accepted')
    # An actual local commit predating this lock must refuse at Git show.
    head = subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()
    try:
        verify.verify(head)
    except (subprocess.CalledProcessError,RuntimeError):
        caught+=1
    else:
        raise AssertionError('Unmerged protocol accepted')
    parsed=0
    for p in Path(__file__).parent.glob('045*.py'):
        ast.parse(p.read_text(encoding='utf-8'))
        parsed+=1
    receipt=dict(status='PRE_SEED_PRODUCER_CHECKS_PASS',
        checks=dict(K_option=12,protected_holds=len(protections),dump_and_known_interval=2,
                    primary_product=1,cap_boundary=2,protected_hold_mutant=1,
                    seal_refusals=caught,parsed_scripts=parsed),
        exclusions=['No successful post-merge verification possible before merge',
                    'No raw pipeline, planted truth attribution, full runtime or independent review'])
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'checks.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__':
    main()
