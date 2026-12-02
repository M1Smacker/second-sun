"""Price eight fixed ramp/gap/eclipse release combinations at box floors 7 and 6.

Only saved choosing background, no planet draws or light. Reuses the reviewed
033 scorer under a relocated write guard. Exact B and D2 event identity gates
must pass before any combination counts are used. Run with project Python -I -B.
"""
import ast
import hashlib
import importlib
import json
from pathlib import Path
import sys
import types

ROOT = Path('D:/second-sun-astra')
SCRIPTS = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/040b'
sys.path.insert(0,str(SCRIPTS))


def prepare():
    source = OUT/'source'
    source.mkdir(exist_ok=True)
    old = ROOT/'data/astra/033/source'
    provenance = json.loads((old/'provenance.json').read_text(encoding='utf-8'))
    for name,row in provenance.items():
        content = (old/name).read_bytes().replace(b'\r\n',b'\n')
        assert hashlib.sha256(content).hexdigest()==row['copy_sha256_lf']
        content = content.replace(b'"033"',b'"040b"')
        ast.parse(content)
        (source/name).write_bytes(content)
        row['copy_sha256_lf'] = hashlib.sha256(content).hexdigest()
    (source/'provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    harness = (SCRIPTS/'033_harness.py').read_text(encoding='utf-8')
    harness = harness.replace('"033"','"040b"').replace('data/astra/033','data/astra/040b')
    module = types.ModuleType('033_harness')
    module.__file__ = str(SCRIPTS/'033_harness.py')
    sys.modules['033_harness'] = module
    exec(compile(harness,'<040b relocated guard>','exec'),module.__dict__)
    # Test the relocated write boundary without actually opening the bad path.
    guard = module.Guard()
    guard.check_write(OUT/'probe.json')
    try:
        guard.check_write(ROOT/'data/astra/033/probe.json')
    except PermissionError:
        pass
    else:
        raise AssertionError('Old output root accepted')
    return module


def decisions(row,index,rivals,intervals,cap,tier_of):
    event = dict(row)
    truth = lambda v: bool(v) and v==v
    event['dominated'] = any(other!=index and rival['snr']>=event['snr']
        and 1.5*event['dur_h']/24<=abs(event['center']-rival['center'])<=6.85
        and not any(truth(rival.get(f)) for f in ('c5','ecl_overlap','orbit_lock','p1_veto','repeater'))
        for other,rival in rivals.items())
    known = any(event['center']+event['dur_h']/48>=a and event['center']-event['dur_h']/48<=b
                for a,b in intervals.get(event['sector'],()))
    event['gap_dump'] = event['gap_dump'] or known
    cap_ok = cap is None or event['depth_ppm']<=cap
    accepted = lambda e: tier_of(e) in {'1A','1B','1L'}
    result = [accepted(event)]
    text = str(event.get('flags') or '')
    for mask in range(8):
        revised = dict(event)
        if mask&1:
            revised['ramp'] = False
        if mask&2:
            revised['gap_dump'] = known or 'momentum dump' in text
        if mask&4:
            revised['ecl_overlap'] = False
        result.append(accepted(revised) and cap_ok)
    return result


def main(campaign,floor):
    assert campaign in ('g2','g3') and floor in ('6','7')
    assert json.loads((OUT/'recount-040b.json').read_text(encoding='utf-8'))['brief_gate_passed']
    print('ROOT:',ROOT,'READ choosing background from 033; WRITE:',OUT,flush=True)
    harness = prepare()
    guard_check = harness.Guard()
    old_path = ROOT/f'data/astra/033/scored/choosing-{campaign}-{floor}-background.json'
    old = json.loads(old_path.read_text(encoding='utf-8'))
    assert all(str(e['tic']) in guard_check.seen[campaign] and e['campaign']==campaign for e in old['candidates'])
    text = (SCRIPTS/'033_background.py').read_text(encoding='utf-8')
    # Remove all unused planet replay code, not merely its command-line entry.
    text = text[:text.index('    records = []')]
    text = text.replace("generated = H.OUT / f'generated-{version}-{campaign}'", "generated = H.OUT.with_name('033') / f'generated-{version}-{campaign}'")
    text = text.replace("json.loads((generated / 'counts.json').read_text(encoding='utf-8'))", "json.loads(D.read(guard, generated / 'counts.json', '033'))")
    # Only the generated group read needs a separate explicit 033 grant.
    old = "group = json.loads(path.read_text(encoding='utf-8'))"
    assert text.count(old)==2
    first = text.index(old)
    text = text[:first+len(old)] + text[first+len(old):].replace(old,"group = json.loads(D.read(guard,path,'033'))",1)
    text += "\n    O.write_json(H.OUT / f'background-{campaign}-{version}.json', output, default=lambda v: v.item() if isinstance(v,np.generic) else str(v))\n"
    namespace = {'__file__':str(SCRIPTS/'040b_background.py'),'__name__':'040b_worker'}
    exec(compile(text,'<040b choosing background scorer>','exec'),namespace)
    namespace['decision'] = decisions
    namespace['CONFIGS'] = ('uncapped',)+tuple('cap'+(' +ramp' if m&1 else '')+(' +gap' if m&2 else '')+(' +eclipse' if m&4 else '') for m in range(8))
    namespace['INDICES'] = {'V0':tuple(range(9))}
    namespace['main'](campaign,'choosing','V0',background_only=True,version=floor)
    data = json.loads((OUT/f'background-{campaign}-{floor}.json').read_text(encoding='utf-8'))
    fields = ('tic','sector','kind','product','center','dur_h','depth_ppm','snr')
    def canonical(doc,column):
        return sorted(tuple(e[k] for k in fields) for e in doc['background'] if e['options'][column])
    assert canonical(data,0)==canonical(old,0), 'Uncapped event identity failed'
    assert canonical(data,1)==canonical(old,1), 'Cap event identity failed'
    result = dict(status='complete',campaign=campaign,floor=floor,identity_columns=[0,1],
                  configurations=data['configs'], counts=[[sum(e['kind']==arm and e['options'][i] for e in data['background']) for arm in ('real','flip')] for i in range(9)])
    (OUT/f'background-{campaign}-{floor}-complete.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':
    main(*sys.argv[1:])
