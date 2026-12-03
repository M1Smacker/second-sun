"""Guarded raw-light integration and exact event identity smoke.

Uses a metadata-selected prefix of clean design groups, never a fenced group.
This is NOT the T156 bench. All differences are retained privately and counted.
"""
import ast
import csv
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
import types

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/042b'
CODE=ROOT/'research/astra/petrova-next/candidates'


def helper(name):
    """Reuse audited helper definitions after explicit path redirection."""
    source=(ROOT/'research/astra/scripts'/f'033_{name}.py').read_text(encoding='utf-8')
    source=source.replace('033','042b')
    mod=types.ModuleType('042b_'+name)
    sys.modules[mod.__name__]=mod
    if name=='harness':
        source=source[:source.index('\n\ndef smoke(')]
        start=source.index('        provenance = json.loads(')
        end=source.index('        sys.path.insert',start)
        source=source[:start]+'''        provenance = json.loads((OUT/'source-manifest.json').read_text(encoding='utf-8'))['candidates'][COPIES.name]
        for name, expected in provenance.items():
            if hashlib.sha256((COPIES/name).read_bytes()).hexdigest() != expected:
                raise RuntimeError('Candidate changed after verification')
'''+source[end:]
    exec(compile(source,mod.__name__,'exec'),mod.__dict__)
    return mod


def clean(guard):
    def rows(path):
        with path.open(encoding='utf-8-sig') as stream:
            return list(csv.DictReader(line for line in stream if not line.startswith('#')))
    catalog=ROOT/'research/astra/tools/fence_catalog'
    xmatch=rows(catalog/'r1_crossmatch_2026-12-03.csv')
    # Deny exact cross-fence identities by Gaia identity, without embedding IDs.
    targets=rows(ROOT/'targets/r1_targets.csv')
    fenced={r['tic'] for r in targets if r['list']=='g1' or r['design_seen']=='0'}
    keys=set()
    for r in xmatch:
        if r['tic'] in fenced:
            keys.update((k,r[k]) for k in ('gaia_dr2','gaia_dr3') if r.get(k) and r[k].isdigit())
    deny={r['tic'] for r in xmatch if any((k,r.get(k)) in keys for k in ('gaia_dr2','gaia_dr3'))}
    quarantine=rows(catalog/'scene_quarantine_2026-12-03.csv')
    # Resolve schema by explicit expected column name, never guess a data cell.
    field=next((k for k in ('design_tic','tic') if k in quarantine[0]),None)
    assert field is not None,'Unknown quarantine schema'
    deny.update(r[field] for r in quarantine)
    original=sum(map(len,guard.seen.values()))
    for name in guard.seen: guard.seen[name]-=deny
    assert original==704 and sum(map(len,guard.seen.values()))==696
    return original-696


def main(campaign,variant,limit):
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use -I -B')
    os.environ.update(SS_SET=campaign,NUMBA_NUM_THREADS='2',
                      VESPER_OPTS='c6,p1'+(',df' if variant in ('fix113','bundle') else '')+
                      (',sc' if variant in ('fix114','bundle') else ''))
    H=helper('harness');H.COPIES=CODE/variant
    D=helper('inputs')
    guard=H.Guard();excluded=clean(guard);guard.start();guard.allow_machine_inputs(campaign)
    import numpy as np
    import pandas as pd
    import stage2_search as S2
    import stage3 as S3
    import stage3_core as C
    import sap_twin as T
    folder=OUT/'runtime'/variant/campaign
    folder.mkdir(parents=True,exist_ok=True)
    S3._init3(folder,campaign,C.GRID_V5)
    manifest=pd.read_csv(C.MANIFEST)
    D.frozen_dump_references(guard,campaign,S2,manifest)
    # The optional converter may read only the same reference's timing columns.
    if hasattr(S2,'read_clock_columns'):
        read_columns=S2.read_clock_columns
        references={Path(p).resolve() for p in S2.S['spoc_by_sector'].values()}
        def read_clock(path,with_quality=False):
            p=Path(path).resolve()
            allowed=with_quality and p in references and p not in guard.reads
            if allowed: guard.reads.add(p)
            try: return read_columns(path,with_quality=with_quality)
            finally:
                if allowed: guard.reads.discard(p)
        S2.read_clock_columns=read_clock
    source=H.DATA/f'stage3_{campaign}'/f'r1dev_{campaign}_seen_{H.DEVELOPMENT_HASH}'
    paths=[p for p in sorted((source/'groups').glob('*.json')) if p.stem.split('_')[0] in guard.seen[campaign]][:limit]
    assert len(paths)==limit,'Insufficient clean groups'
    result=dict(campaign=campaign,variant=variant,excluded_design=excluded,star_sectors=0,
                product_groups=0,event_differences=0,preparation_errors=0,dump_frames={})
    for path in paths:
        star,sector=map(int,path.stem.split('_'))
        for p in (H.DATA/campaign/str(star)).glob('*.fits'):guard.allow_design_file(p)
        for kind in ('groups','groups_sap'):
            oldpath=source/kind/path.name
            if not oldpath.exists():continue
            guard.allow_design_file(oldpath)
            old=json.loads(oldpath.read_text(encoding='utf-8'))
            files=[]
            for m in old['meta']:
                file=H.DATA/campaign/str(star)/Path(m['file'].removesuffix(T.SUFFIX)).name
                guard.allow_design_file(file)
                files.append(str(file)+(T.SUFFIX if kind=='groups_sap' else ''))
            S2.GROUPS=folder/kind;S2.GROUPS.mkdir(exist_ok=True)
            freshpath=Path(S3.do_group3((star,sector,files)))
            if kind=='groups_sap':
                best=pd.read_csv(C.BEST)
                product=best[(best.tic==star)&(best.sector==sector)].iloc[0]['product']
                S3.add_pdc((freshpath,[p.removesuffix(T.SUFFIX) for p in files],product))
            fresh=json.loads(freshpath.read_text(encoding='utf-8'))
            result['preparation_errors']+=sum(str(m.get('status')).startswith('ERROR') for m in fresh['meta'])
            for m in fresh['meta']:
                if 'dump_frame' in m:
                    frame=m['dump_frame'];result['dump_frames'][frame]=result['dump_frames'].get(frame,0)+1
            canon=lambda events:sorted(json.dumps(e,sort_keys=True) for e in events)
            if variant=='baseline': prior=old
            else:
                baseline=OUT/'runtime/baseline'/campaign/kind/path.name
                prior=json.loads(baseline.read_text(encoding='utf-8'))
            if canon(fresh['events'])!=canon(prior['events']):result['event_differences']+=1
            result['product_groups']+=1
        result['star_sectors']+=1
    assert result['preparation_errors']==0,'Preparation errors invalidate the smoke'
    if variant=='baseline':assert result['event_differences']==0,'Frozen replay identity failed'
    (folder/'receipt.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main(sys.argv[1],sys.argv[2],int(sys.argv[3]))
