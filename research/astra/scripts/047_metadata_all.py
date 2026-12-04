"""Complete positional metadata query including TESS high-level products.
No science-file URL is followed. Two network threads; no science imports.
"""
import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

spec=importlib.util.spec_from_file_location('prepare',Path(__file__).with_name('047_prepare.py'))
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)

def query(item):
    i,h=item
    name=h['hostname'] if not h['hostname'].startswith('TIC ') else '2021 TESS system'
    if name.startswith('TOI-1338'): name='TOI-1338'
    result=dict(system=name,query_radius_arcsec=2,identity_status='positional_match_not_scene_clearance')
    try:
        snapshot=p.OUT/f'downloads/mast-all-{i:02}.json'
        service='Mast.Caom.Filtered.Position'
        if snapshot.exists() and json.loads(snapshot.read_bytes()).get('status')=='COMPLETE':
            raw=snapshot.read_bytes(); response=json.loads(raw)
            service=response.get('_second_sun_service',service)
        elif name=='TOI-1338':
            service='Mast.Caom.Filtered'
            target=h['tic_id'].replace('TIC','').strip()
            raw,response=p.mast(service,dict(columns='*',filters=[
                {'paramName':'obs_collection','values':['TESS','HLSP']},
                {'paramName':'dataproduct_type','values':['timeseries']},
                {'paramName':'target_name','values':[target,'TIC '+target]}]))
            p.save(f'downloads/mast-target-fallback-{i:02}.json',raw)
            response['_second_sun_service']=service
            raw=json.dumps(response).encode()
        else:
            raw,response=p.mast('Mast.Caom.Filtered.Position',dict(columns='*',filters=[
                {'paramName':'obs_collection','values':['TESS','HLSP']},
                {'paramName':'dataproduct_type','values':['timeseries']}],
                position=f"{h['ra']}, {h['dec']}, {2/3600}"))
        receipt=p.save(f'downloads/mast-all-{i:02}.json',raw)
        result['receipt']=dict(url='https://mast.stsci.edu/api/v0/invoke',**receipt)
        if response.get('status')!='COMPLETE':
            raise RuntimeError('MAST status '+str(response.get('status')))
        paging=response.get('paging',{})
        if int(paging.get('pagesFiltered',1))>1:
            raise RuntimeError('Pagination requires continuation; refusing truncated inventory')
        rows=response.get('data',[])
        result['query_service']=service
        result['query_limit']='Positional cone' if service.endswith('.Position') else 'Exact TIC target-name aliases; positional filter applied locally; other target-name aliases may be absent'
        selected=[]
        excluded=0
        for r in rows:
            if service=='Mast.Caom.Filtered':
                import math
                distance=math.hypot((r['s_ra']-h['ra'])*math.cos(math.radians(h['dec'])),r['s_dec']-h['dec'])*3600
                if distance>2: excluded+=1; continue
            uri=str(r.get('dataURL') or '')
            if 'tess' not in uri.lower() or not (uri.endswith('_lc.fits') or uri.endswith('_llc.fits') or uri.endswith('-lc.fits')):
                excluded+=1; continue
            selected.append({k:r.get(k) for k in ['obsid','obs_id','target_name','sequence_number',
                'provenance_name','t_min','t_max','t_exptime','dataURL','s_ra','s_dec']})
        # HLSP sequence_number can be absent or a campaign range. Parse only
        # explicit single-sector file tokens, never a year or arbitrary digits.
        import re
        for r in selected:
            tokens=re.findall(r'(?:-|_)s(\d{4})(?=[-_])',r['dataURL'])
            sector_set=set(map(int,tokens))
            if len(sector_set)==1:
                r['sector']=sector_set.pop(); r['sector_source']='URI single-sector token'
            elif len(sector_set)>1:
                r['sector']=None; r['sector_source']='multi-sector range, unresolved'
            elif r.get('sequence_number') is not None and 0<int(r['sequence_number'])<1000:
                r['sector']=int(r['sequence_number']); r['sector_source']='MAST sequence_number'
            else:
                r['sector']=None; r['sector_source']='unresolved'
        result.update(status='COMPLETE',observations=selected,excluded_non_lightcurve_rows=excluded,
            sectors=sorted(set(r['sector'] for r in selected if r['sector'] is not None)),
            products=sorted(set(r['provenance_name'] for r in selected)),
            unresolved_sector_rows=sum(r['sector'] is None for r in selected))
    except Exception as e:
        result.update(status='ERROR',error=type(e).__name__+': '+str(e),observations=[],sectors=[],products=[])
    print(name,result['status'],len(result['observations']),flush=True)
    return result

if __name__=='__main__':
    print('Outputs:',p.OUT,flush=True)
    archive=json.loads((p.OUT/'downloads/archive.json').read_text(encoding='utf-8'))
    extra=p.OUT/'downloads/archive-aliases.json'
    if extra.exists(): archive+=json.loads(extra.read_text(encoding='utf-8'))
    hosts={r['hostname']:r for r in archive}
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows=list(pool.map(query,enumerate(hosts.values())))
    p.save('metadata-all.json',json.dumps(dict(systems=rows,
        limits=['CAOM-discoverable TESS/HLSP timeseries in 2 arcsec cone',
                'No local light inventory available in this worktree',
                'No internal cadence gaps or quality masks available',
                'No science files downloaded or opened']),indent=2).encode())
