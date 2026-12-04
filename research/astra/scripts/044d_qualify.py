"""Bounded, resumable pre-science qualification. Run project Python -I -B.

Commands: prepare, synthetic, identity <campaign>, summary.
No science run is permitted by an input seal alone. All outputs are in 044d.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/044d'
SCRIPTS = ROOT/'research/astra/scripts'
CODE = ROOT/'research/astra/petrova-next/candidates/baseline'
HERE = ROOT/'research/astra/t192'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(name, value):
    path = OUT/name
    assert path.resolve().is_relative_to(OUT.resolve())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, default=lambda x:float(x))+'\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def seal_check():
    receipt = read(OUT/'adapter-seal.json')
    for path, expected in receipt['sha256'].items():
        if sha(ROOT/path) != expected:
            raise RuntimeError('Adapter/input changed since pre-score seal')
    return receipt


def prepare():
    seal = read(OUT/'normalized-seal.json')
    assert seal['status'] == 'passed' and seal['protocol_byte_exact']
    package = read(ROOT/'data/astra/044b/package.json')
    files = list(package['source_hashes']) + [
        'research/astra/t192/PREREG.md',
        'research/astra/t192/runtime_adapter.py',
        'research/astra/scripts/044d_qualify.py',
        'research/astra/scripts/044d_verify_package.py',
        'research/astra/tools/fence_catalog_check.py',
        'research/astra/tools/fence_catalog/position_only_2026-12-03.csv']
    files += ['data/astra/044b/'+x for x in package['artifacts']]
    result = dict(status='sealed_before_raw_light', baseline_options='c6,p1',
                  baseline='path-adapted frozen reference only',
                  sha256={p:sha(ROOT/p) for p in files},
                  scope='Qualification code seal, not an independent review or science verdict')
    dest = OUT/'adapter-seal.json'
    if dest.exists():
        assert read(dest) == result, 'Existing adapter seal differs; do not overwrite'
    else:
        save('adapter-seal.json', result)
    print(json.dumps(dict(adapter_sealed=True, hashes=len(result['sha256']))))


def rows(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(x for x in stream if x.strip() and not x.startswith('#')))


def cohort_guard():
    F = load('fence044d', ROOT/'research/astra/tools/fence_catalog_check.py')
    base = ROOT/'research/astra/tools/fence_catalog'
    cohorts = F.load_cohorts((ROOT/'targets/r1_targets.csv').read_bytes())
    metadata = F.load_metadata((base/'r1_crossmatch_2026-12-03.csv').read_bytes())
    position_only = frozenset(int(r['tic']) for r in rows(base/'position_only_2026-12-03.csv'))
    assessed = F.assess(cohorts, metadata, position_only)
    assert not assessed.unresolved
    quarantine = {int(r['design_tic']) for r in rows(base/'scene_quarantine_2026-12-03.csv')}
    clean = {i for i,c in cohorts.items() if c == 'design'}-assessed.unsafe_design-quarantine
    locked = {int(r['tic']) for r in read(ROOT/'data/astra/044b/hosts.json')}
    assert clean == locked and len(clean) == 696
    return clean, metadata, F


def validate_headers(item, a, b, metadata, F):
    star = int(item['tic'])
    # Header metadata is inspected before any flux column is accessed.
    if int(a.get('TICID', -1)) != star or int(a.get('SECTOR', -1)) != item['sector']:
        raise PermissionError('FITS identity/sector mismatch')
    ra, dec = a.get('RA_OBJ'), a.get('DEC_OBJ')
    if ra is None or dec is None:
        ra, dec = a.get('RA'), a.get('DEC')
    if ra is None or dec is None or not math.isfinite(float(ra)+float(dec)):
        raise PermissionError('FITS sky identity missing')
    header_position = F.Row(star, float(ra), float(dec))
    if F.separation_arcsec(header_position, metadata[star]) > F.LIMIT_ARCSEC+F.EPS:
        raise PermissionError('FITS sky identity differs from fence catalogue')
    ref = float(b.get('BJDREFI', 0))+float(b.get('BJDREFF', 0))
    if ref != 2457000 or b.get('TIMESYS') != 'TDB' or b.get('TIMEUNIT') != 'd':
        raise PermissionError('Unsupported FITS clock')


def synthetic():
    seal_check()
    import numpy as np
    M = load('lane044d', HERE/'runtime_adapter.py')
    calls = []
    class Stock:
        def events(self, thr):
            calls.append(('stock',thr))
            return [dict(center=0.,dur_h=3.,snr=7.,depth_ppm=1.)]
        def scores(self, d):
            calls.append(('score',d))
            return np.array([0.,2.,4.]),np.array([100.,8.,6.99]),np.array([.99,.99,.99])
    S2 = types.SimpleNamespace(Prod=Stock)
    M.install(S2, enabled=False)
    p = S2.Prod()
    assert p.events() == Stock().events(7.)
    assert all(c[0] == 'stock' for c in calls)
    calls.clear()
    log = []
    S2.Prod = Stock
    M.install(S2, enabled=True, width_log=log)
    p = S2.Prod(); p.bd=30/1440; p.med=1.; p.meds={}
    got = p.events()
    assert len(got) == 2 and got[0]['dur_h'] == 3 and got[1]['center'] == 2.
    assert len([c for c in calls if c[0] == 'score']) == 4
    assert got[1]['dur_h'] in (1.,1.5,2.,2.5)
    # The real frozen C8 consumer must forward the EVENT effective width.
    # Extract its function, not a callback facsimile, and intercept the lookup.
    import ast
    tree = ast.parse((CODE/'stage2_search.py').read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='do_group')
    lookups = [n for n in ast.walk(node) if isinstance(n,ast.Call)
               and isinstance(n.func,ast.Attribute) and n.func.attr=='snr_near']
    assert len(lookups) == 1 and ast.unparse(lookups[0].args[1]) == "e['dur_h']"
    # Independent dense integral check for the trapezoid's equivalent width.
    t = np.linspace(-1,1,200001)
    pulse=M.exposure_pulse(t,0,2.4,3500,2/1440)
    area=np.trapz(pulse,t)
    assert abs(area-.0035*.1*.9) < 1e-8
    assert not M.exposure_pulse(np.array([0.]),0,2.4,3500,0)[0] == 0
    clean, metadata, F = cohort_guard()
    star = next(iter(clean)); pos=metadata[star]
    item=dict(tic=str(star),sector=1)
    a=dict(TICID=star,SECTOR=1,RA_OBJ=pos.ra,DEC_OBJ=pos.dec)
    b=dict(BJDREFI=2457000,BJDREFF=0,TIMESYS='TDB',TIMEUNIT='d')
    validate_headers(item,a,b,metadata,F)
    refused=0
    for aa,bb in ((dict(a,TICID=-1),b),(dict(a,SECTOR=-1),b),
                  (dict(a,RA_OBJ=(pos.ra+1)%360),b),(a,dict(b,TIMESYS='UTC')),
                  (a,dict(b,BJDREFI=2400000)),(a,dict(b,TIMEUNIT='s'))):
        try: validate_headers(item,aa,bb,metadata,F)
        except PermissionError: refused+=1
    assert refused == 6
    save('synthetic.json',dict(status='passed',clean_hosts=len(clean),
         header_faults_rejected=refused, lane_disabled_stock_only=True,
         thirty_minute_templates=4, trapezoid_integral=area,
         c8_source_forwards_event_width=True,
         limitation='Synthetic/source checks; full-tier raw-light qualification follows'))
    print('Synthetic preparation passed; no photometry opened')


def helper(name):
    source=(SCRIPTS/f'033_{name}.py').read_text(encoding='utf-8').replace('033','044d')
    module=types.ModuleType('044d_'+name)
    sys.modules[module.__name__]=module
    if name=='harness':
        source=source[:source.index('\n\ndef smoke(')]
        start=source.index('        provenance = json.loads(')
        end=source.index('        sys.path.insert',start)
        source=source[:start]+'''        provenance = {}
'''+source[end:]
    exec(compile(source,module.__name__,'exec'),module.__dict__)
    return module


def identity(campaign):
    seal_check()
    assert read(OUT/'synthetic.json')['status'] == 'passed'
    clean, metadata, F = cohort_guard()
    sample = read(ROOT/'data/astra/044b/identity-sample.json')['rows']
    visits = read(ROOT/'data/astra/044b/visits.json')
    os.environ.update(SS_SET=campaign,NUMBA_NUM_THREADS='2',VESPER_OPTS='c6,p1')
    H=helper('harness'); H.COPIES=CODE
    guard=H.Guard()
    for c in guard.seen:
        guard.seen[c] &= set(map(str,clean))
    guard.start(); guard.allow_machine_inputs(campaign)
    import numpy as np
    import pandas as pd
    from astropy.io import fits
    import stage2_search as S2
    import stage3 as S3
    import stage3_core as C
    import sap_twin as T
    assert all(Path(m.__file__).parent == CODE for m in (S2,S3,C,T))
    D=helper('inputs')
    base=OUT/'identity'/campaign
    base.mkdir(parents=True,exist_ok=True)
    S3._init3(base,campaign,C.GRID_V5)
    D.frozen_dump_references(guard,campaign,S2,pd.read_csv(C.MANIFEST))
    M=load('lane044d',HERE/'runtime_adapter.py')
    stock_class=S2.Prod
    best=pd.read_csv(C.BEST)
    results=[]
    keys=sorted({(r['tic'],r['sector']) for r in sample if r['campaign']==campaign})
    for index,(star,sector) in enumerate(keys):
        selected=[r for r in visits if r['campaign']==campaign and r['tic']==star and r['sector']==sector and r['available']]
        paths=[]; families={}
        for item in selected:
            path=ROOT/item['path']
            guard.allow_design_file(path)
            assert path.stat().st_size == item['bytes']
            with fits.open(path,memmap=False,lazy_load_hdus=True) as hdus:
                validate_headers(item,hdus[0].header,hdus[1].header,metadata,F)
            paths.append(str(path)); families[path.name]=item['author']
        chosen=best[(best.tic==int(star))&(best.sector==sector)]
        if len(chosen)!=1:
            raise RuntimeError('Missing or duplicate best-product assignment')
        product=chosen.iloc[0]['product']
        passes=[('groups',paths)]
        twins=T.twin_groups([(int(star),sector,paths)],{(int(star),sector):product},families)
        if twins: passes.append(('groups_sap',twins[0][2]))
        for kind,inputs in passes:
            pair=[]
            for mode in ('reference','disabled'):
                S2.Prod=stock_class
                if mode=='disabled': M.install(S2,enabled=False)
                dest=base/mode/kind
                dest.mkdir(parents=True,exist_ok=True)
                S2.GROUPS=dest
                output=Path(S3.do_group3((int(star),sector,inputs)))
                if kind=='groups_sap': S3.add_pdc((str(output),paths,product))
                group=read(output)
                if any(str(m.get('status')).startswith('ERROR') for m in group['meta']):
                    raise RuntimeError('Preparation error; identity incomplete')
                pair.append(group)
            canon=lambda g:json.dumps(g,sort_keys=True,allow_nan=True)
            equal=canon(pair[0])==canon(pair[1])
            results.append(dict(sample_index=index,kind=kind,complete_record_equal=equal,
                                events=len(pair[0]['events']), products=len(pair[0]['meta'])))
            save('identity-'+campaign+'.json',dict(status='running',results=results))
            if not equal:
                raise RuntimeError('Raw-light lane-disabled identity differs; stop without tuning')
    save('identity-'+campaign+'.json',dict(status='complete',host_visits=len(keys),
         groups=len(results),differences=0,results=results,
         limitation='Complete per-group records, before cross-host final tiering and adopted B scoring'))
    print(json.dumps(dict(campaign=campaign,identity_host_visits=len(keys),groups=len(results),differences=0)))


if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode, 'Use project Python -I -B'
    print('ROOT='+str(ROOT),flush=True)
    print('OUTPUT='+str(OUT),flush=True)
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/044d'
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('prepare','synthetic','identity'))
    parser.add_argument('campaign',nargs='?',choices=('g2','g3'))
    args=parser.parse_args()
    if args.command=='prepare': prepare()
    elif args.command=='synthetic': synthetic()
    elif args.command=='identity': identity(args.campaign)
