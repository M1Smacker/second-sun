"""One-worker public MAST acquisition, at most 2,000,000,000 network bytes.

No pipeline imports, flux inspection, authentication or automatic disk caches.
Metadata and per-file journals are private under 035b. No sample replacement.
"""
import importlib
import json
from pathlib import Path
import re
import sys
import time
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module('035b_common')
import requests

LIMIT = 2_000_000_000
API = 'https://mast.stsci.edu/api/v0/invoke'
DOWNLOAD = 'https://mast.stsci.edu/api/v0.1/Download/file'
PATTERN = re.compile(r'tess\d+-s(\d+)-(\d+)-\d+-s_lc\.fits$')


def query(service, params):
    rows = []
    for page in range(1, 100):
        request = dict(service=service, params=params, format='json',
                       pagesize=10000, page=page)
        for attempt in range(3):
            try:
                response = requests.post(API, data={'request': json.dumps(request)}, timeout=(20, 90))
                response.raise_for_status()
                obj = response.json()
                if obj.get('status') != 'COMPLETE':
                    raise RuntimeError('MAST query incomplete')
                break
            except (requests.RequestException, ValueError, RuntimeError):
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
        rows.extend(obj['data'])
        if page >= obj.get('paging', {}).get('pagesFiltered', 1):
            return rows
    raise RuntimeError('MAST pagination limit')


def plan(selected, inventory):
    missing = {int(x['tic']) for x in inventory['manifest'] if not x['files']}
    filters = [dict(paramName=k, values=v) for k, v in (
        ('target_name', list(map(str, sorted(missing)))), ('obs_collection', ['TESS']),
        ('provenance_name', ['SPOC']), ('t_exptime', [dict(min=119, max=121)]))]
    observations = query('Mast.Caom.Filtered', dict(columns='*', filters=filters))
    ids = []
    for o in observations:
        if (int(o['target_name']) not in missing or o['provenance_name'] != 'SPOC'
                or abs(float(o['t_exptime'])-120) > 1):
            raise PermissionError('MAST observation mismatch')
        ids.append(str(o['obsid']))
    products = []
    for start in range(0, len(ids), 100):
        products.extend(query('Mast.Caom.Products', dict(obsid=','.join(ids[start:start+100]))))
    chosen = {}
    for p in sorted(products, key=lambda x: x.get('productFilename', '')):
        name = p.get('productFilename', '')
        m = PATTERN.fullmatch(name)
        if not m or p.get('productSubGroupDescription') != 'LC':
            continue
        sector, star = map(int, m.groups())
        if star not in missing:
            continue
        uri = p['dataURI']
        if not uri.startswith('mast:TESS/product/') or Path(uri).name != name:
            raise PermissionError('MAST URI mismatch')
        size = int(p['size'])
        if size <= 0:
            raise ValueError('Missing product size')
        chosen.setdefault((star, sector), dict(tic=star, sector=sector, name=name,
                                               bytes=size, uri=uri))
    files = [chosen[k] for k in sorted(chosen)]
    result = dict(missing_stars=len(missing), observation_count=len(observations),
                  files=files, bytes=sum(x['bytes'] for x in files), limit_bytes=LIMIT,
                  sample_sha256=C.digest(C.OLD/'sample.json'))
    C.write(C.OUT/'download-plan.json', result)
    return result


def main():
    print('ROOT', C.ROOT, 'WRITE', C.OUT, flush=True)
    selected = C.sample()
    allowed = {int(x['tic']) for x in selected}
    inventory = C.read(C.OLD/'inventory.json')
    assert {int(x['tic']) for x in inventory['manifest']} == allowed
    planpath = C.OUT/'download-plan.json'
    p = C.read(planpath) if planpath.exists() else plan(selected, inventory)
    assert p['sample_sha256'] == C.digest(C.OLD/'sample.json')
    if p['bytes'] > LIMIT:
        C.write(C.OUT/'acquisition.json', dict(status='blocked_size_limit',
                                             planned_files=len(p['files']), planned_bytes=p['bytes'],
                                             downloaded_files=0, downloaded_bytes=0))
        print('Acquisition blocked: planned bytes exceed limit', p['bytes'], flush=True)
        return False
    ledgerpath = C.OUT/'download-ledger.json'
    ledger = C.read(ledgerpath) if ledgerpath.exists() else dict(network_bytes=0, files={}, failures=[])
    for item in p['files']:
        star = item['tic']
        if star not in allowed or not PATTERN.fullmatch(item['name']):
            raise PermissionError('Unselected download')
        dest = C.OUT/'lc'/str(star)/item['name']
        relative = str(dest.relative_to(C.ROOT))
        if relative in ledger['files']:
            if not dest.exists() or C.digest(dest) != ledger['files'][relative]['sha256']:
                raise RuntimeError('Downloaded file changed')
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            raise RuntimeError('Unjournaled destination exists')
        part = dest.with_suffix('.part')
        for attempt in range(3):
            if ledger['network_bytes']+item['bytes'] > LIMIT:
                ledger['failures'].append(dict(path=relative, reason='network_byte_cap'))
                break
            try:
                with requests.get(DOWNLOAD, params={'uri': item['uri']}, stream=True,
                                  timeout=(20, 120)) as response:
                    response.raise_for_status()
                    with part.open('wb') as out:
                        for block in response.iter_content(1024*1024):
                            if ledger['network_bytes']+len(block) > LIMIT:
                                raise RuntimeError('Network byte cap')
                            out.write(block)
                            ledger['network_bytes'] += len(block)
                if part.stat().st_size != item['bytes']:
                    raise ValueError('Download size mismatch')
                part.replace(dest)
                entry = dict(path=relative, sector=item['sector'], bytes=item['bytes'])
                C.load(entry, star, allowed, flux=False)
                entry['sha256'] = C.digest(dest)
                ledger['files'][relative] = entry
                break
            except (requests.RequestException, OSError, ValueError, RuntimeError) as exc:
                # Detailed exception may contain identifiers: private journal only.
                ledger['failures'].append(dict(path=relative, attempt=attempt+1, reason=str(exc)))
                if dest.exists():
                    raise RuntimeError('Downloaded FITS failed validation') from exc
                time.sleep(2**attempt)
            finally:
                C.write(ledgerpath, ledger)
    bystar = {int(x['tic']): x for x in inventory['manifest']}
    for item in p['files']:
        relative = str((C.OUT/'lc'/str(item['tic'])/item['name']).relative_to(C.ROOT))
        if relative in ledger['files']:
            bystar[item['tic']]['files'].append(ledger['files'][relative])
    for row in bystar.values():
        row['files'].sort(key=lambda x: x['sector'])
    complete = len(ledger['files']) == len(p['files'])
    summary = dict(status='complete' if complete else 'partial_download_failures',
                   manifest=list(bystar.values()), downloaded_files=len(ledger['files']),
                   downloaded_bytes=sum(x['bytes'] for x in ledger['files'].values()),
                   network_bytes=ledger['network_bytes'], failed_attempts=len(ledger['failures']),
                   no_files=sum(not x['files'] for x in bystar.values()),
                   planned_files=len(p['files']), planned_bytes=p['bytes'])
    C.write(C.OUT/'acquisition.json', summary)
    print(json.dumps({k: v for k, v in summary.items() if k != 'manifest'}), flush=True)
    return complete


if __name__ == '__main__':
    main()
