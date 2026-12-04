r"""Read-only public metadata/literature collection. Never downloads science data.
Run: D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/047_prepare.py
"""
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/047'
SYSTEMS = ['Kepler-16', 'Kepler-34', 'Kepler-35', 'Kepler-38', 'Kepler-47',
           'Kepler-413', 'Kepler-453', 'Kepler-1647', 'Kepler-1661', 'PH1', 'TOI-1338']

def save(name, data):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return dict(file=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

def get(url, name):
    raw = urlopen(Request(url, headers={'User-Agent':'SecondSun-literature-check/047'}), timeout=45).read()
    return raw, dict(url=url, **save(name, raw))

def mast(service, params):
    req = dict(service=service, params=params, format='json', pagesize=10000, page=1)
    body = urlencode({'request':json.dumps(req)}).encode()
    raw = urlopen(Request('https://mast.stsci.edu/api/v0/invoke', data=body), timeout=60).read()
    return raw, json.loads(raw)

def main():
    print('Workspace:', ROOT)
    print('Outputs:', OUT)
    OUT.mkdir(parents=True, exist_ok=True)
    brief = (ROOT/'research/astra/inbox/047-known-planet-truth-list.md').read_text(encoding='utf-8')
    special = re.search(r'TIC\s+\d+', brief).group()
    names = SYSTEMS + [special]
    query = 'select hostname,pl_name,ra,dec,tic_id from pscomppars where hostname in (' + ','.join("'"+n+"'" for n in names) + ')'
    receipts=[]; errors=[]; summary=[]
    url='https://exoplanetarchive.ipac.caltech.edu/TAP/sync?'+urlencode({'query':query,'format':'json'})
    raw, receipt = get(url, 'downloads/archive.json'); receipts.append(receipt)
    archive=json.loads(raw)
    for i, name in enumerate(names):
        host=[r for r in archive if r['hostname']==name]
        label=name if i<11 else '2021 TESS system'
        if not host:
            errors.append(dict(system=label,error='No exact archive host match')); continue
        h=host[0]
        try:
            raw, response=mast('Mast.Caom.Filtered.Position', dict(columns='*', filters=[
                {'paramName':'obs_collection','values':['TESS']},
                {'paramName':'dataproduct_type','values':['timeseries']}],
                position=f"{h['ra']}, {h['dec']}, {2/3600}"))
            receipts.append(dict(url='https://mast.stsci.edu/api/v0/invoke',
                                 **save(f'downloads/mast-position-{i:02}.json',raw)))
            if response.get('status')!='COMPLETE':
                raise RuntimeError('MAST status '+str(response.get('status')))
            rows=response.get('data',[])
            selected=[]
            # Query positions are metadata only. Retain mission timeseries rows;
            # target identity remains an explicit audit item, not a science access gate.
            for r in rows:
                selected.append({k:r.get(k) for k in ['obsid','obs_id','target_name','sequence_number',
                    'provenance_name','t_min','t_max','t_exptime','dataURL','s_ra','s_dec']})
            summary.append(dict(system=label,query_radius_arcsec=2,observations=selected,
                                sectors=sorted(set(int(r['sequence_number']) for r in rows if r.get('sequence_number') is not None)),
                                products=sorted(set(str(r.get('provenance_name')) for r in rows))))
            print(label, 'metadata rows',len(rows),'sectors',len(summary[-1]['sectors']))
        except Exception as e:
            errors.append(dict(system=label,error=type(e).__name__+': '+str(e)))
            print(label,'metadata query failed')
    save('metadata.json',json.dumps(dict(systems=summary,errors=errors),indent=2).encode())
    save('download-receipts.json',json.dumps(receipts,indent=2).encode())
    print('Metadata systems:',len(summary),'errors:',len(errors))

if __name__=='__main__':
    main()
