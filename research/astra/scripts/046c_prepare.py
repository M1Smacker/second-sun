"""T194 serial deck builder, using frozen guarded copies and archived raw plants.

No real scoring entry point. Invoked per campaign for preparation, then assembly.
Candidates must pass the physical/T174 exclusion guard before source event reads.
"""
from collections import Counter,defaultdict
import hashlib,importlib,json,math,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
G=importlib.import_module('046c_sources')
ROOT,OUT=G.ROOT,G.OUT

def module(name,path,source=None):
    m=types.ModuleType(name); m.__file__=str(path); sys.modules[name]=m
    exec(compile(source if source is not None else path.read_text(encoding='utf-8'),str(path),'exec'),m.__dict__)
    return m

def prepare(camp,limit=None):
    eligible,receipt=G.guard()
    candidates=[c for c in G.read(OUT/'unqualified-candidates.json') if c['campaign']==camp]
    if any(c['star'] not in eligible for c in candidates): raise PermissionError('Excluded candidate')
    if limit is not None:
        # The bounded probe must exercise both an injected and an unplanted arm.
        candidates=([c for c in candidates if c['truth']=='A'][:1]+
                    [c for c in candidates if c['truth']=='B'][:1])
    # Load private metadata before audit installation; subsequently every input
    # is individually registered in the runtime allowlist.
    D=importlib.import_module('046c_runtime')
    Science=module('science046c',HERE/'045d_science.py',
        (HERE/'045d_science.py').read_text(encoding='utf-8').replace("'045d_runtime'","'046c_runtime'"))
    runtime=D.open_runtime(camp)
    original_tag=Science.tag
    def tag(runtime,group,kind):
        # Exclude archived events from the same rejected product as well as raw
        # inputs, so they cannot change tier context for either arm.
        filtered=dict(group,events=[e for e in group['events'] if D.allowed_event(group,e)])
        return original_tag(runtime,filtered,kind)
    Science.tag=tag
    baseline,cameras=Science.saved_background(runtime)
    scorer=Science.Scorer(runtime,strict=True)
    ephem=scorer.ns['decision'].__globals__['EPHEM']
    runtime.C.Ephem=lambda *_:ephem
    runtime.C.eb_widths=lambda:None
    frame=scorer.frame(baseline)
    background=scorer.rank(frame)
    panels=module('panels046c',ROOT/'research/stage3/t174/panels.py')
    hosts={int(h['tic']):h for h in runtime.hosts}
    # Avoid redoing one source trial's context and one light product per item.
    ranked_cache={}; prepared={}; rows=[]; refused=Counter()
    def open_group(c):
        p=ROOT/c['source']
        if not p.resolve().is_relative_to((ROOT/'data').resolve()): raise PermissionError('Source escape')
        runtime.guard.reads.add(p.resolve())
        group=G.read(p)
        if (int(group['tic']),int(group['sector']))!=(c['star'],c['sector']):
            raise PermissionError('Source identity mismatch')
        return group
    from datetime import datetime, timezone
    import time
    start=time.monotonic()
    def checkpoint(n):
        if limit is not None: return
        D.U.save('prepare-progress-'+camp+'.json',dict(status='running',checked=n,
            candidates=len(candidates),qualified=len(rows),refused=dict(refused),
            elapsed_seconds=time.monotonic()-start,updated_utc=datetime.now(timezone.utc).isoformat()))
    checkpoint(0)
    for n,c in enumerate(candidates[:limit]):
        if n%50==0: checkpoint(n)
        star,sector=c['star'],c['sector']; group=open_group(c)
        e=group['events'][c['event_index']]
        if not D.allowed_event(group,e):
            refused['sky_identity_excluded_product']+=1; continue
        if e['kind']!='flip' or e['snr']<7: raise RuntimeError('Candidate crossing changed')
        key=(star,c.get('trial'))
        if key not in ranked_cache:
            if c['truth']=='B': ranked_cache[key]=background
            else:
                r=c['plant']; injected=[]
                for sec in r['changed']:
                    for kind in ('groups','groups_sap'):
                        p=(ROOT/c['source']).parents[1]/kind/f'{star}_{sec}.json'
                        if p.is_file():
                            runtime.guard.reads.add(p.resolve()); gr=G.read(p)
                            if (int(gr['tic']),int(gr['sector']))!=(star,sec): raise PermissionError('Trial identity mismatch')
                            injected.extend(Science.tag(runtime,gr,kind))
                own=frame.tic==star
                near=runtime.pd.Series(False,index=frame.index)
                for sec in r['changed']:
                    near|=((frame.sector==sec)&frame.camera.isin(cameras[star,sec]))
                keep=frame[(own|near)&~(own&frame.sector.isin(r['changed']))]
                ranked_cache[key]=scorer.rank(runtime.pd.concat([keep,scorer.frame(injected)],ignore_index=True))
        rank=[x for x in ranked_cache[key] if int(x['tic'])==star and int(x['sector'])==sector
            and x['kind']=='flip' and x['product']==e['product'] and abs(x['center']-e['center'])<1e-8
            and abs(x['dur_h']-e['dur_h'])<1e-8]
        if len(rank)!=1:
            refused['ambiguous_or_merged_event']+=1; continue
        item=None
        light_key=(star,sector,c.get('trial'),c['group'],e['product'])
        if light_key not in prepared:
            matches=[]
            for kind,paths in runtime.passes(star,sector):
                if kind!=c['group']: continue
                runtime.T.MODE['sap']=kind=='groups_sap'
                try:
                    for path in paths:
                        runtime.active=tuple(c['plant']['observed']) if c['truth']=='A' else ()
                        runtime.sign=-1 if c['truth']=='A' else 0
                        runtime.depth=c['plant']['depth_ppm']*1e-6 if c['truth']=='A' else 0
                        data,meta=runtime.S2.prepare(path)
                        if data is not None and meta['product']==e['product']:
                            matches.append(data)
                finally:
                    runtime.T.MODE['sap']=False; runtime.sign=0; runtime.active=()
            prepared[light_key]=matches
        for data in prepared[light_key]:
            # Re-run the detector on the same reconstructed light. This tests
            # planting before mask/windows/detrending, rather than trusting files.
            ev=runtime.S2.Prod(data['t'],data['f'],-1).events(7.)
            if not any(abs(x['center']-e['center'])<=.02 and abs(x['dur_h']-e['dur_h'])<=.01
                and abs(x['snr']-e['snr'])<=.01*e['snr'] for x in ev): continue
            t0,p,_=ephem.by.get(star,[(float('nan'),)*3])[0]
            wp,ws=ephem.widths.get(star,(float('nan'),)*2)
            item=panels.make('',data['t'],2-data['f'],e['center'],e['dur_h'],t0,p,wp,ws)
            if item is not None:
                item['binary_period']=float(p); break
        if item is None:
            refused['picture_or_reproduction_failed']+=1; continue
        row=dict(candidate=c,picture=item,kept=bool(rank[0]['accepted']['B'] and rank[0]['primary']),
            period_bin=str(sum(float(hosts[star]['period'])>=edge for edge in (10,14,20,27.4))),
            brightness='bright' if float(hosts[star]['tmag'])<12 else 'faint',
            product=e['product'],era='pre56' if sector<56 else '56to93' if sector<=93 else '94plus')
        rows.append(row)
        # Bound memory: all products are reproducible from the immutable source.
        if len(prepared)>24: prepared.clear()
        if len(ranked_cache)>8: ranked_cache.clear()
    name=f'qualified-{camp}'+('-smoke' if limit is not None else '')+'.json'
    D.U.save(name,dict(status='complete',rows=rows,refused=dict(refused),checked=min(len(candidates),limit or len(candidates)),
        source_count=len(candidates),exclusions=receipt,all_tiers=True,strict_B=True))
    if limit is None:
        D.U.save('prepare-progress-'+camp+'.json',dict(status='complete',checked=len(candidates),
            candidates=len(candidates),qualified=len(rows),refused=dict(refused),
            elapsed_seconds=time.monotonic()-start,updated_utc=datetime.now(timezone.utc).isoformat()))
    print(json.dumps(dict(qualified=len(rows),refused=dict(refused),bounded=limit is not None,
        seconds=time.monotonic()-start)))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('campaign',choices=['g2','g3'])
    p.add_argument('--limit',type=int); a=p.parse_args(); prepare(a.campaign,a.limit)
