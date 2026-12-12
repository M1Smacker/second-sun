"""Metadata-only safety qualification and split, before any science imports."""
import ast
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/056'
SOURCE = ROOT/'research/astra/scripts/056_engine'
DON = Path('D:/second-sun-donnie/work/047')


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(s for s in stream if s.strip() and not s.startswith('#')))


def save_new(p, obj):
    if p.exists():
        if read(p) != obj:
            raise RuntimeError('Existing preparation differs; preserve it')
        return
    with p.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(obj, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')


def constants(path, wanted):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for name in node.targets:
                if isinstance(name, ast.Name) and name.id in wanted:
                    found[name.id] = ast.literal_eval(node.value)
    return found


def qualify():
    targets = rows(ROOT/'targets/r1_targets.csv')
    cat = ROOT/'research/astra/tools/fence_catalog'
    cross = rows(cat/'r1_crossmatch_2026-12-03.csv')
    quarantine = rows(cat/'scene_quarantine_2026-12-03.csv')
    excluded = {r['design_tic'] for r in quarantine}
    nominal = {r['tic']: r for r in targets if r['list'] in ('g2','g3') and r['design_seen']=='1'}
    assert len(nominal) == 704
    nominal = {t:r for t,r in nominal.items() if t not in excluded}
    assert len(nominal) == 696
    denied = {r['tic'] for r in targets if r['list']=='g1' or r['design_seen']=='0'} | excluded
    # Read only the explicitly named upstream identity helper, not its imports
    # or its private inputs. Extract literal exclusion sets, never timings.
    dep = constants(DON/'census_input_047.py', {'LEGACY_SHA'})['LEGACY_SHA']
    legacy = DON.parent/'044/tiny-two-visit-oracle-v2-044.py'
    assert digest(legacy.read_bytes()) == dep
    known = constants(legacy, {'K','known_kic'})
    denied.update(str(t) for t in known['K'])
    for campaign in ('g2','g3'):
        for r in rows(ROOT/f'targets/{campaign}_chain_targets.csv'):
            if str(r.get('kic','')).isdigit() and int(r['kic']) in known['known_kic']:
                denied.add(r['tic'])
    # New known-source exclusion is declared as a paired assignment upstream.
    tree = ast.parse((DON/'census_input_047.py').read_text(encoding='utf-8'))
    pair = next(n for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t,ast.Tuple) and any(isinstance(x,ast.Name) and x.id=='SPECIAL_TIC' for x in t.elts) for t in n.targets))
    denied.add(str(ast.literal_eval(pair.value)[0]))
    keys = {(k,r[k]) for r in cross if r['tic'] in denied for k in ('gaia_dr2','gaia_dr3') if r.get(k,'').isdigit()}
    positions = [r for r in cross if r['tic'] in denied and r.get('ra_deg') and r.get('dec_deg')]
    lookup = {r['tic']:r for r in cross}
    def vector(r):
        a,d=math.radians(float(r['ra_deg'])),math.radians(float(r['dec_deg']))
        return math.cos(a)*math.cos(d),math.sin(a)*math.cos(d),math.sin(d)
    xyz = [vector(r) for r in positions]
    def safe(t):
        r=lookup.get(t)
        if t in denied or not r or any((k,r.get(k)) in keys for k in ('gaia_dr2','gaia_dr3')):
            return False
        if not r.get('ra_deg') or not r.get('dec_deg'):
            return False
        v=vector(r)
        return all(math.degrees(2*math.asin(min(1.,math.dist(v,u)/2)))*3600 > 45 for u in xyz)
    scope = read(DON/'SCOPE-PRIVATE.json')
    canonical = json.dumps(scope['scope'],allow_nan=False,separators=(',',':'),sort_keys=True).encode()
    spec = read(DON/'LOCK-SPEC.json')
    assert digest(canonical) == scope['sha256'] == spec['scope_sha']
    # Split every clean nominal host first, independent of availability or flux.
    order = sorted(nominal, key=lambda t: digest(('056-dev-check-v1:'+t).encode()))
    dev = set(order[:round(.6*len(order))])
    split = {t:('DEV' if t in dev else 'CHECK') for t in order}
    hosts, rejected = {}, 0
    for t, v in scope['scope']['hosts'].items():
        if t not in nominal or not safe(t):
            rejected += 1
            continue
        host = v['host']
        row = nominal[t]
        if row['list'] != host['campaign'] or abs(float(row['p_bin_d'])/host['pb']-1) > 1e-6:
            raise PermissionError('Current catalogue no longer matches scope')
        position=lookup[t]
        if any(str(host[k]) != position[k] for k in ('gaia_dr2','gaia_dr3')):
            raise PermissionError('Identity changed since timing census')
        plan = json.loads(json.dumps(v['plan']))
        for rec in plan['early']+plan['held']:
            original = Path(rec['path'])
            rel = original.relative_to(Path('D:/second-sun/data'))
            if len(rel.parts)!=3 or rel.parts[:2] != (host['campaign'],t) or rel.suffix!='.fits':
                raise PermissionError('Out-of-scope input path')
            rec['path'] = str(ROOT/'data'/rel)
            if Path(rec['path']).resolve() != (ROOT/'data').resolve()/rel:
                raise PermissionError('Input path redirection escapes data junction')
        hosts[t] = dict(host=host,plan=plan,panel=split[t])
    return dict(split=split, hosts=hosts, nominal=len(nominal), rejected=rejected,
                source_scope_sha256=scope['sha256'], spec=spec)


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use -I -B'
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/056'
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'started.json').exists():
        raise RuntimeError('Preparation is closed after the science run starts')
    print('READ metadata only, qualified design inputs through workspace data junction')
    print('WRITE',OUT)
    q=qualify()
    # Never overwrite a prior split or pretend it was frozen before exposure.
    save_new(OUT/'split.json',q['split'])
    split_sha=digest((OUT/'split.json').read_bytes())
    save_new(OUT/'split-sha256.json',dict(sha256=split_sha,nominal=q['nominal'],
             DEV=sum(s=='DEV' for s in q['split'].values()),CHECK=sum(s=='CHECK' for s in q['split'].values())))
    save_new(OUT/'scope.json',dict(hosts=q['hosts'],source_scope_sha256=q['source_scope_sha256'],split_sha256=split_sha))
    pins={}
    for name in ('two_dip_047.py','aliases_047.py','scoped_stock_047.py'):
        b=(DON/name).read_bytes()
        assert digest(b)==q['spec']['code_sha'][name]
        s=b.decode('utf-8')
        if name=='scoped_stock_047.py':
            before='PIPE=Path(r"D:\\second-sun\\pipeline")'
            assert s.count(before)==1
            s=s.replace(before,'PIPE=Path(__file__).resolve().parent')
        (SOURCE/name).write_text(s,encoding='utf-8',newline='\n')
        pins[name]=dict(original_sha256=digest(b),copy_sha256=digest((SOURCE/name).read_bytes()))
    # Preserve exact geometry functions without the census IO and entry point.
    path=DON/'census_geometry_047.py'; b=path.read_bytes()
    assert digest(b)==q['spec']['code_sha'][path.name]
    text=b.decode('utf-8');tree=ast.parse(text)
    functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz_gap','bisect_cross','geometry')]
    assert len(functions)==3
    s='import numpy as np\nfrom numba import njit\nimport math\nTAU=2*np.pi\n\n'
    for n in functions:
        start=min([n.lineno]+[d.lineno for d in n.decorator_list])-1
        s+='\n'.join(text.splitlines()[start:n.end_lineno])+'\n\n'
    (SOURCE/path.name).write_text(s,encoding='utf-8',newline='\n')
    pins[path.name]=dict(original_sha256=digest(b),copy_sha256=digest((SOURCE/path.name).read_bytes()),adapter='Only three exact geometry function bodies')
    for name,expected in q['spec']['stock_sha'].items():
        # The old pins mix CRLF and LF. Admit only exact pinned bytes or the
        # equivalent tracked blob, without treating a newline mismatch as drift.
        working=(ROOT/f'pipeline/{name}.py').read_bytes()
        tracked=subprocess.run(['git','show',f'HEAD:pipeline/{name}.py'],capture_output=True,check=True).stdout
        choices=[working,working.replace(b'\r\n',b'\n'),tracked]
        b=next((x for x in choices if digest(x)==expected),b'')
        assert digest(b)==expected
        assert b.replace(b'\r\n',b'\n')==working.replace(b'\r\n',b'\n')
        (SOURCE/(name+'.py')).write_bytes(b)
        pins[name+'.py']=dict(original_sha256=expected,copy_sha256=digest(b))
    save_new(OUT/'source-pins.json',pins)
    summary=dict(nominal=q['nominal'],split_sha256=split_sha,scoped_hosts=len(q['hosts']),
                 scoped_DEV=sum(v['panel']=='DEV' for v in q['hosts'].values()),
                 scoped_CHECK=sum(v['panel']=='CHECK' for v in q['hosts'].values()),
                 additional_scope_rejections=q['rejected'],science_flux_opened=False)
    save_new(OUT/'preparation.json',summary)
    print(json.dumps(summary,sort_keys=True))


if __name__=='__main__':
    main()
